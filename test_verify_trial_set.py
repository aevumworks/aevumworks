import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import verify_trial
import verify_trial_set as v

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.names=['handoffcut','ranklineage']
        self.fixtures={n:n.encode() for n in self.names}
        for n,b in self.fixtures.items():(self.root/(n+'.zip')).write_bytes(b)
        patcher=patch.dict(verify_trial.CATALOG,{n:dict(verify_trial.CATALOG[n],sha256=hashlib.sha256(b).hexdigest()) for n,b in self.fixtures.items()})
        patcher.start();self.addCleanup(patcher.stop)
    def test_only_explicit(self):
        (self.root/'unknown.zip').write_bytes(b'unknown')
        with patch.object(v,'trial',return_value={'status':'match'}) as run:
            r=v.run_set(self.root,['ranklineage'])
        self.assertEqual(r['status'],'match');self.assertEqual(r['attempted_trials'],1)
        run.assert_called_once_with('ranklineage',self.root/'ranklineage.zip')
        self.assertTrue(r['trials'][0]['source_unchanged'])
    def test_optional_timing_leaves_receipt_identity_unchanged(self):
        with patch.object(v,'trial',return_value={'status':'match'}):
            prior=v.run_set(self.root,self.names)
            timed=v.run_set(self.root,self.names,timed=True)
        self.assertIn('excludes download',timed.pop('timing_scope'))
        for row in timed['trials']:
            self.assertGreaterEqual(row.pop('elapsed_ms'),0)
        self.assertEqual(prior,timed)

    def test_missing_blocks_all(self):
        (self.root/'ranklineage.zip').unlink()
        with patch.object(v,'trial') as run:r=v.run_set(self.root,self.names)
        self.assertEqual(r['status'],'missing');self.assertEqual(r['attempted_trials'],0);run.assert_not_called()
    def test_partial_blocks_all(self):
        (self.root/'dir.zip').mkdir()
        with patch.object(v,'trial') as run:r=v.run_set(self.root,self.names)
        self.assertEqual(r['status'],'unavailable');run.assert_not_called()
    def test_duplicates_single_execution(self):
        (self.root/'a.zip').write_bytes(self.fixtures['handoffcut'])
        with patch.object(v,'trial',return_value={'status':'match'}) as run:r=v.run_set(self.root,self.names)
        self.assertEqual(r['attempted_trials'],2);self.assertEqual(run.call_count,2)
        self.assertEqual(r['trials'][0]['file'],'a.zip');self.assertEqual(r['trials'][0]['duplicate_copies'],1)
    def test_mixed_results(self):
        with patch.object(v,'trial',side_effect=[{'status':'match'},{'status':'different'}]):
            r=v.run_set(self.root,self.names)
        self.assertEqual(r['status'],'different');self.assertEqual(r['matching_trials'],1)
    def test_runtime_error(self):
        with patch.object(v,'trial',side_effect=[ValueError('ordinary failed run'),{'status':'match'}]):
            r=v.run_set(self.root,self.names)
        self.assertEqual(r['status'],'unavailable');self.assertEqual(r['matching_trials'],1)
    def test_source_change(self):
        def run(name,p):
            p.write_bytes(b'changed test fixture')
            return {'status':'match'}
        with patch.object(v,'trial',side_effect=run):r=v.run_set(self.root,['handoffcut'])
        self.assertEqual(r['status'],'unavailable');self.assertFalse(r['trials'][0]['source_unchanged'])
    def test_no_implicit_selection(self):
        for names in ([],['handoffcut','handoffcut'],['unreviewed']):
            with self.assertRaises(ValueError):v.run_set(self.root,names)
class CapturedEvidenceTests(unittest.TestCase):
    def test_timing_capture_preserves_exact_catalog_evidence(self):
        root=Path(__file__).parent
        timing=json.loads((root/"quickstart-local-timing.json").read_text())
        actual={r["trial"]:r["result_sha256"] for r in timing["rows"]}
        prior={r["trial"]:r["result_sha256"] for r in json.loads((root/"quickstart-all-reviewed-individual.json").read_text())["rows"]}
        self.assertEqual(actual,prior)
        self.assertEqual(len(timing["rows"]),len(prior))
        self.assertTrue(all(r["seconds"]>=0 and r["archive_bytes"]>0 for r in timing["rows"]))
        selected=json.loads((root/"quickstart-selected-timing.json").read_text())
        self.assertEqual(selected["status"],"match")
        self.assertEqual(selected["matching_trials"],5)
        for row in selected["trials"]:
            self.assertEqual(row["result_sha256"],prior[row["trial"]])
            self.assertGreaterEqual(row["elapsed_ms"],0)

    def test_whole_catalog_capture(self):
        root=Path(__file__).parent
        load=lambda name:json.loads((root/name).read_text(encoding='utf8'))
        downloads=load('quickstart-all-reviewed-downloads.json')
        separate=load('quickstart-all-reviewed-individual.json')
        grouped=load('quickstart-all-reviewed-observed.json')
        pins={r['trial']:r['sha256'] for r in downloads['rows'] if r['matched']}
        self.assertEqual(pins,{n:x['sha256'] for n,x in verify_trial.CATALOG.items()})
        self.assertEqual(len(pins),len(downloads['rows']))
        self.assertEqual(grouped['requested_trials'],sorted(pins))
        self.assertEqual(grouped['matching_trials'],len(pins))
        self.assertEqual(grouped['attempted_trials'],len(pins))
        self.assertEqual({r['trial']:r['result_sha256'] for r in separate['rows'] if r['status']=='match' and r['source_unchanged']},
                         {r['trial']:r['result_sha256'] for r in grouped['trials'] if r['status']=='match' and r['source_unchanged']})
        self.assertEqual(len(grouped['trials']),len(pins))
        self.assertTrue(all(r['status']=='match' and r['source_unchanged'] and r['archive_sha256']==pins[r['trial']] for r in grouped['trials']))
if __name__=='__main__':unittest.main()
