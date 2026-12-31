# Three invisible delivery failures, one explicit receipt

If a creative or document pipeline returns a PDF, a Word review copy and a
Broadcast WAV, all three may look or sound correct yet lose nonvisual
delivery intent. This local gate combines three actual independently
pinned CLIs: DOCX comment attachment, PDF initial viewer layout, and
BWF first-sample origin plus PCM content. It does not modify files.

Install only the reader dependency `pypdf==6.21.4` for your own checks.
The fictional native writer trial also uses `python-docx==1.2.0`.
Download these exact public source archives; the gate verifies their
SHA-256 before extracting and executing, without automatic downloads:

- [BatchReceipt](https://github.com/aevumworks/batchreceipt/archive/8a63e725ec695a8c7e6e47e06c8ff48bef68864d.zip)
- [SheetRelink](https://github.com/aevumworks/sheetrelink/archive/514141601620bb9fe160a4315be6f21b6efba74e.zip)
- [OnsetWitness](https://github.com/aevumworks/onsetwitness/archive/159d623a6a96f8f67236948a4368aca33562c4ae.zip)

Run the actual six-case trial:

```sh
python -B examples/review-delivery/trial.py --docx-source batchreceipt.zip --pdf-source sheetrelink.zip --wav-source onsetwitness.zip
```

18 CLI verdicts, one complete match, four differences, one unavailable.
All fixture bytes unchanged by the gate; wrong contract digest refused.
The Word/PDF fixtures use native writers; WAV is a tiny authored PCM
fixture. Separate project evidence covers native FFmpeg copies.
See [observed JSON](observed.json).

For your own trusted files, create a separate approved JSON contract
with exactly one pair per kind, such as:

```json
{"version":1,"pairs":[
  {"kind":"docx","approved":"review.docx","delivered":"delivery/review.docx","approved_sha256":"APPROVED_DOCX_SHA256"},
  {"kind":"pdf","approved":"booklet.pdf","delivered":"delivery/booklet.pdf","approved_sha256":"APPROVED_PDF_SHA256"},
  {"kind":"wav","approved":"dialogue.wav","delivered":"delivery/dialogue.wav","approved_sha256":"APPROVED_WAV_SHA256"}
]}
```

Use independently reviewed SHA-256 values, then independently pin the
contract bytes. Paths are relative to the contract or explicit absolute
local paths. Run:

```sh
python -B examples/review-delivery/check.py --docx-source batchreceipt.zip --pdf-source sheetrelink.zip --wav-source onsetwitness.zip --contract contract.json --require-contract-sha256 APPROVED_CONTRACT_SHA256
```

Exit 0 all matched, 1 at least one differed, 2 any unavailable. This is
a bounded, explicitly selected check, not a sandbox, full-document
equivalence test, production playback guarantee or actual customer adoption.
