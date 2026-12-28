# Don't close an agent task just because it says “done”

A useful local agent workflow must establish both **the right delivered files** and **the right task state**. Neither a successful producer acknowledgment nor a valid graph revision alone establishes both.

This offline consumer uses actual pinned [BatchReceipt](https://github.com/aevumworks/batchreceipt/tree/e4578d28fd94b1450baedabc3699272048d4879f) and [HandoffCut](https://github.com/aevumworks/handoffcut/tree/a043601edbebaa5158c8a873c87333369a18b8d7) CLIs with a fictional two-report task. It prepares an independent exact artifact contract and an explicit authorized graph proposal before reviewing the received files. It checks the candidate directory a second time before sending the version-bound proposal, and never retries a stale submission automatically. The task's preparation dependency is already closed. No producer, model, API, or actual account is involved.

| Case | Initial artifact check | Final check | Graph commit | Closed? |
|---|---:|---:|---:|---|
| Exact two files | 0 | 0 | 0 | Yes |
| Missing report | 1 | — | — | No |
| Same names and IDs, wrong payload bytes | 1 | — | — | No |
| Extra unapproved file | 1 | — | — | No |
| Wrong approval pin | 2 | — | — | No |
| File changed after the first receipt | 0 | 1 | — | No |
| Another actor changes graph revision | 0 | 0 | 1 (stale) | No |
| Proposal token from a different store | 0 | 0 | 1 (stale) | No |

The native CLI trial repeats all eight cases with normal and optimized Python: **24 artifact checks, six commit attempts, two accepted closes, 14 blocked**. An independent final read confirms the exact intended state and graph revision. The gate never modifies stage files; the change-after-receipt fixture deliberately changes its own test file between checks.

This is a trusted, quiet local stage and fictional explicitly authorized close, **not** an atomic transaction across the filesystem and database: artifacts could still change after the final check. To use for real deliveries, enforce immutable/pinned receiver storage or an agreed single-writer boundary and protect the independent approval and task store. The gate does not prove producer completion, distributed durability, or authorize a task close from an untrusted receipt.

## Run the actual checks

Download these exact pinned source ZIPs (the script checks their SHA-256 values before extracting):

- [BatchReceipt source](https://codeload.github.com/aevumworks/batchreceipt/zip/e4578d28fd94b1450baedabc3699272048d4879f)
- [HandoffCut source](https://codeload.github.com/aevumworks/handoffcut/zip/a043601edbebaa5158c8a873c87333369a18b8d7)

From this repository root, Python 3.10+, no packages:

```sh
python -S -B examples/agent-task-delivery/check.py batchreceipt.zip handoffcut.zip
```

The [recorded trial](observed.json) contains exit statuses and final revisions, no private records. [Cross-platform workflow](../../.github/workflows/agent-task-delivery.yml) replays both exact source snapshots.
