# Know which exact source-ZIP trials you already have

The 43 source-ZIP entry points are independently pinned. Downloads can be renamed, duplicated or be the wrong snapshot. Instead of invoking Python on each guessed file, inventory a single explicitly selected, quiet folder:

```sh
python -S -B verify_trial.py --inventory ./downloaded-trials
python -S -B verify_trial.py --inventory ./downloaded-trials --require-trial packreceipt --require-trial digitwitness-duration-unit
```

This is a read-only inventory. Only direct files with a `.zip` extension (case-insensitive) are considered: no recursion, no extraction, no execution, no network. Unknown bytes remain unrecognized even when the filename suggests a known project. The report keeps duplicate copies by content SHA, available named trials and missing explicitly requested trials separate. Nonregular entries, oversized files and read failures remain unavailable rather than being silently ignored. Bounds: at most 256 ZIP entries, 16 MiB per file and 256 MiB aggregate. The chosen directory must be trusted and quiet; this is not a sandbox or a guarantee about a concurrently changing filesystem.

Exit 0 means inventory complete and any requested trial is available (unknown unrelated ZIPs may still be present); 1 means a complete inventory lacks a required exact archive; 2 means the inventory is unavailable or partial. Availability is not a completed trial or evidence of adoption. The existing individually selected `verify_trial.py TRIAL FILE.zip` command still requires a separate explicit invocation.

## Actual local replay

Three real independently downloaded pinned source archives, a renamed duplicate, an unknown invented file and a nested ignored archive. The complete case identifies all three trials despite renaming; requesting the undownloaded personal archive returns missing, and a directory named `.zip` produces partial evidence, never a false completed inventory. Source bytes remain unchanged and no archive is executed. [Captured exact output](quickstart-inventory-observed.json).

Download the three fixed ZIPs shown by `--describe packreceipt`, `--describe digitwitness-duration-unit` and `--describe handoffcut`; save them in a separate directory as `packreceipt.zip`, `digitwitness.zip`, `handoffcut.zip`, and run:

```sh
python -S -B inventory_replay.py ./downloaded-trials
```

## Local visual alternative

[Download the pinned standalone HTML](https://github.com/aevumworks/aevumworks/blob/433718158fab4745ac8543de84437909acbcfcc6/trial-inspector.html) using GitHub Download raw file, then open it locally. Browser file selection is explicit and does not scan folders automatically; the 43 reviewed SHA-256 pins match the Python catalog. No archive extraction or execution. [Evidence and limits](TRIAL-INSPECTOR-DEVELOPMENT.md).
