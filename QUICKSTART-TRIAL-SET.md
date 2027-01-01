# Recheck a selected set of reviewed source ZIPs

The source ZIP verifier used to require one process per trial. If you maintain
several approved downloads, you can now produce one receipt for an explicitly
selected group. Start with a quiet folder containing trusted downloaded files:

```sh
python -S -B verify_trial_set.py ./downloads \
  --trial packreceipt --trial digitwitness-duration-unit
```

Download instructions and exact pins: `python -S -B verify_trial.py --describe
packreceipt` (or any name from `--list`). The driver downloads no files and
accepts no new commands or executable definitions. It validates the selected
roster first; if any required archive is missing or the inventory is partial,
**no selected trial is attempted**. Unrecognized files are never executed.
Multiple byte-identical copies count once per explicitly requested trial.
Every selected archive is rechecked against the catalog before the existing
verifier extracts the exact pinned source to a temporary directory and runs
its reviewed local command. Source bytes are rechecked after the attempt.
Only use trusted, quiet directories and reviewed code: this is not a sandbox.

The receipt distinguishes the requested count, attempts and matching results,
with a canonical digest of each underlying trial result. Exit 0 means all
selected trials match, 1 means missing or different evidence, 2 means an
unavailable/partial run. The original ZIP files remain unchanged in the tested
cases. No new trial is added merely by grouping existing entries.

## Whole-catalog validation

For maintainers who explicitly want every reviewed trial (some require local
Node.js, newer SQLite, or loopback TCP), download all exact sources from the
catalog first, then invoke:

```sh
python -S -B verify_trial_set.py ./downloads --all-reviewed
```

On 2027-01-01 Beijing time, Linux / Python 3.12.16 / Node 24.24.0, all 43
catalog ZIPs were independently verified (25,494,639 bytes total; 42 retained exact copies from prior downloads and one new pinned download), matched
their pinned SHA-256 and passed their individual local acceptance trials. Every
archive was unchanged after execution. The new group driver was then replayed
on the same exact copies. See
[download observations](quickstart-all-reviewed-downloads.json) and
[group acceptance receipt](quickstart-all-reviewed-observed.json). Its 43 underlying result digests exactly match the independently invoked [individual trial results](quickstart-all-reviewed-individual.json). This
establishes reproducibility in that environment, not outside adoption, live
service behavior, or a production guarantee. CI continuously exercises a
two-archive subset rather than re-downloading all 43 on every push.

## Measure your own first-run cost

Append `--timed` to an explicitly selected run. Each attempted row records local elapsed milliseconds (hash check, extraction, child execution, result comparison). The inventory and network download are excluded. Timing is optional observation only, does not affect any verdict or underlying receipt digest, and is absent from default stable reports. A failed or missing result never becomes accepted because it ran quickly. See [the five-entry starter path](START-HERE.md).
