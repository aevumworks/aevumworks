"""Invent recipient files from explicit fixture values, not from manifest."""
from pathlib import Path
root=Path("pack-demo")
root.mkdir()
(root/"reports").mkdir()
for name in ("exact","missing"):
    p=root/name;p.mkdir()
    p.joinpath("result.txt").write_bytes(b"approved fixture\n")
    if name=="exact":p.joinpath(".index").write_bytes(b"required metadata\n")
