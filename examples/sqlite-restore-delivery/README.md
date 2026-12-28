# SQLite restore delivery: schema and values are separate gates

A successful database integrity check is not enough. These two independent
local tools answer different questions: **PackReceipt** checks the approved
foreign-key inventory and actual reference violations, while **DigitWitness**
checks exact selected scalar values by integer key and SQLite storage class.
Neither is a substitute for the other.

## Reproduce with no dependencies

Download the fixed development sources (not releases):

- [PackReceipt ZIP](https://codeload.github.com/aevumworks/packreceipt/zip/de2a2aa8a3dd3492978b0c7b6edadb6c72bbfb17), SHA-256 `101ae313ae9b7b8698a78aae1ff2310e721d7bdfd71080e96261f0d31f2776b3`.
- [DigitWitness ZIP](https://codeload.github.com/aevumworks/digitwitness/zip/80611d25cad3ee633c09933dd56b6601ae19f7e7), SHA-256 `d09c964c3188c39f7b32863494e9ab17872a6864ab93437ac3eefd4eaecc47f5`.

With Python 3.12 (SQLite 3.37+), from this repository:

```sh
python -S -B examples/sqlite-restore-delivery/check.py packreceipt.zip digitwitness.zip
```

The independent consumer verifies archive bytes, creates fictional native
databases, and runs the actual two CLIs in both ordinary and optimized
Python (32 invocations). It compares a fixed expected matrix, not either
source's own reports. Each candidate has equal row counts and passes
SQLite integrity checking.

| Candidate | Foreign-key gate | Scalar gate |
| --- | ---: | ---: |
| Native file backup | pass | pass |
| Truncated NUL-containing text | pass | reject |
| Missing FK declaration | reject | pass |
| Both changes | reject | reject |
| Orphan | reject | pass |
| Delete action changed | reject | pass |
| Row key changed | pass | reject |
| REAL 1.0 changed to INTEGER 1 | pass | reject |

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
and [exact scalar receipt instructions](https://github.com/aevumworks/digitwitness/blob/80611d25cad3ee633c09933dd56b6601ae19f7e7/README.md#check-sqlite-restoration-of-exact-scalar-values).
The combined scope is only a small settled rollback-journal UTF-8
database, approved ordinary tables, explicit FK declarations, and one
selected scalar column; no claim of complete schema, row content,
transaction, security, or backup certification. A changed unselected
column may pass the scalar gate.
