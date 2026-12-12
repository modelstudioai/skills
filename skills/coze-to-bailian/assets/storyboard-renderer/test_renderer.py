"""Contract/security tests only. The real sample is verified separately."""
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer

from renderer import Engine, RenderError, media_url, atomic, handler, srt_time

SHOT = {"caption": "清晨，少年出发。", "audio_url": "https://dashscope-result-bj.oss-cn-beijing.aliyuncs.com/audio.wav", "task_id": "existing-task"}


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.engine = Engine(self.tmp.name)

    def tearDown(self):
        self.engine.pool.shutdown()
        self.tmp.cleanup()

    def test_identical_retry_reuses_task_after_restart(self):
        a = self.engine.submit(json.dumps([SHOT]), "stable-key", False)
        other = Engine(self.tmp.name)
        b = other.submit(json.dumps([SHOT]), "stable-key", False)
        other.pool.shutdown()
        self.assertEqual(a, b)
        self.assertEqual(len(list(Path(self.tmp.name).glob("*/state.json"))), 1)

    def test_same_key_different_input_rejected(self):
        self.engine.submit(json.dumps([SHOT]), "stable-key", False)
        with self.assertRaisesRegex(RenderError, "conflicts"):
            self.engine.submit(json.dumps([{**SHOT, "caption": "另一段文案"}]), "stable-key", False)

    def test_no_empty_or_excessive_shots(self):
        for shots in ([], [SHOT] * 21):
            with self.assertRaises(RenderError):
                self.engine.submit(json.dumps(shots), "key", False)

    def test_ambiguous_video_source_rejected(self):
        with self.assertRaises(RenderError):
            self.engine.submit(json.dumps([{**SHOT, "video_url": SHOT["audio_url"]}]), "key", False)

    def test_url_scheme_and_hosts(self):
        for url in ("http://127.0.0.1/a", "https://evil.example/a", "file:///etc/passwd", "https://dashscope-result-bj.oss-cn-beijing.aliyuncs.com@evil.example/a"):
            with self.assertRaises(RenderError):
                media_url(url, False)
        signed = "http://dashscope-result-bj.oss-cn-beijing.aliyuncs.com/a?Signature=a%2Bb%3D"
        self.assertEqual(media_url(signed, False), signed.replace("http:", "https:", 1))

    def test_srt_no_seconds_rollover(self):
        self.assertEqual(srt_time(59.9996), "00:01:00,000")

    def test_http_auth_rpc_query_and_ticket(self):
        submitted = self.engine.submit(json.dumps([SHOT]), "http-key", False)
        path = self.engine.state_path(submitted["render_id"])
        state = json.loads(path.read_text())
        state.update(status="SUCCEEDED", duration=3, scene_count=1)
        atomic(path, state)
        (path.parent / "final.mp4").write_bytes(b"unit-fixture")
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler(self.engine, "unit-test-token-123456789012", "http://127.0.0.1"))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        def rpc(body, token=True):
            headers = {"Content-Type": "application/json"}
            if token:
                headers["Authorization"] = "Bearer unit-test-token-123456789012"
            with urlopen(Request(base + "/mcp", json.dumps(body).encode(), headers)) as r:
                return json.load(r)
        try:
            with self.assertRaises(HTTPError) as error:
                rpc({"id": 1, "method": "tools/list"}, False)
            self.assertEqual(error.exception.code, 401)
            listed = rpc({"id": 1, "method": "tools/list"})
            self.assertEqual([x["name"] for x in listed["result"]["tools"]], ["submit_render", "get_render"])
            queried = rpc({"id": 2, "method": "tools/call", "params": {"name": "get_render", "arguments": {"render_id": submitted["render_id"]}}})
            self.assertFalse(queried["result"]["isError"])
            output = json.loads(queried["result"]["content"][0]["text"])
            url = output["video_url"].replace("http://127.0.0.1/", base + "/")
            with urlopen(Request(url, headers={"Range": "bytes=0-3"})) as r:
                self.assertEqual(r.status, 206)
                self.assertEqual(r.read(), b"unit")
            with self.assertRaises(HTTPError):
                urlopen(url.split("?")[0])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main(verbosity=2)
