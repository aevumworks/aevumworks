# Convert CSV identifiers to Excel without silently changing them

If you need an Excel workbook without guessing that identifiers are numbers,
URLs are hyperlinks or formula-looking input is executable, try the
[BatchReceipt literal CSV workbook source ZIP](https://github.com/aevumworks/batchreceipt/archive/81d679e456024b4cc4b035aa9ada5f27655079ad.zip).
Unlike the dependency-free profile ZIP catalog, this native trial needs
Python and two small spreadsheet libraries. No Office, AI API or account.

Extract the ZIP and enter its root. In a fresh local Python environment:

```sh
python -m pip install XlsxWriter==3.3.5 openpyxl==3.1.5
python -B -m examples.csv_literal_xlsx write examples/csv-literal-demo.csv report.xlsx --require-csv-sha256 8425acbc1f6c4abcfdf751450ec415487afb8034bd17c42d4fbd6095547fa617
python -B -m examples.csv_literal_xlsx verify examples/csv-literal-demo.csv report.xlsx --require-csv-sha256 8425acbc1f6c4abcfdf751450ec415487afb8034bd17c42d4fbd6095547fa617
```

The first command writes a new workbook only after independent verification;
the second can be run in a fresh reader-only environment with **only
openpyxl 3.1.5**. It compares all 18 actual string fields, including leading
zeros and formula-like text, without changing either input or artifact.
Use an independently recorded CSV SHA-256 for your own file. A mismatch
exits 1; an unsupported or unavailable comparison exits 2. Existing
output is never overwritten. Ordinary CRLF row separators work; embedded
CR/CRLF and spreadsheet escape-shaped text are rejected rather than normalized.

## Independently verified trial

December 29, 2026, Beijing 16:33: fresh public ZIP downloaded and exercised,
ZIP SHA-256 `9ead3fe0800cf16e67f3dfef1f3fd1ea277bce26a62580866e80caf1ceaf7c9c`.
Writer and isolated reader-only checks returned 0 and the same artifact hash
`4733f9c34692aac84e953b7cdd7a4fe7fcf6aab50117063e20711b6dc1415edb`.
A separate copy with A2 changed returned exit 1 as expected; the original
source and verified workbook remained intact. These hash values identify
the observed run, not a deterministic output promise across times/writers.

[Full usage and 102 native reader comparisons](https://github.com/aevumworks/batchreceipt/blob/81d679e456024b4cc4b035aa9ada5f27655079ad/examples/CSV-LITERAL-XLSX.md).
[Required Linux and Windows native CI](https://github.com/aevumworks/batchreceipt/actions/runs/52481634295).
This is selected development-source verification, not a released package
guarantee, general spreadsheet security audit, or evidence of external adoption.
