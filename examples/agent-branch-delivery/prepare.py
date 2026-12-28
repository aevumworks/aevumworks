"""Invented SDK branch deliveries; separate independent lineage observations."""
import asyncio
import json
from pathlib import Path
from agents.extensions.memory import AdvancedSQLiteSession
from importlib.metadata import version

DATA=[{"role":"user","content":"synthetic first"},{"role":"assistant","content":"synthetic answer"},
      {"role":"user","content":"synthetic target"}]
ROOT=Path("branch-demo")

def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()

async def active(session):
    return next(b["branch_id"] for b in await session.list_branches() if b["is_current"])

async def produce(name,wrong):
    s=AdvancedSQLiteSession(session_id="fictional",create_tables=True)
    try:
        await s.add_items(DATA)
        if wrong:
            await s.create_branch_from_turn(1,"other")
            await s.add_items(DATA)  # same contents, genuinely different parent
        parent=await active(s);before=await s.get_items()
        returned=await s.create_branch_from_turn(2,"child")
        child=await active(s);items=await s.get_items()
        preserved=await s.get_items(branch_id="main")
        # Artifact payload and observer are different channels: no candidate
        # delivery generates or defines its own expected proof.
        folder=ROOT/name;folder.mkdir()
        (folder/"prefix.json").write_bytes(encode(items))
        receipt={"parent_before":parent,"source_before":before,"requested_turn":2,
                 "child_after":child,"child_items":items,"source_after":preserved,
                 "returned":returned=="child"}
        (ROOT/"observations"/f"{name}.json").write_bytes(encode(receipt))
        assert preserved==DATA
    finally:s.close()

async def main():
    assert version("openai-agents")=="0.30.0"
    ROOT.mkdir();(ROOT/"reports").mkdir();(ROOT/"observations").mkdir()
    await produce("exact",False);await produce("wrong-parent",True)
    assert (ROOT/"exact/prefix.json").read_bytes()==(ROOT/"wrong-parent/prefix.json").read_bytes()

if __name__=="__main__":asyncio.run(main())
