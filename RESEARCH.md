# Reproducible tools · 可复现工具

Start from a symptom, not a project name. **No API key or package install**
is needed for these first runs. Use Git or download the repository ZIP,
then run the command from the extracted repository root. On Windows, use `py -3` if your
Python launcher is named differently. The first runs
were checked on **Python 3.12 / Node.js 24** on Linux. The commands below use
no Bash-only syntax; see individual repos for platform-specific limits.

**只想先试一个？** 没有终端，打开 [HandoffCut 的 30 秒互动示例](https://aevumworks.github.io/handoffcut/#receipts)。
要排查文本乱码，先试 ByteBoundary；要判断平均帧率是否掩盖了超限，先试 CadenceWitness。
下面每个命令都从仓库根目录执行。需要自己的输入时，看对应仓库的输入格式和限制。

| If this is the symptom… | Start here | What you should see |
| --- | --- | --- |
| Chinese or emoji text changes when split / 分块后乱码 | [ByteBoundary](https://github.com/aevumworks/byteboundary) · `python3 -B calibration.py` | In `utf8_valid`, independent decoding changes 30/37 cases; the correctly finalized stream changes 0/37. Use `byteboundary.py --file` to replace the sample with your own short local file; output can contain its text. |
| The average frame rate looks fine, but gaps seem short / 平均帧率掩盖了短间隔 | [CadenceWitness](https://github.com/aevumworks/cadencewitness) · `python3 -B demo.py` | Same average and gap histogram; one sequence is ambiguous, the other proves a minimum-gap violation. Your own trace needs a sourced timestamp error bound. |
| A localized value is one digit wrong / 本地化时数字变了 | [DigitWitness](https://github.com/aevumworks/digitwitness) · `node probes.mjs` | The large integer example points to `input_coercion`, even when display and accessible name show the same wrong value. It compares observations you provide, not a live browser scraper. |
| A handoff looks delivered, but the receipt may be misleading / 显示交付不等于真的交付 | [HandoffCut](https://github.com/aevumworks/handoffcut) · [open the demo](https://aevumworks.github.io/handoffcut/#receipts) or `node examples/receipt-replay.mjs` | Latest receipt alone separates 3/4 synthetic cases; retained history separates 4/4. Not a field reliability estimate. |
| A benchmark winner changed / 榜单突然换了冠军 | [RankLineage](https://github.com/aevumworks/ranklineage) · `python3 -B rankdiff.py examples/old.csv examples/new.csv` | In the offline example, B wins under the old rule, A under the new rule, and C wins only after joining the roster. The PlayBench and ClickBench replays use pinned existing results, not new runs. |
| An SVG hole disappears after rounding / SVG 压缩后孔洞消失 | [PathFidelity](https://github.com/aevumworks/pathfidelity) · `python3 -B witness.py` | Two 46-byte paths have equal maximum and RMS displacement, yet one result closes the gap. The checker accepts closed straight-line `d` paths only, not general SVG. |
| A focused control is inside the viewport but obscured / 焦点在屏幕内却被挡住 | [FocusReach](https://github.com/aevumworks/focusreach) · `python3 -B replay_w3c.py` | The same link goes from zero uncovered area to full uncovered area in the stored real keyboard replay. Your input needs known clipping and opaque cover rectangles; not an accessibility certification. |
| Two same-name references or late suggestions attach to the wrong item / 同名引用串了 | [BindingRace](https://github.com/aevumworks/bindingrace) · `node replay.mjs` | The per-occurrence ID method gets 8/8 complete cases right; selection-order FIFO gets 4/8. This is an offline replay library, not a browser extension. |
| A note starts quietly even though total RMS matches / 整段同响度但起音不一样 | [OnsetWitness](https://github.com/aevumworks/onsetwitness) · `python3 -B calibration.py` | Equal samples in a different order yield a 64× power difference over the first 20 ms. The WAV tool uses explicit offsets and thresholds, not a listening-quality test. |
| A changed source file never makes it into the app / 源码改了但发布页面没变 | [CueTax](https://github.com/aevumworks/cuetax) · `node quickstart.mjs` | First produces `STALE_BUNDLE`, then passes after rebuilding the same fixture. This is an experiment kit calibrated for its two tasks, not general evidence that shorter prompts are better. |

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
