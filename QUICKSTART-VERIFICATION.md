# First-run verification · 复现入口验收

2026-12-26 06:56 Beijing, Linux, Python 3.12.16 / Node.js 24.24.0.

Ten fresh public source checkouts, one documented first-run command from each repository root. No API calls, paid model usage, package installation, or customer data. All ten exited 0, emitted no stderr, and the selected semantic assertions below were independently checked from their actual output. All ten working trees had no tracked or nonignored untracked changes after execution. These are example-level smoke results, not full unit-suite, browser, model-quality or production guarantees.

| Repository and exact source | Command | Confirmed example outcome |
| --- | --- | --- |
| [byteboundary c114f3a7](https://github.com/aevumworks/byteboundary/tree/c114f3a7d68d4c205c822c3acb0e3c3e74846459) | `python3 -B calibration.py` | UTF-8 valid: 30/37 independent mismatches, 0/37 finalized-stream mismatches |
| [cadencewitness c7493ec0](https://github.com/aevumworks/cadencewitness/tree/c7493ec0e8d9d007e87b8a05424c21af9646861a) | `python3 -B demo.py` | Equal gap histograms and rate; clustered violation, spread ambiguous |
| [digitwitness 1a34f2e7](https://github.com/aevumworks/digitwitness/tree/1a34f2e796ce00c8c9c8ea32a45ff595db97e5b6) | `node probes.mjs` | 10/10 predicted labels; coercion probe reports input_coercion |
| [handoffcut 38af3abd](https://github.com/aevumworks/handoffcut/tree/38af3abd78e609357f4e2876fa08a5edb9d9c4fd) | `node examples/receipt-replay.mjs` | Exactly-once latest 3/4, history 4/4 |
| [ranklineage b84fac00](https://github.com/aevumworks/ranklineage/tree/b84fac00ee650357bf62cd1e676b4c7f0f86f6cc) | `python3 -B rankdiff.py examples/old.csv examples/new.csv` | Old harmonic B; old arithmetic A; new arithmetic full roster C |
| [pathfidelity 222cb8f0](https://github.com/aevumworks/pathfidelity/tree/222cb8f0fee4afca32cdbd8e5692d6a2ac807282) | `python3 -B witness.py` | Both 46-byte candidates equal displacement; one passes, one fails |
| [focusreach d568a5c2](https://github.com/aevumworks/focusreach/tree/d568a5c20cb59bf73c8c802f4cc2996fc020a2c6) | `python3 -B replay_w3c.py` | Stored measured focus replay: zero to full 13689/4 CSS px² uncovered |
| [bindingrace 1d9a500b](https://github.com/aevumworks/bindingrace/tree/1d9a500bdab89c80516570a3adade70fd57317d4) | `node replay.mjs` | Explicit occurrence IDs 8/8 complete; selection FIFO 4/8 |
| [onsetwitness 810df240](https://github.com/aevumworks/onsetwitness/tree/810df240c1e088bea7e0468e1b40b9d0f7261a19) | `python3 -B calibration.py` | Equal sample multiset; 64× window power ratio |
| [cuetax 49220717](https://github.com/aevumworks/cuetax/tree/4922071711e94832355274aab356232ded91d4c1) | `node quickstart.mjs` | STALE_BUNDLE then synchronized pass |

All observations above are bounded fixture results. The [machine-readable run receipt](quickstart-verification.json) records the exact command, commit and stdout SHA-256/byte count for each observation. Hashes are the actual Linux run outputs, not a portable requirement for other OSes or runtime versions. This verifies the ten **research diagnostic** entries of [RESEARCH.md](RESEARCH.md). The separate practical-delivery verification below uses different requirements.

To reproduce, choose the relevant pinned source, use a fresh local checkout, and execute its command from the root. No need to run unrelated demos.


## Practical delivery tools · 三个交付工具

2026-12-26 07:01 Beijing, three additional fresh source checkouts.
The source versions differ from the earlier public release packages:
these results are not a claim that tagged releases include later features.

| Pinned source | First-run result |
| --- | --- |
| [BatchReceipt 1fd43155](https://github.com/aevumworks/batchreceipt/tree/1fd431550c25bff776af34d546ae011ef2bb4105) | Actual producer exit 0; receipt exit 1; only `b` is missing and eligible for retry; `a.json` exists. |
| [PackReceipt ec2d64c3](https://github.com/aevumworks/packreceipt/tree/ec2d64c3bd896059a9f97cdef1dd3742c9f0af35) | Actual negative report: 1 modified, 1 added, 1 removed, 5 unchanged; corrected delivery passes all 7. |
| [SheetRelink 64aa61b9](https://github.com/aevumworks/sheetrelink/tree/64aa61b97b630048547d2470f7ec3fad44e2630d) | Installed source wheel demo exit 0; 3 pairs (before 1→after 3, 2→4, 3→1); other pages remain review/unpaired/blank. Generated 2-page review PDF. |

BatchReceipt and PackReceipt were run using the exact source commands in
[RESEARCH.md](RESEARCH.md), with no package installation. SheetRelink was
built from source in a disposable virtual environment with preinstalled
dependencies (`numpy 2.3.5`, `scipy 1.17.0`, `pillow 13.0.0`,
`pypdfium2 5.13.0`, `reportlab 4.4.10`), using offline build/no-dependency
installation options. Its demo ran from an empty directory outside the
checkout, with the module origin verified inside the temporary environment.
We independently compared the JSON statuses, expected pair mapping,
CSV record count and PDF page count. All three fixture checks passed their
declared expectations; this is not a claim of drawing or semantic accuracy.


## Verified ZIP entry points · 固定源码一键复验

For a machine-readable index of every reviewed trial, run
`python -S -B verify_trial.py --catalog-json`. The version-1 JSON object contains
`trial_count` and the same full descriptions as individual `--describe` calls;
no archive is downloaded or executed. This lets a local UI or CI select one
explicit trial by its problem, runtime, and exact source pin.

Run `python -S -B verify_trial.py --list` to see the available problems, or
`python -S -B verify_trial.py --describe onsetwitness-voice-floor` for the exact
archive URL, SHA-256, runtime and command. Neither discovery action downloads
or executes a trial.

Already downloaded a ZIP but unsure which trial it belongs to (several
projects have multiple development snapshots)? Run:

```sh
python -S -B verify_trial.py --identify "my downloaded archive.zip"
```

This reads at most the existing archive-size budget plus one bounded chunk
and matches the exact SHA-256 to the catalog. It prints the matching
trial description, runtime and command; filenames are irrelevant. Exit 0
means identified, 2 means unrecognized or unavailable. It does not extract,
execute, install, or download anything. To execute, explicitly choose the
reported trial and supply your actual local filename. Identification is
not a code-safety assessment.

A commit pin identifies the source snapshot; GitHub-generated ZIP bytes
can change independently of its member contents (see [GitHub archive
stability](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives#stability-of-source-code-archives)).
If the ZIP is unrecognized, do not execute it through this runner. Use an
already verified copy, or report the trial ID, download URL, and observed
SHA-256 for independent review. The exact-byte requirement is unchanged.

中文：提交固定的是源码快照，不保证 GitHub 生成的 ZIP 字节永远不变。
ZIP 未识别时不要运行；可使用已核验的副本，或提供试验 ID、下载链接和
实测 SHA-256 以便复核。精确字节校验不变。

On December 31, 2026 (Beijing), all 27 independently downloaded public
ZIPs (13,641,822 bytes total) were renamed to paths containing spaces and
Chinese characters; all 27 identified exactly their own catalog entry.
The identification trial did not execute those archives.

Pick one problem, download its pinned development source ZIP and
[verify_trial.py](verify_trial.py), then run the following in a local
terminal (Python 3.10+; the independent context-domain trial also requires local Node.js 20+). No package installation, account, SDK or automatic
downloads. The runner checks the exact ZIP hash **before execution**,
extracts the known snapshot into temporary space, executes its
documented local trial, and checks independent selected output
assertions. It is not a sandbox. Run only code you trust; the
pin identifies exact reviewed bytes, not general code safety.
The projects are development source, not new released packages.

| Problem | Pinned ZIP | Run with the downloaded archive path |
| --- | --- | --- |
| Local model shard and environment approvals disagree | [Model input ZIP](https://github.com/aevumworks/packreceipt/archive/7547a5b348fd33302f808d5679a7af8ab4b0521f.zip) | `python -S -B verify_trial.py packreceipt-model-input packreceipt.zip` |
| Research bundle bytes match despite stale computation or repeated random draw blocks | [Research delivery ZIP](https://github.com/aevumworks/packreceipt/archive/9ef762962c16e89213542ad174ebaae9c31280e3.zip) | `python -S -B verify_trial.py packreceipt-research-delivery packreceipt.zip` |
| Photo XMP or capture time changes despite intact pixels, or an archived HTML link reaches the wrong target | [Personal archive ZIP](https://github.com/aevumworks/batchreceipt/archive/041fc8fffbc3eb1cdb802b9bfe11460249a3c624.zip) | `python -S -B verify_trial.py batchreceipt-personal-archive batchreceipt.zip` |
| Cancelled audio generation overwrites the last complete WAV | [CadenceWitness staged-PCM ZIP](https://github.com/aevumworks/cadencewitness/archive/92d70500202b5b49ac8a9f23defa2e981ca22cd5.zip) | `python -S -B verify_trial.py cadencewitness-staged-pcm cadencewitness.zip` |
| Histogram counts agree but stacked bars move or invert | [DigitWitness stacked-histogram ZIP](https://github.com/aevumworks/digitwitness/archive/3e00d081789c6874d192313fce87d521cb05a65b.zip) | `python -S -B verify_trial.py digitwitness-stacked-histogram digitwitness.zip` |
| Feature units change fitted rank or held-out predictions | [RankLineage unit-invariance ZIP](https://github.com/aevumworks/ranklineage/archive/8f0855f93b63091a23bfb33db691764c2fd322a4.zip) | `python -S -B verify_trial.py ranklineage-unit-invariance ranklineage.zip` |
| Literal replacement changes unapproved text or interprets backslashes | [DigitWitness literal-replace ZIP](https://github.com/aevumworks/digitwitness/archive/97eceacc6e555345db25cb7955f1a7c1b81e916e.zip) | `python -S -B verify_trial.py digitwitness-literal-replace digitwitness.zip` |
| Duration JSON silently changes milliseconds by a factor of one million | [DigitWitness duration ZIP](https://github.com/aevumworks/digitwitness/archive/66eada9c99e4501965db853febb9de3cc0521b5b.zip) | `python -S -B verify_trial.py digitwitness-duration-unit digitwitness.zip` |
| An orthogonal residual alone accepts incorrect full OLS predictions | [RankLineage exact endpoint ZIP](https://github.com/aevumworks/ranklineage/archive/88d5071947c203d49f72884125a6bbe1d2ee5312.zip) | `python -S -B verify_trial.py ranklineage-exact-endpoint ranklineage.zip` |
| Token declarations stay intact but query encoding IDs or order change | [ByteBoundary token-ID ZIP](https://github.com/aevumworks/byteboundary/archive/5201a5c0f510997fb176c6fa12dd60439a886d9b.zip) | `python -S -B verify_trial.py byteboundary-token-ids byteboundary.zip` |
| Delivered Word files lose editable controls or match the wrong template | [BatchReceipt DOCX controls ZIP](https://github.com/aevumworks/batchreceipt/archive/7b5e81f06f6cba4de9abcb1a3003e3076ba66fb6.zip) | `python -S -B verify_trial.py batchreceipt-docx-controls batchreceipt.zip` |
| Correct sweep size hides the wrong negative-index experiment | [RankLineage parameter-grid ZIP](https://github.com/aevumworks/ranklineage/archive/5486776ed8a55967079241fc56079c2d4581fe35.zip) | `python -S -B verify_trial.py ranklineage-parameter-grid ranklineage.zip` |
| Three chart artists hide wrong colors, masks or label directions | [DigitWitness visual chart ZIP](https://github.com/aevumworks/digitwitness/archive/d1e99bc132f35d9448f1cab343f12c5fb67a2e9a.zip) | `python -S -B verify_trial.py digitwitness-visual-chart digitwitness.zip` |
| CSV join has correct count but wrong source row pairs | [DigitWitness CSV join ZIP](https://github.com/aevumworks/digitwitness/archive/118fae1d5dd799b2105462ea994d87df1565dce8.zip) | `python -S -B verify_trial.py digitwitness-csv-left-join digitwitness.zip` |
| A null-key grouped join silently assigns a total to the wrong row | [DigitWitness group-join ZIP](https://github.com/aevumworks/digitwitness/archive/a72df612bfbc9d75a5357326ad5925ae883aac2d.zip) | `python -S -B verify_trial.py digitwitness-group-join digitwitness.zip` |
| Identical captured model predictions select different winners under percentage metrics | [RankLineage percentage-error ZIP](https://github.com/aevumworks/ranklineage/archive/dfe2208d44647afd3232616c36fccaa5cf584de5.zip) | `python -S -B verify_trial.py ranklineage-percentage-error ranklineage.zip` |
| Many independent review domains exceed a single exact-search bound | [HandoffCut component ZIP](https://github.com/aevumworks/handoffcut/archive/b2e6ecb8865e51be87c8bd22f7adaa27d79911db.zip) | `python -S -B verify_trial.py handoffcut-joint-components handoffcut.zip` (Node.js 20+) |
| Nested JSON scalar arrays retain their shape but change values | [DigitWitness enum ZIP](https://github.com/aevumworks/digitwitness/archive/e93481ec21228fc415d332f03dd144b4f6ca141e.zip) | `python -S -B verify_trial.py digitwitness-json-enum digitwitness.zip` |
| Normalized search hits may not map to full original UTF-8 spans | [ByteBoundary normalization ZIP](https://github.com/aevumworks/byteboundary/archive/f38f149872a9c1303b70e572eca8e4b6e842ed69.zip) | `python -S -B verify_trial.py byteboundary-normalization-span byteboundary.zip` |
| PCM audio is too long, has changed samples, or is missing | [CadenceWitness WAV ZIP](https://github.com/aevumworks/cadencewitness/archive/fd27f271ed94c49c5f24dad707e8e343dfb4ed21.zip) | `python -S -B verify_trial.py cadencewitness-wav-delivery cadencewitness.zip` |
| A changed context source must not silently inherit an older approval | [HandoffCut context ZIP](https://github.com/aevumworks/handoffcut/archive/a29ac258455c46727ddadd8f1e96253f3ad9f02e.zip) | `python -S -B verify_trial.py handoffcut-context-proposal handoffcut.zip` |
| An aggregate succeeds but ignores minimum valid count or overflows on chunks | [RankLineage statistics ZIP](https://github.com/aevumworks/ranklineage/archive/690bb5cf0fba523d8363ce9aa88dd14b703b0519.zip) | `python -S -B verify_trial.py ranklineage-statistical-evidence ranklineage.zip` |
| Correct quantization changes which IDs are selected or their order | [RankLineage QDQ ZIP](https://github.com/aevumworks/ranklineage/archive/5c8ba571b627c9cae2e9bd736671d5886b7f6170.zip) | `python -S -B verify_trial.py ranklineage-qdq ranklineage.zip` |
| Multipart upload succeeds but sends the wrong byte range | [HandoffCut byte-range ZIP](https://github.com/aevumworks/handoffcut/archive/4b9e583322f5aa4d185c6a2a6da038cfae99c20d.zip) | `python -S -B verify_trial.py handoffcut-multipart-scope handoffcut.zip` |
| 50,000 valid JSONL rows can still hide an omitted and repeated identity | [BatchReceipt exact roster ZIP](https://github.com/aevumworks/batchreceipt/archive/609564bcba45bdf89cd0a8b0ed6e1fcced7b016d.zip) | `python -S -B verify_trial.py batchreceipt-jsonl-roster batchreceipt.zip` |
| Shared benchmark starts versus independent draws change exact rank intervals | [RankLineage exact rank ZIP](https://github.com/aevumworks/ranklineage/archive/586221cfeacf22a2a1cbabb2ba0b4c8d63f4f7ef.zip) | `python -S -B verify_trial.py ranklineage-paired ranklineage.zip` |
| A finite source read degenerates into one-byte micro-progress or repeated pages | [CueTax read budget ZIP](https://github.com/aevumworks/cuetax/archive/ea9f2e56f351890b2c4e6503a6a3602e0e1272aa.zip) | `python -S -B verify_trial.py cuetax-read-budget cuetax.zip` |
| GGUF overlapping, unaligned or out-of-file tensor ranges | [PackReceipt GGUF ZIP](https://github.com/aevumworks/packreceipt/archive/f2a6683b0accfe4eb876e2f587c8e9bf491e1099.zip) | `python -S -B verify_trial.py packreceipt-gguf packreceipt.zip` |
| Old audio or terminal envelopes survive a speaker interruption | [OnsetWitness receiver trial ZIP](https://github.com/aevumworks/onsetwitness/archive/c04455fd7c01da30e8493fc88923da3799ba0949.zip) | `python -S -B verify_trial.py onsetwitness-voice-floor onsetwitness.zip` |
| Evaluation input drops the question, or numeric scoring falsely passes | [RankLineage judge audit ZIP](https://github.com/aevumworks/ranklineage/archive/8fd57eb7f2c6cef64ea7732bb7437d7616e0f3aa.zip) | `python -S -B verify_trial.py ranklineage-judge ranklineage.zip` |
| A correction appears in final history but not the first tool request, or arguments changed | [HandoffCut first-action ZIP](https://github.com/aevumworks/handoffcut/archive/e114e0e96857eeccf6a5d83e4e5f574948631acb.zip) | `python -S -B verify_trial.py handoffcut-first-action handoffcut.zip` |
| Earlier conversation turns reorder or merge after a tool call | [HandoffCut turn-prefix ZIP](https://github.com/aevumworks/handoffcut/archive/5d904c0f5bdc4a05b97653cf1c425c42a842fc9e.zip) | `python -S -B verify_trial.py handoffcut-turn-prefix handoffcut.zip` |
| A failed SDK batch helper keeps admitting queued requests | [HandoffCut upload ZIP](https://github.com/aevumworks/handoffcut/archive/f317816f9cc6344c781c1d8093bc3ac06ed54df1.zip) | `python -S -B verify_trial.py handoffcut-upload handoffcut.zip` |
| An installed approved wheel is shadowed by an earlier module | [PackReceipt import ZIP](https://github.com/aevumworks/packreceipt/archive/3edd29bc4ecb3f071213a4addda02d4b6e9e29ba.zip) | `python -S -B verify_trial.py packreceipt-import packreceipt.zip` |
| Multi-choice voice output loses identity, audio or terminal reason | [HandoffCut audio ZIP](https://github.com/aevumworks/handoffcut/archive/95a2f04b2319064fdaf8b0fc5acf5f27b8d48b1b.zip) | `python -S -B verify_trial.py handoffcut-audio handoffcut.zip` |
| AI token/score sequence loses or adds records | [HandoffCut ZIP](https://github.com/aevumworks/handoffcut/archive/3c8ac80ce95403bf8f2fd301bfca64eb93d85015.zip) | `python -S -B verify_trial.py handoffcut handoffcut.zip` |
| Ranking reversals under shared tie priorities | [RankLineage ZIP](https://github.com/aevumworks/ranklineage/archive/2806c338f1f76b54b2c37e4dba1863de4cf9a2e8.zip) | `python -S -B verify_trial.py ranklineage ranklineage.zip` |
| Missing files, wrong dependency/exports or model geometry | [PackReceipt ZIP](https://github.com/aevumworks/packreceipt/archive/369622d8e7e48cf8b57bb6914da1acf786f7a1de.zip) | `python -S -B verify_trial.py packreceipt packreceipt.zip` |
| Independent valid wheels claim the same installed library file | [PackReceipt ownership ZIP](https://github.com/aevumworks/packreceipt/archive/f2be272eeefa2763f1a0e00a81ccf735224fc04e.zip) | `python -S -B verify_trial.py packreceipt-ownership packreceipt.zip` |
| Compatible wheel tags hide incorrect Linux ELF machine headers | [PackReceipt ELF ZIP](https://github.com/aevumworks/packreceipt/archive/4f0e2cd6b63fc32eacbd8a517a5b4d12f2d5b11e.zip) | `python -S -B verify_trial.py packreceipt-elf packreceipt.zip` |
| Mixed int64 / float64 predicates select the wrong original NPY rows | [DigitWitness NPY trial ZIP](https://github.com/aevumworks/digitwitness/archive/d28b82ff04736040176c8ad82bc6a7099da9a73f.zip) | `python -S -B verify_trial.py digitwitness-npy digitwitness.zip` |
| Correct group totals hide wrong row membership | [DigitWitness grouped trial ZIP](https://github.com/aevumworks/digitwitness/archive/43b699887b62d4ce5288867e1ab57a6a77b223a5.zip) | `python -S -B verify_trial.py digitwitness-group digitwitness.zip` |
| Identical slide XML hides changed presentation navigation or notes | [BatchReceipt PPTX ZIP](https://github.com/aevumworks/batchreceipt/archive/9afefb94858594f49aed073e52ad1adc10b718a9.zip) | `python -S -B verify_trial.py batchreceipt-pptx batchreceipt.zip` |

Use actual filenames if you did not rename the ZIPs. Exit 0 means
the selected assertions match, 1 means a discrepancy, 2 means
unavailable, wrong archive hash or a partial trial (PackReceipt
requires bundled SQLite 3.37+ for all 17 verdicts). ZIP transport
may be repackaged by the host, in which case the hash must be
requalified rather than silently changed. The runner never updates
its pins or executes unrecognized archives.

Independent Linux source-ZIP runs on December 28, 2026:
HandoffCut 10,000 records → 775-byte sequence approval;
RankLineage 30 comparisons, 5 false reversals under incompatible
tie orders; PackReceipt all 17 verdicts; cross-archive substitution
refused before execution. The [catalog](verify_trial.py) preserves the
exact archive hashes and checked assertions. This is not fresh
external user adoption or general model performance.

Additional local trial: [DigitWitness 10,000-event timezone delivery](https://github.com/aevumworks/digitwitness/blob/a710c14f33579cef59f018b59ba8e2bf774134ac/README.md#one-command-event-delivery-acceptance-trial)
requires IANA timezone data and is intentionally not in the
dependency-free catalog. Native Linux/Windows CI passed.

The additional PackReceipt ownership trial was independently replayed from its exact public source ZIP on December 28, 2026: 18 CLI verdicts, distinct path passes, same-byte and different-byte collision fails, unqualified delivery or wrong pin rejected. It uses fictional plan evidence without pip or network. The separate [actual OpenCV wheels and offline pip report](https://github.com/aevumworks/packreceipt/blob/276d6ea3fd46f47ce0f5d60939f35ca1ab15aa73/examples/WHEEL-SPREAD-REVIEW.md#combine-exact-pip-planning-artifact-delivery-and-shared-path-checks) show a valid selected pair and exact downloaded bytes can still claim 41 overlapping files.

The DigitWitness grouped CSV trial independently replays eleven exact CLI verdicts, including equal aggregates masking incorrect group membership, overflow, null sum, missing and duplicate IDs, and refused replacement. Linux and Windows CI also require the no-install trial. All seven input rows are fictional; actual producer evidence must be captured independently.

The BatchReceipt PPTX trial replays 16 explicitly pinned synthetic-declaration CLI verdicts without third-party libraries. It does not contain a full office-renderable deck; separate native python-pptx writer tests are documented in the project and required by its Ubuntu CI.

The PackReceipt ELF trial adds 16 pinned CLI verdicts over eight deliberately non-executable synthetic wheel-shaped packages. All ordinary tag and RECORD checks pass; the explicit ELF machine check accepts two, rejects five and refuses one malformed header. The separate actual MarkupSafe x86/ARM dry-run trial uses pinned public wheels; no package contents are executed.

All seven catalog entries were requalified against freshly downloaded
exact public ZIPs on December 28, 2026. The ELF trial's required
[Linux 3.10/3.12 and Windows 3.12 checks](https://github.com/aevumworks/packreceipt/actions/runs/52225494475)
passed; the broader Ubuntu integration job was still running at the
time of this check. Substituting the wheel ownership ZIP for the ELF
ZIP was refused before execution.


The eighth catalog entry is a 10,000-row NPY membership trial. Exact numeric
equality selects 20 rows; a deliberately rounded candidate selects 5,012.
The independent read-only stdlib verifier finds all 4,992 extra selections,
detects a wrong equal-count mask and rejects invalid mask/approval evidence.
All six ordered verdicts and original-array preservation are pinned.
[Required Linux and Windows CI](https://github.com/aevumworks/digitwitness/actions/runs/52230924304)
passed. The illustrative rounded producer is distinct from the actual NumPy
2.5.5 native replay in the same project. No installation, data upload or
conversion of original integer identifiers is required.

All eight exact source ZIPs were freshly downloaded and independently
replayed on December 28, 2026. Every selected assertion matched; substituting
the grouped CSV archive for the new NPY archive was refused before execution.


The ninth entry exercises the independent audio choice assembler and
receiver receipt without an SDK. It pins the exact one-line summary:
66 synthetic histories (both choice orders, 11 base64 split points,
late versus terminal expiry), 12 negative histories and two actual
CLI controls. The separate [native Go v4.16.1 replay](https://github.com/aevumworks/handoffcut/blob/28a8e4f286b7c33326acccf83e31286fb83500eb/examples/AUDIO-CHOICE-RECEIPT.md#actual-newer-go-sdk-replay)
found loss of audio identity, data, transcript, expiry and continuation
ID in all 66 synthetic selected choices, while the 33 late-expiry
choices lost their terminal reason. [All three original native/receipt
CI jobs passed](https://github.com/aevumworks/handoffcut/actions/runs/52242809021).
The assembler trial is not real audio playback or a live SDK call;
it tests fictional captured events and fails closed when identity or
completion evidence is absent. No package installation or API required.

All nine pinned source ZIPs were freshly downloaded and independently
replayed on December 28, 2026; every selected assertion matched.
Substituting the earlier HandoffCut logprob ZIP for the audio ZIP was
refused before execution. The audio assembler's [required Ubuntu
CI replay](https://github.com/aevumworks/handoffcut/actions/runs/52243181271)
passed; Windows was still running at the time of this catalog check.

The PackReceipt import-origin trial was independently replayed from its exact public source ZIP on December 28, 2026: nine CLI verdicts, no installation or payload execution. It compiles a contract from an independently pinned fictional wheel and catches identical-byte shadowing, changed source, missing binding, wrong pins and overwrite attempts. Separate [native installed public-wheel calibration](https://github.com/aevumworks/packreceipt/blob/1913333ae055e697c4c49f0fa8811878f0ec4b30/examples/IMPORT-ORIGIN-REVIEW.md#compile-the-contract-from-an-independently-pinned-wheel) documents idna and six.

The two additional trials independently replay nine actual judge audit CLI
verdicts and eighteen stored upload-lifecycle cases, respectively. The
first refuses to score an incomplete request roster; the second distinguishes
three baseline failures from six baseline success/cancellation controls and
nine candidate controls. Neither trial calls a provider or runs a model.
The separate native studies are linked in each project's README.


The OnsetWitness receiver trial runs two actual local TCP connections in
the downloaded source, with thirteen synthetic envelopes. Five meet
the declared receiver policy (four PCM chunks and one terminal), eight
are rejected. Both old/new sample-byte digests and the exact ordered
verdict roster are independently checked by the profile verifier. This
requires loopback TCP permission; no external service, microphone,
SDK model or audio device. [Native CI](https://github.com/aevumworks/onsetwitness/actions/runs/52275142165)
passed on Linux and Windows. The separate Chromium playback test is
not part of this dependency-free twelve-plus-one catalog.


The GGUF trial uses the exact source ZIP above and invokes the supported
`packreceipt gguf-header-review` command nine times. Two valid local/header-only
controls pass; overlap, unaligned and out-of-file extents, truncation,
wrong header pin and two mistaken scope controls are refused. All invented
input files stay byte-identical. No weights, SDK, optional packages or model
execution. For public Qwen results and the limits of structural inspection,
see the separate [actual header calibration](https://github.com/aevumworks/packreceipt/blob/f2a6683b0accfe4eb876e2f587c8e9bf491e1099/examples/GGUF-HEADER-REVIEW.md).

The turn-prefix entry was independently replayed from the exact source ZIP on December 29, 2026 (Beijing). Ten CLI verdicts matched the separately specified expected first-request and continuation statuses; no provider SDK, network, or tool dispatch.


The first-action entry independently checks twelve actual CLI verdicts (one match, nine differences, two unavailable) from the exact development source archive. The contract checks selected first user messages, selected request/call labels, tool and exact raw argument identity, with independently retained approval hash and explicit capture coverage. No dispatch or replay is authorized. In the separate [native SDK experiment](https://github.com/aevumworks/handoffcut/blob/e114e0e96857eeccf6a5d83e4e5f574948631acb/examples/AGENTS-SESSION-CORRECTION-CUT.md), 64 runs reopen their SQLite session and the toy wrapper withholds 24 mismatched fictional local effects. Native SDK is not needed for the offline quickstart. [All 16 hosted CI jobs](https://github.com/aevumworks/handoffcut/actions/runs/52350216781) passed.

### Full catalog strict-type replay

The verifier now recursively compares selected JSON values with exact types, so a nested `false` cannot stand in for an integer exit code 0 and a float 1.0 cannot stand in for an integer 1. On December 29, 2026 at 01:47 Beijing, all seventeen fixed source ZIPs were independently re-downloaded and replayed with the stricter verifier on Linux/Python 3.12.16. Every selected result matched, and all seventeen verifier tests passed. The [replay roster](quickstart-strict-replay.json) records each exact source and archive hash. No third-party package installation, provider calls or automatic dispatch was required for those catalog entries.


### Eighteenth entry: exact rank designs

A four-row fictional benchmark has model A scores 1 and 3, and model B scores
0 and 2 at the same two starts. With aligned resampling A always ranks first,
while independent resampling introduces rank uncertainty for both. The local
ZIP trial checks exact integer masses against independent enumeration of all
16 independent and 4 paired outcomes, and checks row-order invariance.
Neither model nor game runs. This is about the chosen empirical resampling
design, not population confidence or universal model superiority.

[Observed trial receipt](quickstart-rank-design-replay.json) (December 29,
2026, Python 3.12.16). This is an additional pinned entry, not a repeat of the
previous seventeen-source replay.


The BatchReceipt 50,000-record roster ZIP was independently downloaded
and replayed on December 29, 2026. A machine-generated CSV contains a
600,001-character explicit approved ID array: the default compiler
refuses it without creating output, and the explicit field budget
compiles exactly those IDs. In a fresh read-only stage, reversed order
passes and a same-row-count stream with one missing ID and one duplicate
fails. Count-only checks pass both. A separate Python Counter oracle
agrees; the approved contract and stage artifacts remain unchanged.
No producer, provider, account, SDK or API is executed. This is a
development-source trial, not a released CLI package.
[Verified receipt](quickstart-batch-roster-replay.json).


### Twentieth entry: explicit upload byte range

Try a fictional 27-byte source with an approved 14-byte remainder.
The exact pinned program independently parses synthetic MIME bodies
and runs the actual compiler and receiver CLIs. Eight verdicts:
approved remainder matches, same-length wrong slice, entire file,
duplicate/missing file parts and wrong purpose differ; out-of-bounds
intent and wrong contract pin are unavailable. Source and approved
contract remain unchanged. No SDK, actual HTTP, account or paid API.
[Verified source ZIP receipt](quickstart-multipart-scope-replay.json).
The separate [native SDK evidence](https://github.com/aevumworks/handoffcut/blob/4b9e583322f5aa4d185c6a2a6da038cfae99c20d/examples/OPENAI-MULTIPART-FILE-RANGE.md)
observes actual request bytes from 20 offline SDK calls; this local
trial is a teaching fixture, not a claim of actual provider storage.


### Twenty-first entry: quantized ranking

A fictional four-score decision separates representation-specific
conformance, original membership and original order. Four literal
controls (one-step cutoff tie, within-Top-K order reversal, strict-gap
control and incorrect engine observation) run the actual receipt CLI
under all three policies. Six verdicts pass and six reject.
The fixed source ZIP was independently downloaded, checked and replayed
on December 29, 2026, Beijing. No packages, model execution or provider
requests. [Verified receipt](quickstart-qdq-replay.json).

The separate [actual native ONNX experiment](https://github.com/aevumworks/ranklineage/blob/d9de7748bf373d303d110a4e9de2ebe9e08e780b/QDQ-TOPK-RECEIPT.md)
observed 19,683 boundary-heavy decisions per engine, zero conformance
failures, 5,887 membership changes and 4,112 order-only changes. These
are constructed cases, not real-model accuracy rates.


### Twenty-second entry: statistical evidence

A captured native grouped aggregate gives a value despite too few valid
samples. A second captured result reports impossible population excess
kurtosis when the same integer values are split into two chunks.
The independently downloaded fixed source ZIP executes the actual
minimum-count and kurtosis receipt CLIs against five captured native
observations: reject, pass, pass, reject, pass. No Arrow, NumPy,
provider, account or API is used by the trial.
[Verified receipt](quickstart-statistical-evidence-replay.json).

An optional `python -S -B try_statistical_evidence.py --large-csv`
inside the extracted pinned RankLineage ZIP reproduces the same
2,097,152-row fictional CSV and three further receipt checks, not a new
native Arrow run. [Full source trial and native evidence](https://github.com/aevumworks/ranklineage/blob/690bb5cf0fba523d8363ce9aa88dd14b703b0519/STATISTICAL-EVIDENCE-TRIAL.md).


### Twenty-third entry: exact context approval

An actual dependency-free local workflow proposes an ordered context
roster, refuses an overwrite and missing approval, refuses a changed
document with the old digest, and only compiles after a separately selected
new approval digest. The earlier proposal remains unchanged. The
receiver accepts the new bundle and refuses it against the old roster.
Nine real CLI controls: 0, 2, 2, 2, 0, 2, 0, 0, 1.
[Verified receipt](quickstart-context-proposal-replay.json).

Only fictional files are created in a temporary directory. No model,
agent task, network service or execution approval is requested.
[Source workflow and practical usage](https://github.com/aevumworks/handoffcut/blob/a29ac258455c46727ddadd8f1e96253f3ad9f02e/examples/GEMINI-FLAT-MEMORY.md#propose-the-ordered-roster-without-manually-assembling-hashes).


### Twenty-fourth entry: WAV audio delivery

The reviewed source ZIP executes eight actual dependency-free PCM WAV
acceptance checks: one correct delivery, four mismatches and three
unavailable/invalid controls. In the repeated-mono case, each source sample
appears exactly twice at the same rate. A same-length sample change,
wrong sample rate and unexpected stereo are also rejected. Missing,
truncated and wrong-reference-pin inputs are refused.
[Verified receipt](quickstart-wav-delivery-replay.json).

The source ZIP was independently downloaded and checked on December 30, 2026
(Beijing). No audio files outside the temporary diagnostic trial, packages,
FFmpeg or remote service are needed. [Source trial and native MoviePy
experiments](https://github.com/aevumworks/cadencewitness/blob/fd27f271ed94c49c5f24dad707e8e343dfb4ed21/AUDIO-CHANNEL-REPLAY.md#a-mono-array-can-have-twice-the-intended-sample-count).


### Twenty-fifth entry: normalized search spans

Five actual CLI controls on an independently downloaded and hash-pinned ByteBoundary source ZIP distinguish separable original byte spans from whole-text normalization hits. The partial ligature and reordered combining mark each produce a normalized hit that cannot be mapped to a complete separable source span. The composed/decomposed whole match succeeds, an isolated scalar that disappears under NFC yields zero hits, and a wrong source digest is refused. Four valid reports and one unavailable control; input bytes unchanged. [Verified receipt](quickstart-normalization-span-replay.json). No packages, editor mutation, model/API, or private files are needed. This is an original synthetic research diagnostic, not edit authorization. [Full source research](https://github.com/aevumworks/byteboundary/blob/f38f149872a9c1303b70e572eca8e4b6e842ed69/README.md#a-normalized-search-result-is-not-automatically-an-editable-original-span).


### Twenty-sixth entry: exact JSON scalar arrays

A fixed DigitWitness source ZIP runs its actual read-only receipt CLI
against six original synthetic controls. Exact and equivalent numeric
spellings match; rounded integer and underflow, boolean-to-number,
and a missing array are identified; an incorrect source digest is
refused. All inputs remain unchanged. Only the Python standard library
is required; no Node, provider, API or tool call. The separate
[native Node study](https://github.com/aevumworks/digitwitness/blob/e93481ec21228fc415d332f03dd144b4f6ca141e/JSON-ENUM-RECEIPT.md)
observes six changed entries of sixteen; the ZIP trial is a separate
data-only check. [Verified receipt](quickstart-json-enum-replay.json).


### Twenty-seventh entry: independent context domains

A fixed HandoffCut source ZIP executes the actual ceiling CLI on 64 and
4,096 invented review trials. With no evidence field, the exact optima
are 32 and 2,048; with the field, 64 and 4,096. A genuinely connected
domain beyond the explicit 16-trial component limit is refused.
Five verdicts (1, 0, 1, 0, 2), and each returned policy is checked
against the original trial labels. This is a finite deterministic
ceiling, not AI accuracy or an executed review action.
Python 3.10+ with local Node.js 20+; no package installation or account.
[Verified receipt](quickstart-joint-components-replay.json).

### Twenty-eighth entry: percentage-error ranking

The independent source ZIP trial replays 111 captured actual held-out
predictions per model and six verdicts without sklearn or model fitting.
The nonzero MAPE winner is kNN, WAPE winner Ridge, reordered IDs
remain equivalent, missing rows and wrong approval pin are unavailable.
[Verified receipt](quickstart-percentage-error-replay.json).

### Twenty-ninth entry: null-key grouped join

Ten dependency-free verdicts on actual captured native pandas 2.2.3 and
3.1.2 outputs. Join wrongly transfers 99 from the null-key row to the
unknown-key row; explicit merge control passes. Missing row, reorder
and incorrect approval pin are tested independently.
[Verified receipt](quickstart-group-join-replay.json).

### Thirtieth entry: literal replacement

Eighteen dependency-free CLI verdicts across two pinned actual pandas
captures. Zero insensitive replacement and escaped newline each change nine
rows; sensitive controls agree. A native backreference error is unavailable,
not a fabricated receiver output. Reorder, missing row and wrong approval pin
are independently tested. No pandas rerun, private data or network required.
[Verified receipt](quickstart-literal-replace-replay.json).

### Thirty-first entry: prediction unit invariance

Eighteen dependency-free CLI verdicts from two pinned actual scikit-learn
fit captures. The newer default fit changes effective rank and three
held-out predictions for each scaled axis, while explicit original units
and low-tolerance controls match the synthetic ground truth. Reordered,
missing, rank-only and wrong-pin controls preserve distinct outcomes.
No sklearn, NumPy or model fitting in the replay.
[Verified receipt](quickstart-unit-invariance-replay.json).

### Thirty-second entry: stacked histogram geometry

All 80 captured native chart geometries are compared against independent
bin counts and 18 selected CLI verdicts. Both Matplotlib versions show
264 wrong patches despite equal returned counts. The zero-baseline
controls match, missing and duplicate patches are rejected, and the
wrong approval pin is unavailable. No plotting or dependencies needed.
[Verified receipt](quickstart-stacked-histogram-replay.json).

### Thirty-third entry: staged PCM handoff

Ten actual local PCM delivery controls using independent approved prior/new
WAV samples and the existing independent receipt CLI. A synthetic direct
write fails prior-file acceptance; staged complete delivery matches the new
reference. Cancellation, invalid frame extent, missing terminal, close and
replacement failures preserve the prior file, while absent output stays
absent. Receipt exit 0 for a preserved prior file is not producer success.
No provider SDK, credentials, external source or plotting dependencies.
[Verified receipt](quickstart-staged-pcm-replay.json).

### Thirty-fourth entry: join CSV source identity

Nine actual dependency-free file CLI verdicts from the exact reviewed source ZIP. Both source CSV byte digests are approved independently; the trial preserves literal keys, including leading zero, newline, comma, null versus empty and duplicate matching right row IDs. Reordered valid rows pass; an equal-count wrong pair, a missing duplicate, an empty-string conflation and a numeric conversion are detected. Invalid source pin and ambiguous header remain unavailable, not successful checks. Every input remains unchanged. No pandas, model, credentials or network use in the local trial. [Verified receipt](quickstart-csv-left-join-replay.json). The separate [native pandas CSV exports](https://github.com/aevumworks/digitwitness/blob/118fae1d5dd799b2105462ea994d87df1565dce8/NULL-LEFT-JOIN-RECEIPT.md#apply-directly-to-two-source-csvs-and-a-delivered-join-csv) are documented in the source repo.

### Thirty-fifth entry: combined chart artist identity

Twenty offline CLI verdicts from two fixed native Matplotlib captures, each independently checking flow color bounds, stacked-area missing support and pie label alignment. Four matched controls, ten detected discrepancies including isolated chart errors and missing ID, six unavailable cases for wrong pin, duplicate and wrong kind. No Matplotlib installation, drawing or API call; captured evidence stays byte-identical. [Verified receipt](quickstart-visual-chart-replay.json). [Native study and file adapter](https://github.com/aevumworks/digitwitness/blob/d1e99bc132f35d9448f1cab343f12c5fb67a2e9a/VISUAL-CHART-REVIEW.md).


### Thirty-sixth entry: parameter sweep index identity

Eight dependency-free CLI file verdicts with fixed actual scikit-learn 1.8.0
and 1.9.1 captures. The seven-point sweep has correct iteration and size but
nine wrong negative-index outcomes out of 16 queries per version. The
independent enumerated and reordered ledgers pass; missing and extra IDs
differ, while duplicate IDs and stale approved plan are unavailable. No model
training or scikit-learn installation during replay.
[Verified receipt](quickstart-parameter-grid-replay.json).
[Native study and file adapter](https://github.com/aevumworks/ranklineage/blob/5486776ed8a55967079241fc56079c2d4581fe35/PARAMETER-GRID-RECEIPT.md).


### Thirty-seventh entry: editable Word controls in batch delivery

Three actual dependency-free CLI batches exercise 15 per-file verdicts
from two independently approved synthetic document templates. The exact
batch passes; the second detects lost editable controls despite identical
visible text, a wrong template, a missing file and an empty file. Duplicate
control IDs make the third batch unavailable rather than a successful
review. Inputs remain unchanged; no Office, native producer or rendering
is invoked. [Verified receipt](quickstart-docx-control-batch-replay.json).
The separate [native merge and file study](https://github.com/aevumworks/batchreceipt/blob/7b5e81f06f6cba4de9abcb1a3003e3076ba66fb6/examples/DOCX-CONTENT-CONTROL-RECEIPT.md)
demonstrates the selected control loss on two python-docx versions.


### Thirty-eighth entry: exact tokenizer output IDs

Seven actual no-install CLI controls distinguish unchanged query/ID
records, changed IDs, altered query text, reordered and omitted queries,
duplicate query identities and a wrong approval pin. The source archive and independent
expected outcomes are fixed; neither native tokenizers nor a model is
executed in this trial. [Verified receipt](quickstart-token-id-replay.json).
[Native configuration round-trip study](https://github.com/aevumworks/byteboundary/blob/5201a5c0f510997fb176c6fa12dd60439a886d9b/TOKENIZER-ADDED-IDENTITY.md).


### Thirty-ninth entry: exact full least-squares endpoint

Eight dependency-free actual CLI file controls distinguish accepted
endpoints (including fractional coefficients), a false pass by residual
orthogonality alone, missing/reordered rows, duplicate identities, wrong
source pin, and rank deficiency. The exact engine uses small binary64
rational designs; all inputs remain unchanged. No NumPy, producer model
or training execution in this trial. [Verified receipt](quickstart-exact-endpoint-replay.json).
[Native and exact-rational study](https://github.com/aevumworks/ranklineage/blob/88d5071947c203d49f72884125a6bbe1d2ee5312/LARS-ENDPOINT-RECEIPT.md).


### Fortieth entry: ordinary duration JSON unit acceptance

Twenty-four no-install receiver controls retain actual numeric lexemes
from Pydantic 2.13.4 and 2.14.4. Two-hour milliseconds become 7.2
rather than 7200000 on the subclass route. Exact builtin results pass;
each subclass millisecond batch reports eleven different rows, while
missing/reordered rows differ and duplicate IDs or the wrong approval
pin are unavailable. The trial performs no native serialization and
does not modify source files.
[Verified receipt](quickstart-duration-unit-replay.json).
[Native study and receiver CLI](https://github.com/aevumworks/digitwitness/blob/66eada9c99e4501965db853febb9de3cc0521b5b/DURATION-UNIT-RECEIPT.md).


## Forty-first entry: personal archive acceptance

A photo can keep its original bytes while a same-named sidecar belongs
to another folder; an archived HTML page can retain its headings but
send a link to the wrong target. A photo's decoded pixels can stay identical
while its original timezone or fractional timestamp changes. One trial verifies
all three distinct delivery boundaries without Pillow, Pandoc, an account,
or a photo server.

Download [this fixed BatchReceipt source ZIP](https://github.com/aevumworks/batchreceipt/archive/041fc8fffbc3eb1cdb802b9bfe11460249a3c624.zip)
and run from this profile repository:

```sh
python -S -B verify_trial.py batchreceipt-personal-archive path/to/download.zip
```

Archive SHA-256: `a21b1c1f026016f2020030947d33b1f46c295597a3e4dc5d980eadccb075f4cd`.
The exact reviewed source is `041fc8fffbc3eb1cdb802b9bfe11460249a3c624`.
Two independently downloaded ZIPs matched. Only exact matching bytes
are executed, in a temporary folder; this is not a security sandbox.

Three actual CLI photo-pair cases use two tiny real synthetic JPEGs
with the same basename in different folders: intact, exchanged XMP
sidecars (photo bytes still match), missing sidecar. The same trial
then independently replays twelve actual captured Pandoc HTML
outputs (fragment prefix mismatch, duplicate IDs, wrong target,
missing link, Unicode controls and wrong pin). The current replay
does not run native encoders or Pandoc. Original included input
fixtures remain unchanged. Three actual stored PNGs also replay the
capture-time receiver: exact, missing offset/fraction, and changed offset
(13 hours). All three use the no-site-packages container reader.

Look for `status: "match"`. This means all eighteen expected
verdicts match, including deliberate failures. It does not imply
actual photo server behavior, dynamic HTML or browser navigation,
full production validation, or external adoption. For your own files
see [photo/XMP pair receiver](https://github.com/aevumworks/batchreceipt/blob/041fc8fffbc3eb1cdb802b9bfe11460249a3c624/examples/PHOTO-XMP-PAIR-RECEIPT.md)
[photo time receiver](https://github.com/aevumworks/batchreceipt/blob/041fc8fffbc3eb1cdb802b9bfe11460249a3c624/examples/PHOTO-CAPTURE-TIME-RECEIPT.md),
and [HTML fragment receiver](https://github.com/aevumworks/batchreceipt/blob/041fc8fffbc3eb1cdb802b9bfe11460249a3c624/examples/HTML-FRAGMENT-RECEIPT.md).

The earlier two-boundary trial remains reproducible at [profile commit 3c92c91](https://github.com/aevumworks/aevumworks/tree/3c92c9171c147a9b51b289448fe94c02fff5e7d9).


## Forty-second entry: research delivery gate

One source ZIP combines independently approved notebook dependency/output
evidence, distinct resampling-block receipts and byte delivery. No
installation, account, model or automatic network access is required.

Download the [fixed source ZIP](https://github.com/aevumworks/packreceipt/archive/9ef762962c16e89213542ad174ebaae9c31280e3.zip)
and run from this profile repository:

```sh
python -S -B verify_trial.py packreceipt-research-delivery packreceipt.zip
```

Archive SHA-256: `38d339bb1d26922239e15d1a144092c40d7baf2ea27517291effcfbeebb836ad`.
The pinned source includes the original MIT companion snapshots with
their license notices. Twelve actual subprocess verdicts: one correct
bundle, nine mismatched/missing-evidence cases and two invalid pins.
Three wrong bundles are intentionally frozen after the mistake:
their byte manifests match but independent acceptance refuses them.
This is synthetic evidence, not a proof of reproducibility of arbitrary
notebooks or statistical independence. Read [the tool guide](https://github.com/aevumworks/PackReceipt/blob/9ef762962c16e89213542ad174ebaae9c31280e3/examples/RESEARCH-DELIVERY-GATE.md).
[Recorded independent result](quickstart-research-delivery-replay.json).


## Model input acceptance before loading · 模型上机前验收

Download the [fixed source ZIP](https://github.com/aevumworks/packreceipt/archive/7547a5b348fd33302f808d5679a7af8ab4b0521f.zip) and run:

```sh
python -S -B verify_trial.py packreceipt-model-input packreceipt.zip
```

Nine no-install combinations of invented shard/header and runtime
metadata plus a wrong-plan-pin control, without any GPU use,
model download, model inference, package import or environment
mutation. The independent approval binds the index and runtime
roster together; only the combination of two matching inputs
passes. The verifier identifies mismatches and unavailable evidence
without fabricating readiness. [Verified receipt](quickstart-model-input-replay.json)
and [guide](https://github.com/aevumworks/packreceipt/blob/7547a5b348fd33302f808d5679a7af8ab4b0521f/examples/MODEL-INPUT-REVIEW.md).
This does not verify actual weight bytes, GPU compatibility or launch
authorization. The separate native study used synthetic real
Safetensors files and disposable uv environments; this short trial
needs only Python.
