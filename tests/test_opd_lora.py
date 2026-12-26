"""Offline entry-point tests. No bl credentials, network, uploads or billable jobs."""
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/bailian-ft/scripts"))
import opd_openapi as api
import opd_preflight as opd
import reconcile_opd as recovery


class OpdTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.scope = dict(profile="default", workspace_id="ws-test", student="student",
                          teacher="teacher", mtu_spec="MTU4", training_type=api.LORA)
        self.cfg = dict(config="default", console_site="domestic", console_region="cn-beijing",
                        workspace_id="ws-test", base_url="https://dashscope.aliyuncs.com", active={"api_key": "env"})
        self.evidence = dict(scope=self.scope, training_inputs=["file-train"], source="test", effective_records=128,
                             defaults=dict(batch_size=64, n_epochs=2, nnodes_training=1, n_gpus_training=8,
                                           nnodes_rollout=1, n_gpus_rollout=8, opd_teacher_nnodes=1,
                                           opd_teacher_n_gpus_per_node=8, opd_teacher_num_replicas=1))
        self.common = ["--config", "default", "--workspace-id", "ws-test", "--base-model", "student",
                       "--teacher-model", "teacher", "--job-name", "example"]
        self.training = ["--run-dir", str(self.path), "--datasets", "file-train",
                         "--evidence", str(self.path / "input.json"), "--mtu-spec", "MTU4", "--mtu-count", "24"]
        self.selection = ["--training-type", "pg-opd-lora"]
        self.queries, self.posts = [], []
        self.detail = dict(job_id="ft-test", job_name="example", training_type=api.LORA, model="student",
                           teacher_model="teacher", training_file_ids=["file-train"], validation_file_ids=[])
        self.post_error = None
        self.auth_ready = True
        self.response_status = 200
        for p in (patch.dict(os.environ, {"DASHSCOPE_API_KEY": "offline"}, clear=True),
                  patch.object(api, "local", return_value=self.cfg), patch.object(opd, "call", self.cli),
                  patch.object(recovery, "read_cli", side_effect=AssertionError("unexpected CLI read"))):
            p.start()
            self.addCleanup(p.stop)
        mock = patch("http.client.HTTPSConnection")
        self.connection = mock.start().return_value
        self.addCleanup(mock.stop)
        self.connection.request.side_effect = self.request

    def cli(self, scope, domain, method, action, *args):
        self.assertEqual((domain, method), ("finetune", "opd"))
        if action == "authorize":
            self.assertNotIn("--authorize", args)
            return {"ok": self.auth_ready, "checks": [{"required": True, "status": "READY"}]}, [], None
        self.assertFalse(self.selection, "LoRA must never use CLI params or run")
        if action == "params":
            return {"output": {"hyper_params": [{"name": "batch_size"}]}}, [], None
        self.assertEqual(action, "run")
        if "--dry-run" in args:
            return {"action": "finetune.opd.run", "workspace_id": "ws-test",
                    "body": dict(model="student", teacher_model="teacher", training_type="pg_opd",
                                 job_name="example", resource_config={"charge_type": "mtu_postpaid"})}, [], None
        self.assertIn("--yes", args)
        return {"output": {"job_id": "ft-full"}}, [], None

    def request(self, method, path, body, headers):
        self.assertEqual(headers["X-DashScope-WorkSpace"], "ws-test")
        url = urlsplit(path)
        query = parse_qs(url.query)
        base = "/api/v1/fine-tunes"
        if method == "POST":
            self.assertEqual(path, base)
            self.posts.append(json.loads(body))
            if self.post_error:
                raise self.post_error
            output = {"job_id": "ft-test"}
        elif url.path == base + "/fine-tunes-params":
            self.assertEqual(method, "GET")
            self.assertEqual(query["training_type"], [api.LORA])
            self.assertEqual(query["input_model"], ["student"])
            self.assertEqual(query["mtu_spec_code"], ["MTU4"])
            self.queries.extend(query["param_type"])
            output = {"hyper_params": [{"name": "lora_rank", "support_values": ["64"]},
                                       {"name": "lora_dropout"}, {"name": "opd_rollout_enable_thinking"}]}
        elif url.path == base:
            self.assertEqual(method, "GET")
            output = {"jobs": [{"job_id": "ft-other", "training_type": "pg_opd"},
                               {"job_id": "ft-test", "training_type": api.LORA}], "total": 2}
        else:
            self.assertEqual((method, path), ("GET", base + "/ft-test"))
            output = self.detail
        response = self.connection.getresponse.return_value.__enter__.return_value
        response.status = self.response_status
        response.read.return_value = json.dumps({"output": output}).encode()

    def run_entry(self, action, *extra, code=0):
        (self.path / "input.json").write_text(json.dumps(self.evidence))
        args = [action] + self.common + self.selection + self.training + list(extra)
        if action == "submit":
            report = json.loads((self.path / "opd-preflight.json").read_text())
            args += ["--approved-digest", report["digest"], "--approval-ref", "offline-test"]
        stream = io.StringIO()
        with patch.object(sys, "argv", ["opd_preflight.py"] + args), redirect_stdout(stream), redirect_stderr(stream):
            self.assertEqual(opd.main(), code)
        return json.loads(stream.getvalue())

    def test_approved_body_and_single_attempt(self):
        args = ["--validations", "file-val", "--hp", "lora_rank=64", "--hp", "lora_dropout=0",
                "--hp", "opd_rollout_enable_thinking=false"]
        body = self.run_entry("preflight", *args)["body_preview"]
        self.assertEqual(self.queries, ["hyper", "resource"])
        self.assertFalse(self.posts)
        self.assertEqual(body["training_type"], "pg_opd_lora")
        self.assertEqual(body["training_datasets"], [{"data_source_type": "file_id", "file_id": "file-train"}])
        self.assertEqual(body["validation_datasets"][0]["file_id"], "file-val")
        self.assertEqual(body["hyper_parameters"]["lora_rank"], 64)
        self.assertIs(body["hyper_parameters"]["opd_rollout_enable_thinking"], False)
        self.assertEqual(body["hyper_parameters"]["lora_dropout"], 0)
        self.run_entry("submit", code=2)
        self.assertFalse(self.posts)
        self.assertEqual(self.run_entry("submit", *args)["job_id"], "ft-test")
        self.run_entry("submit", *args, code=2)
        self.assertEqual(self.posts, [body])

    def test_timeout_no_retry_and_no_defaults_sent(self):
        body = self.run_entry("preflight")["body_preview"]
        self.assertNotIn("hyper_parameters", body)
        self.assertNotIn("validation_datasets", body)
        self.post_error = TimeoutError("do not expose")
        result = self.run_entry("submit", code=1)
        self.assertEqual(result["state"], "acceptance_unknown")
        self.assertNotIn("do not expose", str(result))
        self.run_entry("submit", code=2)
        self.assertEqual(self.posts, [body])
        self.assertEqual(self.connection.close.call_count, 5)

    def test_invalid_inputs_and_authorization_block(self):
        self.run_entry("preflight", "--hp", "lora_rank=128", code=1)
        self.run_entry("preflight", "--datasets", str(self.path / "input.json"), code=1)
        self.auth_ready = False
        self.run_entry("preflight", code=1)
        self.run_entry("submit", code=2)
        self.assertFalse(self.posts)

    def test_wrong_route_never_connects(self):
        self.cfg["workspace_id"] = "ws-other"
        self.run_entry("preflight", code=2)
        self.cfg["workspace_id"] = "ws-test"
        os.environ["DASHSCOPE_BASE_URL"] = "https://example.invalid"
        self.run_entry("preflight", code=2)
        del os.environ["DASHSCOPE_BASE_URL"]
        os.environ["BAILIAN_PRE"] = "1"
        self.run_entry("preflight", code=2)
        self.connection.request.assert_not_called()

    def test_failed_parameter_query_does_not_fall_back(self):
        self.response_status = 403
        result = self.run_entry("preflight", code=1)
        self.assertIn("OPENAPI_HTTP_403", str(result["stages"]))
        self.assertEqual(self.queries, ["hyper", "resource"])
        self.run_entry("submit", code=2)
        self.assertFalse(self.posts)

    def test_full_opd_evidence_cannot_approve_lora(self):
        del self.scope["training_type"]
        self.run_entry("preflight", code=1)
        self.run_entry("submit", code=2)
        self.assertFalse(self.posts)

    def test_reconcile_checks_list_and_detail_type(self):
        args = self.common + self.selection + ["--train-file-id", "file-train"]
        for kind, code in ((api.LORA, 0), ("pg_opd", 1)):
            self.detail["training_type"] = kind
            stream = io.StringIO()
            with patch.object(sys, "argv", ["reconcile_opd.py"] + args), redirect_stdout(stream):
                self.assertEqual(recovery.main(), code)
            result = json.loads(stream.getvalue())
            self.assertFalse(result["resubmit"])
            self.assertEqual(result["candidates"], ["ft-test"] if not code else [])
        self.assertFalse(self.posts)

    def test_default_full_opd_stays_on_cli(self):
        self.selection = []
        del self.scope["training_type"]
        os.environ.clear()
        self.run_entry("preflight", "--hp", "lora_rank=64", code=1)
        self.assertEqual(self.run_entry("preflight")["body_preview"]["training_type"], "pg_opd")
        self.assertEqual(self.run_entry("submit")["job_id"], "ft-full")
        self.connection.request.assert_not_called()
