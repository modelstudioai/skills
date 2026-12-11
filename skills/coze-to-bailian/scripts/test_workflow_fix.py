"""Observable regression checks for migration failures; never connects to cloud services."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
import zipfile

import workflow_fix as fix


def sample():
    return {"nodes": [
        {"id": "S", "type": "Start", "x": 1, "config": {"outputParams": [{"key": "input"}]}},
        {"id": "M", "type": "MCP", "config": {"inputParams": [{"key": "q", "value": "${S.input}"}], "outputParams": [{"key": "result"}], "nodeParam": {"serverCode": "source", "toolName": "old"}}},
        {"id": "E", "type": "End", "config": {"inputParams": [{"key": "result", "value": "${M.result}"}]}}
    ], "edges": [{"id": "sm", "source": "S", "target": "M"}, {"id": "me", "source": "M", "target": "E"}]}


class MigrationTests(unittest.TestCase):
    def test_empty_or_unconverted_graph_is_not_a_valid_target(self):
        self.assertFalse(fix.audit({"nodes": [], "edges": []})["static_pass"])
        a = sample()
        a["nodes"][0]["type"] = "start"
        self.assertFalse(fix.audit(a)["static_pass"])

    def test_unknown_and_invalid_endpoint_block_delivery(self):
        a = sample()
        a["nodes"][1]["type"] = "Unknown"
        a["nodes"][1]["config"]["nodeParam"]["url"] = "https://adapter.invalid/do"
        result = fix.audit(a)
        self.assertFalse(result["static_pass"])
        self.assertIn("W02", {x["case"] for x in result["findings"]})

    def test_nested_loop_endpoints_and_reference_are_checked(self):
        a = sample()
        a["nodes"].insert(2, {"id": "I", "type": "Iterator", "config": {"nodeParam": {"block": {"nodes": [{"id": "IS", "type": "IteratorStart"}], "edges": [{"source": "IS", "target": "MISSING"}]}}}})
        a["nodes"][1]["config"]["inputParams"][0]["value"] = "${GONE.content}"
        kinds = {x["kind"] for x in fix.audit(a)["findings"]}
        self.assertIn("edge_endpoint_missing_in_scope", kinds)
        self.assertIn("reference_node_missing", kinds)

    def test_knowledge_binding_blocked_until_real_index_is_provided(self):
        a = sample()
        a["nodes"][1]["type"] = "Retrieval"
        a["nodes"][1]["config"]["nodeParam"] = {"knowledgeBaseCodeList": []}
        self.assertFalse(fix.audit(a)["static_pass"])
        a["nodes"][1]["config"]["nodeParam"]["knowledgeBaseCodeList"] = ["target-index"]
        self.assertTrue(fix.audit(a)["static_pass"])

    def test_secret_report_does_not_echo_value(self):
        a = sample()
        sensitive = "Bearer sensitive-value-0123456789"
        a["nodes"][1]["config"]["authorization"] = sensitive
        result = fix.audit(a)
        self.assertFalse(result["static_pass"])
        self.assertNotIn(sensitive, json.dumps(result))

    def test_header_descriptor_credentials_are_not_packaged(self):
        a = sample()
        a["nodes"][1]["config"]["headers"] = [{"key": "Authorization", "value": "plain-sensitive-key-value"}]
        self.assertFalse(fix.audit(a)["static_pass"])

    def test_patch_preview_is_immutable_and_preconditioned(self):
        a = sample()
        original = copy.deepcopy(a)
        plan = {"source_sha256": "abc", "operations": [
            {"op": "test", "path": "/nodes/1/id", "value": "M"},
            {"op": "replace", "path": "/nodes/1/config/nodeParam/toolName", "expected": "old", "value": "real"}
        ]}
        result, changes, report = fix.apply_patch(a, plan, "abc")
        self.assertEqual(a, original)
        self.assertEqual(result["nodes"][1]["config"]["nodeParam"]["toolName"], "real")
        self.assertTrue(report["static_pass"])
        self.assertEqual(len(changes), 1)
        with self.assertRaises(fix.SafeError):
            fix.apply_patch(a, plan, "stale")
        plan["operations"][1]["expected"] = "wrong"
        with self.assertRaises(fix.SafeError):
            fix.apply_patch(a, plan, "abc")

    def test_patch_rejects_new_orphan_and_secret(self):
        for op in [
            {"op": "remove", "path": "/nodes/1", "expected": sample()["nodes"][1]},
            {"op": "add", "path": "/nodes/1/config/apiKey", "value": "sk-" + "0" * 32}
        ]:
            with self.assertRaises(fix.SafeError):
                fix.apply_patch(sample(), {"source_sha256": "abc", "operations": [op]}, "abc")

    def test_typed_preconditions_do_not_confuse_bool_and_number(self):
        self.assertFalse(fix.strict_equal(True, 1))

    def test_compare_keeps_nested_configuration_differences(self):
        a = sample()
        b = copy.deepcopy(a)
        b["nodes"].reverse()
        b["nodes"][2]["x"] = 200
        self.assertEqual(fix.normalized_canvas(a, True), fix.normalized_canvas(b, True))
        b["nodes"][1]["config"]["nodeParam"]["toolName"] = "different"
        self.assertTrue(fix.diff_paths(fix.normalized_canvas(a, True), fix.normalized_canvas(b, True)))

    def test_outer_success_cannot_mask_inner_error_or_processing(self):
        responses = [
            ({"success": True, "data": {"success": False, "code": 100004}}, "failed"),
            ({"isError": False, "content": [{"type": "text", "text": "{\"status\":\"PROCESSING\",\"taskId\":\"t1\"}"}]}, "pending"),
            ({"success": True, "content": [{"text": "401 APIKEY Unauthorized"}]}, "failed"),
            ({"success": True, "data": {"code": "NEW_PROVIDER_CODE"}}, "unconfirmed"),
            ({"isError": False}, "unconfirmed"),
            ({"success": True, "status": 3}, "unconfirmed"),
            ({"status": "SUCCEEDED", "url": "https://example.com/final.mp4"}, "success_candidate")
        ]
        for value, state in responses:
            with self.subTest(state=state):
                result = fix.classify_response(value)
                self.assertEqual(result["state"], state)
                self.assertFalse(result["artifact_verified"])

    def test_output_never_overwrites_existing_source(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "canvas.json"
            fix.write_new(p, b"first")
            with self.assertRaises(fix.SafeError):
                fix.write_new(p, b"second")
            self.assertEqual(p.read_bytes(), b"first")

    def test_cli_preview_does_not_write_and_explicit_write_preserves_source(self):
        with tempfile.TemporaryDirectory() as t:
            source = Path(t) / "before.json"
            out = Path(t) / "after.json"
            plan = Path(t) / "patch.json"
            source.write_bytes(fix.json_bytes(sample()))
            before = source.read_bytes()
            plan.write_bytes(fix.json_bytes({"source_sha256": fix.digest(before), "operations": [
                {"op": "replace", "path": "/nodes/1/config/nodeParam/toolName", "expected": "old", "value": "new"}
            ]}))
            cmd = [sys.executable, str(Path(fix.__file__)), "patch", str(source), str(plan), "--out", str(out)]
            preview = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(preview.returncode, 0)
            self.assertFalse(out.exists())
            execute = subprocess.run(cmd + ["--write"], capture_output=True, text=True)
            self.assertEqual(execute.returncode, 0)
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(json.loads(out.read_text())["nodes"][1]["config"]["nodeParam"]["toolName"], "new")

    def test_pack_md5_matches_exact_utf8_payload(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "template.yml"
            # JSON is also valid YAML; exercises the same byte-preserving DSL pack.
            raw = json.dumps({"workflow": {"graph": sample()}}, ensure_ascii=False).encode()
            p.write_bytes(raw)
            z = Path(t) / "workflow.zip"
            fix.pack(p, z)
            with zipfile.ZipFile(z) as archive:
                self.assertEqual(set(archive.namelist()), {"template.yml", "md5.txt"})
                self.assertEqual(archive.read("template.yml"), raw)
                self.assertEqual(archive.read("md5.txt").decode(), hashlib.md5(raw).hexdigest())
            self.assertTrue(fix.audit(fix.load(z)[0])["static_pass"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
