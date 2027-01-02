import hashlib
import io
from pathlib import Path
import tempfile
import subprocess
import sys
import json
import re
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import verify_trial


class TrialTests(unittest.TestCase):
    def test_identify_is_byte_based_and_never_opens_or_executes_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"下载 archive.zip"
            raw=b"fixture bytes"
            p.write_bytes(raw)
            fake=dict(verify_trial.CATALOG["handoffcut"],sha256=hashlib.sha256(raw).hexdigest())
            with patch.dict(verify_trial.CATALOG,{"handoffcut":fake}), patch("verify_trial.ZipFile") as unzip, patch("verify_trial.subprocess.run") as run:
                r=verify_trial.identify(p)
                self.assertEqual(r["status"],"identified")
                self.assertEqual(r["archive_bytes"],len(raw))
                self.assertEqual(r["matches"],[verify_trial.describe("handoffcut")])
                p.write_bytes(raw+b"x")
                self.assertEqual(verify_trial.identify(p)["status"],"unrecognized")
                unzip.assert_not_called()
                run.assert_not_called()

    def test_identify_budget_and_read_error(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"archive.zip"
            p.write_bytes(b"012345")
            with patch.object(verify_trial,"MAX_ZIP",5):
                self.assertEqual(verify_trial.identify(p),{"status":"unavailable","reason":"archive_budget","matches":[]})
            with self.assertRaises(OSError):
                verify_trial.identify(Path(d)/"missing.zip")

    def test_identify_cli_unrecognized_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"archive.zip"
            p.write_bytes(b"not a reviewed snapshot")
            for path,status in ((p,"unrecognized"),(Path(d)/"absent.zip","unavailable")):
                q=subprocess.run([sys.executable,"-S","-B",str(Path(verify_trial.__file__)), "--identify",str(path)],capture_output=True)
                self.assertEqual(q.returncode,2)
                self.assertEqual(json.loads(q.stdout)["status"],status)
                self.assertEqual(json.loads(q.stdout)["matches"],[])

    def test_inventory_direct_archive_roster_without_execution(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);raw=b"known source fixture";known=hashlib.sha256(raw).hexdigest()
            for name in ("a copy.zip","中文.ZIP"):(root/name).write_bytes(raw)
            (root/"other.zip").write_bytes(b"unknown");(root/"ignored.txt").write_bytes(raw)
            (root/"nested").mkdir();(root/"nested"/"ignored.zip").write_bytes(raw)
            fake=dict(verify_trial.CATALOG["handoffcut"],sha256=known)
            with patch.dict(verify_trial.CATALOG,{"handoffcut":fake}),patch("verify_trial.ZipFile") as unzip,patch("verify_trial.subprocess.run") as run:
                r=verify_trial.inventory(root,["handoffcut"])
                self.assertEqual(r["status"],"complete")
                self.assertEqual(r["available_trials"],{"handoffcut":["a copy.zip","中文.ZIP"]})
                self.assertEqual(r["duplicate_archives"],[{"sha256":known,"files":["a copy.zip","中文.ZIP"]}])
                self.assertEqual(len(r["files"]),3);self.assertEqual(r["executed_trials"],0)
                self.assertEqual(verify_trial.inventory(root,["packreceipt"])["status"],"missing")
                (root/"not-regular.zip").mkdir()
                self.assertEqual(verify_trial.inventory(root,["packreceipt"])["status"],"partial")
                unzip.assert_not_called();run.assert_not_called()

    def test_inventory_bounds_and_cli_status(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"a.zip").write_bytes(b"1234");(root/"b.zip").write_bytes(b"5678")
            with patch.object(verify_trial,"MAX_INVENTORY_FILES",1):
                with self.assertRaises(ValueError):verify_trial.inventory(root)
            with patch.object(verify_trial,"MAX_INVENTORY_BYTES",5):
                r=verify_trial.inventory(root);self.assertEqual(r["status"],"partial");self.assertEqual(r["files"][1]["reason"],"inventory_byte_budget")
            cmd=[sys.executable,"-S","-B",str(Path(verify_trial.__file__)),"--inventory",str(root)]
            for args,code in (([],0),(["--require-trial","packreceipt"],1)):
                r=subprocess.run(cmd+args,capture_output=True);self.assertEqual(r.returncode,code,r.stderr)
            (root/"folder.zip").mkdir();r=subprocess.run(cmd,capture_output=True);self.assertEqual(r.returncode,2,r.stderr)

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

    def test_percentage_error_pins_actual_captured_winners(self):
        expected=verify_trial.CATALOG["ranklineage-percentage-error"]["expect"]
        self.assertEqual((expected["captured_seed"],expected["rows"],expected["models"]),(3,111,3))
        self.assertEqual([x["winners"] for x in expected["cases"]],[["knn"],["ridge"],["knn"],["ridge"],None,None])
        self.assertEqual([x["exit"] for x in expected["cases"]],[0,0,0,0,2,2])
        self.assertEqual(expected["model_fits_this_run"],0)

    def test_grouped_join_pins_two_native_output_rosters(self):
        expected=verify_trial.CATALOG["digitwitness-group-join"]["expect"]
        self.assertEqual([x["exit"] for x in expected["cases"]],[1,0,0,1,2]*2)
        self.assertEqual([x["changed_ids"] for x in expected["cases"] if x["case"]=="join"],[["row1","row2"]]*2)
        self.assertEqual(expected["native_dataframes_this_run"],0)

    def test_literal_replace_pins_native_capture_verdicts(self):
        item=verify_trial.CATALOG["digitwitness-literal-replace"]
        self.assertEqual(item["args"],["try_literal_replace.py"])
        e=item["expect"]
        self.assertEqual([c["exit"] for c in e["cases"]],[0,1,1,0,2,0,0,1,2]*2)
        self.assertEqual([len(c["changed_ids"]) for c in e["cases"] if c["case"] in ("zero_insensitive","escaped_newline")],[9]*4)
        self.assertEqual(e["native_dataframes_this_run"],0)
        self.assertTrue(e["files_unchanged"])

    def test_unit_invariance_pins_rank_and_prediction_outcomes(self):
        item=verify_trial.CATALOG["ranklineage-unit-invariance"]
        self.assertEqual(item["args"],["try_unit_invariance.py"])
        e=item["expect"]
        self.assertEqual([c["exit"] for c in e["cases"]],[0,0,0,0,0,0,1,1,2,0,1,0,1,0,0,1,1,2])
        self.assertEqual([c["changed_ids"] for c in e["cases"] if c["case"] in ("axis0_7_default","axis1_7_default")],[[],[],["0","1","2"],["0","1","3"]])
        self.assertEqual(e["model_fits_this_run"],0)
        self.assertTrue(e["files_unchanged"])

    def test_histogram_captures_pin_counts_and_geometry_outcomes(self):
        item=verify_trial.CATALOG["digitwitness-stacked-histogram"]
        self.assertEqual(item["args"],["try_stacked_histogram.py"])
        e=item["expect"]
        self.assertEqual([c["exit"] for c in e["cases"]],[0,1,1,1,0,0,1,1,2]*2)
        self.assertEqual([c["changed_patch_count"] for c in e["cases"]],[0,12,12,9,0,0,0,0,None]*2)
        self.assertEqual([r["wrong_patches"] for r in e["summary"]],[264,264])
        self.assertTrue(e["files_unchanged"])
        self.assertEqual(e["native_plots_this_run"],0)

    def test_staged_pcm_does_not_confuse_preserved_prior_with_success(self):
        e=verify_trial.CATALOG["cadencewitness-staged-pcm"]["expect"]
        self.assertEqual([c["receipt_exit"] for c in e["cases"]],[1,0,0,2,0,0,0,0,0,0])
        self.assertEqual([c["producer_success"] for c in e["cases"]],[False,True]+[False]*8)
        self.assertEqual(sum(c["prior_retained"] for c in e["cases"]),7)
        self.assertFalse(e["api_called"])
        self.assertTrue(e["input_references_unchanged"])
        self.assertTrue(all(c["temporary_files_removed"] for c in e["cases"]))

    def test_csv_join_uses_two_approved_input_rosters(self):
        entry=verify_trial.CATALOG["digitwitness-csv-left-join"]
        self.assertEqual(entry["args"],["csv_left_join_trial.py"])
        rows=entry["expect"]["rows"]
        self.assertEqual([r["exit"] for r in rows],[0,0,1,1,1,1,0,2,2])
        self.assertTrue(all(r["inputs_unchanged"] for r in rows))
        self.assertEqual(rows[2]["report"]["expected_pairs"],rows[2]["report"]["observed_pairs"])
        self.assertEqual(rows[2]["report"]["missing_occurrences"],1)
        self.assertFalse(rows[6]["report"]["nulls_match"])
        self.assertIsNone(rows[7]["report"])

    def test_docx_control_trial_localizes_delivery(self):
        e=verify_trial.CATALOG["batchreceipt-docx-controls"]["expect"]
        self.assertTrue(e["fixtures_unchanged"])
        self.assertFalse(e["producer_executed"])
        self.assertEqual([e[k]["exit"] for k in ("exact","differences","unavailable")],[0,1,2])
        self.assertEqual([r["status"] for r in e["unavailable"]["jobs"]],
                         ["match","match","different","different","missing","empty","unavailable"])
        self.assertEqual([r["id"] for r in e["differences"]["jobs"]][2:4],
                         ["lost-editability","wrong-template"])

    def test_parameter_grid_requires_complete_lookup_roster(self):
        entry=verify_trial.CATALOG["ranklineage-parameter-grid"]
        outcomes=entry["expect"]["outcomes"]
        self.assertEqual(entry["args"],["try_parameter_grid.py"])
        for v in ("1.8.0","1.9.1"):
            r=outcomes["native-"+v]
            self.assertEqual(r["exit"],1)
            self.assertEqual(r["report"]["changed_ids"],[f"index--{i}" for i in range(1,10)])
            self.assertEqual(r["report"]["observed_queries"],16)
        self.assertEqual(outcomes["enumerated"]["exit"],0)
        self.assertEqual(outcomes["reverse-ledger"]["exit"],0)
        self.assertEqual(outcomes["missing"]["report"]["missing_ids"],["index--9"])
        self.assertEqual(outcomes["extra"]["report"]["extra_ids"],["unplanned"])
        self.assertIsNone(outcomes["duplicate"]["report"])
        self.assertIsNone(outcomes["stale-plan"]["report"])

    def test_visual_chart_trial_localizes_each_artist(self):
        e=verify_trial.CATALOG["digitwitness-visual-chart"]["expect"]
        self.assertEqual(e["native_draws_this_run"],0)
        self.assertTrue(e["captures_unchanged"])
        self.assertEqual([r["exit"] for r in e["rows"]],[0,1,1,1,1,0,1,2,2,2]*2)
        self.assertEqual([r["bad_ids"] for r in e["rows"] if r["case"]=="only-pie"],[["pie"]]*2)
        self.assertEqual([r["missing_ids"] for r in e["rows"] if r["case"]=="missing"],[["pie"]]*2)

    def test_duration_trial_checks_raw_native_cases(self):
        e=verify_trial.CATALOG["digitwitness-duration-unit"]["expect"]
        self.assertEqual(e["native_serializations_this_run"],0)
        self.assertTrue(e["inputs_unchanged"])
        self.assertEqual([r["exit"] for r in e["cases"]],[0,0,0,0,0,0,1,1,1,1,2,2]*2)
        self.assertEqual([len(r["different"]) for r in e["cases"] if r["case"].startswith("milliseconds-subclass")],[11]*4)

    def test_personal_archive_combines_independent_boundaries(self):
        e=verify_trial.CATALOG["batchreceipt-personal-archive"]["expect"]
        self.assertEqual([x["exit"] for x in e["photos"]],[0,1,1])
        self.assertEqual(e["photos"][1]["photo_matches"],[True,True])
        self.assertEqual(e["photos"][1]["sidecar_matches"],[False,False])
        self.assertEqual(len(e["html_links"]),12)
        self.assertEqual([x["exit"] for x in e["photo_capture_times"]],[0,1,1])
        self.assertIsNone(e["photo_capture_times"][1]["offset_from_approved_ns"])
        self.assertEqual(e["photo_capture_times"][2]["offset_from_approved_ns"],13*3600*10**9)
        self.assertEqual({x["case"]:x["exit"] for x in e["html_links"]}["prefix_mixed"],1)
        self.assertTrue(e["source_fixtures_unchanged"])
        self.assertEqual(e["native_pandoc_runs_this_trial"],0)

    def test_research_delivery_keeps_independent_gates(self):
        rows=verify_trial.CATALOG["packreceipt-research-delivery"]["expect"]["cases"]
        self.assertEqual(len(rows),12)
        self.assertEqual([x["exit"] for x in rows].count(0),1)
        self.assertEqual([x["exit"] for x in rows].count(1),9)
        self.assertEqual([x["exit"] for x in rows].count(2),2)
        by_name={r["scenario"]:r for r in rows}
        for name,key in (("stale_before_freeze","notebook_evidence_matches"),
                         ("repeated_before_freeze","draw_blocks_distinct"),
                         ("missing_before_freeze","received_roster")):
            self.assertTrue(by_name[name]["gates"]["delivery_matches"])
            self.assertFalse(by_name[name]["gates"][key])

    def test_quick_table_exposes_every_catalog_trial_and_exact_source(self):
        guide=Path(verify_trial.__file__).with_name("QUICKSTART-VERIFICATION.md").read_text(encoding="utf-8")
        rows={}
        for line in guide.splitlines():
            if not line.startswith("|") or "verify_trial.py " not in line:
                continue
            match=re.search(r"`python -S -B verify_trial\.py ([a-z0-9-]+) [a-z0-9-]+\.zip`",line)
            self.assertIsNotNone(match,line)
            name=match.group(1)
            self.assertNotIn(name,rows)
            self.assertIn(name,verify_trial.CATALOG)
            spec=verify_trial.describe(name)
            url=spec["archive_url"]
            self.assertIn("]("+url+")",line)
            self.assertIn("`"+" ".join(spec["command"])+"`",line)
            rows[name]=url
        self.assertEqual(set(rows),set(verify_trial.CATALOG))

    def test_catalog_is_explicit(self):
        self.assertEqual(set(verify_trial.CATALOG),{"packreceipt-model-input","packreceipt-research-delivery","batchreceipt-personal-archive","digitwitness-duration-unit","ranklineage-exact-endpoint","byteboundary-token-ids","batchreceipt-docx-controls","ranklineage-parameter-grid","digitwitness-visual-chart","digitwitness-csv-left-join","cadencewitness-staged-pcm","digitwitness-stacked-histogram","ranklineage-unit-invariance","digitwitness-literal-replace","digitwitness-group-join","ranklineage-percentage-error","handoffcut-joint-components","digitwitness-json-enum","byteboundary-normalization-span","cadencewitness-wav-delivery","handoffcut-context-proposal","ranklineage-statistical-evidence","ranklineage-qdq","handoffcut-multipart-scope","batchreceipt-jsonl-roster","ranklineage-paired","cuetax-read-budget","packreceipt-gguf","onsetwitness-voice-floor","handoffcut","ranklineage","packreceipt","packreceipt-ownership","digitwitness-group","batchreceipt-pptx","packreceipt-elf","digitwitness-npy","handoffcut-audio","packreceipt-import","ranklineage-judge","handoffcut-upload","handoffcut-turn-prefix","handoffcut-first-action"})
        for entry in verify_trial.CATALOG.values():
            self.assertRegex(entry["commit"],"[a-f0-9]{40}")
            self.assertRegex(entry["sha256"],"[a-f0-9]{64}")
            self.assertTrue(entry["args"])
            self.assertTrue(entry["expect"])


    def test_discovery_is_explicit_and_read_only(self):
        self.assertEqual(set(verify_trial.PROBLEMS),set(verify_trial.CATALOG))
        with patch("verify_trial.subprocess.run") as run:
            info=verify_trial.describe("onsetwitness-voice-floor")
            self.assertFalse(info["automated_download"])
            self.assertIn("loopback TCP",info["runtime"])
            run.assert_not_called()
        p=Path(verify_trial.__file__)
        listed=subprocess.run([sys.executable,"-S","-B",str(p),"--list"],capture_output=True,text=True)
        self.assertEqual(listed.returncode,0)
        self.assertEqual(len(listed.stdout.splitlines()),len(verify_trial.CATALOG))
        desc=subprocess.run([sys.executable,"-S","-B",str(p),"--describe","onsetwitness-voice-floor"],capture_output=True,text=True)
        self.assertEqual(json.loads(desc.stdout),info)
        ambiguous=subprocess.run([sys.executable,"-S","-B",str(p),"--list","handoffcut","x.zip"],capture_output=True,text=True)
        self.assertEqual(ambiguous.returncode,2)

    def test_catalog_json_matches_every_individual_description(self):
        p=Path(verify_trial.__file__)
        result=subprocess.run([sys.executable,"-S","-B",str(p),"--catalog-json"],capture_output=True)
        self.assertEqual(result.returncode,0)
        catalog=json.loads(result.stdout)
        self.assertEqual(catalog["version"],1)
        self.assertEqual(catalog["trial_count"],len(verify_trial.CATALOG))
        self.assertEqual([row["trial"] for row in catalog["trials"]],list(verify_trial.CATALOG))
        for row in catalog["trials"]:
            direct=subprocess.run([sys.executable,"-S","-B",str(p),"--describe",row["trial"]],capture_output=True)
            self.assertEqual(direct.returncode,0)
            self.assertEqual(row,json.loads(direct.stdout))
            self.assertFalse(row["automated_download"])
        for args in (["--catalog-json","--list"],["--catalog-json","handoffcut","unused.zip"]):
            self.assertEqual(subprocess.run([sys.executable,"-S","-B",str(p),*args],capture_output=True).returncode,2)

    def test_nested_json_types_are_not_coerced(self):
        self.assertFalse(verify_trial.same_value({"cases":[{"exit":False,"matched":1}]},{"cases":[{"exit":0,"matched":True}]}))
        self.assertFalse(verify_trial.same_value([{"count":1.0}],[{"count":1}]))
        self.assertFalse(verify_trial.same_value({"a":None},{}))
        self.assertTrue(verify_trial.same_value({"x":[False,1,None],"y":"abc"},{"y":"abc","x":[False,1,None]}))

    def test_joint_component_trial_declares_runtime_and_exact_coverage(self):
        item=verify_trial.CATALOG["handoffcut-joint-components"]
        self.assertIn("Node.js 20+",verify_trial.describe("handoffcut-joint-components")["runtime"])
        self.assertEqual(item["runtime"],"node")
        self.assertEqual(item["args"],["examples/try-joint-components.mjs"])
        expected=item["expect"]
        self.assertEqual([c["actual_optimum"] for c in expected["rows"]],[32,64,2048,4096])
        self.assertEqual([c["cli_exit"] for c in expected["rows"]],[1,0,1,0])
        self.assertEqual(expected["connected_refusal"],2)
        self.assertFalse(verify_trial.same_value(dict(expected,connected_refusal=2.0),expected))

    def test_node_runtime_unavailable_is_not_a_success(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"fixture.zip"
            buffer=io.BytesIO()
            with ZipFile(buffer,"w") as z:
                z.writestr("handoffcut-local/demo.mjs","console.log('fixture')")
            raw=buffer.getvalue()
            path.write_bytes(raw)
            entry={"repository":"handoffcut","commit":"local","sha256":hashlib.sha256(raw).hexdigest(),
                   "runtime":"node","args":["demo.mjs"],"expect":{}}
            with patch.dict(verify_trial.CATALOG,{"handoffcut-joint-components":entry}):
                with patch("verify_trial.shutil.which",return_value=None),patch("verify_trial.subprocess.run") as run:
                    with self.assertRaisesRegex(ValueError,"requires local Node"):
                        verify_trial.trial("handoffcut-joint-components",path)
                    run.assert_not_called()

    def test_normalization_span_pins_mapped_and_unmapped_hits(self):
        expected=verify_trial.CATALOG["byteboundary-normalization-span"]["expect"]
        self.assertTrue(expected["input_unchanged"])
        self.assertEqual([r["exit"] for r in expected["cases"]],[0,0,0,0,2])
        self.assertEqual([r["unmapped_hits"] for r in expected["cases"]],[1,1,0,0,None])
        self.assertEqual(expected["cases"][0]["spans"],[[4,6],[8,10]])
        self.assertFalse(verify_trial.same_value(dict(expected,input_unchanged=1),expected))

    def test_wav_delivery_pins_all_eight_cli_verdicts(self):
        item=verify_trial.CATALOG["cadencewitness-wav-delivery"]
        self.assertEqual(item["repository"],"cadencewitness")
        self.assertEqual(item["args"],["try_wav_delivery.py"])
        expected=item["expect"]
        self.assertTrue(expected["trial_ok"])
        self.assertEqual(expected["case_count"],8)
        self.assertEqual([c["exit"] for c in expected["cases"]],[0,1,1,1,1,2,2,2])
        self.assertEqual([c["matched"] for c in expected["cases"]],[True,False,False,False,False,None,None,None])
        self.assertEqual(sum(c["exact_mono_sample_repeat"] is True for c in expected["cases"]),1)
        changed=[dict(c) for c in expected["cases"]]
        changed[1]["exact_mono_sample_repeat"]=1
        self.assertFalse(verify_trial.same_value(changed,expected["cases"]))

    def test_context_proposal_pins_explicit_approval_boundary(self):
        expected=verify_trial.CATALOG["handoffcut-context-proposal"]["expect"]
        self.assertEqual([c["exit"] for c in expected["cases"]],[0,2,2,2,0,2,0,0,1])
        self.assertTrue(expected["old_proposal_preserved"])
        self.assertTrue(expected["explicit_new_approval_required"])
        self.assertFalse(expected["execution_authorized"])
        self.assertNotEqual(expected["old_proposal_sha256"],expected["new_proposal_sha256"])
        changed=dict(expected,execution_authorized=0)
        self.assertFalse(verify_trial.same_value(changed,expected))

    def test_statistical_evidence_trial_pins_actual_capture_verdicts(self):
        item=verify_trial.CATALOG["ranklineage-statistical-evidence"]
        expected=item["expect"]
        self.assertEqual(item["repository"],"ranklineage")
        self.assertEqual(item["args"],["try_statistical_evidence.py"])
        self.assertEqual(expected["cli_invocations"],5)
        self.assertIs(expected["large_csv"],False)
        self.assertEqual([case["exit"] for case in expected["cases"]],[1,0,0,1,0])
        altered=[dict(case) for case in expected["cases"]]
        altered[0]["exit"]=True
        self.assertFalse(verify_trial.same_value(altered,expected["cases"]))

    def test_qdq_trial_pins_conformance_and_selection_separately(self):
        expected=verify_trial.CATALOG["ranklineage-qdq"]["expect"]
        self.assertEqual(expected["cli_invocations"],12)
        self.assertEqual([case["conformant"] for case in expected["cases"]],[True,True,True,False])
        self.assertEqual([case["verdicts"]["membership"] for case in expected["cases"]],["reject","pass","pass","reject"])
        self.assertEqual([case["verdicts"]["order"] for case in expected["cases"]],["reject","reject","pass","reject"])
        altered=[dict(case) for case in expected["cases"]]
        altered[0]["conformant"]=1
        self.assertFalse(verify_trial.same_value(altered,expected["cases"]))

    def test_multipart_scope_pins_exact_verdicts(self):
        item=verify_trial.CATALOG["handoffcut-multipart-scope"]
        expect=item["expect"]
        self.assertEqual(item["repository"],"handoffcut")
        self.assertEqual((expect["source_bytes"],expect["selected_offset"],expect["selected_bytes"]),(27,13,14))
        self.assertEqual(set(expect["verdicts"]),{"approved_remaining","unexpected_whole","same_length_wrong_slice","duplicate_selected","missing_file","wrong_purpose","out_of_bounds","wrong_contract_pin"})
        self.assertEqual(expect["verdicts"]["approved_remaining"],0)
        self.assertEqual(expect["verdicts"]["same_length_wrong_slice"],1)
        self.assertEqual(expect["verdicts"]["out_of_bounds"],2)
        self.assertTrue(expect["source_and_contract_unchanged"])
        fake=dict(expect["verdicts"],approved_remaining=False)
        self.assertFalse(verify_trial.same_value(fake,expect["verdicts"]))

    def test_batch_roster_trial_pins_count_and_identity_verdicts(self):
        item=verify_trial.CATALOG["batchreceipt-jsonl-roster"]["expect"]
        self.assertEqual(item["ids"],50000)
        self.assertEqual(item["field_characters"],600001)
        self.assertTrue(item["default_refused_without_output"])
        self.assertEqual([v["count_only_exit"] for v in item["cases"]],[0,0])
        self.assertEqual([v["roster_exit"] for v in item["cases"]],[0,1])
        self.assertEqual([v["oracle_matched"] for v in item["cases"]],[True,False])
        self.assertEqual([v["producer_executed"] for v in item["cases"]],[False,False])

    def test_paired_rank_trial_pins_exact_masses_and_design(self):
        item=verify_trial.CATALOG["ranklineage-paired"]["expect"]
        self.assertTrue(item["row_order_invariant"])
        self.assertEqual(item["independent_denominator"],"16")
        self.assertEqual(item["paired_denominator"],"4")
        self.assertEqual(item["independent"]["A"]["rank_counts"],["15","1"])
        self.assertEqual(item["paired"]["A"]["interval_90"],[1,1])
        self.assertEqual(item["paired"]["B"]["interval_90"],[2,2])
        for kind in ("independent","paired"):
            self.assertEqual(item["oracle"][kind],
                             {m:s["rank_counts"] for m,s in item[kind].items()})

    def test_first_action_pins_all_twelve_ordered_verdicts(self):
        entry=verify_trial.CATALOG["handoffcut-first-action"]
        self.assertEqual(entry["repository"],"handoffcut")
        rows=entry["expect"]["cases"]
        self.assertEqual([r["exit"] for r in rows],[0,1,1,1,1,1,1,1,1,1,2,2])
        self.assertEqual([r["matches"] for r in rows],[True]+[False]*9+[None]*2)
        self.assertFalse(entry["expect"]["dispatch_authorized"])
        self.assertEqual(entry["expect"]["provider_calls"],0)

    def test_read_budget_pins_all_five_cases(self):
        cases=verify_trial.CATALOG["cuetax-read-budget"]["expect"]["cases"]
        self.assertEqual(len(cases),5)
        self.assertEqual(cases[1]["status"]["calls"],8)
        self.assertEqual(cases[1]["verdicts"][-1],"request_budget")
        self.assertTrue(cases[2]["status"]["complete"])
        self.assertIn("no_progress_budget",cases[2]["verdicts"])

    def test_gguf_trial_pins_nine_real_cli_verdicts(self):
        item=verify_trial.CATALOG["packreceipt-gguf"]["expect"]
        self.assertEqual(len(item["cases"]),9)
        self.assertEqual([r["exit"] for r in item["cases"]],[0,2,2,2,2,0,2,2,2])
        self.assertTrue(item["input_unchanged"])
        self.assertEqual(item["cases"][5]["scope"],"header_only_declared_extent")

    def test_voice_floor_pins_full_event_roster(self):
        item=verify_trial.CATALOG["onsetwitness-voice-floor"]["expect"]
        self.assertEqual(len(item["outcomes"]),13)
        self.assertEqual(sum(x["verdict"]=="accepted" for x in item["outcomes"]),5)
        self.assertEqual(item["completed_receipt"]["accepted_bytes"],192)
        self.assertEqual(item["guarded_audio_admissions"],4)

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
