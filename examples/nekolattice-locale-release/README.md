# NekoLattice v0.2.1: retained locale behavior

Release [v0.2.1](https://github.com/Hisakazu333/NekoLattice/releases/tag/v0.2.1),
the December 31, 2026 tag, descends from both merged PRs.
[Compare #298](https://github.com/Hisakazu333/NekoLattice/compare/1f3a731073565ac202bcc85a6f20bdb18a5919d7...v0.2.1)
and [compare #299](https://github.com/Hisakazu333/NekoLattice/compare/9a1c2ec8c4b9cb7f50142b6033e265faa1c03c1f...v0.2.1).
Both comparisons show zero commits behind.

The original #298 component was later removed. This is merge ancestry,
not evidence that its old UI was shipped unchanged.
The tagged locale helper retains #299's behavior. The following replay
executes only the three pinned helper functions and their local constants,
after stripping TypeScript annotations. No package or model API is used.

```sh
curl -fsSL https://raw.githubusercontent.com/Hisakazu333/NekoLattice/56badf44281bd3a097994736a019ae601410defb/apps/desktop/src/i18n/index.ts -o index.ts
node check.cjs index.ts
```

Node 24.24.0, January 2, 2027: 32 combinations (eight mock preference
rosters × readable/blocked storage × writable/blocked storage) pass.
The source SHA must match before any execution. Among the tests:
supported saved preference wins, unsupported first preference can fall
through to zh-HK despite a storage-read failure, unsupported nonempty
preference falls back to English, empty preference to Simplified
Chinese, and the page language is updated before persistence.

This is V8 execution of tagged source with mocked browser/storage.
It is not an installer, desktop runtime, browser UI or comprehensive
localization test.
