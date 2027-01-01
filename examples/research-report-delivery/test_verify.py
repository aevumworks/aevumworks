import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from verify import check

HERE=Path(__file__).resolve().parent
PIN="1042512130db5eb70ac18145af086551b6750d0b648dd6a0554dd2a57ec8a5cf"

def read(name):
    return json.loads((HERE/name).read_bytes())

class ReportTests(unittest.TestCase):
    def test_sources(self):
        for name,meta in read("sources.json").items():
            self.assertEqual(hashlib.sha256((HERE/name).read_bytes()).hexdigest(),meta["sha256"])
        self.assertEqual(hashlib.sha256((HERE/"approved.json").read_bytes()).hexdigest(),PIN)

    def test_complete(self):
        p=read("approved.json")
        good=check(p,read("accepted.json"))
        bad=check(p,read("native.json"))
        self.assertTrue(good["matched"])
        self.assertFalse(bad["matched"])
        self.assertEqual(sum(g["accepted"] for g in good["groups"].values()),53)
        self.assertEqual(sum(g["accepted"] for g in bad["groups"].values()),0)

    def test_independent_group(self):
        p=read("approved.json")
        for key in ("dates","extrema","intervals"):
            good=read("accepted.json")
            good[key]=read("native.json")[key]
            self.assertEqual([k for k,v in check(p,good)["groups"].items() if v["mismatch_ids"]],[key])

    def test_cli(self):
        for name,code in (("accepted.json",0),("native.json",1)):
            r=subprocess.run([sys.executable,"-S",str(HERE/"verify.py"),str(HERE/"approved.json"),
                str(HERE/name),"--plan-sha256",PIN],capture_output=True,text=True)
            self.assertEqual(r.returncode,code,r.stderr)
        r=subprocess.run([sys.executable,"-S",str(HERE/"verify.py"),str(HERE/"approved.json"),
                str(HERE/"accepted.json"),"--plan-sha256","0"*64],capture_output=True)
        self.assertEqual(r.returncode,2)

if __name__=="__main__":
    unittest.main()
