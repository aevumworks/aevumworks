# Reproducible tools · 可复现工具

Start from a symptom, not a project name. **No API key** is needed for
these first runs. SheetRelink needs local Python dependencies; the other
first runs below need no third-party packages. Use Git or download the repository ZIP,
then run the command from the extracted repository root. On Windows, use `py -3` if your
Python launcher is named differently. The first runs
were checked on **Python 3.12 / Node.js 24** on Linux. The commands below use
no Bash-only syntax; see individual repos for platform-specific limits.

**只想先试一个？** 没有终端，打开 [HandoffCut 的 30 秒互动示例](https://aevumworks.github.io/handoffcut/#receipts)。
要排查文本乱码，先试 ByteBoundary；要判断平均帧率是否掩盖了超限，先试 CadenceWitness。
下面每个命令都从仓库根目录执行。需要自己的输入时，看对应仓库的输入格式和限制。

## Three independent checks for AI and data pipelines

These fictional inputs can be exercised from source ZIPs, without accounts,
model inference or third-party packages. Fresh public archives were actually
downloaded, extracted, and retested with Python 3.12 and site packages disabled
on December 27, 2026 (Beijing time). Run each command from its own extracted
repository root.

| Symptom / 需求 | Pinned source & command | What to expect |
| --- | --- | --- |
| Unicode text changed bytes; are they equivalent under a stated policy? / 文本字节变了是否仍等价 | [ByteBoundary ZIP](https://github.com/aevumworks/byteboundary/archive/b7d74d44fe5e3b50bd14428889f8c47a1d104b84.zip) | See the command below. |
| Task queue drained, but results may be missing / 队列结束却漏结果 | [HandoffCut ZIP](https://github.com/aevumworks/handoffcut/archive/9386f1ea8b441793677fccc6d0f794e29237c23f.zip) · `python -S -B examples/queue-join-receipt.py` | Five drained queues; only two accepted against independent receiver evidence. |
| Train/test sets might contain matching inputs / 训练测试特征重叠 | [RankLineage ZIP](https://github.com/aevumworks/ranklineage/archive/9d82a6cbfc2b3e164268970d35c4e09fc49632b5.zip) · `python -S -B split_overlap_csv.py examples/train-features.csv examples/test-features.csv --column entity --column amount --decimal-column amount` | One shared key at data record index 0; exit 1 is the intentional overlap flag. |

For ByteBoundary use:

```sh
python -S -B decomposition_digest_replay.py
```

The actual fictional files are 1,250,000 and 1,450,000 bytes; their raw
digests differ but their NFD digests agree even with different read chunk
widths. Its [official Unicode 15 replay and cross-platform CI](https://github.com/aevumworks/byteboundary/actions/runs/51998696115)
checked 576,086 cut cases with zero mismatches. NFD equivalence is not
raw-byte identity or security authorization. For your own quiet local files:
`python -B decomposition_digest.py approved.txt received.txt --form NFD`.

The updated pinned ZIP also supports NFC/NFKC with a distinct retained
scalar budget. From that same extracted root:

```sh
python -S -B composition_digest_replay.py
```

Expect original 1,600,000 bytes versus normalized 1,300,000 bytes,
raw hashes different and normalized hashes matching within each
explicit policy. NFC and NFKC have different normalized hashes despite
the identical byte lengths. Both the old and new file replays were
actually rerun from the downloaded ZIP with site packages disabled and
matched their recorded JSON byte-for-byte. [Current CI and official
Unicode conformance](https://github.com/aevumworks/byteboundary/actions/runs/52012855119)
verified 576,086 composition cuts with zero mismatches and both
million-byte deliveries. Use `--form NFC` or `--form NFKC` with the
separate `--max-retained-scalars` budget; never treat compatibility
normalization as a substitute for approved raw content.

HandoffCut's closed queue fixture actually uses asyncio and SQLite; a
successful join cannot prove delivery, and an accepted cancellation does
not identify committed effects. [Linux/Windows native CI](https://github.com/aevumworks/handoffcut/actions/runs/51995867604)
ran all four required queue tests without skips. RankLineage checks only
explicit exact feature keys, not near duplicates or provenance; the
[UCI fixed-test experiment](https://github.com/aevumworks/ranklineage/blob/9d82a6cbfc2b3e164268970d35c4e09fc49632b5/observed-wine-feature-overlap.json)
shows why that can change a model comparison.
[Cross-platform CLI CI](https://github.com/aevumworks/ranklineage/actions/runs/51988559246).

**Task reassignment and stale completion:** [download the tested HandoffCut source ZIP](https://github.com/aevumworks/handoffcut/archive/e2f32206ce187eceb5dda3aba5cb10c8226c90a0.zip), then run `python3 -B examples/receiver-generation-fence.py` and `node --test test/receiver-generation-fence.test.mjs`. Three real SQLite connections, seven controlled takeover orderings: all seven final rows say done, but only four contain the expected generation's artifact. A startup ownership precheck does not protect a subsequent blind write; an atomic generation/owner/running-state predicate rejects the stale writer. The [native experiment](https://github.com/aevumworks/handoffcut/blob/e2f32206ce187eceb5dda3aba5cb10c8226c90a0/README.md#a-stale-worker-can-complete-the-current-job-without-owning-it) passed on [Linux and Windows CI](https://github.com/aevumworks/handoffcut/actions/runs/52050194700), six required tests each with no skips. Fresh public source independently reproduced the JSON twice and all six required tests. This is the final-state local receipt, not lease expiry, external effect rollback or historical exactly-once assurance.

**Ambiguous raw receipt JSON:** [HandoffCut source ZIP](https://github.com/aevumworks/handoffcut/archive/26de9ed7efce826328d6f3b3f0dcfe9cdb392175.zip) · `node --test test/receipt-summary-cli.test.mjs`. The prior actual CLI returned a positive verdict when duplicate `complete` and `matches` names silently discarded conflicting claims; eight raw duplicate-name variants all produced valid verdicts under the old parser. The new decoder refuses repeated decoded names within one object (including escaped spellings) before issuing a verdict, while repeated agreeing observations in different objects remain valid. Two hundred constructed scoped-member comparisons, nine independently downloaded CLI tests, and [Linux/Windows CI](https://github.com/aevumworks/handoffcut/actions/runs/52051242822) passed. The [serialization boundary](https://github.com/aevumworks/handoffcut/blob/26de9ed7efce826328d6f3b3f0dcfe9cdb392175/study/receipt-summary/README.md#raw-serialization-boundary) is not completeness or authenticity evidence.

**Projected stream-choice ambiguity:** [updated HandoffCut source ZIP](https://github.com/aevumworks/handoffcut/archive/dea33f34d00e715ad821b82ae5da27358164f52f.zip) · `node --test test/choice-receipt.test.mjs`. Actual prior CLI marked all seven ambiguous raw inputs complete, including a declaration of two choices overwritten by one and conflicting finish reasons. The fixed CLI shares the strict name check: all seven exit 2 with no verdict; unambiguous missing choice still exits 1 and the reversed-order complete control exits 0. Bounded reads retain the 500,000-byte limit and errors do not echo paths or raw input. [Both hosted CI jobs](https://github.com/aevumworks/handoffcut/actions/runs/52052256352) and three tests from a fresh public ZIP passed. This checks projected event evidence, not raw SSE transport or provider authenticity.

**Clean SSE EOF and completion evidence:** [HandoffCut source ZIP](https://github.com/aevumworks/handoffcut/archive/85be2300b60810d18c759d9fb49dcc8a44a0ac2e.zip) · `python -B examples/sse-clean-eof-replay.py` with OpenAI Node 7.82.1 and Python 3.74.0 installed. Six offline byte-stream fixtures, 869 partitions per decoder (2,607 total): the pinned Node decoder exposes a terminal event at clean EOF without a complete blank-line separator, while the pinned Python sync/async decoders do not. Proper LF/CRLF delimiters agree; interrupted transport raises rather than delivering that terminal event. [Ubuntu native SDK replay](https://github.com/aevumworks/handoffcut/actions/runs/52058434777) matched the frozen report and both hosted offline jobs passed; a fresh public ZIP reproduced the report byte for byte. This is a version-specific decoder observation, not a live API or high-level client reliability claim.

**SSE completion can hide a missing Unicode delta:** [HandoffCut source ZIP](https://github.com/aevumworks/handoffcut/archive/4ba864d783106d35f03e235c5a900f8f59b41a95.zip) · `python -B examples/sse-bom-replay.py` with the same pinned SDKs. Full JSON object comparisons in nine fictional byte streams, 1,551 layouts per decoder (4,653 total): every stream produces completion, but Python sync/async lose the initial delta in all 170 leading-BOM layouts, while Node retains it. A BOM after a heartbeat reverses the disagreement relative to the HTML event-stream framing reference; six ordinary controls and the double-BOM control agree. [Native Ubuntu SDK replay](https://github.com/aevumworks/handoffcut/actions/runs/52059302262) and both hosted offline jobs passed; a fresh source ZIP reproduced the frozen JSON byte for byte. Version-specific low-level evidence, no live provider API claim.

**Augmentation/source-lineage overlap:** [tested RankLineage source ZIP](https://github.com/aevumworks/ranklineage/archive/ee245575fea583b99bd567068d74d7d6ba2e7536.zip) · `OPENBLAS_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1 python -B digits_lineage_leakage_replay.py`. Five native fixed-test Digits splits use identical original training/test panels, matched added class counts and a deliberately authored 0.99 pixel-scale variant. Exact feature keys remain disjoint in all ten arms, but source-ID overlap is 0 versus 540; 1-NN improves from 531–535/540 to 540/540 in every contaminated arm. No winner reversal for 1-NN versus 9-NN. [The replay and CSV lineage recipe](https://github.com/aevumworks/ranklineage/blob/ee245575fea583b99bd567068d74d7d6ba2e7536/README.md#exact-feature-disjointness-does-not-establish-source-lineage-disjointness) show how to retain pre-augmentation source IDs and check those separately from feature digests. Fresh source reproduced frozen JSON byte-for-byte and the actual CLI test; [five hosted CI jobs](https://github.com/aevumworks/ranklineage/actions/runs/52057877564) passed. This is deliberate synthetic overlap on real bundled data, not evidence of natural contamination or a general performance estimate.

**Probability-column identity:** on the real bundled Digits dataset
(540 held-out samples), changing only class-column associations reversed
the log-loss winner for one fixed pair of KNN models. Download the
[pinned source ZIP](https://github.com/aevumworks/ranklineage/archive/b6ea713bd609e522bfc771871758fffd1d736d17.zip)
and run the dependency-free reference fixture:

```sh
python -S -B class_probability_receipt.py examples/classes-approved.json examples/classes-reordered.json
```

Expect `matches: true` despite both ordering flags being false.
The [native study](https://github.com/aevumworks/ranklineage/blob/b6ea713bd609e522bfc771871758fffd1d736d17/digits-class-probability-observed.json)
and [five successful CI jobs](https://github.com/aevumworks/ranklineage/actions/runs/52011258129)
include a required scikit-learn replay. The actual public source ZIP was
downloaded and both the standard-library example and optional native
replay retested; its native JSON matched the archived record byte for byte.
This checks explicit class and row identities, not model improvement.
Use independently trusted labels and exact probability strings.

**Held-out threshold selection:** [download the independently tested source ZIP](https://github.com/aevumworks/ranklineage/archive/2f0208e2715bba45dd4fc4a5ea847441de1758dc.zip) and run `OPENBLAS_NUM_THREADS=1 LOKY_MAX_CPU_COUNT=1 python -B digits_threshold_selection_replay.py` with pinned scikit-learn 1.8.0 / NumPy 2.3.5. The actual held-out winner reverses on one of five fixed binary-Digits splits when test labels are reused to optimize F1 thresholds. The independent public source download reproduced the frozen JSON exactly; all three focused tests and [five hosted CI jobs](https://github.com/aevumworks/ranklineage/actions/runs/52032021125) passed, including the actual native replay. The [receipt](https://github.com/aevumworks/ranklineage/blob/2f0208e2715bba45dd4fc4a5ea847441de1758dc/README.md#selecting-a-threshold-on-test-labels-changes-the-comparison) keeps test optimization opt-in and diagnostic, not a held-out score. Disjoint IDs do not rule out every form of leakage.

**A reader can be stale even after the worker has settled.** The
[new HandoffCut WAL replay](https://github.com/aevumworks/handoffcut/blob/402682175b96c2db81a647ae157c4c6e607e3701/README.md#a-settled-writer-is-not-proof-of-a-fresh-reader-snapshot)
shows stale read transactions falsely accepting a deleted row or
rejecting a committed insert/update. Download the
[pinned source ZIP](https://github.com/aevumworks/handoffcut/archive/402682175b96c2db81a647ae157c4c6e607e3701.zip),
then run from the extracted root:

```sh
python -S -B examples/receiver-read-snapshot.py
node cli.mjs audit examples/receiver-read-snapshot-cases.json writerSettled oldReaderState
node cli.mjs audit examples/receiver-read-snapshot-cases.json writerSettled oldReaderState freshReaderState
```

Actual public-source replay: the old-state projection has a 4/7 ceiling
(exit 1); the fresh-state projection reaches 7/7 (exit 0) on these seven
closed fictional cases. [Linux/Windows CI](https://github.com/aevumworks/handoffcut/actions/runs/52010079963)
executed all five required native queue/receiver regressions with zero
skips. This is current-state evidence, not historical exactly-once or
permission to retry an operation. **代理任务结束后，旧读事务不等于当前交付。**

**Completeness belongs to the receiver snapshot:** [HandoffCut's native WAL cutoff replay](https://github.com/aevumworks/handoffcut/blob/fc7522483f5ab585bd54572269b37c3779fb44fb/examples/RECEIVER-WATERMARK-SNAPSHOT.md) · `python examples/receiver-watermark-snapshot.py` and `node --test test/receiver-watermark-snapshot.test.mjs`. Five actual SQLite 3.55.0 cases use three connections and a trusted contiguous settlement watermark updated atomically with append-only effects. For requested cutoff 2, pairing stale rows with a fresh watermark wrongly yields exactly-once `yes`; same-snapshot evidence is `unknown`, and a fresh snapshot reveals both effects (`no`). The older cutoff 1 is correctly covered by the old snapshot. All 15 receiver CLI classifications were actually evaluated; fresh public [source ZIP](https://github.com/aevumworks/handoffcut/archive/fc7522483f5ab585bd54572269b37c3779fb44fb.zip) reproduced the JSON byte for byte. [Linux and Windows CI](https://github.com/aevumworks/handoffcut/actions/runs/52073554795) each executed the new native test (54 of 56 tests passed; two optional skipped). This is a closed append-only scope, not completeness inferred from maximum row IDs or remote retry authorization.

三类结果分别说明文本身份、任务交付和实验数据边界，不能相互替代。上述
命令全部使用自带虚构示例；不需要提交自己的数据，也不需要调用 AI 接口。

## Try PackReceipt without your files

The corrected development source has an install-free, self-contained demo.
[Download the verified source ZIP](https://github.com/aevumworks/packreceipt/archive/bdf1161c17e9ffe0c4a6d83415733111b631c351.zip),
extract it into a clean folder, and open a terminal in its project root
with Python 3.10+:

```sh
python -S -B -m packreceipt demo
```

The exact public source ZIP at commit `bdf1161c17e9ffe0c4a6d83415733111b631c351`
(351,183 bytes; SHA-256
`84fd2105ca4f002f9dfb3dece2696bda6bab1db6dee370e1337708edd95a9efc`)
was independently downloaded and run without Git metadata or site packages.
Expect `demo_ok: true` and `sender_unchanged: true`: complete delivery exits
0, same-size wrong revision exits 1, wrong revision plus missing asset exits
1. Only invented temporary files are created and cleaned up. All 28 focused
core tests passed, including linked output and duplicate JSON rejection.
Two fictional folders with Chinese names and spaces produced exit 0 for a
matching delivery and 1 for a same-size wrong revision; both Chinese HTML
reports were generated. [Three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52083113545)
passed for the tested source. The [updated bilingual quickstart](https://github.com/aevumworks/packreceipt/blob/7ad1b7883cffacca6f8fd716b95d626cf3520c0f/README.md)
now leads with this corrected source rather than the old v0.1.0 download.
No new release is implied; the old binary remains unchanged and has the
compatibility warning below.

**For package maintainers:** the [complete release-set review](https://github.com/aevumworks/packreceipt/blob/b0c00ff82e8a4d5dc05cbf2bddae73da2c3c3e59/README.md#review-a-complete-local-release-set-before-distribution)
checks a wheel, standalone zipapp and source bundle against the approved
checkout. The separately verified earlier source ZIP at commit `b0c00ff82e8a4d5dc05cbf2bddae73da2c3c3e59` was used to build all
three, and the four independent checks passed, including all 13 wheel
RECORD rows. The native mixed-version regression detects different
source bytes even when the version string and RECORD are valid.
Building the wheel needs supported local setuptools and wheel;
the review itself needs only Python. These are local development
builds, not a published release or an external adoption claim.

**先用虚构数据试验：** 解压当前源码后运行一条命令，完整、错版、漏交
三种验收结果都会自动验证，不用准备你自己的交付文件。

## No checkout needed · 无需克隆仓库

**BatchReceipt beta.2:** download the [portable Python application](https://github.com/aevumworks/batchreceipt/releases/download/v0.1.0-beta.2/batchreceipt-0.1.0-beta.2.pyz)
from the [official project release](https://github.com/aevumworks/batchreceipt/releases/tag/v0.1.0-beta.2).
With Python 3.10+ already installed, just run:

```sh
python batchreceipt-0.1.0-beta.2.pyz --demo
```

Use valid Unicode artifact filenames; the [source-only preflight update](https://github.com/aevumworks/batchreceipt/commit/7f052fd640306dc8febe083f7acc483439012d39) is not in beta.2.

The 16,980-byte download was checked against the published SHA-256
and run in a fresh directory without a repository checkout. All three
synthetic producers exit successfully; the receipt accepts complete
delivery and identifies input `b` for retry in both incomplete
cases. Expect `demo_ok: true`. No API account, install, or real
input data is required.

**不想安装依赖？** 下载上述单文件，直接执行命令。它演示的是
产物是否按输入交付，而非内容是否正确。

**PackReceipt 0.1.0 (original portable demo):** download its [portable Python application](https://github.com/aevumworks/packreceipt/releases/download/v0.1.0/packreceipt-0.1.0.pyz)
from the [official release](https://github.com/aevumworks/packreceipt/releases/tag/v0.1.0).
Read the [current source and version notice](https://github.com/aevumworks/packreceipt#packreceipt) first.
The old binary does not have the new hard-link output protection or
duplicate-member check. Use fresh output filenames without `--force`;
for externally generated receipts, prefer the corrected development source.
The tested demonstration below does not use forced overwrites.
Given two separate local copies of a small, nonprivate test folder named
`approved` and `received`, store the receipt and reports outside both folders:

```sh
python packreceipt-0.1.0.pyz scan approved --out receipt.json
python packreceipt-0.1.0.pyz verify receipt.json received --html review.html --json review.json
```

Open `review.html` in a browser. The recipient needs the independently
created sender receipt, not a receipt generated after the handoff.
The independently downloaded 12,101-byte application (observed SHA-256
`105364d30dbccdd7630d28ac443abd8e2a3ee1f99a4ae3466207dda99ab922d8`)
ran in a fresh folder with Python 3.12 isolated mode, no repository and
no third-party dependencies. Three invented files including a Chinese
filename all verified; an equal-byte-count edit and one omitted file
produced exactly one modified, one removed, one unchanged (exit 1).
The approved folder was unchanged. This verifies file delivery, not
semantic correctness or the authenticity of an untrusted receipt.

**收文件时先验收：** 发送方生成 `receipt.json`，接收方验证实际收到的
文件夹并打开 HTML 报告。报告文件存到两个待比较文件夹之外。

## Check model metadata before downloading weights

A model's index declares which tensor belongs to each shard. The
[public header receipt](https://github.com/aevumworks/packreceipt/blob/536cca0f89490f13018a110ccd1989cfa2041530/examples/PUBLIC-SAFETENSORS-HEADER-REVIEW.md)
uses exact HTTP byte ranges to inspect only the declared headers. In
two real, pinned Qwen public checkpoints:

| Model | Index and header bytes read | Declared tensor payload | Keys / shards |
| --- | ---: | ---: | ---: |
| [Qwen2.5-3B-Instruct](https://github.com/aevumworks/packreceipt/blob/536cca0f89490f13018a110ccd1989cfa2041530/examples/observed-qwen3b-public-headers.json) | 85,197 | 6,171,877,376 | 434 / 2 |
| [Qwen2.5-7B-Instruct](https://github.com/aevumworks/packreceipt/blob/536cca0f89490f13018a110ccd1989cfa2041530/examples/observed-qwen-public-headers.json) | 66,616 | 15,231,233,024 | 339 / 4 |

All declared tensor-to-shard mappings and total declared payload sizes
matched. These are metadata observations; no weight payload was read,
hashed or validated. No GPU, account, third-party packages or inference
API is needed, but public network access is required.

Try the 3B example from the extracted root of this
[pinned PackReceipt source ZIP](https://github.com/aevumworks/packreceipt/archive/536cca0f89490f13018a110ccd1989cfa2041530.zip)
(not the older portable release):

```sh
python -B examples/public_safetensors_header_review.py --repo Qwen/Qwen2.5-3B-Instruct --revision aa8e72537993ba99e69dfaafa59ed015b17504d1 --index-sha256 bc8aaa0c87d4335177e01c765f1de0db81661c67c1a72fbfb0d521b09f5ddc56
```

Expect `all_rosters_match: true` and `index_total_size_matches: true`.
If the remote server cannot provide exact ranges or the approved index
has changed, the command reports unavailable; it does not fetch whole
shards. After downloading a model, the [three-layer local delivery
replay](https://github.com/aevumworks/packreceipt/blob/536cca0f89490f13018a110ccd1989cfa2041530/examples/CHECKPOINT-DELIVERY-REPLAY.md)
shows why shard membership, tensor schema and pinned bytes are separate
claims. The local replay uses invented tensors and has passed hosted CI.

**Optional strict tensor-span arithmetic:** from the [tested updated source ZIP](https://github.com/aevumworks/packreceipt/archive/e0ec0b093374854b3206223f01cd24bdae0c6ac6.zip), append `--require-tensor-span-schema` to the pinned model command. New actual public 3B and 7B replays checked all **773 BF16 declarations** in six shards, reading **151,813 metadata body bytes** and no weight payload. Both original header digests and metadata reports agree. In the [native tiny-file control](https://github.com/aevumworks/packreceipt/blob/e0ec0b093374854b3206223f01cd24bdae0c6ac6/examples/PUBLIC-SAFETENSORS-HEADER-REVIEW.md#optional-exact-shape--dtype-byte-span-check), the old offset/roster review accepted altered shape or dtype despite unchanged names, spans and payload; native safetensors and the strict option both rejected those invalid headers. [Three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52056748828) and six tests from a fresh public ZIP passed, with both recorded reports verified. The check supports a stated byte-aligned dtype subset; it is not model loading, full parser validity, weight value verification or inference quality.

**Direct glTF geometry and texture delivery:** [PackReceipt source ZIP](https://github.com/aevumworks/packreceipt/archive/42463998ead322f229bfca9eda85ea55eeb5f98e.zip) · `python -S -B -m examples.gltf_resource_replay` (append `--blender blender` for the original native fixture). Five byte-identical model JSON files point to separately delivered buffers and images. Actual Blender 4.3.2 finishes four imports, including missing image data, substituted image and same-length substituted geometry; only the intact package matches. The [new pinned-approval resource receipt](https://github.com/aevumworks/packreceipt/blob/42463998ead322f229bfca9eda85ea55eeb5f98e/examples/GLTF-RESOURCE-MANIFEST-REVIEW.md) supports percent-encoded local paths in a deliberately narrow glTF 2.0 JSON subset, comparing document and direct resources by size/hash without opening URI targets. A fresh public ZIP reproduced the full native report byte-for-byte and all four focused tests; [three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52061384174) executed and passed those tests (Blender replay local only). This is approval and resource membership evidence, not glTF schema validity or rendering quality.

**Binary GLB is not necessarily self-contained:** [updated PackReceipt source ZIP](https://github.com/aevumworks/packreceipt/archive/feca719f8eacf1e643f83134c7760c839d762093.zip) · `python -S -B -m examples.gltf_resource_replay --glb` (optional `--blender blender`). All four real Blender 4.3.2 imports finish even when an external image is missing, replaced, or the same-length embedded geometry buffer is substituted; only the intact approved package matches. [Opt-in GLB review](https://github.com/aevumworks/packreceipt/blob/feca719f8eacf1e643f83134c7760c839d762093/examples/GLTF-RESOURCE-MANIFEST-REVIEW.md#binary-gltf-can-still-depend-on-external-images) streams the entire bounded approved container hash while retaining its JSON chunk, then compares direct external resource entries. A >2 MiB control verifies bounded reads and detects changed BIN bytes despite identical JSON. Fresh public ZIP reproduced the native report byte-for-byte and all eight GLB/glTF tests; [three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52062408351) executed those tests successfully (Blender replay local only). This selected delivery check supports JSON plus optional final BIN chunks, not all GLB layouts, validation or rendering.

**Independent public glTF sample:** [PackReceipt source ZIP](https://github.com/aevumworks/packreceipt/archive/c4d406d888c4304877ea561b5504c503ee4b6153.zip) · [the pinned Khronos Box Textured replay recipe](https://github.com/aevumworks/packreceipt/blob/c4d406d888c4304877ea561b5504c503ee4b6153/examples/GLTF-RESOURCE-MANIFEST-REVIEW.md#independent-public-asset-replay-khronos-box-textured). Actual public model and resources from Cesium's 2017 CC BY 4.0 sample (logos/trademarks excluded) were verified against four size/SHA pins. Real Blender 4.3.2 imports the complete external package, missing/replaced image and one-byte same-size buffer corruption with the same 24 vertices/12 faces; missing buffer errors. All four wrong deliveries fail the receipt. The actual fully embedded GLB has no linked resources and passes ordinary whole-file comparison instead. The [fresh source](https://github.com/aevumworks/packreceipt/archive/c4d406d888c4304877ea561b5504c503ee4b6153.zip) independently reproduces the entire native report. [All three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52063435251) passed with the source pin/control test executed; actual public asset and Blender runs were local. No original third-party assets or visual samples redistributed, no model-wide validity or renderer guarantee.

**Named product swatch selection:** [PackReceipt original fixture and replay](https://github.com/aevumworks/packreceipt/blob/209cb1be8b71c53b5d98a64bbcab27e511a5b822/examples/GLTF-VARIANT-REPLAY.md) · `python -S -B -m examples.gltf_variant_replay --blender blender`. Native Blender 4.3.2 imports three original triangle fixtures with the same geometry and image declarations, then actually selects each named variant and restores the default. A wrong mapping reverses the yellow/green swatches despite a correct blue default; consistent reindexing preserves the approved names-to-image mapping. The active image and decoded solid pixel were observed, not rendered views. An independent pinned Khronos MaterialsVariantsShoe JSON graph shows the corresponding filename reversal, without downloading its textures. Fresh [public source ZIP](https://github.com/aevumworks/packreceipt/archive/209cb1be8b71c53b5d98a64bbcab27e511a5b822.zip) reproduces the native report byte for byte; [all three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52071551001) executed the graph test (116 total tests per job, Blender replay local only). This is a scoped demonstration of independent acceptance before freezing bytes; the existing extension policy is unchanged.

**下载模型前先预检：** 只读取几十 KiB 公开元数据，核对权重键的分片归属
及声明大小；不能代替下载后的实际权重校验。

## Practical delivery checks · 工程交付验收

These three tools cover different stages: produce the declared artifacts,
review drawing-page identity, then verify the handoff folder. They run
locally, do not share your data, and do not certify engineering correctness.
Try these with fictional data first, in each repository's root. Choose a
new output directory each time.

| Need / 需求 | Try it | Expected result |
| --- | --- | --- |
| Batch job says success but missed files / 批处理产物漏交 | [BatchReceipt](https://github.com/aevumworks/batchreceipt) · `python batchreceipt.py --contract example.json --stage demo-out -- python fixture.py "{out}" partial` | Producer exit 0, receipt exit 1, retry candidate `b`; successful `a.json` remains. [Choose a real workflow example](https://github.com/aevumworks/batchreceipt/blob/main/examples/README.md). |
| Drawing PDF revisions have changed page order / 图纸版本页码变化 | [SheetRelink](https://github.com/aevumworks/sheetrelink) · install with `python -m pip install .`, then `python -m sheetrelink demo --out demo` | Three paired drawings; duplicate candidates left for manual review. The [latest source review examples](https://github.com/aevumworks/sheetrelink/blob/main/examples/REPORT-DECISION-REVIEW.md) check decisions across JSON, CSV and PDF. [Paper-size metadata check](https://github.com/aevumworks/sheetrelink/blob/main/examples/DECLARED-PAPER-REVIEW.md) is separate from scale or measurement. |
| Delivery folder may differ from sender's version / 交付文件不一致 | [PackReceipt](https://github.com/aevumworks/packreceipt) · `python -B -m packreceipt demo` | Fresh synthetic delivery returns 0/1/1; no user files. For a complete visual walkthrough, `python examples/create_demo.py examples/demo` generates failed and corrected HTML reports. See the [source and release notice](https://github.com/aevumworks/packreceipt#packreceipt). |

The three source demos were re-run on Linux with Python 3.12. The optional
SheetRelink examples and recent BatchReceipt research are in their source
trees; do not assume an earlier release contains them.

### Run the receiver review

When a receiver gets a folder **and** its matching receipt, both may be
from the wrong revision. The current source recipe checks two separately
approved digests: the production contract and the sender's frozen folder
receipt. At the receiver, verification runs without relaunching the
producer. The older downloadable releases do **not** contain these new
checks.

Run the dependency-free fictional example from an empty work directory
with Git and Python 3.10+ installed. These exact pinned fetches and
commands were independently re-executed on December 26, 2026:

```sh
git init pack
git -C pack fetch --depth 1 https://github.com/aevumworks/packreceipt.git 25fb714b981975b49d04f7c260bb11305f5d95d9
git -C pack checkout --detach FETCH_HEAD
git init batch
git -C batch fetch --depth 1 https://github.com/aevumworks/batchreceipt.git 19ff131f33ccfd71a3dee31ef4453a0809c092d1
git -C batch checkout --detach FETCH_HEAD
cd pack
python -B -m examples.contract_pin_handoff --batch-checkout ../batch
```

In `read_only_receiver_gates`, expect:

| Received bundle | Pinned transfer | Pinned artifact check |
| --- | ---: | ---: |
| Stale files and their matching stale receipt | 2 | 2 |
| Exact approved files | 0 | 0 |
| Same-length wrong JSON with the approved receipt | 1 | 1 |

Two clean replays returned byte-identical aggregate JSON, both source
checkouts stayed clean, and the recipient checks did not run a producer.
This is local synthetic evidence, not authenticity, a signature or an
atomic snapshot. The [full pinned guide](https://github.com/aevumworks/packreceipt/blob/25fb714b981975b49d04f7c260bb11305f5d95d9/examples/CONTRACT-PIN-HANDOFF.md)
shows the commands for your own independently approved digests.

**收件复核：** 旧文件与旧清单同时到达时，单纯哈希一致仍可能验错版本。
独立保存审批计划摘要与发送方清单摘要；收件时无需重新执行生产程序。
上述命令仅使用虚构数据，开发源码功能尚未打包进旧发布版。

### Evidence from real workflows · 实际验证

- **Producer → recipient:** the [two-stage PDF export replay](https://github.com/aevumworks/batchreceipt/blob/fb0d2c9d54a0208471253f2bef6cf2f476d6c17f/examples/README.md#combine-producer-and-delivery-checks) uses actual Poppler and ZIP transfers. BatchReceipt catches a page missing before packaging; PackReceipt catches one missing after packaging. A receipt of an already-incomplete folder cannot substitute for a production contract.
- **PDF attachment → recipient:** [PackReceipt and SheetRelink combined delivery replay](https://github.com/aevumworks/packreceipt/blob/b5cf97ef2a0ce232940b658ba70b18c756a53ab5/examples/PDF-ATTACHMENT-HANDOFF.md). Six synthetic native cases, with actual PyMuPDF and pypdf, separate the sender semantic check, ZIP transport and receiver semantic check. All six ZIP CRCs pass; a relocated attachment can pass a manifest frozen after the error, while an approved PDF can arrive without its guide. Two local runs, an independent replay from fresh public source ZIPs ([PackReceipt](https://github.com/aevumworks/packreceipt/archive/b5cf97ef2a0ce232940b658ba70b18c756a53ab5.zip), [SheetRelink](https://github.com/aevumworks/sheetrelink/archive/360aff7652bab40013542bcb9e67d7d5142f7411.zip)), and [one hosted native replay](https://github.com/aevumworks/packreceipt/actions/runs/52030452681) produced identical JSON; all three CI groups passed. This is scoped attachment and transfer acceptance, not a full PDF approval or a security audit.
- **Typed data → recipient:** the [three-layer Parquet delivery replay](https://github.com/aevumworks/batchreceipt/blob/b5e3615e9ef0bbe523e1b86bce56a8cc5f395391/examples/PARQUET-DELIVERY-REPLAY.md) was independently rerun from fresh public BatchReceipt and PackReceipt checkouts using PyArrow 25.0.1. Five cases show that complete nonempty files can still contain altered decimal or null values, and an otherwise correct dataset can arrive without its guide or with a substituted report. Run the recipe before adopting it; freeze only a semantically accepted stage. The new source passed [six CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/51881813084); the cross-repository replay itself was run locally, not by CI or the existing beta.2 portable release.
- **Workbook → recipient:** [PackReceipt × BatchReceipt seven-case delivery replay](https://github.com/aevumworks/packreceipt/blob/2a13c71e3620058d68a3124aab94ef881e256bc5/examples/XLSX-DECLARATION-HANDOFF.md). All seven native ZIPs pass CRC and all received three-row DataFrames agree; only two pass sender declaration, exact transport and receiver declaration together. Repacking the workbook changes its bytes despite identical inner member bytes; review the replacement before freezing, not after a transport mismatch. An unsupported filter stays unavailable and a missing guide stays missing. Run the guide using [PackReceipt source](https://github.com/aevumworks/packreceipt/archive/2a13c71e3620058d68a3124aab94ef881e256bc5.zip) and [BatchReceipt source](https://github.com/aevumworks/batchreceipt/archive/56e0d523eccce7eb53497d1e61c59ba323a76ae3.zip). Local, fresh public source, and [hosted replay](https://github.com/aevumworks/packreceipt/actions/runs/52049044106) produced the same JSON; all three CI groups and six focused ZIP tests passed. This checks selected declarations and approved bytes, not workbook rendering or authenticity.
- **Video production → approval → recipient:** [run three independent gates](https://github.com/aevumworks/cadencewitness/blob/8e113a6562a463c2bf720213da4cda02d2c53277/CHAPTER-RECEIPT.md#end-to-end-three-independent-delivery-gates). BatchReceipt checks the exact output inventory, CadenceWitness checks chapter timing and titles, and PackReceipt verifies the frozen accepted bytes. Four actual FFmpeg cases have identical decoded frames yet different acceptance results; two independent replays produced identical JSON. The guide pins all three source checkouts and generates temporary fictional video. **先验收产物与章节，再冻结清单并核对交付。** None of the three checks is a complete video quality assessment.
- **MP4 publishing layout:** download the [pinned CadenceWitness source ZIP](https://github.com/aevumworks/cadencewitness/archive/ab8b4af77f102cee68cf9328a3da7d15377b5ced.zip), then run `python -S -B mp4_layout_receipt.py candidate.mp4` from the extracted root. Actual FFmpeg stream-copy remux left all eight packet hashes, timestamps and decoded frames equal, and both files were 3,193 bytes; the movie metadata moved from offset 2,309 to 28. Reading just 32 top-level header bytes distinguished them (exit 1 versus 0). The [native experiment](https://github.com/aevumworks/cadencewitness/blob/ab8b4af77f102cee68cf9328a3da7d15377b5ced/README.md#mp4-layout-equal-media-packets-do-not-identify-where-movie-metadata-starts) and [five CI jobs](https://github.com/aevumworks/cadencewitness/actions/runs/52014132991) passed; the actual downloaded ZIP was also retested. The check is read-only and does not prove playback latency or complete media validity.
- **Bilingual media handoff:** [replay font and editing-cue acceptance](https://github.com/aevumworks/packreceipt/blob/a92e79ff7e7bd50fea47c179bafab9fd1128176b/examples/MEDIA-HANDOFF-REPLAY.md). Two actual local runs with FFmpeg 7.1.6 produce identical results: missing CJK fallback changes 3,330 sample-frame pixels, WAV stream copy loses two cue IDs despite identical PCM, and all four candidate bundles pass their own transfer receipts. Only the exact candidate passes the independently approved byte manifest. The [native observations](https://github.com/aevumworks/packreceipt/blob/a92e79ff7e7bd50fea47c179bafab9fd1128176b/examples/observed-media-handoff.json) use fictional media; this is not a general video quality assessment.
- **CI artifact delivery:** in the [actual GitHub Actions run](https://github.com/aevumworks/packreceipt/actions/runs/51695842193), all three transfer variants pass native SHA-256 verification, while only one preserves all three required files and paths. [Reproduce the synthetic fixture](https://github.com/aevumworks/packreceipt/blob/e47a7700206426cd035556b0852348aa8823cbe0/.github/workflows/artifact-handoff.yml).
- **Archive executable metadata:** [download the tested PackReceipt source ZIP](https://github.com/aevumworks/packreceipt/archive/e2976e1da5fe115ed7bc5291f4cf87181ce458f9.zip) and run `python -S -B -m unittest discover -s tests -p test_archive_executable_receipt.py -v` with Git and Python on PATH. Two local Git commits have identical file blobs; both ZIP and TAR content receipts match, but an independently required `--require-executable run.sh` detects the archive missing the owner execute bit. The fresh public source ZIP was independently tested; [all three hosted jobs](https://github.com/aevumworks/packreceipt/actions/runs/52018695316) executed the native test. This checks stored modes, not extraction or runtime executability.
- **ZIP alternate filename metadata:** [download the tested PackReceipt source ZIP](https://github.com/aevumworks/packreceipt/archive/bc3b202d3b34a6aced63ea26269699249ae2ed62.zip) and run `python -S -B -m examples.zip_unicode_name_replay`. In the [initial hosted comparison](https://github.com/aevumworks/packreceipt/actions/runs/52046053284), CPython 3.10.22 accepted the ASCII fallback of a valid Unicode Path extra field, whereas 3.12.16 and 3.12.10 reported the alternate filename and rejected the review. The scoped ZIP manifest review now refuses the alternate-name field in either header, even when both names match. [Three hosted jobs](https://github.com/aevumworks/packreceipt/actions/runs/52046981282) replayed seven real ZIP fixtures: all four alternate-name cases return 2 against both manifests, with plain ASCII and direct UTF-8 controls retaining the expected 0/1 results; the payload CRCs all pass. A fresh source ZIP replay matched the recorded CPython 3.12.16 JSON byte for byte, with eight focused tests passing. This is an explicit filename interpretation policy, not an extraction or security guarantee.
- **Drawing revision review:** [two public Montana plan sets](https://github.com/aevumworks/sheetrelink/blob/4eee65d06190b4011b93f8f14e83b4af0e9165d0/examples/MONTANA-VIEWPORT-REPLAY.md) yield six correct automatic pairs out of seven; the remaining pair is held for manual review. Two different renderers independently confirm local map displacement, not a count of changes to the design.
- **PDF attachment identity:** [download the tested SheetRelink source ZIP](https://github.com/aevumworks/sheetrelink/archive/360aff7652bab40013542bcb9e67d7d5142f7411.zip), make the local project dependencies available, and run `python -B -m unittest discover -s tests -p test_attachment_delivery_review.py -v` with PyMuPDF 1.26.6 and pypdf 6.21.4. The [combined CLI](https://github.com/aevumworks/sheetrelink/blob/360aff7652bab40013542bcb9e67d7d5142f7411/README.md#check-document-level-and-page-level-attachments-on-the-same-pdf-snapshots) keeps catalog and page scopes independent. Four focused attachment tests passed from a freshly downloaded source archive; a separate actual CLI trial moved identical attachment bytes from the catalog to page 2 and reported both changes despite the matching payload digest. [Three hosted CI jobs](https://github.com/aevumworks/sheetrelink/actions/runs/52024327039) passed, including the actual native two-test gate. This is scoped document-delivery review, not certified drawing approval.
- **PDF text-widget declarations:** [native experiment and optional CLI](https://github.com/aevumworks/sheetrelink/blob/94ac9ab2d8132831ed980493ad077f543d6a5b0c/README.md#pdf-text-widget-declarations-can-change-without-changing-value-or-appearance). Five invented form variants retain identical text and PyMuPDF raster bytes; pypdf independently observes different ReadOnly, Required and NoExport flags. Value-only review accepts all five, while `--compare-flags` accepts only the unchanged control. Independently replayed both focused tests from the [pinned ZIP](https://github.com/aevumworks/sheetrelink/archive/94ac9ab2d8132831ed980493ad077f543d6a5b0c.zip); all [three CI jobs](https://github.com/aevumworks/sheetrelink/actions/runs/52036021759) passed, including the required native gate. This verifies parser-reported flags, not viewer enforcement or security.
- **PDF bookmark view declarations:** [tested SheetRelink source ZIP](https://github.com/aevumworks/sheetrelink/archive/e189fd902a7c24f36152517425121b8ddca74596.zip) · `python -m examples.bookmark_view_review approved.pdf candidate.pdf` with pypdf 6.21.4 and PyMuPDF 1.26.6. Native fictional PDFs have equal rendered pages, titles, hierarchy and destinations; the page-only checker matches but two stored XYZ view operands change. A separate eight-mode fixture correctly accepts an independently approved page reorder and flags a changed FitR rectangle. [Detailed scope](https://github.com/aevumworks/sheetrelink/blob/e189fd902a7c24f36152517425121b8ddca74596/examples/BOOKMARK-DESTINATION-REVIEW.md#optional-explicit-view-operands-same-target-page-different-view): raw explicit local arrays and parsed operands, cross-reader target verification, null distinct from zero, unsupported actions unavailable. [All three hosted jobs](https://github.com/aevumworks/sheetrelink/actions/runs/52064421029) passed; Ubuntu native gate actually executed all three new tests, and six bookmark tests passed from a fresh public ZIP. Not actual viewer viewport behavior, exact original numeric spelling or engineering approval.
- **PDF link quadrilateral declarations:** [tested SheetRelink source ZIP](https://github.com/aevumworks/sheetrelink/archive/28b19f0e4937f956ba3ac84b633d990ca13ceec2.zip) · `python -m examples.internal_link_review approved.pdf received.pdf --source-page 1 --compare-quad-points` (optionally combine with `--compare-view`). Four actual pypdf-authored links preserve their enclosing rectangle, target page and pixels; native PDFium 5.13.0 reports one left group, one right group, no QuadPoints or two groups, yet all five sampled link-at-point queries agree. The target-only checker accepts all four, the opt-in stored declaration check accepts only the approved control. [All three CI jobs](https://github.com/aevumworks/sheetrelink/actions/runs/52065344790) passed with two required native tests explicitly executed, and five link tests passed from a fresh public ZIP. This is a scoped [parsed-coordinate declaration check](https://github.com/aevumworks/sheetrelink/blob/28b19f0e4937f956ba3ac84b633d990ca13ceec2/README.md#same-visible-sheet-different-internal-cross-reference), not geometry validity, actual viewer hit-region equivalence or engineering approval.

These are observed, bounded examples, not customer deployments or universal accuracy claims.

### Release input scope · 发布包的输入范围

A successful, reproducible build can still contain the wrong files if the
build's input set is not independently fixed. Three local experiments
with intentionally harmless invented untracked files illustrate the
difference:

| Project and pinned evidence | Observed control | Guard |
| --- | --- | --- |
| [PackReceipt staged wheel tests](https://github.com/aevumworks/packreceipt/blob/fcc5e0dff99423ddaa984b73245e779ce872de41/tests/test_repro_build.py) | Ordinary setuptools package discovery included an invented local-only module. | Stage only reviewed release paths; verify exact package members and bytes. [All three CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/51866966808) executed the new regression. |
| [BatchReceipt explicit module and zipapp](https://github.com/aevumworks/batchreceipt/commit/c7ba57147e8b6fec10d069e82b215e818dd21284) | Extra synthetic files changed neither of two builds; the actual portable artifact matched the already published beta.2 bytes. | Explicit single-module packaging; independently check membership and run the installed command. |
| [SheetRelink package declaration](https://github.com/aevumworks/sheetrelink/blob/64aa61b97b630048547d2470f7ec3fad44e2630d/pyproject.toml) | A local-only Python module inside the declared package increased the wheel from 17,284 to 17,515 bytes (12 to 13 members); an unrelated example marker was not included. | Build from an empty directory exported from the exact approved Git commit. |

The SheetRelink replay used setuptools 84.2.1, wheel 0.48.0 and
`SOURCE_DATE_EPOCH=1700000000`. The clean export had SHA-256
`361b7edc3b5b72fee7f3d1a38dd3f65faa045196c7ca1e9129d5cd888f9572b1`;
the dirty copy had
`4d68cd2ba4b1b6b6e630695b6aaf22fc1078d0d5fb0eb34a2f277df83c8c6fc6`.
Exporting the pinned commit with `git archive HEAD` while the synthetic
marker was still untracked produced a byte-identical clean wheel.
An offline install of that wheel in a separate temporary environment
with dependencies available ran `python -I -m sheetrelink demo --out demo`
outside the checkout and produced all five expected demo files.

For your own release, start with a disposable, approved source snapshot;
declare allowed runtime files, build in isolation, inspect archive
member names and payloads, then execute a first-run smoke test outside
the checkout. Byte equality is meaningful only with the same inputs
and controlled build environment. Git archive does not automatically
include submodule contents or independently fetched large-file payloads.
These are synthetic controls, not evidence of a prior public leak;
no existing release was changed.

### More delivery contracts · 可独立验收的具体内容

- **Stage-root identity on Windows:** [tested development source ZIP](https://github.com/aevumworks/batchreceipt/archive/3ac00e05928499865bbbdbc05ca8055d6776b461.zip) · `python -S -B -m unittest test_stage_links -v`. A producer can relocate its output directory and replace the original path with a junction back to the same directory; the former followed-identity predicate accepted this root in four native cases on each of Python 3.10 and 3.12. The corrected source rejects the replaced root before artifact checks, with or without a pinned digest and exact inventory. The [six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52053697631) passed; eight real Windows cases executed, while the freshly downloaded Linux source passed two modeled-metadata tests and the synthetic demo (two Windows-only tests correctly skipped). The older beta.2 source tag still uses the prior predicate; use the corrected development source for this Windows scenario, rather than assuming the older portable demo includes it. Trusted, quiet input only; not a security sandbox.
- **Join policy versus row grain:** [tested BatchReceipt source ZIP](https://github.com/aevumworks/batchreceipt/archive/803c71b3bc30c5919af0185039aff9b1f0f7f3ab.zip) · `python -B examples/pandas_null_join_replay.py` with pandas 2.2.3. Native SQLite ordinary/null-safe equality and two pandas left merges (both validate one-to-one) all retain five rows and literal IDs. Under the independently authored ordinary-equality contract, SQLite null-safe and pandas default attach an unintended payload to the null key; row-grain/structural receipts pass but selected text review flags record 2. Literal empty and `NA` are preserved separately. [Recipe](https://github.com/aevumworks/batchreceipt/blob/803c71b3bc30c5919af0185039aff9b1f0f7f3ab/examples/CSV-TEXT-RECEIPT.md#one-to-one-validation-can-pass-with-an-unintended-null-match), fresh public ZIP replay and [six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52060316208) passed, including the required native test (199 examples, three optional skips). This is a deliberately specified relationship policy, not a pandas defect or universal prescription for joins.
- **Compile the complete artifact acceptance contract from a spreadsheet:** [tested BatchReceipt source ZIP](https://github.com/aevumworks/batchreceipt/archive/777754263852713b20ed55963aa57ace12878f18.zip) · [copy the exact CSV example](https://github.com/aevumworks/batchreceipt/blob/777754263852713b20ed55963aa57ace12878f18/README.md#declare-artifact-structure-in-the-spreadsheet-development-source). The required first three columns remain unchanged; optional identity, exact header JSON array, row count and approved digest compile to existing typed fields, no handwritten JSON required. Four actual artifacts with producer exit zero: complete delivery passes; wrong identity/header/count/digest flags all four IDs, short CSV alone flags only 002. Fresh public source tests (10/10) and a separate README copy/paste trial succeeded using a 36,080-byte standalone dev app with Python `-I -S`; replacing only the known binary flags 004. [All six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52066440496) executed the extended compiler tests and installed command smoke successfully. This is development source; the published beta.2 remains unchanged.
- **Select a candidate-input contract without rerunning the job:** [tested BatchReceipt source ZIP](https://github.com/aevumworks/batchreceipt/archive/b724b5c60eb532be6403ffb5680c4ed8be95d0af.zip) · [the new `--select-retry-contract` workflow](https://github.com/aevumworks/batchreceipt/blob/b724b5c60eb532be6403ffb5680c4ed8be95d0af/README.md#select-a-candidate-input-contract-without-rerunning-the-producer-development-source). A pinned completed-producer/failed-artifact receipt selects complete original input contracts, not just failed files, and refuses mismatched rosters, unsupported evidence or ambiguous inventories. Actual standalone three-input test selects only 002/003; original contract, receipt and stage remain unchanged, and a separately initiated synthetic second producer passes in a new stage. A further local 4,096-input / 8,192-artifact synthetic run selects exactly 240 complete input contracts (133 missing files and 107 digest mismatches) without executing anything. Fresh public ZIP passed six focused tests; [six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52067931541) actually executed both selector tests and the installed console smoke. The selection is diagnostic, not receipt authenticity, authorization to retry, producer argument inference or output merging. Older beta.2 is unchanged.
- **Verify recovery without mixing output groups:** [tested BatchReceipt source ZIP](https://github.com/aevumworks/batchreceipt/archive/d8616b81fa20af2b8d9e1655c7a9d694f08b2bb0.zip) · [the read-only `--verify-recovery` workflow](https://github.com/aevumworks/batchreceipt/blob/d8616b81fa20af2b8d9e1655c7a9d694f08b2bb0/README.md#verify-a-recovered-delivery-without-merging-stages-development-source). Recheck unselected whole inputs in the original stage and selected whole inputs in a disjoint recovery stage; never mix the old passing file into a partial new group. Native synthetic controls detect a formerly accepted original file changed, a missing recovered file even with its old counterpart present, and unexpected recovered inventory. A further actual local 4,096-input run covering 240 recovered groups (480 files) confirmed five complete/mismatch/restored cases, with file hashes unchanged by verification. [All six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52068981017) actually executed the recovery test and installed console smoke; independent source ZIP passed seven focused tests. No producer execution, merge, overwrite, delivery authorization or atomic multi-stage snapshot is implied. Fixed beta.2 remains unchanged.
- **Try whole-input recovery in one command:** [corrected development source ZIP](https://github.com/aevumworks/batchreceipt/archive/ac534a19e93eece878437310717774c8ead664f4.zip) · [build and run `--demo-recovery`](https://github.com/aevumworks/batchreceipt/blob/ac534a19e93eece878437310717774c8ead664f4/README.md#try-whole-input-recovery-without-your-files-development-source). Three fixed fictional producers exit 0; the first receipt fails, selection retains both files for input `b` without launching a producer, partial recovery fails even with the old JSON present, and a complete separate recovery passes. Real stage files remain unchanged by verification; demo files are cleaned up. A second actual experiment found that Python demo children in the previous source and fixed beta.2 could import incidental same-named modules and startup hooks from their environment even when the parent was isolated. The corrected source starts its fixed children with `-I -S`; run its zipapp with `python -I -S batchreceipt.pyz --demo-recovery` as well. Both commands pass the synthetic import-path regression; caller-provided producer commands are unchanged. [All six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52072932616) executed both demo tests and the installed console smoke; the fresh source ZIP builds the same standalone file and report, with nine focused tests passing. The old beta.2 binary is unchanged and does not contain this command or child isolation; use a clean folder and trusted Python environment. This is not a sandbox or automatic retry.
- **Recovered output groups → recipient:** [PackReceipt × BatchReceipt recovery handoff](https://github.com/aevumworks/packreceipt/blob/75b30c63f8e43b5430fc3721ca9bb3a8eb747a9d/examples/RECOVERY-HANDOFF.md). Four actual synthetic assembly/ZIP cases show that stale JSON with the same declared identity can pass sender and receiver semantic checks, ZIP CRC, and a manifest frozen after the wrong copy. A manifest independently composed from the selected original/recovered source bytes before assembly rejects all three wrong deliveries. The original stages remain unchanged. Two fresh pinned source ZIPs reproduced the report byte for byte; [all three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52070125032) passed, with the actual two-repository replay executed on Ubuntu Python 3.12. This is a reproducible example, not an assembly command or an atomic/authenticity guarantee.
- **Turn verified recovery bytes into a delivery manifest:** [BatchReceipt source](https://github.com/aevumworks/batchreceipt/archive/b6b696203c744ae102febe0db727873be90f52ce.zip) adds [`--include-byte-roster`](https://github.com/aevumworks/batchreceipt/blob/b6b696203c744ae102febe0db727873be90f52ce/README.md#retain-the-independently-selected-source-bytes-before-assembly), hashing each accepted selected artifact in the same read as semantic checks; a failed recovery supplies no complete roster. Actual tests cover whole-group selection, raw BOM/CRLF CSV, JSON/JSONL, a 2.3 MB binary, one-read hashing, and no writes. [All six CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52075217466) executed both new tests and installed smoke. [PackReceipt's projection CLI](https://github.com/aevumworks/packreceipt/blob/8e01f03d3a778c03794d23c5176c721bbc46a530/examples/RECOVERY-HANDOFF.md#project-a-retained-recovery-receipt-to-a-manifest) converts the trusted retained recovery receipt into a scoped manifest using independent contract and receipt pins and explicit reviewed input IDs. It refuses wrong pins, incomplete or mismatched path/source scope and malformed JSON; it emits JSON but does not copy or authorize a retry. The actual four-ZIP replay now verifies the CLI projection against separate source scans before assembly: only the correct delivery passes the retained selected-source manifest. Both fresh pinned source ZIPs reproduced the observed JSON byte for byte. [All three PackReceipt CI groups](https://github.com/aevumworks/packreceipt/actions/runs/52075651019) executed the two new projection tests; Ubuntu Python 3.12 additionally executed the real cross-repository replay. This closes a practical handoff gap for trusted quiet stages, not an atomic snapshot or receipt authenticity guarantee.
- **Recover an actual image-tool batch:** [PackReceipt + BatchReceipt native ImageMagick example](https://github.com/aevumworks/packreceipt/blob/81f9be0790200de3a119f3d3c216f06d48276258/examples/IMAGEMAGICK-RECOVERY.md). Two original 32×32 PPM fixtures exercise real native conversions: corrupt input `b` fails but a deliberately flawed wrapper returns zero, so BatchReceipt identifies only `b` and a separate corrected fictional input recovers the whole group. The approved PPM bytes are independently constructed from constant inverted RGB values. Three candidate deliveries: correct passes both gates; stale same-ID JSON from the first attempt passes semantic acceptance but fails the retained source manifest; same-size wrong pixels fail both. Original stages and invalid input remain unchanged. Both fresh pinned public source ZIPs reproduced the local ImageMagick 7.1.1-43 report byte for byte. [All three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52076707397) passed; Ubuntu Python 3.12 actually repeated the native experiment with ImageMagick 7.1.2-18 and matched every field other than the reported tool version. This is a wrapper-error demonstration, not an ImageMagick defect or general image quality guarantee.

- **XLSX export:** [Formula, stored result and literal text type](https://github.com/aevumworks/batchreceipt/blob/79fc095134d5aa04098e8e3b7d76b06140ae5a68/examples/XLSX-FORMULA-CACHE-RECEIPT.md) checks explicitly declared integer inputs, formula strings, cached integer results and exact literal strings independently. In an actual three-cell mixed contract, identical formula-mode values had stored types `s/f/n` versus `f/f/n`; only the literal text check rejected the changed workbook, while formula/cache and numeric checks matched. [Fresh source ZIP](https://github.com/aevumworks/batchreceipt/archive/79fc095134d5aa04098e8e3b7d76b06140ae5a68.zip) replay passed 3 focused tests with openpyxl 3.1.5, XlsxWriter 3.3.5 and pandas 2.2.3. [All six CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52029317236) passed after two macOS runner cancellations and one retry; the required native test ran on Ubuntu. It never evaluates formulas and is not a complete workbook safety audit.
- **XLSX declaration delivery:** [download the tested BatchReceipt source ZIP](https://github.com/aevumworks/batchreceipt/archive/940f630fcb35c33e1c67461b3c0e250395e86359.zip) and run `python -B -m unittest examples.test_xlsx_declaration_receipt examples.test_xlsx_navigation_receipt -v` with pandas 2.2.3 and openpyxl 3.1.5 available. All five focused tests passed from the fresh public archive. A separate actual four-check CLI example found unchanged merged ranges and validation but changed print scope and very-hidden sheet state, even though the named Report DataFrame was identical. [The command and scope](https://github.com/aevumworks/batchreceipt/blob/940f630fcb35c33e1c67461b3c0e250395e86359/examples/XLSX-DECLARATION-RECEIPT.md) distinguish unavailable checks and mismatches; [all six hosted jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52021796545) passed. This source-tree tool is not in the older beta.2 app. [Worksheet AutoFilter receipt](https://github.com/aevumworks/batchreceipt/blob/86b7e50e0c02ab445eed3b38060f6490906146b2/examples/XLSX-FILTER-RECEIPT.md) separately checks stored range and ordinary value-list criteria; actual pandas export retained six rows and all values but dropped both declarations. [Pinned source ZIP](https://github.com/aevumworks/batchreceipt/archive/86b7e50e0c02ab445eed3b38060f6490906146b2.zip) passed native and guide checks; [six CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52043429376) passed after retrying the two macOS jobs that were initially cancelled before execution. [Optional schema-default normalization](https://github.com/aevumworks/batchreceipt/blob/52534501c3c856278248928e17b162999a91d2de/examples/XLSX-FILTER-RECEIPT.md#opt-in-default-normalized-comparison-across-actual-writers) uses three boolean defaults verified directly in the official ECMA-376 Transitional XSD. Actual openpyxl and XlsxWriter exports with identical values differ in literal declarations but match the explicit default-normalized contract; non-default changes still differ. [Pinned ZIP](https://github.com/aevumworks/batchreceipt/archive/52534501c3c856278248928e17b162999a91d2de.zip) passed five focused tests, and [all six CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52046330474) passed including both required native filter tests. This is not proof of viewer filtering behavior.
- **Combined filter and print acceptance:** [pinned source ZIP](https://github.com/aevumworks/batchreceipt/archive/56e0d523eccce7eb53497d1e61c59ba323a76ae3.zip) · `python -S -B -m examples.xlsx_declaration_receipt approved.xlsx delivered.xlsx --sheet Report --check autofilter --check print-scope --normalize-filter-defaults`. The [native six-case replay](https://github.com/aevumworks/batchreceipt/blob/56e0d523eccce7eb53497d1e61c59ba323a76ae3/examples/XLSX-DECLARATION-RECEIPT.md#filter-and-print-declarations-on-the-very-same-snapshots) shows that equivalent filter defaults can coexist with a literal print difference (sheet-name quoting); a genuinely changed criterion or unsupported custom filter remains distinct. The receipt checks fixed snapshots and explicitly names untested categories, not filter visibility or print rendering. All [six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52048039786) passed including the required native test, and seven tests passed from a fresh public download.
- **PDF subset:** [Ordered physical-page selection](https://github.com/aevumworks/batchreceipt/blob/main/examples/PDF-MERGE-RECEIPT.md#verify-a-selection-from-one-reference-pdf) checks a delivery directly against original page positions, including repeats and reordering. It compares rendered samples, not engineering meaning.
- **JSON handoff:** [Exact integer IDs bound to a stable row key](https://github.com/aevumworks/digitwitness#compare-ids-with-an-independent-original-export) distinguishes missing rows from same-count ID reassociation. The actual jq study demonstrates how adding zero can change an apparently intact table.
- **Cross-platform folder:** [Windows filename policy](https://github.com/aevumworks/packreceipt/blob/main/examples/WINDOWS-NAME-REVIEW.md) checks ordinary name restrictions in addition to exact bytes; the installed command has been tested on Windows and Linux. It does not emulate every target filesystem.
- **Video delivery:** [portable BatchReceipt segment replay](https://github.com/aevumworks/batchreceipt/blob/482f3587793eece4fa39f04f592bc1aa0a63ba74/examples/FFMPEG-SEGMENT-DELIVERY.md) catches a missing clip even though FFmpeg exits zero. [CadenceWitness trim replay](https://github.com/aevumworks/cadencewitness/blob/7b81b61a9c43bc869f19556f2016737bb1774d3b/TRIM-DELIVERY.md) goes further: three generated MP4 outputs each report 20 container samples but default-decode only 19 frames. Independently compared source pixels, exact PTS and duration identify the correct controls and reject swapped clip identities. The recipes were replayed locally using FFmpeg 7.1.6; the explicit rate is a control for the fixed-frame-rate source, not a universal repair. [Color and pixel-representation receipt](https://github.com/aevumworks/cadencewitness/blob/b32f8af48798ec61b9275d32abd2aac6a57aa5ef/COLOR-METADATA-RECEIPT.md): actual FFmpeg center-to-left chroma-location remux preserves encoded packet and native YUV samples; a black clip's 8-bit to 10-bit conversion retains common RGB24 and YUV420p outputs despite the reported native format change. These are scoped declaration checks, not visual superiority or effective precision. [Pinned source ZIP](https://github.com/aevumworks/cadencewitness/archive/b32f8af48798ec61b9275d32abd2aac6a57aa5ef.zip) four focused tests passed without site packages on FFmpeg7.1.6; [five CI jobs](https://github.com/aevumworks/cadencewitness/actions/runs/52045012906) passed with both native tests on FFmpeg8.0.1.
- **Video and subtitles:** [SRT-to-delivered-track receipt](https://github.com/aevumworks/cadencewitness/blob/main/SUBTITLE-RECEIPT.md) compares packet payload and exact time independently of video frames; on an actual silent FFmpeg fixture, a 200 ms cue shift is detected while the video receipt still matches.
- **Explicit Chinese subtitle scripts:** [CadenceWitness native Matroska replay](https://github.com/aevumworks/cadencewitness/blob/a7e8dd393012af07ec1ed46b2db98c0ff5b5e2d6/SUBTITLE-SCRIPT-REPLAY.md). Four subtitle-only original fixtures preserve exact approved cue packets, timings, default/forced flags and legacy `chi` labels, yet reversed preferred BCP 47 labels require rejection; consistent reorder passes and missing declarations mean unverified. Native mkvextract identifies each track by actual extracted cue contents, not by language or assumed ffprobe ordinal. Fresh [public source ZIP](https://github.com/aevumworks/cadencewitness/archive/a7e8dd393012af07ec1ed46b2db98c0ff5b5e2d6.zip) reproduced the MKVToolNix 92.0 / ffprobe 7.1.6 report exactly. [Five hosted CI jobs](https://github.com/aevumworks/cadencewitness/actions/runs/52077817672) passed; the Ubuntu native job actually repeated the matrix with MKVToolNix 97.0 / ffprobe 8.0.1 and identical case outcomes. No player-selection prediction, inferred script, core dependency, or audio.
- **Real stream-copy loss and explicit restoration:** [CadenceWitness subtitle-only remux experiment](https://github.com/aevumworks/cadencewitness/blob/3fb0ae66093a6acaf57c087d44c1af1c65b9a03a/SUBTITLE-SCRIPT-REPLAY.md#actual-ffmpeg-stream-copy-can-remove-the-preferred-declaration). Native FFmpeg stream copy preserves the approved cue packet bytes, rational timing, legacy `chi` labels and default/forced flags, but removes both preferred Chinese script declarations in the tested fixture. Native MKVToolNix identifies each track by extracted cue identity; setting independently approved labels on a separate fictional copy restores both declarations without subtitle re-encoding. Original and unmodified remux file hashes remain unchanged. [Fresh public source ZIP](https://github.com/aevumworks/cadencewitness/archive/3fb0ae66093a6acaf57c087d44c1af1c65b9a03a.zip) reproduces both native report matrices byte for byte with FFmpeg 7.1.6/MKVToolNix 92.0. [Five hosted CI jobs](https://github.com/aevumworks/cadencewitness/actions/runs/52078166871) passed, including the actual Ubuntu FFmpeg 8.0.1/MKVToolNix 97.0 remux and restoration, with the same case results. No claim that every FFmpeg version loses declarations, all other metadata survives, or player behavior is determined.
- **Check your own independently approved Matroska subtitle tracks:** [CadenceWitness read-only script-specific receipt](https://github.com/aevumworks/cadencewitness/blob/9c30df04a41937efa52f7938b0b40bb16c310c65/SUBTITLE-SCRIPT-REPLAY.md#verify-a-real-independently-approved-local-subtitle-package) · `python -B subtitle_script_receipt.py approved.json delivery.mkv` (trusted local FFmpeg/ffprobe and MKVToolNix). Supply explicit zh-Hans or zh-Hant, approved SRTs and flags. Exact cue identity must agree across native extract/probe observations before declaring a script match; missing, unsupported or ambiguous evidence is unverified, not guessed. Real eight-case acceptance CLI returns correct/reordered 0, swapped/flags 1, legacy-only/duplicate/remux 2, explicitly restored copy 0; every input hash remains unchanged. Independent [source ZIP](https://github.com/aevumworks/cadencewitness/archive/9c30df04a41937efa52f7938b0b40bb16c310c65.zip) passed all three focused tests using MKVToolNix 92.0/FFmpeg 7.1.6. [All five CI jobs](https://github.com/aevumworks/cadencewitness/actions/runs/52079421737) passed; the Ubuntu native step after MKVToolNix installation actually ran the three CLI/contract/scope tests successfully. A narrower pure/core suite remains dependency-free. This verifies an explicit focused declaration contract, not arbitrary language tags, translation accuracy or visual/player behavior.
- **Review several subtitle packages without losing failure identities:** [CadenceWitness batch script receipt](https://github.com/aevumworks/cadencewitness/blob/f03dd62f4386b56113173db81375880883837981/SUBTITLE-SCRIPT-REPLAY.md#review-a-batch-with-explicit-per-input-identities) · `python -B subtitle_script_batch_receipt.py plan.json`. The explicit manifest identifies up to 64 local MKV/contract pairs; duplicate IDs, duplicate resolved candidate paths and ambiguous JSON members are refused. The actual mixed native test starts with a missing candidate, then a swapped script, a legacy-only file and a correct file. The receipt retains all four input IDs in independent match/difference/unverified lists, returns 2 for mixed unknown evidence, 1 for confirmed-only failure, and 0 when all match. Files are unchanged; no directory scan, repair, publish, or retry. A fresh [source ZIP](https://github.com/aevumworks/cadencewitness/archive/f03dd62f4386b56113173db81375880883837981.zip) passed the three focused native and pure tests. [Five CI jobs](https://github.com/aevumworks/cadencewitness/actions/runs/52080450759) passed, with the Ubuntu native step actually running all six single/batch tests after tool installation. This is a focused local acceptance receipt, not an atomic snapshot or a proof of physical-file independence.
- **Do not reduce a video display matrix to its rotation angle:** [CadenceWitness same-angle native regression](https://github.com/aevumworks/cadencewitness/blob/e6f888bdf7519a7a128f1d0c2c463e1999e935be/test_display_matrix.py) shows two silent 96 × 64 remuxes both report −180° and retain the same four packet hashes, stored frames and PTS. Their matrix diagonal signs and actual autorotated pixels differ; separate manual hflip+vflip and hflip controls reproduce those exact native frame bytes. The existing full-matrix receipt refuses the reflected delivery and accepts the same-matrix control; no new CLI. Local FFmpeg 7.1.6 passed all 126 native tests without skips, the fresh pinned source ZIP passed three focused tests, and [all five hosted CI jobs](https://github.com/aevumworks/cadencewitness/actions/runs/52083682147) passed, including the required same-angle test on FFmpeg 8.0.1. Renderer-specific, not universal player behavior.
- **Combine three independent subtitle delivery gates:** [PackReceipt × BatchReceipt × CadenceWitness executable handoff](https://github.com/aevumworks/packreceipt/blob/905cd568aa14d3a4bfdcace65ec1e9b0bf70bddb/examples/SUBTITLE-DELIVERY-HANDOFF.md). Six native fictional two-episode deliveries distinguish inventory completeness, independently approved subtitle script/cue/role bindings, and exact approved-source byte preservation. Swapped or legacy-only tracks can pass inventory and a manifest frozen after the error; a semantically equivalent post-freeze reorder still requires byte re-review, rather than being called a script error. Only the correct case passes all three; original sources remain unchanged. Three fresh pinned source ZIPs reproduced the report; [all three hosted CI jobs](https://github.com/aevumworks/packreceipt/actions/runs/52081473247) passed, and Ubuntu Python 3.12 actually ran the six-case experiment with FFmpeg 8.0.1 and MKVToolNix 97. This is a reproducible acceptance workflow, not an authenticity guarantee, automatic repair or evidence of player behavior.
- **Verify ebook chapter delivery independently of ZIP completeness:** [PackReceipt EPUB spine receipt](https://github.com/aevumworks/packreceipt/blob/bdf1161c17e9ffe0c4a6d83415733111b631c351/examples/EPUB-SPINE-REVIEW.md) · `python -B -m examples.epub_spine_review approved.epub delivery.epub`. Six real Pandoc EPUB3 export/readback controls retain ZIP inventory and CRC, but swapped, omitted, duplicate and non-linear first chapters yield wrong marker sequences; consistent manifest ID renaming preserves the intended order. The scoped standard-library command compares resolved local XHTML spine paths and linear declarations, treating malformed/unsupported inputs as unavailable, and leaves files unchanged. It is not an EPUB validator, byte-content receipt or player/navigation test. A [fresh pinned source ZIP](https://github.com/aevumworks/packreceipt/archive/bdf1161c17e9ffe0c4a6d83415733111b631c351.zip) reproduced the retained report byte for byte and passed all three focused tests. [All three hosted CI groups](https://github.com/aevumworks/packreceipt/actions/runs/52083113545) passed; Ubuntu Python 3.12 actually reproduced the six cases with Pandoc 3.7.0.2 against the local 3.1.11.1 observation.
- **Review modern EPUB TOC and legacy NCX destinations independently:** [PackReceipt navigation receipt](https://github.com/aevumworks/packreceipt/blob/299849156de00d2da0b75334ab9814493f8cc9da/examples/EPUB-NAVIGATION-REVIEW.md) · `python -B -m examples.epub_navigation_review approved.epub delivery.epub`. All six native Pandoc controls have equal ZIP inventory, CRC, extracted chapter body and approved spine; swapped modern/legacy targets, respectively or together, differ. Selecting an existing section anchor flags a declaration change without calling it broken; a missing target fragment is unverified. Narrow local XHTML labels, hierarchy, links and optional referenced NCX, not a reading-system or EPUB compliance test. A native CI fixture failure exposed version-dependent URL formatting; the corrected replay swaps complete targets and selects a separately created anchor, preserving intent across Pandoc 3.1.11.1 and 3.7.0.2. A fresh pinned source ZIP reproduced the report and passed four focused tests; [all three hosted groups](https://github.com/aevumworks/packreceipt/actions/runs/52085933836) passed including actual native six-case comparison.
- **Measure EPUB declaration scope against public standards-workgroup fixtures:** [nine pinned W3C navigation samples](https://github.com/aevumworks/packreceipt/blob/de97e9fa7172db6caf70eb26e9df0d6107c85d89/examples/EPUB-W3C-NAVIGATION-SCOPE.md) at W3C revision `dbbe050e4c68311514fbd36bf513376598747e0b`. The real locally obtained 55 files (507,474 bytes) matched Git blob and SHA-256 pins; all nine spine declarations and seven TOCs were available, two image-label TOCs explicitly unsupported. Local controls of the navigation activation sample preserve non-navigation bytes, labels and spine while swapping target links (exit 1) or referencing a missing member (exit 2). This is declaration coverage, not W3C test success, interactivity or accessibility conformance. The offline replay sends nothing and redistributes no original test assets; the fresh pinned PackReceipt source ZIP reproduced the observed external sample report byte for byte. [All three CI groups](https://github.com/aevumworks/packreceipt/actions/runs/52086470247) passed, including actual pure roster and integrity tests; the external fixture replay was separately performed locally, not downloaded by CI.
- **PDF current rendering and text extraction are not saved-revision clearance:** [SheetRelink invented redaction revision replay](https://github.com/aevumworks/sheetrelink/blob/c1d2bbd433b6bc3c3832add7b6269a3cc681aca0/examples/PDF-REDACTION-REVISION-REPLAY.md). Actual PyMuPDF 1.26.6, pypdf 6.21.4 and PDFium reproduce six fictional cases. Three applied-redaction saves have identical pixels in each of two renderers and no marker in either current text extractor. The incremental save retains the entire original PDF as an exact prefix; the uncollected full rewrite retains its known synthetic hex marker spelling despite not retaining that prefix. The collected rewrite lacks these two specific indicators; that is not a general confidentiality guarantee. All titles retained, original unchanged, no real document or generalized historical extraction. Local 102 tests passed, a fresh source ZIP reproduced the report, and [all three CI groups](https://github.com/aevumworks/sheetrelink/actions/runs/52084824153) passed with actual native required regression and six-case report comparison after installation.

- **CSV identifiers:** [Nullable-column precision replay](https://github.com/aevumworks/digitwitness/blob/f221da477d770a8e3613c9c5a8b4c94e41ae6ff0/pandas-nullable-id-replay.py) reproduces two damaged IDs with actual pandas 2.2.3 when a blank row changes inference. Casting the damaged column back to integer does not restore the values; explicit import types preserve the three distinct original IDs in this fixture.
- **SVG artwork:** [Vertex-marker placement check](https://github.com/aevumworks/pathfidelity/blob/0d2912675f4fdf45ec57de9acfcc87fa755cb712/marker_sites.py) distinguishes a retained directed boundary from lost marker sites. In the synthetic Inkscape example, moving an intermediate vertex changes rendered symbols even though the same number of vertices and the same boundary remain. [Inline namespace replay](https://github.com/aevumworks/pathfidelity/blob/ee7b58939569225b6246eb9698ea43607529b4ff/README.md#inline-svg-namespace-replay-browser-verification): actual SVGO 4.0.0 equal/normalized basenames produced duplicate gradient IDs. Two hosted Chrome 159 runs matched seven standalone pairs and confirmed 576/576 changed pixels in the second inline region for each collision, zero with explicit distinct namespaces. The initial position-confounded failure is preserved; matching reference positions removed the 120/132 position-only differences. [Corrected CI replay](https://github.com/aevumworks/pathfidelity/actions/runs/52041081440) produced byte-identical observation JSON; two offline checks passed from the [pinned source ZIP](https://github.com/aevumworks/pathfidelity/archive/ee7b58939569225b6246eb9698ea43607529b4ff.zip). Scope: simple gradient fill and the tested browser. [No-install HTML demo](https://github.com/aevumworks/pathfidelity/blob/61db900bd8818b66acd7de44b43c855aad7105fd/inline-ids-demo.html) (8,280 bytes; download and open locally): isolated, colliding, and fixed swatch pairs. [Native CI](https://github.com/aevumworks/pathfidelity/actions/runs/52042245990) verified actual six center colors and document IDs, and the standalone file matched the independently downloaded source ZIP and deterministic builder.
- **Transparent PNG delivery:** [BatchReceipt's alpha and background receipt](https://github.com/aevumworks/batchreceipt/blob/64c471f5545baa741722bcfe8b355d7647b6e9d9/examples/PNG-ALPHA-RECEIPT.md). Actual Pillow and ImageMagick white-flattening preserved all four white-background pixels but changed three on black. Hidden RGB under alpha zero changed exact RGBA while both composites matched. These are distinct sample-space contracts, not color-managed appearance. Both native tests and three guide tests passed from the [pinned source ZIP](https://github.com/aevumworks/batchreceipt/archive/64c471f5545baa741722bcfe8b355d7647b6e9d9.zip); [six hosted CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52036968439) passed with the required Pillow test executed (optional ImageMagick test skipped in hosted CI). The [WebP extension](https://github.com/aevumworks/batchreceipt/blob/3a0edebacffa3bb393f8a01ee9eba9c66a5a7fc0/examples/PNG-ALPHA-RECEIPT.md#opt-in-webp-delivery-lossless-encoding-is-not-always-exact-hidden-rgb) shows actual VP8L lossless encodes with and without `exact` preserve alpha and both backgrounds, but only exact preserves invisible RGB in this fixture. [New pinned ZIP](https://github.com/aevumworks/batchreceipt/archive/3a0edebacffa3bb393f8a01ee9eba9c66a5a7fc0.zip): six tests passed independently; [all six CI jobs](https://github.com/aevumworks/batchreceipt/actions/runs/52039073244) passed including the required native WebP test.

These are current source features; the earlier tagged releases may not contain them. Some require optional local dependencies as listed in their guides.

## Research diagnostics · 研究诊断工具

[Latest first-run verification · 十个入口实测](QUICKSTART-VERIFICATION.md): all ten documented research commands passed their expected example checks in fresh pinned source checkouts on Python 3.12.16 / Node.js 24.24.0.

| If this is the symptom… | Start here | What you should see |
| --- | --- | --- |
| Chinese or emoji text changes when split / 分块后乱码 | [ByteBoundary](https://github.com/aevumworks/byteboundary) · `python3 -B calibration.py` | In `utf8_valid`, independent decoding changes 30/37 cases; the correctly finalized stream changes 0/37. Use `byteboundary.py --file` to replace the sample with your own short local file; output can contain its text. |
| The average frame rate looks fine, but gaps seem short / 平均帧率掩盖了短间隔 | [CadenceWitness](https://github.com/aevumworks/cadencewitness) · `python3 -B demo.py` | Same average and gap histogram; one sequence is ambiguous, the other proves a minimum-gap violation. Your own trace needs a sourced timestamp error bound. |
| A localized value is one digit wrong / 本地化时数字变了 | [DigitWitness](https://github.com/aevumworks/digitwitness) · `node probes.mjs` | The large integer example points to `input_coercion`, even when display and accessible name show the same wrong value. It compares observations you provide, not a live browser scraper. |
| A handoff looks delivered, but the receipt may be misleading / 显示交付不等于真的交付 | [HandoffCut](https://github.com/aevumworks/handoffcut) · [open the demo](https://aevumworks.github.io/handoffcut/#receipts) or `node examples/receipt-replay.mjs` | Latest receipt alone separates 3/4 synthetic cases; retained history separates 4/4. Not a field reliability estimate. |
| A benchmark winner changed / 榜单突然换了冠军 | [RankLineage](https://github.com/aevumworks/ranklineage) · `python3 -B rankdiff.py examples/old.csv examples/new.csv` | In the offline example, B wins under the old rule, A under the new rule, and C wins only after joining the roster. The PlayBench and ClickBench replays use pinned existing results, not new runs. |
| An SVG hole disappears after rounding / SVG 压缩后孔洞消失 | [PathFidelity](https://github.com/aevumworks/pathfidelity) · `python3 -B witness.py` | Two 46-byte paths have equal maximum and RMS displacement, yet one result closes the gap. The checker accepts closed straight-line `d` paths only, not general SVG. |
| A focused control is inside the viewport but obscured / 焦点在屏幕内却被挡住 | [FocusReach](https://github.com/aevumworks/focusreach) · `python3 -B replay_w3c.py` | The same link goes from zero uncovered area to full uncovered area in the stored real keyboard replay. Your input needs known clipping and opaque cover rectangles; not an accessibility certification. The [native dialog replay](https://github.com/aevumworks/focusreach/blob/70f90276fea95c821069e9ea1f226c122656f6a4/README.md#native-dialog-and-inertness-qualification) measured identical control rectangles but only 5 of 10 target/case combinations received trusted clicks; two [actual Chrome runs](https://github.com/aevumworks/focusreach/actions/runs/52028160108) produced identical archived JSON. |
| Two same-name references or late suggestions attach to the wrong item / 同名引用串了 | [BindingRace](https://github.com/aevumworks/bindingrace) · `node replay.mjs` | The per-occurrence ID method gets 8/8 complete cases right; selection-order FIFO gets 4/8. This is an offline replay library, not a browser extension. |
| A note starts quietly even though total RMS matches / 整段同响度但起音不一样 | [OnsetWitness](https://github.com/aevumworks/onsetwitness) · `python3 -B calibration.py` | Equal samples in a different order yield a 64× power difference over the first 20 ms. The WAV tool uses explicit offsets and thresholds, not a listening-quality test. |
| A changed source file never makes it into the app / 源码改了但发布页面没变 | [CueTax](https://github.com/aevumworks/cuetax) · `node quickstart.mjs` | First produces `STALE_BUNDLE`, then passes after rebuilding the same fixture. This is an experiment kit calibrated for its two tasks, not general evidence that shorter prompts are better. |

For code-reading research, [CueTax's Gemini CLI static-span pilot](https://github.com/aevumworks/cuetax/tree/d06126dc3ef6fa777b776a08c2a9664afa8825e2/pilots/typescript-spans) measures 424 declarations in 39 source files. A 51-line window contains 285 complete declarations; exact AST spans contain all by construction and read fewer bytes overall. This is structural evidence, not a model performance or token benchmark.

**Literal context budget:** [CueTax's exact selection trial](https://github.com/aevumworks/cuetax/blob/16b70da13d15e78943e7da6b2681d098fd9c7aeb/pilots/inventory/TOKEN-SELECTION.md) can be reproduced with the [tool ZIP](https://github.com/aevumworks/cuetax/archive/16b70da13d15e78943e7da6b2681d098fd9c7aeb.zip) and [frozen corpus ZIP](https://github.com/aevumworks/cuetax/archive/70743f889227755eb4992c715c7ac76626b79115.zip). A fresh download and tiktoken 0.12.0 replay matched the recorded JSON exactly: each of two encodings evaluated 32 subsets, with 12 feasible. Exact and ordered greedy selection tied at declared weight 14 in both. The [hosted controls](https://github.com/aevumworks/cuetax/actions/runs/52026099359) passed 82 Python and 17 Node tests, with zero skips; native tokenizer replay was local. This is an explicit budget optimization, not a measure of model quality or permission to delete instructions.

### Follow-on checks with real framework results

- **Streaming events:** [ByteBoundary's HTTPX-SSE replay](https://github.com/aevumworks/byteboundary/blob/afcb8f47c97ccb810d4cafa3540596482654cfcf/test_sse_boundary.py)
  compares 588 sync and 588 async chunk layouts. A complete JSON data
  line at EOF does not establish an emitted SSE event; the generic line
  reader also splits two characters that SSE retains. Run with the
  optional pinned dependencies documented in ByteBoundary.
- **Evaluation policy:** [RankLineage's exact group-weight CLI](https://github.com/aevumworks/ranklineage/blob/2fe6257480dce3994c97a158bb0462f9ab0dbd21/DIGITS-WEIGHT-REPLAY.md)
- **Selective accuracy versus coverage:** [RankLineage's exact confidence-group receipt](https://github.com/aevumworks/ranklineage/blob/b373a2aa456808f0eca7964f611f4a7a77c227de/README.md#abstention-can-improve-reported-accuracy-by-answering-fewer-questions) replays fixed multiclass Digits KNN predictions on five 540-row held-out splits. All-row accuracy favors k=3 in five of five; the same 0.9 confidence cutoff favors k=9 on conditional accuracy but with fewer answers. Only 540 is a common positive accepted count without splitting tied confidence groups in these splits. Independent [source ZIP](https://github.com/aevumworks/ranklineage/archive/b373a2aa456808f0eca7964f611f4a7a77c227de.zip) replay was byte-identical and three focused tests passed; [all five CI jobs](https://github.com/aevumworks/ranklineage/actions/runs/52038027778) passed including the actual native replay. Not a generalization or equal-coverage superiority result.
  uses frozen real sklearn predictions. `python group_weight_threshold.py digits-weight-observed.json --group 8`
  identifies the exact 4× tie for two classifiers; no model training or
  dependency installation is needed for the frozen count replay.
  This is a one-group sensitivity analysis, not general model superiority.

- **Installed package vs source checkout:** [CueTax's release-context replay](https://github.com/aevumworks/cuetax/blob/4922071711e94832355274aab356232ded91d4c1/pilots/release-context/README.md) compares the actual BatchReceipt beta.2 wheel and pinned source ZIP. The source fixture runs with exit 1 (expected incomplete delivery), the same source command after wheel-only installation exits 2 (script absent), and the installed `batchreceipt --demo` exits 0. When writing instructions for an agent, specify the working context, expected exit and output together; syntax checks alone cannot establish availability.

- **Final candidate membership:** [CueTax's staged-scope replay](https://github.com/aevumworks/cuetax/blob/76e380a2fd9914ef8fb4c34f2231f6338e55549e/pilots/release-context/STAGED-SCOPE.md) reconstructs our actual PackReceipt CI failure. Identical feature bytes passed before staging (74 declared/74 tracked), failed after staging (74/77), and passed with the corrected manifest (77/77). The final staged tree matched the published correction. This qualifies the test's observed input scope, not a model-performance or prompt-ablation result.
- **CI attempt identity:** [CueTax's attempt-pinned receipt](https://github.com/aevumworks/cuetax/blob/b13a08d70b7a18748c398b7c1b220e2914ac36f7/pilots/release-context/CI-ATTEMPT-RECEIPT.md) uses actual public GitHub API captures of BatchReceipt run 52029317236. The same commit and run had 4/6 required passing jobs in attempt 1 and 6/6 in attempt 2; four passing jobs in the later view had completed before that attempt started despite new job IDs and run_attempt fields. The optional strict fresh-evidence check therefore differs from the effective matrix gate. [Hosted CI](https://github.com/aevumworks/cuetax/actions/runs/52033747082) executed 85 Python and 17 Node tests with zero skips. This is observed metadata qualification, not proof of every internal test or a change to the release gate. [Pinned source ZIP](https://github.com/aevumworks/cuetax/archive/b13a08d70b7a18748c398b7c1b220e2914ac36f7.zip) also passed six focused tests without Git or third-party Python packages; from its root, run `python -S -B pilots/release-context/ci_matrix_receipt.py pilots/release-context/ci-attempt-observed.json --case 1` (effective 6/6, fresh 2/6).
- **Actual raw step outcome:** [CueTax source ZIP](https://github.com/aevumworks/cuetax/archive/3dee2adcc43b4bf47de937d02e91e4afb809c2f8.zip) · `python -S -B pilots/release-context/ci_step_outcome_receipt.py pilots/release-context/ci-step-outcome-observed.json`. In the [actual isolated synthetic CI run](https://github.com/aevumworks/cuetax/actions/runs/52055130171), both jobs and both selected probe conclusions are green, but one real process returns 17 and logs `outcome=failure conclusion=success`. The effective matrix accepts both; the independent strict selected-outcome receipt accepts only one (exit 1), refusing missing or mismatched evidence. Fresh public source reproduced both CLI results and all three focused tests; [normal project CI](https://github.com/aevumworks/cuetax/actions/runs/52055361051) passed 88 Python and 17 Node tests. [Scope and provenance](https://github.com/aevumworks/cuetax/blob/3dee2adcc43b4bf47de937d02e91e4afb809c2f8/pilots/release-context/CI-STEP-OUTCOME.md): explicit requirement and attempt identity, not log authentication or test quality.

- **SQLite JSON identifiers:** [DigitWitness's local ID-list audit](https://github.com/aevumworks/digitwitness/blob/916741a104139e9c88d190c00a546cf244c59f6d/README.md#check-your-own-approved-integer-list-against-the-native-sqlite-projection) tests exact integer tokens against SQLite scalar extraction. On Node.js 24.24, 10,000 consecutive synthetic integers around the signed 64-bit boundary become 5,003 distinct scalar values. Run `node sqlite-json-id-audit.mjs approved-ids.txt` with one canonical integer per line; the report contains counts and positions rather than raw IDs. This diagnoses the tested projection, not a SQLite defect.
- **SQLite numeric categories:** [Download the tested source ZIP](https://github.com/aevumworks/digitwitness/archive/b02158ce0f0043e749717efbcc82f08446cf6749.zip), extract it, and run `python -S -B sqlite_float_class_replay.py` with Python 3.12. All seven fictional measurement IDs remain, but a bound NaN becomes NULL; equal positive and negative infinities yield NULL for SUM, TOTAL and AVG. The independently supplied ID/category receipt detects the change. [Linux and Windows offline CI](https://github.com/aevumworks/digitwitness/actions/runs/52015798174) each executed 11 Python and 79 Node tests (three optional pandas tests skipped). The public source ZIP was independently downloaded and replayed without installing packages; results match the recorded local SQLite 3.55.0 evidence. This compares categories, not finite magnitudes.

### Four dependency-free acceptance exercises

Fresh public checkouts of the pinned versions below were independently
executed on Python 3.12.16 / Node.js 24.24 on December 26. Seven
processes exited 0, with no stderr and no nonignored changes to the
checkouts. No model, account, npm dependency, or private data was used.

| Symptom / 问题 | Command and expected result |
| --- | --- |
| Chunked lowercase changes text / 分块转小写改变文字 | [ByteBoundary](https://github.com/aevumworks/byteboundary/tree/fa3bc2e8cd1c515ca7a875082d951058527d87c6): `node lowercase-cut-replay.mjs` — 1,000,359 partitions, naive 108,952 mismatches, stateful 0. The specified alphabet is finite; the stream is default casing, not locale mapping. |
| Correct Unicode text, wrong editor selection / 文字正确但编辑位置错了 | [BindingRace text-offset mapping](https://github.com/aevumworks/bindingrace/blob/d4fe67e8171fc2d75ebd382385e3adf371e5f4ea/text-offsets.mjs): `node --input-type=module -e 'import {scalarToUtf16} from "./text-offsets.mjs"; console.log(scalarToUtf16("A😀B",2,3))'` maps scalar span 2:3 to UTF-16 3:4. It still requires exact current text-node identity. |
| Aggregating identical predictions changes the winner / 汇总方式改变赢家 | [RankLineage](https://github.com/aevumworks/ranklineage/blob/1b1a511a009c09f401d28e1ca80a42453a35611b/DIGITS-FOLD-F1.md): copy the six-row synthetic JSON example to a local `folds.json`, then `python -B fold_f1.py folds.json` — pooled winner A, equal-fold winner B (on the same predictions). |
| A transaction reports success but receiver settlement differs / 事务成功提示不等于交付结算 | [HandoffCut](https://github.com/aevumworks/handoffcut/blob/34527b35dbe3415bc5e7bf85a07dbd037005bc20/examples/SAVEPOINT-CONTEXT-RECEIPT.md): `python -B examples/savepoint-context-receipt.py legacy-empty rollback --export-only \| node cli.mjs receipt-summary -` yields yes/yes; substitute `explicit-begin` to get no/no. The export is complete only in the closed synthetic fixture, not an authorization to retry. |

The text-offset smoke used both forward and inverse conversion and
verified the selected string was B. The SQLite guidance separately
compares the final receiver receipt rather than the writer's logged
success; a valid verdict is not necessarily an affirmative verdict.

### What is ready for your input?

- **Standalone diagnostics:** ByteBoundary, CadenceWitness, FocusReach,
  OnsetWitness, PathFidelity (its limited syntax). Each repo documents
  inputs, what a failure means, and where the tool cannot infer a result.
- **Replay and instrumentation:** DigitWitness and BindingRace need
  structured observations you capture; RankLineage needs a compatible CSV
  design or pinned benchmark input.
- **Research harnesses:** HandoffCut and CueTax include executable demos
  and study designs. Their protected, independent evaluation is separate.

A useful reproduction report contains the commit, runtime, command,
observed result and expected result. A non-reproduction is valuable.
Do not post private input files or transcripts.
