import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import verify_trial


class TrialTests(unittest.TestCase):
    def test_wrong_pin_never_executes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"wrong.zip";p.write_bytes(b"not a source snapshot")
            with patch("verify_trial.subprocess.run") as run:
                with self.assertRaises(ValueError):
                    verify_trial.trial("handoffcut",p)
                run.assert_not_called()

    def test_unsupported_archive_never_executes_even_if_pinned(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"unsafe.zip"
            buffer=io.BytesIO()
            with ZipFile(buffer,"w") as z:
                z.writestr("handoffcut-test/../not-contained","fixture")
            raw=buffer.getvalue();p.write_bytes(raw)
            fake={"commit":"test","sha256":hashlib.sha256(raw).hexdigest(),"args":[],"expect":{}}
            with patch.dict(verify_trial.CATALOG,{"handoffcut":fake}):
                with patch("verify_trial.subprocess.run") as run:
                    with self.assertRaises(ValueError):
                        verify_trial.trial("handoffcut",p)
                    run.assert_not_called()

    def test_catalog_is_explicit(self):
        self.assertEqual(set(verify_trial.CATALOG),{"handoffcut","ranklineage","packreceipt","packreceipt-ownership","digitwitness-group","batchreceipt-pptx","packreceipt-elf","digitwitness-npy","handoffcut-audio","packreceipt-import","ranklineage-judge","handoffcut-upload"})
        for entry in verify_trial.CATALOG.values():
            self.assertRegex(entry["commit"],"[a-f0-9]{40}")
            self.assertRegex(entry["sha256"],"[a-f0-9]{64}")
            self.assertTrue(entry["args"])
            self.assertTrue(entry["expect"])


    def test_judge_trial_pins_all_nine_verdicts(self):
        cases=verify_trial.CATALOG["ranklineage-judge"]["expect"]
        self.assertEqual(len(cases),9)
        self.assertIsNone(cases["lost_question"]["output"]["numeric"])
        self.assertEqual(cases["wrong_numeric_answer"]["output"]["numeric"]["fail"],1)
        self.assertEqual(cases["wrong_contract_pin"]["exit"],2)
        self.assertEqual(verify_trial.CATALOG["handoffcut-upload"]["output"],"text")
        self.assertIn("3 baseline failures",verify_trial.CATALOG["handoffcut-upload"]["expect"]["stdout"])

    def test_presentation_trial_pins_sixteen_verdicts(self):
        item=verify_trial.CATALOG["batchreceipt-pptx"]
        cases=item["expect"]["cases"]
        self.assertEqual(len(cases),16)
        self.assertEqual(cases["internal_without_link_review"]["exit"],0)
        self.assertEqual(cases["internal_required"]["exit"],1)
        self.assertEqual(cases["bad_note_reciprocal"]["exit"],2)

    def test_group_trial_pins_all_eleven_ordered_verdicts(self):
        item=verify_trial.CATALOG["digitwitness-group"]
        self.assertEqual(item["repository"],"digitwitness")
        cases=item["expect"]["cases"]
        self.assertEqual(len(cases),11)
        self.assertEqual(dict((c["case"],c["exit"]) for c in cases)["wrong_members_detected"],1)
        self.assertEqual(dict((c["case"],c["exit"]) for c in cases)["wrong_members_aggregate_passes"],0)

    def test_import_trial_pins_exact_nine_verdicts(self):
        item=verify_trial.CATALOG["packreceipt-import"]
        self.assertEqual(item["repository"],"packreceipt")
        self.assertEqual(item["expect"]["verdict_count"],9)
        self.assertEqual([c["exit"] for c in item["expect"]["cases"]],[2,0,2,0,1,1,0,2,1])
        self.assertEqual(item["expect"]["installed_packages"],0)
        self.assertEqual(item["expect"]["executed_payloads"],0)

    def test_elf_trial_pins_all_sixteen_verdicts(self):
        item=verify_trial.CATALOG["packreceipt-elf"]
        self.assertEqual(item["repository"],"packreceipt")
        cases=item["expect"]["cases"]
        self.assertEqual(len(cases)*2,item["expect"]["verdict_count"])
        self.assertTrue(all(c["prior_self_check_exit"]==0 for c in cases))
        self.assertEqual([c["elf_review_exit"] for c in cases],[0,0,1,1,1,1,1,2])

    def test_npy_trial_pins_all_six_exact_verdicts(self):
        item=verify_trial.CATALOG["digitwitness-npy"]
        self.assertEqual(item["repository"],"digitwitness")
        expected=item["expect"]
        self.assertEqual(expected["rows"],10000)
        self.assertEqual(expected["rounded_matches"]-expected["exact_matches"],4992)
        self.assertEqual([c["exit"] for c in expected["cases"]],[0,1,1,2,2,2])
        self.assertEqual(expected["cases"][2]["false_positives"],1)
        self.assertEqual(expected["cases"][2]["false_negatives"],1)

    def test_audio_trial_exact_stdout_and_pin(self):
        item=verify_trial.CATALOG["handoffcut-audio"]
        self.assertEqual(item["repository"],"handoffcut")
        self.assertEqual(item["expect"]["stdout"],"66 exact synthetic histories, 12 failure controls and 2 CLI controls passed\n")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"trial.zip"
            buffer=io.BytesIO()
            with ZipFile(buffer,"w") as z:
                z.writestr("handoffcut-test/demo.py","print('actual fixture')")
            raw=buffer.getvalue();p.write_bytes(raw)
            fake={"repository":"handoffcut","commit":"test","sha256":hashlib.sha256(raw).hexdigest(),"args":["demo.py"],"output":"text","expect":{"stdout":"actual fixture\n"}}
            with patch.dict(verify_trial.CATALOG,{"handoffcut-audio":fake}):
                self.assertTrue(verify_trial.trial("handoffcut-audio",p)["matched"])
                fake["expect"]["stdout"]="fixture\n"
                self.assertFalse(verify_trial.trial("handoffcut-audio",p)["matched"])
                fake["expect"]["stdout"]="actual fixture\nextra\n"
                self.assertFalse(verify_trial.trial("handoffcut-audio",p)["matched"])

    def test_alias_requires_actual_repository_prefix(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"trial.zip"
            buffer=io.BytesIO()
            with ZipFile(buffer,"w") as z:
                z.writestr("packreceipt-test/demo.py", "import json; print(json.dumps(dict(ok=True)))")
            raw=buffer.getvalue();p.write_bytes(raw)
            fake={"repository":"packreceipt","commit":"test","sha256":hashlib.sha256(raw).hexdigest(),"args":["demo.py"],"expect":{"ok":True}}
            with patch.dict(verify_trial.CATALOG,{"packreceipt-ownership":fake}):
                self.assertTrue(verify_trial.trial("packreceipt-ownership",p)["matched"])


if __name__=="__main__":unittest.main()
