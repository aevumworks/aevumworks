# Separate transport acceptance from release acceptance

A successful artifact upload and download does not show that a built
wheel matches the independently approved source. This example runs the
actual PackReceipt build and release-set checker at
[fixed source commit 507fc9a](https://github.com/aevumworks/packreceipt/tree/507fc9a5982d78fdd30cce5f28b1d00a2aa096d7).
The producer builds a genuine development zipapp, source bundle and wheel
and creates two fictional, internally consistent metadata mutations of
that wheel. No package is uploaded to a package index and no candidate
wheel is executed.

| Candidate | Producer byte receipt | Independent release gate |
| --- | --- | --- |
| Actual approved build | Match | Match |
| Wrong Python requirement (>=99) | Match | Reject dependency declarations |
| Wrong metadata version (9.9.9) | Match | Reject release identity |

The local replay reproduced all three outcomes on Python 3.12.16,
setuptools 84.2.1 and wheel 0.48.0. The
[hosted cross-job workflow](../../.github/workflows/packreceipt-release-handoff.yml)
uses separate producer and Linux/Windows receiver jobs, with pinned official
artifact upload/download actions. Hosted results are separate from the local
replay. The receiver independently obtains the pinned approved source, not a
contract generated from the disputed artifact.

## Try locally

Download [the exact approved source ZIP](https://github.com/aevumworks/packreceipt/archive/507fc9a5982d78fdd30cce5f28b1d00a2aa096d7.zip)
as `approved.zip` in the profile repository root (the script checks the full
archive SHA-256). Prepare requires Python 3.12 with setuptools 84.2.1 and
wheel 0.48.0 already installed; the receiver uses only Python's standard
library. Run in a disposable local directory:

```sh
python -B examples/packreceipt-release-handoff/replay.py prepare approved.zip artifact-demo
python -B examples/packreceipt-release-handoff/replay.py verify approved.zip artifact-demo
```

The producer creates a new folder only, and the receiver checks all
six transferred files and independently verifies the three complete
release candidates. This is exact release-set acceptance for the trusted
PackReceipt source, not a general packaging security scanner or proof of
runtime compatibility. The producer's transport receipt is not an
independent approval or authenticated provenance.
