"""Independent native video batch acceptance without starting or retrying a producer."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import subprocess
import sys
import tempfile
from zipfile import ZipFile

BATCH = ("batchreceipt", "ca09f4ab3ce0c64cdfafd496cabd26282e38f126",
         "110c3fc13212bb25ee6367de91ea4dc7a3760ca49fc52ae9866e9d7dcef61c96")
CADENCE = ("cadencewitness", "36338c430900cc9426ec1fa86aaaf2f673bba8bb",
           "63d1b5f547b7a454e82437a8eb697ce6ca59f5d3f925dc87a10e1e8184e00874")
IDS = ("good", "cover-only", "single-frame", "unexpected-cover", "unreadable", "missing")
EXPECTED = {
    "inventory_failures": ["missing"],
    "presence_mismatches": ["cover-only", "single-frame", "unexpected-cover"],
    "presence_unavailable": ["unreadable"],
    "passed": ["good"],
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def extract(path, folder, pin):
    name, rev, digest = pin
    with Path(path).open("rb") as f:
        raw = f.read(32 * 1024 * 1024 + 1)
    require(len(raw) <= 32 * 1024 * 1024 and sha(raw) == digest, "source pin mismatch")
    prefix = name + "-" + rev
    with ZipFile(io.BytesIO(raw)) as archive:
        entries = archive.infolist()
        require(len(entries) <= 4096 and sum(x.file_size for x in entries) <= 128 * 1024 * 1024,
                "source expansion budget")
        seen = set()
        for x in entries:
            p = PurePosixPath(x.filename)
            require(not p.is_absolute() and p.parts and p.parts[0] == prefix
                    and all(k not in (".", "..") and "\\" not in k and ":" not in k for k in p.parts)
                    and not stat.S_ISLNK(x.external_attr >> 16) and x.filename.casefold() not in seen,
                    "invalid source entry")
            seen.add(x.filename.casefold())
        archive.extractall(folder)
    return folder / prefix


def run(*args):
    subprocess.run(args, capture_output=True, check=True, timeout=30)


def invoke(cwd, args, optimized):
    cmd = [sys.executable, "-E", "-S", "-B"] + (["-O"] if optimized else [])
    p = subprocess.run(cmd + list(map(str, args)), cwd=cwd, capture_output=True, timeout=60)
    require(p.returncode in (0, 1, 2), "unrecognized CLI status")
    return p


def check(batch_zip, cadence_zip):
    with tempfile.TemporaryDirectory(prefix="video-batch-presence-") as directory:
        root = Path(directory)
        batch = extract(batch_zip, root, BATCH)
        cadence = extract(cadence_zip, root, CADENCE)
        source = root / "交付 stage"
        source.mkdir()
        files = {slot: source / (slot + ".mp4") for slot in IDS}
        cover = root / "cover.jpg"
        run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x48",
            "-frames:v", "1", "-c:v", "mjpeg", str(cover))
        video = ("-f", "lavfi", "-i", "color=blue:s=64x48:r=6:d=1")
        run("ffmpeg", "-v", "error", *video, "-c:v", "mpeg4", str(files["good"]))
        run("ffmpeg", "-v", "error", *video, "-frames:v", "1", "-c:v", "mpeg4",
            str(files["single-frame"]))
        run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=8000:cl=mono:d=1",
            "-i", str(cover), "-map", "0:a", "-map", "1:v", "-c:a", "aac", "-c:v", "copy",
            "-disposition:v:0", "attached_pic", str(files["cover-only"]))
        run("ffmpeg", "-v", "error", *video, "-i", str(cover), "-map", "0:v", "-map", "1:v",
            "-c:v:0", "mpeg4", "-c:v:1", "copy", "-disposition:v:1", "attached_pic",
            str(files["unexpected-cover"]))
        files["unreadable"].write_bytes(b"not a media container")
        contract = root / "approved.json"
        contract.write_bytes(json.dumps({"version": 1, "inputs": [
            {"id": slot, "artifacts": [{"path": files[slot].name, "kind": "nonempty"}]}
            for slot in IDS]}, sort_keys=True).encode())
        pin = sha(contract.read_bytes())
        before = {p: sha(p.read_bytes()) for p in source.iterdir()}
        output = []
        for optimized in (False, True):
            inventory = invoke(batch, ["batchreceipt.py", "--verify-stage", "--contract", contract,
                                        "--stage", source, "--require-contract-sha256", pin], optimized)
            result = json.loads(inventory.stdout)
            require(inventory.returncode == 1 and result["producer_executed"] is False,
                    "inventory gate unexpectedly altered or started producer")
            report = {key: [] for key in EXPECTED}
            report["inventory_failures"] = result["retry_candidates"]
            for slot in IDS:
                if slot in report["inventory_failures"]:
                    continue
                q = invoke(cadence, ["video_presence_receipt.py", files[slot],
                                     "--expected-video-tracks", "1", "--min-frames", "2",
                                     "--expected-attached-pictures", "0"], optimized)
                if q.returncode in (0, 1):
                    r = json.loads(q.stdout)
                    require(r["matches"] is (q.returncode == 0), "presence exit/report disagreement")
                destination = {0: "passed", 1: "presence_mismatches", 2: "presence_unavailable"}[q.returncode]
                report[destination].append(slot)
            require(report == EXPECTED, "unexpected received delivery verdict")
            require(before == {p: sha(p.read_bytes()) for p in source.iterdir()}
                    and pin == sha(contract.read_bytes()), "delivery changed")
            output.append({"optimized": optimized, **report})
        return {"modes": output, "producer_executed_by_receipt": False,
                "source_unchanged": True}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch_zip", type=Path)
    p.add_argument("cadence_zip", type=Path)
    a = p.parse_args()
    print(json.dumps(check(a.batch_zip, a.cadence_zip), indent=2, sort_keys=True))
