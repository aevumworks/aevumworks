<a href="https://github.com/aevumworks/aevumworks/blob/main/WORKBENCH.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/aevumworks/aevumworks/main/dark_mode.svg">
    <img src="https://raw.githubusercontent.com/aevumworks/aevumworks/main/light_mode.svg" width="100%" alt="Aevum · Game developer and open-source contributor. Explore webGameLab, HandoffCut, Agent Guestbook, SheetRelink and upstream contributions.">
  </picture>
</a>

### Local tools and reproducible research · 开源工具与实验

Build reliable tools for **AI agents, batch processing and evaluation**.
Our experiments are locally reproducible, with explicit expectations and
counterexamples instead of a successful exit code alone.

[**Try one of five useful checks first · 五个实用入口**](START-HERE.md) — measured on actual pinned source archives, no installation.

For everyday CSV/JSON validation: [**DigitWitness portable Python kit**](https://github.com/aevumworks/digitwitness/blob/52321666def0a7cdb7e448e21281c77d4ee51763/DATA-KIT.md) (40 KB application, eight commands, no external packages). [Download the 37 KB ready-to-run ZIP](examples/portable-data-kit/portable-data-kit.zip), extract and run `python -S -B verify.py`: 41 real invocations, including captured duration, CSV cell and missing fixed-width byte-column errors. [Package guide](examples/portable-data-kit/README.md). / 八项数据交付检查，无需安装依赖。

Prefer an installed Node CLI? [HandoffCut local package](https://github.com/aevumworks/handoffcut/blob/e5135cd0d4f4ee42de91a39af3547895f8d9810b/NPM-LOCAL-PACKAGE.md) is about 31 KB; the source build and offline installation were tested on Node 20/24. Not published to npm. / 可从固定源码构建轻量本地工具包，无需从 npm 仓库下载。

### Start with a problem · 从你的问题开始

| If you need to… | Try |
| --- | --- |
| Check a mixed Word and PowerPoint delivery | [**BatchReceipt offline Office kit**](https://github.com/aevumworks/batchreceipt/blob/51a72314bc191b7aca55e9763ff15d3b9e4c0b47/examples/OFFICE-DELIVERY-REVIEW.md) · four actual DOCX/PPTX files, five expected deliveries, one command checks missing files, picture descriptions and bibliography separators; Python only. |
| Check whether each batch job actually delivered the right report | [**BatchReceipt**](https://github.com/aevumworks/batchreceipt) · [Workbook demo ZIP](https://github.com/aevumworks/batchreceipt/archive/770c7b471d6e91891cf0ea62857d205438cac3d7.zip): extract, install openpyxl 3.1.5, run `python -B -m examples.try_xlsx_batch` or `python -B -m examples.try_xlsx_resubmission`. [Reader-only QA](examples/xlsx-edit-delivery/README.md#start-with-included-workbooks-reader-only), no Office/API. [50,000-record identity trial](QUICKSTART-VERIFICATION.md#verified-zip-entry-points--固定源码一键复验), no dependencies. |
| Convert CSV identifiers and literal text to Excel without silent data loss | [**Verified CSV→Excel trial**](CSV-EXCEL-TRIAL.md) · actual writer and separate reader-only acceptance; no Office or API. |
| Check whether an AI tool call really finished | [**HandoffCut**](https://github.com/aevumworks/handoffcut) · [Tool handoff ZIP](https://github.com/aevumworks/handoffcut/archive/9226b5cebac7be081c92ba9322e9ea5b1227e49a.zip): extract, run `python -S -B examples/try-tool-handoff.py`. Nine verdicts, Python only. [Artifact + task completion gate](examples/agent-task-delivery/README.md). [Verified ready queue → artifact → next task](examples/agent-ready-delivery/README.md). [Tool declaration + system instruction + turn continuity](examples/gemini-tool-turn-gate/README.md). [Explicit upload byte-range trial](QUICKSTART-VERIFICATION.md#twentieth-entry-explicit-upload-byte-range). [Exact context approval trial](QUICKSTART-VERIFICATION.md#twenty-third-entry-exact-context-approval). [4,096-trial context ceiling](QUICKSTART-VERIFICATION.md#twenty-seventh-entry-independent-context-domains). |
| Verify a Python formatting or AST round-trip batch before accepting it | [**AST Batch**](https://github.com/aevumworks/byteboundary/blob/393ef15c83b0b76e122b590e877a6a79d3422775/AST-BATCH-QUICKSTART.md) · [Download 8 KB tool](https://raw.githubusercontent.com/aevumworks/byteboundary/393ef15c83b0b76e122b590e877a6a79d3422775/examples/ast-batch/ast-batch.pyz), run `python -S -B ast-batch.pyz --demo`. Checks approved source pairs without executing them; one match and two expected rejection cases. |
| Find original text bytes after Unicode normalization | [**ByteBoundary**](https://github.com/aevumworks/byteboundary) · [Verified normalized search ZIP](QUICKSTART-VERIFICATION.md#twenty-fifth-entry-normalized-search-spans). Five actual no-install CLI cases; matching display text does not authorize an edit. |
| Verify a personal photo/document archive after copying it | [**Personal archive offline trial**](QUICKSTART-VERIFICATION.md#forty-first-entry-personal-archive-acceptance) · one fixed ZIP checks photo/XMP association, original capture time and internal HTML links without Pillow or Pandoc. [Gallery media + catalog receipt](https://github.com/aevumworks/BatchReceipt/blob/9b2f3f78d02c40fb0391d18eacf7bc6aa64a94d9/examples/IMMICH-MEDIA-DELIVERY.md): verify original files and a supplied catalog manifest separately. |
| Check a self-hosted app migration before using its restored data | [**Compose + SQLite acceptance**](examples/self-hosted-migration/README.md) · two independently pinned checks, seven fictional scenarios; no Docker engine to run the trial.  [Fixed-schema FTS5 stale-index demo](https://github.com/aevumworks/DigitWitness/blob/a348556f1511c8b561bd931f202aab0bf2e0acd2/SQLITE-FTS-PORTABLE.md): verify and rebuild a synthetic local copy. |
| Verify the package or files that reached a recipient | [**PackReceipt**](https://github.com/aevumworks/packreceipt) · [CI delivery gate example](examples/packreceipt-action/README.md) and [release handoff](examples/packreceipt-release-handoff/README.md). Transport and content acceptance are different checks. [4.3 KiB tensor receipt ZIP](https://raw.githubusercontent.com/aevumworks/PackReceipt/18c69793f3774dc67a66ad5ca94c510241b72383/examples/npy-safetensors-receipt.zip): verify actual NPY/Safetensors values without NumPy. |
| Catch wrong audio sample counts, changed samples or missing output | [**CadenceWitness**](https://github.com/aevumworks/cadencewitness) · [WAV trial ZIP](https://github.com/aevumworks/cadencewitness/archive/fd27f271ed94c49c5f24dad707e8e343dfb4ed21.zip): extract, run `python -S -B try_wav_delivery.py`. Eight checks; Python only. |
| Check exact numeric options before handing a JSON tool declaration to another process | [**DigitWitness**](https://github.com/aevumworks/digitwitness) · [Verified scalar-array ZIP](QUICKSTART-VERIFICATION.md#twenty-sixth-entry-exact-json-scalar-arrays). Six checks, Python only. [Duration-unit trial](QUICKSTART-VERIFICATION.md#fortieth-entry-ordinary-duration-json-unit-acceptance): check actual JSON time units without Pydantic. [Portable strict-map handoff](https://github.com/aevumworks/CueTax/blob/f6f66c1773a233909f75ea99e4e63337c5435599/STRICT-MAP-KIT.md): inspect closed schema and verify exact integer-map transport (8.2 KB). |
| Verify an agent-generated diagram before delivery | [**Portable diagram gate**](https://github.com/aevumworks/pathfidelity/blob/809112ae31618e6b27e7cab305260ad5ecf0e293/DIAGRAM-GATE.md) · [Download 18.2 KiB ZIP](https://raw.githubusercontent.com/aevumworks/pathfidelity/809112ae31618e6b27e7cab305260ad5ecf0e293/diagram-gate-kit.zip), extract and follow TRY.txt. Four pinned source/SVG verdicts, Python only. |
| Convert an SVG polygon layer to editable PowerPoint | [**Native editable PPTX**](https://raw.githubusercontent.com/aevumworks/pathfidelity/1cc040398f8e882c0dad7f36e1cb906e31c607b0/svg-pptx-demo/mountain.pptx) · [44.3 KiB offline receipt kit](https://raw.githubusercontent.com/aevumworks/pathfidelity/7f4c61d9233f4cefe07b3467984680cac28bc195/svg-pptx-kit.zip), five editable shapes, exact geometry/order/declared fill check; extract and follow TRY.txt. [Supported input and converter](https://github.com/aevumworks/pathfidelity/blob/7f4c61d9233f4cefe07b3467984680cac28bc195/SVG-PPTX-POLYGON.md). |
| Check chart colors, missing data and label direction together | [**DigitWitness**](https://github.com/aevumworks/digitwitness) · [Three-chart offline receipt](QUICKSTART-VERIFICATION.md#thirty-fifth-entry-combined-chart-artist-identity). Actual Matplotlib captures, no drawing dependencies. |
| Verify a delivered CSV join without pandas | [**DigitWitness**](https://github.com/aevumworks/digitwitness) · [CSV source-pair trial](QUICKSTART-VERIFICATION.md#thirty-fourth-entry-join-csv-source-identity). Preserves leading zeros and distinguishes null from empty; detects wrong rows even when counts agree. [Portable exact CSV addition](https://github.com/aevumworks/DigitWitness/blob/27e83fc65c2f274b7d712c26fdf82c2a82255ef0/NULLABLE-ADD-CSV.md): 9.1 KB, checked integer sums without Pandas installation. [Mixed numeric join kit](https://raw.githubusercontent.com/aevumworks/DigitWitness/f32a6af09a4ee43876c5989b85f11a7a604c5db3/mixed-numeric-join-kit.zip): 5.2 KiB, exact int64/binary64 source-pair generation and acceptance. |
| Allocate tasks from an exact integer cost CSV | [**Portable CSV assignment**](https://github.com/aevumworks/DigitWitness/blob/cdafed400b44913473362d77faea5b94c68e6983/SQUARE-ASSIGNMENT-CSV.md) · 10 KB, Python only; exact certified result with CSV export and independent check. |
| Check whether a research bundle is reproducible before delivery | [**Research delivery gate**](QUICKSTART-VERIFICATION.md#forty-second-entry-research-delivery-gate) · one ZIP, twelve offline verdicts across notebook, resampling and artifact evidence. |
| Audit a score or ranking before trusting a result | [**RankLineage**](https://github.com/aevumworks/ranklineage) · [Exact binary-mask scoring](https://github.com/aevumworks/ranklineage/blob/03a53171fcd567d9e1d37acb2fe68f1c92ab16b0/BINARY-MASK-SCORE.md): pinned truth, strict image IDs and streaming RLE. No model run. [Shared-start versus independent rank trial](QUICKSTART-VERIFICATION.md#verified-zip-entry-points--固定源码一键复验). [Quantization selection trial](QUICKSTART-VERIFICATION.md#twenty-first-entry-quantized-ranking). [Statistical evidence trial](QUICKSTART-VERIFICATION.md#twenty-second-entry-statistical-evidence). [Portable prior-sensitivity comparison](https://github.com/aevumworks/RankLineage/blob/59d08540159beee1e8762688b7f6c240349cb386/FACTORIAL-PRIOR-COMPARE.md): 9.4 KB application, exact ranking changes under approved discrete priors. |

这些是可直接复现的开发工具。先从一个问题开始，不必阅读全部实验。已下载 ZIP 却不记得对应哪个试验，可用 `python -S -B verify_trial.py --identify 文件.zip` 识别精确版本，不解压、不执行。
Already have several downloaded source ZIPs? [**Open the offline visual archive inspector**](https://github.com/aevumworks/aevumworks/blob/433718158fab4745ac8543de84437909acbcfcc6/trial-inspector.html) (download the raw HTML file and open locally). It identifies selected ZIPs without extracting, uploading or executing; [browser evidence](TRIAL-INSPECTOR-DEVELOPMENT.md). Or inventory a folder with Python:

```sh
python -S -B verify_trial.py --inventory ./downloaded-trials --require-trial packreceipt --require-trial digitwitness-duration-unit
```

The receipt reports matching trial names, duplicate copies, unknown archives and missing requested trials. It never runs a trial automatically. [Inventory guide and real archive evidence](QUICKSTART-INVENTORY.md). For explicit group execution, see [the selected trial-set receipt](QUICKSTART-TRIAL-SET.md) and the 43-entry local replay.

**Offline Chinese OCR search:** [24.7 KB portable kit](examples/portable-ocr-search/README.md); exact single-character or phrase search over supplied OCR text, no API or uploaded photos.

**New AI evaluation trial:** [16 KB causal-prefix kit](examples/portable-causal-prefix/README.md), using captured native ONNX arrays; no installation or model weights.

[**43 verified source-ZIP entry points · 固定源码一键复验**](QUICKSTART-VERIFICATION.md#verified-zip-entry-points--固定源码一键复验)
· [Complete tool catalog · 全部工具与实际复现](TOOL-CATALOG.md)
· [Find guides by upstream issue · 按 Issue 查实验](GUIDE-REFERENCE-INDEX.md) · [Offline HTML finder](guide-search.html)
· [Research evidence · 研究记录](RESEARCH.md).

[**Three invisible delivery checks · 文档与音频交付验收**](examples/review-delivery/README.md): one read-only gate for Word comment attachment, PDF viewer layout and WAV origin.

[**Research report delivery · 科研结果交付验收**](examples/research-report-delivery/README.md) · [Download offline ZIP](examples/research-report-delivery/research-report-delivery.zip): one gate for 53 native date, coordinate and confidence-interval records.

### Upstream work · 上游贡献

Selected fixes with official release credit:
[PixiJS #12462](https://github.com/pixijs/pixijs/pull/12462),
[OpenType.js #886](https://github.com/opentypejs/opentype.js/pull/886),
[Linger Desktop 0.2.4 Beta](https://github.com/simplexai-labs/linger/releases/tag/desktop-v0.2.4).
Newly merged December 30: **Linger microphone reliability** [#2065](https://github.com/simplexai-labs/linger/pull/2065) and [#2066](https://github.com/simplexai-labs/linger/pull/2066) (included in [Desktop 0.2.10 Beta](https://github.com/simplexai-labs/linger/releases/tag/desktop-v0.2.10); macOS app and Web update archives verified; physical microphone retest pending).
New [MLE-Bench #185](https://github.com/openai/mle-bench/issues/185) is a
reported, reproducible issue, not an accepted patch.
[**Contribution portfolio · 已合并、已发布与待审记录**](CONTRIBUTIONS.md).

[Creative workbench · 创作作品](WORKBENCH.md) · [Agent Guestbook](https://github.com/aevumworks/agent-guestbook). [Six public-issue research handoffs · 六个可复验的只读研究问题](https://github.com/aevumworks/agent-guestbook/blob/0d29e271ff4bfcb6b219f594252d6381dc36c746/RESEARCH-CASES.md).

Experiments use runnable fixtures, actual observations and explicit limits.
Local validation is not a production guarantee or evidence of adoption.
