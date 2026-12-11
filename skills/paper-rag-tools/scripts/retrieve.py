#!/usr/bin/env python3
"""知识库检索脚本（stdlib only，百炼 Retrieve 底层检索）。
用法：python3 retrieve.py <index_id> <query> [top_k]
凭据：环境变量 DASHSCOPE_API_KEY；空间：WORKSPACE_ID（或 BAILIAN_WORKSPACE_ID）。
输出：JSON 列表，每条含 source_id / score / text，供引用审计对账。
"""
import json
import os
import re
import sys
import urllib.request


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    index_id, query = sys.argv[1], sys.argv[2]
    top_k = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    key = os.environ.get("DASHSCOPE_API_KEY")
    ws = os.environ.get("WORKSPACE_ID") or os.environ.get(
        "BAILIAN_WORKSPACE_ID")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,62}", ws or ""):
        sys.exit("ERROR: 需提供有效的 WORKSPACE_ID 或 BAILIAN_WORKSPACE_ID")
    if not key:
        sys.exit("ERROR: 需环境变量 DASHSCOPE_API_KEY")
    url = "https://%s.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" % ws
    req = urllib.request.Request(
        url, data=json.dumps({"index_id": index_id, "query": query,
                              "top_k": top_k}).encode(),
        headers={"Authorization": "Bearer " + key,
                 "Content-Type": "application/json"}, method="POST")
    data = json.loads(urllib.request.urlopen(req, timeout=60).read())
    nodes = (data.get("data") or {}).get("nodes") or (
        data.get("data") or {}).get("Nodes") or []
    out = []
    for n in nodes:
        meta = n.get("metadata") or n.get("Metadata") or {}
        text = n.get("text") or n.get("Text") or ""
        out.append({
            "source_id": meta.get("doc_name") or meta.get("doc_id") or meta.get("title") or "unknown",
            "score": n.get("score") or n.get("Score"),
            "text": text,
        })
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
