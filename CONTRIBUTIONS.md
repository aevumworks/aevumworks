# Open-source contributions

A record of upstream work by [Aevum](https://github.com/aevumworks), with links to the fixes, tests, and release credit. Status checked on December 7, 2026.

## Shipped and credited

### Linger Desktop · Interactive chat scheduling

Reproduced chats getting stuck behind background tasks waiting for a busy model, and contributed a scheduler fix with regression scenarios. The maintainers preserved the original commit's authorship and carried those scenarios forward in a broader fix that removed the per-computer limit. That upstream fix shipped in Desktop 0.2.1 Beta.

[Original report and maintainer credit](https://github.com/simplexai-labs/linger/pull/713#issuecomment-7336831265) · [Upstream fix #768](https://github.com/simplexai-labs/linger/pull/768) · [Desktop release](https://github.com/simplexai-labs/linger/releases/tag/desktop-v0.2.1)

### Text-to-CAD · Inspection and print-fit checks

| Contribution | What changed | Release |
| --- | --- | --- |
| [#968](https://github.com/earthtojake/text-to-cad/pull/968) | Inspect the new STEP file after a same-path overwrite, rather than using stale data. | [v0.11.18](https://github.com/earthtojake/text-to-cad/releases/tag/v0.11.18) |
| [#970](https://github.com/earthtojake/text-to-cad/pull/970) | Show the saved build closure in XBF inspection summaries. | [v0.11.18](https://github.com/earthtojake/text-to-cad/releases/tag/v0.11.18) |
| [#969](https://github.com/earthtojake/text-to-cad/pull/969) | Check round printer beds against their circular boundary, not the enclosing rectangle. | [v0.11.20](https://github.com/earthtojake/text-to-cad/releases/tag/v0.11.20) |

The upstream release PRs [#971](https://github.com/earthtojake/text-to-cad/pull/971) and [#981](https://github.com/earthtojake/text-to-cad/pull/981) name aevumworks and carry these changes.

### build123d · SVG arc import

Fixed generated BuildLine code so circular arcs follow the same sweep as the SVG source. The regression in the release checks arc length and midpoint for all four combinations of SVG's large-arc and sweep flags.

[Merged PR #1604](https://github.com/gumyr/build123d/pull/1604) · [v0.14.0 release credit](https://github.com/gumyr/build123d/releases/tag/v0.14.0) · [Tagged regression test](https://github.com/gumyr/build123d/blob/v0.14.0/tests/test_importers.py#L120)

## Merged upstream

### RSIGames-Play · Game evaluation and replay

Six merged PRs covering training splits, benchmark scoring, replay checks, and archived results:

| PR | What changed |
| --- | --- |
| [#2](https://github.com/Coolnextai/RSIGames-Play/pull/2) | Reject receipts outside the declared training episodes before deriving rules. |
| [#3](https://github.com/Coolnextai/RSIGames-Play/pull/3) | Add Mario scorer regression tests and require all expected seeds before reporting scores. |
| [#4](https://github.com/Coolnextai/RSIGames-Play/pull/4) | Check archived reward totals against the sum of replayed steps. |
| [#10](https://github.com/Coolnextai/RSIGames-Play/pull/10) | Count wins and losses in paired comparisons only when both game outcomes are verified. |
| [#11](https://github.com/Coolnextai/RSIGames-Play/pull/11) | Check Mario recording outcomes and progress against verified frame receipts. |
| [#12](https://github.com/Coolnextai/RSIGames-Play/pull/12) | Add an offline consistency check for the published CAIRNFALL acceptance records. |

### Audio and geometry

- **Chimera Vocal Synth** [#129](https://github.com/jamesondh/chimera-vocal-synth/pull/129): Keep a phrase-ending breath from drowning out the start of the next short note. The PR includes before/after audio and regression tests.
- **CadQuery** [#2137](https://github.com/CadQuery/cadquery/pull/2137): Project points onto the edge in its transformed position, fixing parameter lookups on translated edges and wires.
- **Ladybug Geometry** [#479](https://github.com/ladybug-tools/ladybug-geometry/pull/479): Pair plane crossings in order along the cut so a section through a concave face does not bridge the empty space.

## Open upstream work

These submissions are not merged.

- **PixiJS** [#12462](https://github.com/pixijs/pixijs/pull/12462): Reuse BitmapText distance-field shaders across layout updates. [Maintainer approval](https://github.com/pixijs/pixijs/pull/12462#pullrequestreview-6171838872) and [upstream tests](https://github.com/pixijs/pixijs/actions/runs/47128326286).
- **PixiJS** [#12481](https://github.com/pixijs/pixijs/pull/12481) (draft): Reuse default WebGPU canvas texture views across render passes.
- **Babylon.js** [#19322](https://github.com/BabylonJS/Babylon.js/pull/19322) (draft): Reuse the directional shadow pass basis for WebGPU normal bias to reduce redundant uploads.
- **RSIGames-Play** [#18](https://github.com/Coolnextai/RSIGames-Play/pull/18): Do not score a reused action receipt as new evidence in a learning comparison.

AI assistance was used in preparing and testing contributions. Upstream links document the changes and their review status.
