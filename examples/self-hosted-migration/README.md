# Self-hosted app migration: check storage and data independently

Changing the Docker Compose project name can redirect a service to a newly
named volume. Even with the correct endpoint, a backup may contain stale
SQLite rows. These are separate failure modes. Run both selected checks
before deciding whether to use a restored app.

## Try the complete fictional migration locally

Download these fixed development source archives (not releases):

- [PackReceipt ZIP](https://codeload.github.com/aevumworks/packreceipt/zip/45390a91cd9f288dad5b75ccaede803c60e5020c), SHA-256 `ea99eadabfa711c8175b031f67a4cb65e8a7da3668bbfa7da18478c228a00698`.
- [DigitWitness ZIP](https://codeload.github.com/aevumworks/digitwitness/zip/419ff7d0f2f82e96c8362abb75b542ebb1335be5), SHA-256 `4ef48146b79c324305bdc7f8d428ee5ee35edcf4ee09bcb3c20645e480a83783`.

From a copy of this profile repository, using Python 3.12 / SQLite 3.37+:

```sh
python -S -B examples/self-hosted-migration/gate.py packreceipt.zip digitwitness.zip --demo
```

No Docker engine or packages are needed for the demo. It checks the exact
archive hashes before extracting and invoking the pinned source programs. The
two saved configurations are actual Compose v5.8.1 config-only captures on an
invented model. The data fixtures are actual temporary SQLite online backup
and deliberately incomplete main-file-only control (never copy a real live
database this way). The selected column has the same row count with an old
value in the incomplete copy.

| Scenario | Storage | Selected data | Overall |
| --- | --- | --- | --- |
| Both correct | match | match | 0 |
| Different resolved volume | mismatch | match | 1 |
| Stale snapshot, same count | match | mismatch | 1 |
| Both wrong | mismatch | mismatch | 1 |
| Wrong config approval pin | unavailable | mismatch | 2 |
| Wrong database approval pin | mismatch | unavailable | 2 |
| Sidecar present | match | unavailable | 2 |

The [actual receipt](observed.json) preserves the independent outcomes.
Eleven child CLI invocations across seven cases; unavailable inputs are
refused before invoking that axis. Neither independent axis masks the other.

The optional native replay compares the saved config bytes to two fresh
`config --format json` invocations, with an absent Docker socket and a
fictional image name:

```sh
python -S -B examples/self-hosted-migration/capture_configs.py /path/to/docker-compose-v5.8.1
```

It requires the official Linux x86-64 binary pinned by [the PackReceipt native
research](https://github.com/aevumworks/packreceipt/blob/45390a91cd9f288dad5b75ccaede803c60e5020c/examples/COMPOSE-STORAGE-REVIEW.md).
[Capture evidence](compose-capture.json). It never starts a container or
contacts an engine. The data scenario is based on the [native SQLite WAL
experiment](../sqlite-restore-delivery/README.md#committed-wal-state-a-separate-practical-check).

## Apply to your own trusted reviewed files

Use only settled, local rollback-journal SQLite snapshots; preserve the
original independently approved configuration and snapshot before migration.
Verify their SHA-256 pins independently and select an ordinary table with a
single integer primary key and a distinct scalar column. Save Compose
resolved JSON privately; it may contain environment values. The command
doesn't print configuration values or upload anything.

```sh
python -S -B examples/self-hosted-migration/gate.py packreceipt.zip digitwitness.zip \
  --approved-config approved.json --candidate-config candidate.json \
  --approved-config-sha256 APPROVED_CONFIG_SHA256 \
  --approved-db approved.db --candidate-db restored.db \
  --approved-db-sha256 APPROVED_DB_SHA256 \
  --table archive --key id --column value
```

Exit 0 selected checks match, 1 mismatch, 2 unavailable. Input file hashes
are checked before and after reading, but this is not a concurrent-write
snapshot facility. The caller must establish separately that the database
being examined actually came from the intended volume. Both passes are
necessary for these two checks, **not sufficient for a complete restore**.
No actual running service, file ownership, other tables, full schema,
credentials, container startup or rollback is checked. Never treat a
receipt as authorization to start an app. See the individual tools for
precise scope and bounds.
