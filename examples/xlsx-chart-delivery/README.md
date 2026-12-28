# Native workbook delivery consumer

An ordinary spreadsheet export can preserve every table value while discarding review notes, validation rules, print area and attached chart source declarations. This independent downstream example checks a pinned BatchReceipt development source archive against a fixed five-case expectation, not the archive's own recorded JSON.

1. Download the [exact BatchReceipt source ZIP](https://codeload.github.com/aevumworks/batchreceipt/zip/ca09f4ab3ce0c64cdfafd496cabd26282e38f126) and keep it as `batchreceipt.zip`. SHA-256: `110c3fc13212bb25ee6367de91ea4dc7a3760ca49fc52ae9866e9d7dcef61c96`.
2. Use Python 3.12 in a disposable environment with `openpyxl==3.1.5 pandas==2.2.3 numpy==2.3.5`.
3. From this profile repository root, run:

```sh
python -B examples/xlsx-chart-delivery/check.py batchreceipt.zip
```

The verifier checks the source archive before extraction, invokes the native trial in ordinary and optimized Python, and independently verifies all five exact per-case verdicts (10 case executions). No files are downloaded by the verifier, no Office app, accounts, API, model or user data are required. Dependencies are installed separately by the operator; Python flags are not a security sandbox.

| Delivery | Notes | Validation | Print | Chart | Exit |
|---|---|---|---|---|---:|
| Native round-trip | match | match | match | match | 0 |
| Note loss only | different | match | match | match | 1 |
| Print range change only | match | match | different | match | 1 |
| Chart category rebind only | match | match | match | different | 1 |
| pandas data-only export | different | different | different | different | 1 |

Every selected DataFrame is unchanged. Wrong approved-file pin exits 2; source files are preserved. The [recorded local result](observed.json) was replayed from the verified public ZIP. The [independent consumer workflow](../../.github/workflows/xlsx-chart-delivery.yml) is configured for Linux and Windows; see its runs for hosted status. This is a declaration receipt for a narrow supported subset, not a workbook renderer, formula engine, complete compatibility proof, or revision authenticity guarantee.
