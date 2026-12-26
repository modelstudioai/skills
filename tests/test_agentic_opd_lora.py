"""Offline checks for the SDK path. The real SDK/FC replay is run separately."""
import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch
import zipfile

ROOT = Path(__file__).resolve().parents[1] / "skills/bailian-ft"
sys.path.insert(0, str(ROOT / "scripts"))
import agentic_opd_lora as ag
import preview_agentic_opd as preview
from reconcile_opd import detail_match


class TestAgentic(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.args = argparse.Namespace(workspace_id="ws-test", config="default", run_dir=self.root,
                                       action="preflight", job_name="test", approval_ref="offline")

    def test_customer_wheel_checksum_is_verified(self):
        args = argparse.Namespace(package=self.root / "demo.zip", student="s", teacher="t", mtu_count=24)
        wheel = b"offline"
        for data in (wheel, b"modified"):
            with zipfile.ZipFile(args.package, "w") as z:
                z.writestr(preview.DEMO + "README.md",
                           "The bundled wheel was built from dashscope/dashscope-sdk-python at `81f0f8d`.\n"
                           f"Its SHA256 is `{hashlib.sha256(wheel).hexdigest()}`.")
                z.writestr(preview.DEMO + "dashscope-demo.whl", data)
                for role in ("train", "validation"):
                    z.writestr(preview.DEMO + f"data/{role}.jsonl", "{}\n")
                z.writestr(preview.DEMO + "submit_job.py",
                           "async def submit(args):\n"
                           " await client.run(model=args.student_model,teacher_model=args.teacher_model,"
                           "resources={'charge_type':'mtu_postpaid','mtu_spec_code':'MTU4','mtu_capacity':24})")
            result = preview.inspect_package(args)
            self.assertEqual(result["blockers"], [] if data == wheel else ["wheel_checksum_mismatch"])

    def test_workspace_and_pre_release_guard(self):
        cfg = dict(config="default", console_region="cn-beijing", console_site="domestic", active={"api_key": "env"})
        with patch.dict(os.environ, {"DASHSCOPE_API_KEY": "offline"}, clear=True), patch("opd_openapi.local", return_value=cfg):
            api = ag.LoraAPI(self.args, sdk_workspace=True)
            self.assertEqual(api.endpoint, "https://ws-test.cn-beijing.maas.aliyuncs.com")
            cfg["workspace_id"] = "ws-other"
            with self.assertRaises(ValueError):
                ag.LoraAPI(self.args, sdk_workspace=True)
            cfg["workspace_id"] = "ws-test"
            os.environ["BAILIAN_PRE"] = "true"
            with self.assertRaises(ValueError):
                ag.LoraAPI(self.args, sdk_workspace=True)

    def test_uncertain_submit_keeps_files_and_prevents_retry(self):
        job = SimpleNamespace(name="test", teacher_model="t", model=SimpleNamespace(name="s"),
                              training=SimpleNamespace(type="pg_opd_lora"),
                              functions=[SimpleNamespace(type="rollout", entity_id="component",
                                                         runtime=SimpleNamespace(layer_code="layer-test"))],
                              datasets=[SimpleNamespace(type="training", file_id="file-1", file_name="train.jsonl")])
        client = SimpleNamespace(tuning=job, register_functions=AsyncMock(), upload_datasets=AsyncMock(),
                                 submit_job=Mock(side_effect=TimeoutError))
        path = self.root / "opd-attempt.json"
        record = ag.reserve_attempt(self.args, path, "offline", {"scope": {}})
        with self.assertRaises(TimeoutError):
            asyncio.run(ag.submit(client, record, path))
        self.args.action = "submit"
        with self.assertRaisesRegex(ValueError, "已有"):
            ag.execute(self.args)
        saved = json.loads(path.read_text())
        self.assertEqual(saved["state"], "acceptance_unknown")
        self.assertEqual(saved["files"], {"training": "file-1"})
        self.assertEqual(saved["components"][0]["entity_id"], "component")
        self.assertIsNone(job.datasets[0].file_name)
        client.submit_job.assert_called_once()

    def test_agentic_reconciliation_requires_exact_sdk_suffix_and_rollout(self):
        args = SimpleNamespace(workspace_id="ws-test", agentic=True, job_name="demo.1", training_type=ag.LORA,
                               base_model="s", teacher_model="t", train_file_id=["file-train"], validation_file_id=[])
        row = dict(job_id="ft-test", model="s", teacher_model="t", training_type=ag.LORA,
                   training_file_ids=["file-train"], validation_file_ids=[], rollout={"rollout_id": "test"})
        for name in ("demo.1", "demo-1-ab12cd34", "demo.1-123", "demo.1-ab12cd34-extra"):
            self.assertIs(detail_match(dict(row, job_name=name), "ft-test", args), False)
        row["job_name"] = "demo.1-ab12cd34"
        self.assertTrue(detail_match(row, "ft-test", args))
        del row["rollout"]
        self.assertIsNone(detail_match(row, "ft-test", args))
