# From video batch to approved receiver
# 视频交付：缺片、错片与传输替换

A file inventory cannot tell whether an existing MP4 contains the **right**
shot. A video semantic receipt cannot establish that exact accepted bytes
arrived at the recipient. This executable trial connects three tools without
requiring any account, model, or package installation.

## Run locally

Python 3.10+, FFmpeg/FFprobe with libx264. Download the three fixed archives
using the links below and save with the indicated filenames. Do not substitute
a branch or newer source. The runner independently verifies all three exact
archive SHA-256 values before execution; no automatic download.

| Save as | Reviewed snapshot | SHA-256 |
|---|---|---|
| batch.zip | [BatchReceipt](https://github.com/aevumworks/batchreceipt/archive/ac71b47391537fdc3edcb96e6c0d27e01ce29320.zip) | `55cd8dc70a96c31c43daae7e202fa555cd9d57570d44ea2758fa2eebe0fc35b3` |
| cadence.zip | [CadenceWitness](https://github.com/aevumworks/cadencewitness/archive/b33ef9969027a4b41b71f2b5f0741d68182e7960.zip) | `66cb9cb52259a012539db7be6d46401c736ef44e5c00b558f9ac06652ad4910b` |
| pack.zip | [PackReceipt](https://github.com/aevumworks/packreceipt/archive/8116cd5800b6837a18d63fcc9fc5a52aab26272d.zip) | `cd817758cdab98d5c988d59bed5178305f084fb0b716587e173af2c7db0f8785` |

Save [verify_video_delivery.py](verify_video_delivery.py) alongside them:

```sh
python -S -B verify_video_delivery.py batch.zip cadence.zip pack.zip
```

## Reproduced on FFmpeg 7.1.6

Three original silent 64×48 clips, four frames per clip. Chinese paths with
spaces. The script creates and inspects only its temporary synthetic files.

| Stage | Result |
|---|---|
| Initial exact file inventory | Exit 1: missing slot 003 |
| Initial independently pinned timeline checks | 001 matches; 002 wrong shot despite equal durations/PTS; 003 unverified |
| Separately assembled delivery | Only the two identified slots replaced from approved fixture references, all three match |
| Recipient after exact copy | Byte receipt exit 0 |
| Recipient after replacing 002 with another shot | Byte receipt exit 1 |

The original delivery and independent reference source hashes remain unchanged.
A real recovery may require re-rendering rather than copying; the script
does not authorize or perform repairs on your files. It freezes a manifest
only after both first gates accept the new assembly. It does not assess
audio, subjective quality, playback on all devices, signatures, or
authenticity of independently supplied approvals. Stable local trusted data
only; Python execution is not a sandbox.

**实际工作流：** 先确认哪条素材缺失；再按独立参考核对每个镜头内容和时间轴；
另建交付目录，只补已明确问题的镜头；通过验收后冻结文件哈希，再核对接收端。
不要用刚收到的文件反过来生成“正确”的参考。
