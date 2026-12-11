#!/usr/bin/env python3
"""arxiv_paper MCP SSE 客户端（stdlib only）。
MA 运行时对 SSE-only 市场服务注入工具失败时的兜底通道：
直连同一个开源 arxiv_paper MCP 服务（dashscope /sse 端点），走 MCP 协议。
凭据只读环境变量 DASHSCOPE_API_KEY，不硬编码。
用法：
  python3 arxiv_client.py tools
  python3 arxiv_client.py search "LLM agent tool use" [maxResults]
  python3 arxiv_client.py pdf_url <arXivID或URL>
  python3 arxiv_client.py parse <arXivID或URL>
"""
import http.client
import json
import os
import sys
import urllib.request
from urllib.parse import urljoin, urlparse

BASE = "https://dashscope.aliyuncs.com/api/v1/mcps/arxiv_paper/sse"


def _key():
    k = os.environ.get("DASHSCOPE_API_KEY")
    if not k:
        sys.exit("ERROR: env DASHSCOPE_API_KEY not set")
    return k


class SseMcpClient:
    def __init__(self, url=BASE):
        self.url = url
        self.msg_url = None
        u = urlparse(url)
        self.conn = http.client.HTTPSConnection(u.hostname, timeout=60)
        self.conn.request("GET", u.path, headers={
            "Authorization": "Bearer " + _key(),
            "Accept": "text/event-stream",
        })
        self.resp = self.conn.getresponse()
        if self.resp.status != 200:
            sys.exit("ERROR: SSE connect HTTP %s" % self.resp.status)
        self._read_until_endpoint()

    def _events(self):
        ev, data = None, []
        while True:
            line = self.resp.readline()
            if not line:
                return
            line = line.decode("utf-8", "replace").rstrip("\r\n")
            if line == "":
                if data:
                    yield ev, "\n".join(data)
                ev, data = None, []
            elif line.startswith("event:"):
                ev = line[6:].strip()
            elif line.startswith("data:"):
                data.append(line[5:].strip())

    def _read_until_endpoint(self):
        for ev, data in self._events():
            if ev == "endpoint":
                self.msg_url = data if data.startswith(
                    "http") else urljoin(self.url, data)
                return
        sys.exit("ERROR: no endpoint event")

    def _post(self, payload):
        req = urllib.request.Request(
            self.msg_url, data=json.dumps(payload).encode(),
            headers={"Authorization": "Bearer " + _key(),
                     "Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(req, timeout=60).read()

    def _wait_response(self, rid):
        for ev, data in self._events():
            if ev == "message":
                msg = json.loads(data)
                if msg.get("id") == rid:
                    return msg
        sys.exit("ERROR: timeout waiting id=%s" % rid)

    def call(self, method, params=None, rid=1):
        self._post({"jsonrpc": "2.0", "id": rid, "method": method,
                    "params": params or {}})
        return self._wait_response(rid)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    c = SseMcpClient()
    c.call("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                          "clientInfo": {"name": "ma-arxiv-client", "version": "1.0"}}, rid=1)
    c._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    if cmd == "tools":
        msg = c.call("tools/list", {}, rid=2)
        print(json.dumps([t["name"]
              for t in msg["result"]["tools"]], ensure_ascii=False))
        return

    tool, args = {
        "search": ("search_arxiv", {"query": sys.argv[2],
                                    "maxResults": int(sys.argv[3]) if len(sys.argv) > 3 else 5}),
        "pdf_url": ("get_arxiv_pdf_url", {"input": sys.argv[2]}),
        "parse": ("parse_paper_content", {"input": sys.argv[2]}),
    }[cmd]
    msg = c.call("tools/call", {"name": tool, "arguments": args}, rid=2)
    if "error" in msg:
        sys.exit("ERROR: %s" % msg["error"])
    for block in msg["result"].get("content", []):
        if block.get("type") == "text":
            print(block["text"])


if __name__ == "__main__":
    main()
