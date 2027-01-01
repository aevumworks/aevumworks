# Find the guide that cited an upstream issue · 按上游 Issue 找实验指南

The six selected repositories contain many useful studies beyond their
root READMEs. This read-only index maps **explicit GitHub issue URLs**
in Markdown to the exact source commit, document path, SHA-256 and
title. A citation is not proof that the issue was reproduced, fixed
or accepted by its maintainer. Read the linked guide and its controls.

**No terminal needed:** [open the single-file guide finder](guide-search.html) (about 91 KB) on GitHub, choose Download raw file, then open the saved HTML in your browser. The index is embedded; no installation, network requests or account are needed. You can filter by repository, paste a full Issue URL, or search literal title/path text. Links open the exact pinned guide. Browser title search uses ordinary Unicode lowercase matching.

Run from this repository with Python 3.10+; no dependencies, account,
network, SDK or paid API:

```sh
python -S -B guide_reference_index.py --summary
python -S -B guide_reference_index.py --issue https://github.com/python-pillow/Pillow/issues/11215
python -S -B guide_reference_index.py --issue py-pdf/pypdf/issues/4770
python -S -B guide_reference_index.py --title "scene transition"
```

The pinned snapshot has six repositories, 277 Markdown documents with
explicit issue references, and 300 distinct issue URLs. The latter
number counts citations, not contributions. An issue number by itself
is not enough to distinguish repositories. Issue matching is exact;
title matching is a case-insensitive literal substring of the title
or path, not semantic search. A valid query with zero matches reports
an empty list; it does not prove no research exists. Invalid queries
or unavailable evidence return exit 2.

按完整 Issue 链接查询对应的固定源码指南；索引只代表文档明确引用，
不代表已经修复或获得维护者认可。无结果也不代表从未研究。

## Rebuild independently

The [source roster in the script](guide_reference_index.py) pins the
six commit SHAs and actual archive SHA-256 digests. Obtain the exact
public source ZIPs from each repository's
`https://codeload.github.com/aevumworks/<repo>/zip/<commit>`
and save as `<repo>.zip` in one directory. Do not execute downloaded code.
Then run:

```sh
python -S -B guide_reference_index.py --rebuild downloaded > rebuilt.json
python -S -B -m unittest test_guide_reference_index
```

Compare rebuilt bytes to [guide-references.json](guide-references.json).
The builder reads the ZIP's Markdown entries without extracting or
executing anything. Missing or changed archives refuse the build rather
than silently creating a partial index. It indexes conventional literal
GitHub issue URL syntax, not every Markdown reference style or external
citation, and does not fetch issue content or current status. The limits
are six exact pinned ZIPs, 128 MiB per archive and 512 KiB per Markdown file.
The command reads the index only after verifying its expected digest.
The existing 43 offline trial entries remain separate and unchanged.
