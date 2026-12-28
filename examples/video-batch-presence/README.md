# Video batch preflight without rerendering

When a batch producer returns six filenames, checking that the paths
exist is necessary but not enough. This native downstream example
combines **BatchReceipt** (which approved jobs delivered nonempty files)
with **CadenceWitness** (whether the installed FFmpeg actually sees the
declared ordinary video streams and minimum decoded frames).

Download these exact source archives:

- [BatchReceipt](https://codeload.github.com/aevumworks/batchreceipt/zip/ca09f4ab3ce0c64cdfafd496cabd26282e38f126) SHA-256 `110c3fc13212bb25ee6367de91ea4dc7a3760ca49fc52ae9866e9d7dcef61c96`.
- [CadenceWitness](https://codeload.github.com/aevumworks/cadencewitness/zip/36338c430900cc9426ec1fa86aaaf2f673bba8bb) SHA-256 `63d1b5f547b7a454e82437a8eb697ce6ca59f5d3f925dc87a10e1e8184e00874`.

With Python 3.12 and FFmpeg/FFprobe on PATH:

```sh
python -S -B examples/video-batch-presence/check.py batch.zip cadence.zip
```

It verifies both source ZIP byte hashes, creates a six-slot fictional
delivery using native silent AAC, solid-color video and one solid JPEG,
then runs a fixed independent expected matrix in both ordinary and
optimized Python. All paths are temporary; the producer is not
executed again by either receipt.

| Approved job | File inventory | Video presence | Result |
| --- | --- | --- | --- |
| good | present | matches | pass |
| cover-only | present | differs | inspect mismatch |
| single-frame | present | differs | inspect mismatch |
| unexpected-cover | present | differs | inspect mismatch |
| unreadable | present | unavailable | investigate, not automatic retry |
| missing | missing | not run | missing job |

A nonempty inventory passes five of six slots, but only one passes
the independently declared video policy (one ordinary stream, at
least two decoded frames, zero attached pictures). Two verification
modes each execute one inventory and five presence commands; the
source directory and approval bytes remain unchanged.
[Recorded receipt](observed.json) and [native Linux workflow](../../.github/workflows/video-batch-presence.yml).

This is a first-pass QC gate, not a complete review of video content,
timing, quality or playback. Missing/mismatching/unavailable results
remain classifications for the operator; no rerender, deletion,
overwrite, automatic upload or retry is authorized. For approved exact
shot content and final receiver bytes, see [the three-tool delivery
trial](../../VIDEO-DELIVERY-TRIAL.md).
