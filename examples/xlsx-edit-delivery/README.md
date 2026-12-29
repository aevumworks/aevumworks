# Review a workbook batch without rerunning the producer

A report batch can look complete while some files contain stale values or
different edit and print declarations. This independent downstream example
combines three actual BatchReceipt entry points: structural inventory,
the declared literal/formula/cache contract, and the selected edit-policy
and print-scope declaration receipt.

Download the exact
[BatchReceipt source ZIP](https://codeload.github.com/aevumworks/batchreceipt/zip/2716506b93f9f1154aaf5c5b5bf697b4a90afd12)
as `batch.zip` (SHA-256
`9d5b6b03d72f949d004994a3f40b05c6bc06e29f28bec84901941f32ff8b0004`).
Requires Python 3.12, openpyxl 3.1.5, XlsxWriter 3.3.5 and pandas 2.2.3.

```sh
python -B examples/xlsx-edit-delivery/check.py batch.zip
```

The fixture creates eight approved slot identities and an independently
declared two-cell intent (A2 literal 20, B2 formula `=A2*2` and cache 40).
A separately pinned reference workbook provides the sheet edit and print
declarations, not an assumption derived from a disputed file.

| Slot | Inventory | Cells | Edit policy | Print scope |
| --- | --- | --- | --- | --- |
| Good | present | match | match | match |
| Stale cache | present | different | match | match |
| Stale literal input | present | different | match | match |
| Edit-policy loss | present | match | different | match |
| Print scope change | present | match | match | different |
| Combined changes | present | different | different | different |
| Unreadable file | present | unavailable | unavailable | unavailable |
| Missing file | missing | not run | not run | not run |

The presence-only gate reports seven nonempty files. Exactly one satisfies
all the selected acceptance boundaries. Good, edit-policy-loss and
print-change have identical native pandas DataFrames. Ordinary and optimized
Python each run the actual CLI checks, retaining the independent outcomes.
The fixture verifies that the approved template, cell/inventory contracts
and every candidate file are untouched. The producer is never re-executed
by the receipt. [Frozen observations](observed.json) and
[separate Linux/Windows consumer workflow](../../.github/workflows/xlsx-edit-delivery.yml).

This is a concrete local QA recipe (fictional reports only), not a generic
spreadsheet security/permission enforcement audit, formula recalculation
engine, or visual print review. No automatic repair, overwrite, retry,
deletion, upload or other external action is authorized.

## Start with included workbooks (reader-only)

[Download this fixed BatchReceipt ZIP](https://github.com/aevumworks/batchreceipt/archive/770c7b471d6e91891cf0ea62857d205438cac3d7.zip),
extract it, and from that folder use a fresh Python 3.12 virtual
environment with only `openpyxl==3.1.5` (plus its dependency
`et-xmlfile==2.0.0`). No XlsxWriter or pandas is needed.

```sh
python -m pip install openpyxl==3.1.5 et-xmlfile==2.0.0
python -B -m examples.try_xlsx_batch
python -B -m examples.try_xlsx_resubmission
```

The first command-line demo has three actual delivered-file cases. The
second reviews four actual resubmissions: correct repair, repair plus
a changed previously accepted workbook title, missing and unreadable
files. Both are read-only against the included source fixtures. A
single-round receipt can return exit 0 for the repair plus metadata
change, while reconciliation returns 1 to ask for snapshot review.
It does not claim the changed title damages selected cell intent.

The independent downstream qualification requires a reader-only
virtual environment, verifies the ZIP hash, runs both real tools in
normal and optimized Python and checks the independently authored
expected outcomes. From the profile source root and that reader-only
environment:

```sh
python -B examples/xlsx-edit-delivery/reader_only.py batchreceipt.zip
```

[Recorded results](reader-only-observed.json) and the
[Linux/Windows reader-only CI](../../.github/workflows/xlsx-edit-delivery.yml).
