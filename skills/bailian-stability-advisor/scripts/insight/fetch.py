# -*- coding: utf-8 -*-
"""两层取数编排：全部经 bl CLI（显式 --output json，兼容 2.5.x 默认 text）。
只读：不执行任何写命令。单命令失败/超时不中断整体，记入 fetch_errors。"""

import json
import os
import shutil
import subprocess

from . import normalize as nz

TIMEOUT = 45
BL_BIN = os.environ.get("BL_BIN") or shutil.which("bl") or "bl"


class FetchError(RuntimeError):
    pass


def load_config(path):
    """只读 access_token / workspace_id 做登录态与默认空间判断；不登录、不碰 AK/SK。"""
    cfg = {}
    try:
        with open(os.path.expanduser(path), "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        return cfg
    return cfg


def check_login(cfg):
    return bool(cfg.get("access_token") or cfg.get("api_key"))


NETWORK_MARKERS = ("ECONNRESET", "ETIMEDOUT", "EAI_AGAIN", "Network request failed", "timeout>")


def run_bl(args, timeout=TIMEOUT, retries=1):
    """执行 bl 子命令；返回解析后的 JSON，或带 _error 的 dict（不抛异常）。
    全部为只读命令；网络类错误原样重试一次（不改参数），其余错误不重试。"""
    cmd = [BL_BIN] + list(args) + ["--output", "json", "--timeout", str(timeout)]
    result = None
    for attempt in range(retries + 1):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 20)
        except subprocess.TimeoutExpired:
            result = {"_error": "timeout>%ss" % timeout, "_cmd": " ".join(cmd[1:])}
            if attempt < retries:
                continue
            return result
        if p.returncode != 0:
            err = (p.stderr or p.stdout or "").strip()[:300]
            result = {"_error": err, "_cmd": " ".join(cmd[1:])}
            if attempt < retries and any(mk in err for mk in NETWORK_MARKERS):
                continue
            return result
        try:
            return json.loads(p.stdout)
        except ValueError:
            return {"_error": "non-JSON output", "_raw": p.stdout[:300]}
    return result


def _ws(args, workspace):
    if workspace:
        return list(args) + ["--workspace-id", workspace]
    return list(args)


def layer1(days, workspace=None):
    """首层五件套。monitor metrics 必须带 --metric（实测缺省报错）。"""
    return {
        "overview": run_bl(_ws(["monitor", "overview", "--days", str(days)], workspace)),
        "errors": run_bl(_ws(["monitor", "errors", "--days", str(days)], workspace)),
        "trend": run_bl(_ws(["monitor", "metrics", "--metric", "model_call_count",
                             "--days", str(days)], workspace)),
        "models": run_bl(_ws(["monitor", "models", "--days", str(days)], workspace)),
        "usage": run_bl(_ws(["usage", "summary"], workspace)),
    }


def failed_models(models_raw, limit):
    rows = nz.model_rows(models_raw)
    rows = [r for r in rows if r["failed"] > 0]
    rows.sort(key=lambda r: -r["failed"])
    return rows[:limit]


def layer2(models, days, workspace=None, max_th_hours=None):
    """第二层深挖：逐失败模型下钻 + 全局交叉核对。
    峰值定位两步走：先 step 86400 锁峰值日，再对该日显式窗口查小时级 429
    （--days 直查小时序列的时间戳不对齐全小时，实测会与显式窗口口径冲突）。"""
    hours = min(days * 24, max_th_hours or 168)
    per_model = {}
    for m in models:
        name = m["model"]
        daily = run_bl(_ws(["monitor", "metrics", "--metric", "model_call_failed_count",
                            "--model", name, "--step", "86400", "--days", str(days)], workspace))
        peak_day = _peak_day_bj(daily)
        hourly_args = ["monitor", "metrics", "--metric", "model_call_429_count",
                       "--model", name, "--step", "3600"]
        if peak_day:
            hourly_args += ["--start-time", "%sT00:00:00+08:00" % peak_day,
                            "--end-time", "%sT00:00:00+08:00" % _next_day(peak_day)]
        else:
            hourly_args += ["--days", str(days)]
        entry = {
            "daily": daily,
            "peak_day": peak_day,
            "hourly429": run_bl(_ws(hourly_args, workspace)),
            "errors": run_bl(_ws(["monitor", "errors", "--model", name, "--days", str(days)], workspace)),
            "audit": {},
            "inference": {},
        }
        for sc in ("CLIENT_ERROR", "SERVER_ERROR"):
            # 斜杠简写仅文档可读；字面执行必须两值各跑一次（实测斜杠报错）
            entry["audit"][sc] = run_bl(_ws(
                ["log", "audit", "list", "--model", name, "--status-code", sc,
                 "--hours", str(hours), "--max-results", "3"], workspace))
            inf = run_bl(_ws(
                ["log", "inference", "list", "--model", name, "--status-code", sc,
                 "--max-results", "3"], workspace))
            entry["inference"][sc] = inf
            for row in nz.log_rows(inf):
                if row["supported_inference_log"] and row["request_id"]:
                    entry["inference"].setdefault("detail", {})[row["request_id"]] = run_bl(
                        _ws(["log", "inference", "get", "--request-id", row["request_id"]], workspace))
        per_model[name] = entry
    cross = {
        "quota_check": run_bl(_ws(["quota", "check", "--period", "5"], workspace)),
        "quota_history": run_bl(_ws(["quota", "history"], workspace)),
        "alert_list": run_bl(_ws(["alert", "list"], workspace)),
        "alert_history": run_bl(_ws(["alert", "history"], workspace)),
        "alert_templates": run_bl(_ws(["alert", "template", "list"], workspace)),
        "log_status": run_bl(_ws(["log", "status"], workspace)),
        "delivery": run_bl(_ws(["monitor", "delivery", "status"], workspace)),
        "free": run_bl(_ws(["usage", "free"], workspace)),
        "token_plan": run_bl(_ws(["usage", "token-plan"], workspace)),
    }
    return {"per_model": per_model, "cross": cross}


def _peak_day_bj(daily_raw):
    """日级失败序列最大值点 → 'YYYY-MM-DD'（北京时间）；无非零点返回 None。"""
    from datetime import datetime, timezone, timedelta
    pts = [p for p in normalize_peak_points(daily_raw) if p[1] > 0]
    if not pts:
        return None
    ts = max(pts, key=lambda x: x[1])[0]
    bj = timezone(timedelta(hours=8))
    return datetime.fromtimestamp(ts / 1000, tz=bj).strftime("%Y-%m-%d")


def _next_day(day):
    from datetime import datetime, timedelta
    return (datetime.strptime(day, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")


def normalize_peak_points(raw):
    from . import normalize as _nz
    return _nz.series_points(raw)


def collect_errors(*blobs):
    """递归收集带 _error 的取数失败项 → {cmd: error}。"""
    out = {}

    def walk(node, path):
        if isinstance(node, dict):
            if "_error" in node:
                out[node.get("_cmd", path)] = node["_error"]
            for k, v in node.items():
                if k != "_error":
                    walk(v, "%s.%s" % (path, k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, "%s[%d]" % (path, i))

    for b in blobs:
        walk(b, "$")
    return out
