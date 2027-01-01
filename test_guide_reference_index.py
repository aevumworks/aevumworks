import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from guide_reference_index import ROOT, SOURCES, INDEX_SHA256, ISSUE, search, rebuild

class GuideReferenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=(ROOT/'guide-references.json').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==INDEX_SHA256
        cls.rows=json.loads(raw)

    def test_snapshot_and_ref_roster(self):
        self.assertEqual(len(self.rows),277)
        self.assertEqual(len({ref for r in self.rows for ref in r['refs']}),300)
        self.assertEqual({r['repo'] for r in self.rows},set(SOURCES))
        self.assertEqual(len({(r['repo'],r['path']) for r in self.rows}),277)
        for r in self.rows:
            self.assertEqual(r['sha'],SOURCES[r['repo']][0])
            self.assertRegex(r['doc_sha256'],r'^[0-9a-f]{64}$')

    def test_actual_issue_queries(self):
        cases={
          'Python-Pillow/Pillow/issues/11215':{('pathfidelity','TEXT-INK-RECEIPT.md')},
          'matplotlib/matplotlib/issues/32886':{('digitwitness','AXIS-ALIGNMENT-RECEIPT.md')},
          'apache/arrow/issues/56514':{('digitwitness','ARROW-EMPTY-PROJECTION-RECEIPT.md')},
          'scipy/scipy/issues/27532':{('ranklineage','BIN-EXTREMA-RECEIPT.md')},
          'py-pdf/pypdf/issues/4770':{('batchreceipt','examples/PDF-MERGE-RECEIPT.md'),('batchreceipt','examples/PDF-VERTEX-PLAN-RECEIPT.md')},
          'mifi/lossless-cut/issues/3436':{('cadencewitness','SCENE-PARTITION-RECEIPT.md')},
        }
        for key,expected in cases.items():
            for q in (key,'https://github.com/'+key+'#issuecomment-42'):
                got=search(self.rows,q)
                self.assertEqual({(r['repo'],r['path']) for r in got},expected)
                for x in got:self.assertIn('/blob/'+x['sha']+'/',x['url'])
        self.assertEqual(search(self.rows,'py-pdf/pypdf/issues/47700'),[])
        self.assertEqual(search(self.rows,'aevumworks/pypdf/issues/4770'),[])
        self.assertTrue(any(x['path']=='TEXT-INK-RECEIPT.md' for x in search(self.rows,'text ink','title')))
        with self.assertRaises(ValueError):search(self.rows,'4770')

    def test_issue_regex_not_numeric_prefix(self):
        self.assertIsNone(ISSUE.search('https://github.com/a/b/issues/123abc'))
        self.assertEqual(ISSUE.search('https://github.com/a/b/issues/123#comment').group(2),'123')

    def test_unavailable_sources_not_empty_catalog(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            with self.assertRaises(OSError):rebuild(folder)
            (folder/'batchreceipt.zip').write_bytes(b'bad bytes')
            with self.assertRaisesRegex(ValueError,'archive digest differs'):rebuild(folder)

    def test_cli(self):
        cmd=[sys.executable,'-S','-B',str(ROOT/'guide_reference_index.py')]
        for args,status in [(['--summary'],0),(['--issue','apache/arrow/issues/56514'],0),
                            (['--issue','a/b/issues/1'],0),(['--issue','56514'],2)]:
            got=subprocess.run(cmd+args,capture_output=True,check=False)
            self.assertEqual(got.returncode,status,got.stderr)
            self.assertIsInstance(json.loads(got.stdout),dict)
