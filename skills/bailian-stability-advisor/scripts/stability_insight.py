#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""百炼稳定性全局研判 · 单一入口。

用法：
    python3 scripts/stability_insight.py [--config-file ~/.bailian/config.json] \
        [--workspace-id <id>] [--days 1] [--fast]

只读：全部取数经 bl CLI 只读命令；不执行提额/告警/日志开关等写操作。
输出：StabilityInsightData JSON（stdout）。
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from insight import data, fetch, schema  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="百炼稳定性全局研判（只读）")
    ap.add_argument("--config-file", default=os.path.expanduser("~/.bailian/config.json"),
                    help="bl 配置文件路径；脚本只读其中 access_token/workspace_id，不登录、不碰 AK/SK")
    ap.add_argument("--workspace-id", default=None, help="限定业务空间；不传按配置或默认空间")
    ap.add_argument("--days", type=int, default=1, help="统计近 N 天，默认 1，最大 30")
    ap.add_argument("--fast", action="store_true",
                    help="跳过下钻约 5 秒出结果；仅用户明确要求速览时使用")
    args = ap.parse_args()
    if not 1 <= args.days <= 30:
        ap.error("--days 必须在 1..30")

    cfg = fetch.load_config(args.config_file)
    if not fetch.check_login(cfg):
        sys.stderr.write("错误：未能在 %s 读到 access_token/api_key，请先执行 bl auth login\n"
                         % args.config_file)
        return 2
    workspace = args.workspace_id or cfg.get("workspace_id")

    layer1 = fetch.layer1(args.days, workspace)
    failed = fetch.failed_models(layer1.get("models"), data.THRESHOLDS["max_failed_models"])
    layer2 = None if args.fast else fetch.layer2(
        failed, args.days, workspace, data.THRESHOLDS["audit_max_hours"])

    out = schema.build(layer1, layer2, failed, args.days, args.fast, workspace)
    out["analysis"]["fetch_errors"] = fetch.collect_errors(layer1, layer2)
    out["analysis"]["validation"] = schema.validate(out)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
