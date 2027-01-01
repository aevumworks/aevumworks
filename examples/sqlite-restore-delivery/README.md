# SQLite restore delivery: schema, values and allocator history are separate gates

A successful database integrity check is not enough. These independent
local tools answer different questions: **PackReceipt** checks the approved
foreign-key inventory and actual reference violations, while **DigitWitness**
checks exact selected scalar values by integer key and SQLite storage class,
and independently checks the selected AUTOINCREMENT allocator history.
None is a substitute for the others.

## Reproduce with no dependencies

Download the fixed development sources (not releases):

- [PackReceipt ZIP](https://codeload.github.com/aevumworks/packreceipt/zip/de2a2aa8a3dd3492978b0c7b6edadb6c72bbfb17), SHA-256 `101ae313ae9b7b8698a78aae1ff2310e721d7bdfd71080e96261f0d31f2776b3`.
- [DigitWitness ZIP](https://codeload.github.com/aevumworks/digitwitness/zip/419ff7d0f2f82e96c8362abb75b542ebb1335be5), SHA-256 `4ef48146b79c324305bdc7f8d428ee5ee35edcf4ee09bcb3c20645e480a83783`.

With Python 3.12 (SQLite 3.37+), from this repository:

```sh
python -S -B examples/sqlite-restore-delivery/check.py packreceipt.zip digitwitness.zip
```

The independent consumer verifies archive bytes, creates fictional native
databases, and runs the actual three CLIs in both ordinary and optimized
Python (54 invocations). It compares a fixed expected matrix, not either
source's own reports. Each candidate has equal row counts and passes
SQLite integrity checking.

| Candidate | Foreign-key gate | Scalar gate | Allocator gate |
| --- | ---: | ---: | ---: |
| Native file backup | pass | pass | pass |
| Truncated NUL-containing text | pass | reject | pass |
| Missing FK declaration | reject | pass | pass |
| Both changes | reject | reject | pass |
| Orphan | reject | pass | pass |
| Delete action changed | reject | pass | pass |
| Row key changed | pass | reject | pass |
| REAL 1.0 changed to INTEGER 1 | pass | reject | pass |
| Allocator history lost (same live rows) | pass | pass | reject |

The allocator fixture independently verifies the next native ID by
allocating only on a fresh in-memory backup. Expected ID is 11 for
all other cases, 3 for the history-loss case, despite unchanged
current task IDs. No write to any reviewed database.

The corruption cases are explicit fictional mutations; for actual
`iterdump()` behavior on your SQLite build, run
`python -S -B try_sqlite_restore.py` inside the extracted DigitWitness
source. See [recorded independent results](observed.json) and
[Linux/Windows workflow](../../.github/workflows/sqlite-restore-delivery.yml).
No package installation, external API, database upload, or changes to
the original files. Python flags are not a security sandbox.

## Existing databases

Use the separately approved original data plus a reviewed relation
contract and quiescent trusted local SQLite snapshots. See the
[foreign-key receipt instructions](https://github.com/aevumworks/packreceipt/blob/de2a2aa8a3dd3492978b0c7b6edadb6c72bbfb17/examples/SQLITE-FK-REVIEW.md)
and [exact scalar receipt instructions](https://github.com/aevumworks/digitwitness/blob/419ff7d0f2f82e96c8362abb75b542ebb1335be5/README.md#check-sqlite-restoration-of-exact-scalar-values).
The combined scope is only a small settled rollback-journal UTF-8
database, approved ordinary tables, explicit FK declarations, and one
selected scalar column plus separate AUTOINCREMENT table history; no claim of complete schema, row content,
transaction, security, or backup certification. A changed unselected
column may pass the scalar gate.


## Committed WAL state: a separate practical check

For a live SQLite app, copying just the main database file is not a reliable
backup: the [SQLite WAL documentation](https://sqlite.org/wal.html) explains
that committed state may still reside in the WAL. Prefer the supported
[online backup API](https://sqlite.org/backup.html) or
[transactional VACUUM INTO](https://sqlite.org/lang_vacuum.html) to create a
**new** snapshot. Do not separate a real app's WAL from its database.

Run the native synthetic replay with the same pinned DigitWitness ZIP above:

```sh
python -S -B examples/sqlite-restore-delivery/wal_snapshot_replay.py digitwitness.zip
```

The trial makes five fictional committed database states and uses three
native copy methods (including an intentionally incomplete main-file-only
control). It settles only the newly created disposable copies, checks
integrity, then independently checks approved keys and selected text using
the pinned receipt in normal and optimized Python: **30 actual CLI checks**.
All 30 integrity checks pass; six incomplete-copy results are rejected
(three distinct committed states, tested twice). Two of those three retain
the exact row count while losing revised data or a replacement key.
Both supported native snapshot methods pass all five states in both
interpreter modes. Checkpointed/no-change controls also pass. See
[observed results](wal-observed.json). This is not a real app backup or a
universal consistency guarantee for concurrent writes; all source and
candidate data were invented, and the receipt did not modify reviewed copies.
