# -*- coding: utf-8 -*-
"""键名兼容层：bl 原始 JSON（metricName/aggMethod/points[].value|timestamp 等）
与归一化结构互转。所有取数结果先过本层，上层只消费归一化结构。
"""
__all__ = ['normalize_overview', 'normalize_errors', 'normalize_metrics', 'normalize_models']



def pick(d, keys, default=None):
    """按候选键顺序取第一个非 None 值。"""
    if not isinstance(d, dict):
        return default
    for k in keys:
        if d.get(k) is not None:
            return d[k]
    return default


def series_points(raw):
    """monitor metrics 原始/归一化两种形态 → [(timestamp_ms, value), ...]（按时间升序）。"""
    if not isinstance(raw, dict):
        return []
    series = raw.get("series") or raw.get("list") or []
    pts = []
    if isinstance(series, list):
        for s in series:
            for p in (s.get("points") or []):
                ts = pick(p, ["timestamp", "time", "ts"])
                val = pick(p, ["value", "count", "v"], 0)
                if ts is not None:
                    pts.append((int(ts), val or 0))
    pts.sort(key=lambda x: x[0])
    return pts


def peak_point(raw):
    """取非零最大值点 → (timestamp_ms, value) 或 None。"""
    pts = [p for p in series_points(raw) if p[1] > 0]
    return max(pts, key=lambda x: x[1]) if pts else None


def model_rows(raw):
    """monitor models → [{model, calls, failed, failed_percent, x4xx, x5xx}, ...]"""
    lst = (raw or {}).get("list") or []
    out = []
    for r in lst:
        out.append({
            "model": pick(r, ["model", "modelName", "name"]),
            "calls": pick(r, ["callCount", "calls", "total"], 0) or 0,
            "failed": pick(r, ["callFailedCount", "failed"], 0) or 0,
            "failed_percent": pick(r, ["callFailedPercent", "failedPercent"], 0.0) or 0.0,
            "x4xx": pick(r, ["call4xxErrorCount"], 0) or 0,
            "x5xx": pick(r, ["call5xxErrorCount"], 0) or 0,
        })
    return out


def error_rows(raw):
    """monitor errors → [{http_status, code, count, percent, message}, ...]"""
    lst = (raw or {}).get("list") or []
    out = []
    for r in lst:
        code = pick(r, ["errorCode", "code"])
        out.append({
            "http_status": pick(r, ["httpStatusCode", "status"]),
            "code": None if code in (None, "null", "") else code,
            "count": pick(r, ["callCount", "count"], 0) or 0,
            "percent": pick(r, ["callPercent", "percent"], 0.0) or 0.0,
            "message": pick(r, ["errorMessage", "message"]),
        })
    return out


def log_rows(raw):
    """log audit/inference list → [{request_id, http_status, code, message, api_key, client_ip,
    supported_inference_log, request, response}, ...]"""
    lst = (raw or {}).get("list") or []
    out = []
    for r in lst:
        out.append({
            "request_id": pick(r, ["requestId", "request_id", "id"]),
            "http_status": pick(r, ["httpStatusCode", "statusCode", "status"]),
            "code": pick(r, ["errorCode", "code"]),
            "message": pick(r, ["errorMessage", "message"]),
            "api_key": pick(r, ["apiKeyId", "apiKey", "api_key"]),
            "client_ip": pick(r, ["clientIp", "client_ip", "ip"]),
            "supported_inference_log": bool(pick(r, ["supportedInferenceLog"], False)),
            "request": pick(r, ["request", "requestBody"]),
            "response": pick(r, ["response", "responseBody"]),
        })
    return out


def quota_rows(raw):
    """quota check → [{model, rpm_used, rpm_limit, tpm_used, tpm_limit, status}, ...]"""
    lst = raw if isinstance(raw, list) else (raw or {}).get("list") or []
    out = []
    for r in lst:
        out.append({
            "model": pick(r, ["model", "modelName"]),
            "rpm_used": pick(r, ["rpmUsage", "rpmUsed"], 0) or 0,
            "rpm_limit": pick(r, ["rpmLimit"], 0) or 0,
            "tpm_used": pick(r, ["tpmUsage", "tpmUsed"], 0) or 0,
            "tpm_limit": pick(r, ["tpmLimit"], 0) or 0,
            "status": pick(r, ["status"]),
        })
    return out


def free_quota_rows(raw):
    """usage free → [{model, type, remaining, total}, ...]"""
    lst = raw if isinstance(raw, list) else (raw or {}).get("list") or []
    out = []
    for r in lst:
        remaining = pick(r, ["remaining", "remainingQuota", "left"])
        total = pick(r, ["total", "totalQuota", "quota"])
        if remaining is None or total is None:
            continue
        out.append({
            "model": pick(r, ["model", "modelName"]),
            "type": pick(r, ["type", "modality"]),
            "remaining": remaining,
            "total": total,
        })
    return out


def alert_rules(raw):
    """alert list → [{rule_id, name, models, enabled}, ...]"""
    lst = (raw or {}).get("list") or []
    out = []
    for r in lst:
        out.append({
            "rule_id": pick(r, ["ruleId", "id", "templateId"]),
            "name": pick(r, ["ruleName", "name"]),
            "models": r.get("models") or [],
            "enabled": bool(pick(r, ["enabled"], True)),
        })
    return out


def log_switches(raw):
    """log status → {audit: 'On'/'Off'/None, inference: ...}"""
    if not isinstance(raw, dict):
        return {"audit": None, "inference": None}

    def sw(node):
        if not isinstance(node, dict):
            return None
        on = pick(node, ["switch", "switchStatus", "openStatus", "enabled"])
        if isinstance(on, bool):
            return "On" if on else "Off"
        if isinstance(on, str):
            return on
        return None

    return {
        "audit": sw(raw.get("audit")) or sw(raw.get("auditLog")),
        "inference": sw(raw.get("inference")) or sw(raw.get("inferenceLog")),
    }


def delivery_switch(raw):
    if not isinstance(raw, dict):
        return None
    on = pick(raw, ["deliverySwitch", "switch", "enabled"])
    if isinstance(on, bool):
        return "On" if on else "Off"
    return on
if __name__ == "__main__":
    import sys
    print("normalize: library module imported by stability_insight.py, not a standalone script", file=sys.stderr)
    sys.exit(0)

