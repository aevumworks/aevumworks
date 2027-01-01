# Exact OCR text search (24.7 KB, offline)

[Download the ZIP](ocr-search-kit.zip) and extract it in a new folder.
Python 3 with standard SQLite support is enough; no API, model,
installation or photo upload is involved.

```sh
python -S -B ocr_box_search.py ocr-box-demo.json --query 卡 --query 卡详情
python -S -B -m unittest test_ocr_box_search
```

**中文：** 对已提取的 OCR 文本框执行本地精确搜索。示例中“卡”命中
14 个文本框，“卡详情”命中 3 个。返回原始图片 ID、文本框 ID
和首个匹配字符的位置。它不是 OCR 识别器，也不是 Immich 插件。

For your own OCR output, supply a UTF-8 JSON file consisting of
`{"boxes":[{"asset":"photo-1","box":"line-1","text":"卡详情"}]}`.
The data stays on your computer. Text is not joined across boxes;
the tool returns zero-based Unicode codepoint offsets, not byte
offsets or bounding rectangles. It does not read image pixels or
perform fuzzy matching, case folding or script conversion.
The tool accepts at most 10,000 boxes and 200,000 total characters.
An existing index is reusable within a Python process via BoxSearch.

The included corpus is invented. All 128 seeded queries over
1,000 boxes agree with a simple independent substring scan, and
the actual SQLite FTS comparison illustrates differences in
tokenizer semantics. No actual Immich server was run.

ZIP SHA-256:
`ae1e4ec246fd1ae5a24ca7cd8a6a8407645165e1f47a032db7282d47a7f3a6e1`
(24,700 bytes). All nine files are copied verbatim from
[the pinned ByteBoundary revision](https://github.com/aevumworks/byteboundary/tree/273f0255028d59f0a116263f6d642341429719a4),
including its license and measured local observations.
This small kit is separate from the 43 full-source trials.

Maintainers can reproduce the exact ZIP from the pinned source
ZIP with `python -S -B build.py source.zip new-kit.zip`.
The builder refuses to overwrite an existing destination.
