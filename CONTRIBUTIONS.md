# Open-source contributions

A record of upstream work by [Aevum](https://github.com/aevumworks), with links to the fixes, tests, and release credit. Release-credit examples were last reviewed December 25, 2026. Selected upstream PR and issue statuses checked December 30, 2026.

## Newly reported (not merged)

- **OpenAI MLE-Bench [#185](https://github.com/openai/mle-bench/issues/185)** — the shared binary RLE decoder accepted incomplete and out-of-bounds runs. On the actual pinned main checkout, 10 of 15 focused tests failed before the two proposed structural guards; all 15 passed afterward. The source-pinned [independent replay](https://github.com/aevumworks/ranklineage/blob/31311b0b0eafeaa3f664e860b65632355640d257/SALT-RLE-REPLAY.md) passed six hosted CI jobs. Still open as of December 30, 2026; no upstream merge claimed.

## Shipped and credited

### PixiJS · BitmapText shader lifetime

Reused the first distance-field shader during text layout updates rather than reallocating it on every change. The regression checks that sampler listeners remain stable across repeated updates and verifies cleanup. The change merged and was credited in the official release.

[Merged PR #12462](https://github.com/pixijs/pixijs/pull/12462) · [v8.24.0 contributor credit](https://github.com/pixijs/pixijs/releases/tag/v8.24.0)

### Chimera Vocal Synth · Singing-note articulation

Kept a phrase-ending breath from masking the onset of the next short note. The PR includes before/after audio and regression tests; the upstream release commit explicitly lists the fix.

[Merged PR #129](https://github.com/jamesondh/chimera-vocal-synth/pull/129) · [Plugin 0.2.2](https://github.com/jamesondh/chimera-vocal-synth/releases/tag/plugin-v0.2.2) · [Release commit](https://github.com/jamesondh/chimera-vocal-synth/commit/25520b8297c2ca141cd71d81b859dc13566856cf)

### OpenType.js · SVG path serialization

Fixed an export bug where a near-zero negative coordinate lost its minus sign when rounded and joined the previous number. Added a regression that checks both the serialized path and the coordinates read back from it.

[Merged PR #886](https://github.com/opentypejs/opentype.js/pull/886) · [2.0.2 release and first-time contributor credit](https://github.com/opentypejs/opentype.js/releases/tag/2.0.2) · [npm package](https://www.npmjs.com/package/opentype.js?activeTab=readme)

### Linger Desktop · Windows startup and quick-start docs

Added a build-time check that catches a missing Electron startup file in the Windows portable ZIP. Clarified which shells ship with Windows Desktop and the difference between closing the window and quitting from the tray. Both contributions are included in Desktop 0.2.4 Beta.

[Startup check #1328](https://github.com/simplexai-labs/linger/pull/1328) · [Windows docs #1321](https://github.com/simplexai-labs/linger/pull/1321) · [Desktop 0.2.4 Beta](https://github.com/simplexai-labs/linger/releases/tag/desktop-v0.2.4)

### Linger Desktop · Interactive chat scheduling

Reproduced chats getting stuck behind background tasks waiting for a busy model, and contributed a scheduler fix with regression scenarios. The maintainers preserved the original commit's authorship and carried those scenarios forward in a broader fix that removed the per-computer limit. That upstream fix shipped in Desktop 0.2.1 Beta.

[Original report and maintainer credit](https://github.com/simplexai-labs/linger/pull/713#issuecomment-7336831265) · [Upstream fix #768](https://github.com/simplexai-labs/linger/pull/768) · [Desktop release](https://github.com/simplexai-labs/linger/releases/tag/desktop-v0.2.1)

### Text-to-CAD · Inspection and print-fit checks

| Contribution | What changed | Release |
| --- | --- | --- |
| [#968](https://github.com/earthtojake/text-to-cad/pull/968) | Inspect the new STEP file after a same-path overwrite, rather than using stale data. | [v0.11.18](https://github.com/earthtojake/text-to-cad/releases/tag/v0.11.18) |
| [#970](https://github.com/earthtojake/text-to-cad/pull/970) | Show the saved build closure in XBF inspection summaries. | [v0.11.18](https://github.com/earthtojake/text-to-cad/releases/tag/v0.11.18) |
| [#969](https://github.com/earthtojake/text-to-cad/pull/969) | Check round printer beds against their circular boundary, not the enclosing rectangle. | [v0.11.20](https://github.com/earthtojake/text-to-cad/releases/tag/v0.11.20) |

The three original PRs were closed without direct merges. The upstream release PRs [#971](https://github.com/earthtojake/text-to-cad/pull/971) and [#981](https://github.com/earthtojake/text-to-cad/pull/981) name aevumworks and carry these changes.

### build123d · SVG arc import

Fixed generated BuildLine code so circular arcs follow the same sweep as the SVG source. The regression in the release checks arc length and midpoint for all four combinations of SVG's large-arc and sweep flags.

[Merged PR #1604](https://github.com/build123d/build123d/pull/1604) · [v0.14.0 release credit](https://github.com/build123d/build123d/releases/tag/v0.14.0) · [Tagged regression test](https://github.com/build123d/build123d/blob/v0.14.0/tests/test_importers.py#L120)

## Merged upstream

### Linger · Voice input reliability

Two independent fixes merged upstream on December 30, 2026:

| PR | Verified contribution | Upstream merge |
| --- | --- | --- |
| [#2065](https://github.com/simplexai-labs/linger/pull/2065) | Keep the macOS microphone check and request handler consistent for unknown permission status. Retain the existing prompt for not-determined status; do not add permission grants. | [bb6247b](https://github.com/simplexai-labs/linger/commit/bb6247b036609f04e09d24242731e329de4ca124) |
| [#2066](https://github.com/simplexai-labs/linger/pull/2066) | Bound microphone enumeration and preserve the existing device binding when a background refresh times out or fails. | [9999297](https://github.com/simplexai-labs/linger/commit/9999297d0380eea261565d90dea322b9e3b2c1cd) |

Both changes received upstream review and passed CI. [Desktop 0.2.10 Beta](https://github.com/simplexai-labs/linger/releases/tag/desktop-v0.2.10), published December 30, 2026, includes both merges in its release tag. The tagged Web microphone files match the #2066 merge byte for byte; the tagged desktop microphone code retains the #2065 change, with only unrelated additions to that file. The official release notes also identify the macOS microphone permission status fix.

The published Web update archive matches the official manifest SHA-256
`de26b971f64a127df0edcd45a5257bb48fa202d7646a0f968ca300aac998a0e7`.
Its compiled microphone module contains the bounded enumeration wait and timeout cleanup.
The macOS Apple-silicon app archive also matches the official manifest SHA-256
`b9069eb430f27c0350aa566e06320f322041f60c7bc4ceaf085ef9c8e921992c` (380,536,602 bytes).
Its Info.plist reports 0.2.10, and its packaged Electron main JavaScript contains the #2065 status-consistency change. This is read-only artifact inspection, not execution on macOS, code-signature verification, or a physical microphone test. Neither change implements multi-agent voice streaming.

### RSIGames-Play · Game evaluation and replay

Selected merged PRs covering training splits, benchmark scoring, replay checks, and local model settings:

| PR | What changed |
| --- | --- |
| [#2](https://github.com/Coolnextai/RSIGames-Play/pull/2) | Reject receipts outside the declared training episodes before deriving rules. |
| [#3](https://github.com/Coolnextai/RSIGames-Play/pull/3) | Add Mario scorer regression tests and require all expected seeds before reporting scores. |
| [#4](https://github.com/Coolnextai/RSIGames-Play/pull/4) | Check archived reward totals against the sum of replayed steps. |
| [#10](https://github.com/Coolnextai/RSIGames-Play/pull/10) | Count wins and losses in paired comparisons only when both game outcomes are verified. |
| [#11](https://github.com/Coolnextai/RSIGames-Play/pull/11) | Check Mario recording outcomes and progress against verified frame receipts. |
| [#12](https://github.com/Coolnextai/RSIGames-Play/pull/12) | Add an offline consistency check for the published CAIRNFALL acceptance records. |
| [#17](https://github.com/Coolnextai/RSIGames-Play/pull/17) | Make the local model context and request timeout configurable. |
| [#18](https://github.com/Coolnextai/RSIGames-Play/pull/18) | Require fresh completion evidence in learning comparisons. |
| [#24](https://github.com/Coolnextai/RSIGames-Play/pull/24) | Recover when observation waits cannot proceed in a stationary scene. |
| [#33](https://github.com/Coolnextai/RSIGames-Play/pull/33) | Keep the documented local test commands copyable across shells. |
| [#34](https://github.com/Coolnextai/RSIGames-Play/pull/34) | Preserve literal Unicode line separators inside stream scorer JSONL messages. |
| [#36](https://github.com/Coolnextai/RSIGames-Play/pull/36) | Keep startup time out of the idle-share denominator, matching its numerator. |

The maintainer merged and acknowledged all three on December 23. On December 25, an independent replay at upstream commit `4f9f78eb2dea85fbed13e895841d8392124c0e41` passed the eight stream-evaluation tests, including the 26-second local scripted-model scenario, the LF/CRLF Unicode checks and the startup/respawn denominator checks. No external model API was called.

### NekoLattice · Desktop localization

[NekoLattice #298](https://github.com/Hisakazu333/NekoLattice/pull/298) translated the offline workspace hint; [#299](https://github.com/Hisakazu333/NekoLattice/pull/299) preserved the language preference when local storage was unavailable. Both merged into `develop`. Both merge commits are in the ancestry of the December 31 [v0.2.1 release](https://github.com/Hisakazu333/NekoLattice/releases/tag/v0.2.1) ([#298 comparison](https://github.com/Hisakazu333/NekoLattice/compare/1f3a731073565ac202bcc85a6f20bdb18a5919d7...v0.2.1), [#299 comparison](https://github.com/Hisakazu333/NekoLattice/compare/9a1c2ec8c4b9cb7f50142b6033e265faa1c03c1f...v0.2.1)). On January 2, 2027, the [pinned locale helper replay](examples/nekolattice-locale-release/README.md) passed 32 preference/storage controls, including a secondary zh-HK preference when storage reads are blocked. The original #298 offline-banner component was removed by a later refactor; no unchanged UI, installed-app replay or complete Traditional Chinese localization is claimed.

### Python QRCode · SVG command-line output

[Merged PR #449](https://github.com/lincolnloop/python-qrcode/pull/449) makes file output honor the selected SVG drawer, as standard output already did. [Shipped and credited in 8.3.1](https://github.com/lincolnloop/python-qrcode/blob/v8.3.1/CHANGES.rst). Independent replay of the published 8.3 and 8.3.1 wheels: all six supported SVG/SVG-path drawer combinations differed between stdout and file in 8.3; all six matched exactly in 8.3.1. An unknown drawer on a supported SVG factory also failed before opening the destination in 8.3.1. Factories without drawer aliases retain the documented 8.x compatibility behavior.

### Geometry

- **CadQuery** [#2137](https://github.com/CadQuery/cadquery/pull/2137): Project points onto the edge in its transformed position, fixing parameter lookups on translated edges and wires.
- **Ladybug Geometry** [#479](https://github.com/ladybug-tools/ladybug-geometry/pull/479): Pair plane crossings in order along the cut so a section through a concave face does not bridge the empty space.

### Linger · Windows build documentation

[Merged PR #1796](https://github.com/simplexai-labs/linger/pull/1796) corrects the pgvector Windows build instructions to use the documented PGROOT configuration. This was checked against the pinned upstream Makefile, not built on a native Windows machine.

### WSM · Guest download troubleshooting

[Merged PR #11](https://github.com/HemantKArya/WSM/pull/11) documents separate diagnostic paths for App Store, browser downloads, package managers, and installers in the macOS guest. Merged December 26, 2026; the [troubleshooting section](https://github.com/HemantKArya/WSM#troubleshoot-software-downloads-in-the-guest) is present on upstream main. This is documentation adoption, not an ARM-application compatibility fix, VM runtime validation, or release claim.

## Pre-merge reuse and independent checks

These are evidence of collaboration, not merged or released contributions.

- **NumberFlow** [#205](https://github.com/barvian/number-flow/pull/205): localized non-Latin digit wheels without changing the broader bidi layout. Another contributor, Farzin-Firoozi, explicitly incorporated this patch as the first commit of [RTL support #208](https://github.com/barvian/number-flow/pull/208), explaining why it is needed. The [original commit](https://github.com/barvian/number-flow/commit/5901c1109bc1e8e2a20119092d9ff84cba68f504) and the [carried commit](https://github.com/barvian/number-flow/commit/f24567842a75eaa87cf6fbdcee199f2445bfbc94) have identical retrieved diffs across five files; the carried commit retains aevumworks as author. Both PRs remain open as of December 25, 2026. No upstream release or end-user installation is claimed.
- **OpenAI Harmony** [#171](https://github.com/openai/harmony/pull/171): render nullable outer objects without losing the required nullable field. [TheOutlandsDev independently reported](https://github.com/openai/harmony/pull/171#issuecomment-8036442220) an offline strict TypeScript compile comparison: all three outer-null assignments failed on base and passed on the PR, while seven positive and five negative controls retained their intended outcomes. This is an independent contributor's check, not an official OpenAI review, and the PR remains open.

## Resolved reports and upstream fixes

These are authored reports and reproductions; the linked fixes were written and merged by upstream maintainers, not submitted as my own PRs.

- **OpenAI Node SDK** [#3320](https://github.com/openai/openai-node/issues/3320): reported a missing completion event in streamed tool arguments using offline synthetic SSE. Extended the reproduction to eight cases. Fixed upstream by [#3359](https://github.com/openai/openai-node/pull/3359); the follow-up local replay passed all eight cases against the fixed source.
- **OpenAI Node SDK** [#3361](https://github.com/openai/openai-node/issues/3361): demonstrated that tool-argument callbacks alone could not distinguish the same tool index across two completion choices, with eight paired offline reproductions. The maintainer's merged [#3363](https://github.com/openai/openai-node/pull/3363) adds `choice_index` to both event types and an interleaved multi-choice regression. An independent replay of the merged TypeScript module transpiled into the 7.82.1 CommonJS package passed all eight paired cases and preserved the final completions. This is a module-level runtime check, not a full upstream package build. The issue was closed as completed; package release inclusion has not yet been verified.
- **OpenAI Agents SDK** [#6807](https://github.com/openai/openai-agents-python/issues/6807): showed that the visualization instructions omit the system Graphviz executable and do not save or display a graph in a regular script. The maintainer credited the reproduction in the merged documentation fix [#6808](https://github.com/openai/openai-agents-python/pull/6808). Independent replay of the revised complete example using the published `openai-agents` 0.27.0 package, Python `graphviz` 0.21 and Graphviz 2.42.4 rendered a 776 × 396 PNG and a valid SVG containing the declared nodes. The bare script exited successfully without writing a graph; withholding `dot` from PATH reproduced `ExecutableNotFound`, leaving only the intermediate DOT source. No agent was run and no API or MCP server call was made.

### OpenAI Cookbook · Reproductions acknowledged and addressed upstream

- **Diarization** [#3480](https://github.com/openai/openai-cookbook/pull/3480): demonstrated that a valid short clip can produce no audio at normal playback speed and added a regression. The maintainer [explicitly thanked the reproduction](https://github.com/openai/openai-cookbook/pull/3480#issuecomment-8023443884) and confirmed the behavior was addressed in the merged rewrite [#3615](https://github.com/openai/openai-cookbook/pull/3615).
- **Image evaluation** [#3481](https://github.com/openai/openai-cookbook/pull/3481): reproduced invalid case selections and unnecessary reference checks before image generation. The maintainer [acknowledged the preflight checks](https://github.com/openai/openai-cookbook/pull/3481#issuecomment-8023448991) and confirmed the merged [#3583](https://github.com/openai/openai-cookbook/pull/3583) validates case identifiers and selected references before paid runs.

Both original PRs were closed without merge because upstream had addressed the behavior; the replacement code is credited to the maintainer, not to these PRs.

**Dreamshift (formerly Taskdesk)** [#1529](https://github.com/dreamshiftdev/dreamshift/pull/1529) is closed without merge. The midnight-transition behavior was addressed independently in the merged [#3672](https://github.com/dreamshiftdev/dreamshift/pull/3672). That upstream merge is not credited to my PR.

## Selected open upstream work

These submissions are not merged.

- **PixiJS** [#12481](https://github.com/pixijs/pixijs/pull/12481) (draft): Reuse default WebGPU canvas texture views across render passes.
- **Babylon.js** [#19322](https://github.com/BabylonJS/Babylon.js/pull/19322) (draft): Reuse the directional shadow pass basis for WebGPU normal bias to reduce redundant uploads.

- **Dreamshift** [#1523](https://github.com/dreamshiftdev/dreamshift/pull/1523): Preserve fallback alerts when a browser rejects a notification constructor despite granted permission. The rebased PR is ready for review, [CI passed](https://github.com/dreamshiftdev/dreamshift/actions/runs/51504414011), and it is not merged.
- **Linger** [#2067](https://github.com/simplexai-labs/linger/pull/2067): Reopen exhausted same-target memory consolidation when its actual available cap increases, while keeping retry accounting bounded. Updated after maintainer review; [CI passed](https://github.com/simplexai-labs/linger/actions/runs/52709042171). Still open on December 30, 2026.
- **RSIGames-Play** [#39](https://github.com/Coolnextai/RSIGames-Play/pull/39): Reject duplicate JSON members in benchmark inputs instead of allowing an ambiguous score to depend on member order. Still open on December 30, 2026.

## Closed without merge

- **Linger** [#1602](https://github.com/simplexai-labs/linger/pull/1602): Reject interrupted foreground Chrome connections. The scoped CI passed, but the PR was closed without merge. The retained patch is not a shipped contribution.

AI assistance was used in preparing and testing contributions. Upstream links document the changes and their review status.
