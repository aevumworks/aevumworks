# From a verified ready queue to an accepted task delivery

Two different receipts are needed before a workflow closes a task:
the selected work is eligible on a pinned revision, and the intended
artifact actually arrived. After closing, replan rather than reusing
the previous snapshot. This local, fictional example composes exact
versions of HandoffCut and BatchReceipt, using actual CLI calls and
a disposable SQLite task store.

| Fixture | Ready plan | Artifact | Commit | Successor becomes ready? |
| --- | --- | --- | --- | --- |
| Exactly matching | 0 | 0 | 0 | Yes |
| Missing file | 0 | 1 | — | No |
| Wrong file bytes | 0 | 1 | — | No |
| Changed plan priority | 1 | — | — | No |
| Stale revision before acceptance | 1 | — | — | No |
| Competing update after artifact check | 0 | 0 | 1 | No |

Only the exact case closes the fictional report and makes its dependent
review ready. Its previous ready projection is subsequently rejected
against the newer graph snapshot. Every fresh projection is independently
verified. No actual task is dispatched, no producer is called, and the
staged source bytes stay intact.

Download the pinned source archives and run with Python 3.10+:

- [BatchReceipt source](https://codeload.github.com/aevumworks/batchreceipt/zip/e4578d28fd94b1450baedabc3699272048d4879f)
- [HandoffCut source](https://codeload.github.com/aevumworks/handoffcut/zip/ae7d5eb96a509e3353b159e33d3267b88c0daa2a)

```sh
python -S -B examples/agent-ready-delivery/check.py batchreceipt.zip handoffcut.zip
```

The source archive digests are pinned in the script; no external packages,
accounts, network requests by the script, or production task store.
[Actual result](observed.json) is replayed in CI, including optimized mode.

These are separate local checks, not atomic across a real filesystem and
database. A real integration needs an independently authorized graph
proposal, immutable or quiet artifact storage, and verification of the
currently approved source. The demo does not grant dispatch permission
or guarantee artifact stability after a receipt.
