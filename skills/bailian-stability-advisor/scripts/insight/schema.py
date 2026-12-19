# -*- coding: utf-8 -*-
"""StabilityInsightData 组装与硬约束校验。
可数约束（条数/排序/链接白名单/contentAvailable 标记）在此确定性执行；
措辞与客户视角改写留给宿主 LLM（见 SKILL「执行建议的写法」）。"""

from datetime import datetime, timezone, timedelta

from . import classify as cl
from . import data
from . import normalize as nz
from . import param_rules as pr

BJ = timezone(timedelta(hours=8))
PRIO_ORDER = {"P0": 0, "P1": 1, "P2": 2}


def _fmt_ts(ms):
    return datetime.fromtimestamp(ms / 1000, tz=BJ).strftime("%m-%d %H:%M")


def _pct(x):
    return "%.2f%%" % (x * 100)


def _err(blob):
    return isinstance(blob, dict) and "_error" in blob


def build(layer1, layer2, failed_rows, days, fast, workspace, thresholds=None):
    th = thresholds or data.THRESHOLDS
    models_all = nz.model_rows(layer1.get("models"))
    catalog = {r["model"] for r in models_all}
    global_errors = nz.error_rows(layer1.get("errors"))
    global_429 = sum(r["count"] for r in global_errors if r["http_status"] == 429)

    per_model = (layer2 or {}).get("per_model", {})
    cross = (layer2 or {}).get("cross", {})

    recommendations, todos, drilled, deep_missing = [], [], [], []
    if fast:
        deep_missing.append("fast 模式：跳过全部下钻（峰值时段/报错原文/请求采样/交叉核对）")

    for m in failed_rows:
        name = m["model"]
        drilled.append(name)
        l2 = per_model.get(name)
        errors = nz.error_rows((l2 or {}).get("errors")) if l2 else [
            r for r in global_errors]  # fast 模式退化为全局构成
        te = cl.top_error(errors)
        modality = next((r.get("type") for r in nz.free_quota_rows(cross.get("free"))
                         if r.get("model") == name), None) if cross else None

        # 采样与请求正文
        diagnostics = []
        sample_keys, sample_ips = [], []
        if l2:
            for sc in ("CLIENT_ERROR", "SERVER_ERROR"):
                for row in nz.log_rows(l2["audit"].get(sc)) + nz.log_rows(l2["inference"].get(sc)):
                    if row.get("api_key") and row["api_key"] not in sample_keys:
                        sample_keys.append(row["api_key"])
                    if row.get("client_ip") and row["client_ip"] not in sample_ips:
                        sample_ips.append(row["client_ip"])
                    detail = (l2["inference"].get("detail") or {}).get(row["request_id"]) or {}
                    body_req = row.get("request") or detail.get("request")
                    body_resp = row.get("response") or detail.get("response")
                    pd = pr.diagnose(row.get("code"), row.get("message"), body_req)
                    diagnostics.append({
                        "model": name,
                        "requestId": row.get("request_id"),
                        "httpStatus": row.get("http_status"),
                        "errorCode": row.get("code"),
                        "errorMessage": row.get("message"),
                        "contentAvailable": body_req is not None or body_resp is not None,
                        "request": body_req, "response": body_resp,
                        "parameter": (pd or {}).get("parameter"),
                        "value": (pd or {}).get("value"),
                        "issue": (pd or {}).get("issue"),
                        "fix": (pd or {}).get("fix"),
                    })
            if not diagnostics:
                deep_missing.append("%s：审计/推理日志无采样（失败超出 168h 保留期或开关关闭），"
                                    "证据只到错误码粒度" % name)
        else:
            deep_missing.append("%s：未下钻，无失败请求采样" % name)

        cause = cl.classify_model(name, name in catalog, errors, modality,
                                  request_body=diagnostics[0]["request"] if diagnostics else None)
        peak = nz.peak_point((l2 or {}).get("hourly429")) if l2 else None
        model_429 = sum(r["count"] for r in errors if r["http_status"] == 429)
        sporadic = cl.is_sporadic(m["failed_percent"], m["failed"], th)
        level = "info" if sporadic else cl.severity_level(m["failed_percent"], m["failed"], th)

        evidence = ["失败率 %s（%s/%s 次）" % (_pct(m["failed_percent"]),
                                              format(m["failed"], ","), format(m["calls"], ","))]
        if peak:
            evidence.append("峰值时段 %s，%s 次 429" % (_fmt_ts(peak[0]), format(peak[1], ",")))
        if te:
            evidence.append("最高频错误码 %s（%s 次，占失败 %s）"
                            % (te["code"] or "%s(无错误码)" % te["http_status"],
                               format(te["count"], ","), _pct(te["percent"])))
        for d in diagnostics[:2]:
            if d["requestId"]:
                evidence.append("requestId %s" % d["requestId"])
        if sample_keys:
            evidence.append("来源 API Key：%s" % "、".join(sample_keys[:2]))
        if sample_ips:
            evidence.append("客户端 IP：%s" % "、".join(sample_ips[:2]))

        links = [data.LINKS[cause["link"]]]
        steps = [
            "排查范围：近 %d 天失败集中在 %s（失败率 %s），%s。"
            % (days, name, _pct(m["failed_percent"]),
               ("峰值时段 %s" % _fmt_ts(peak[0])) if peak else "失败分布见监控"),
            "调用方：%s；请找对应业务负责人确认该时段业务是否仍在使用。"
            % (("来源 API Key %s" % "、".join(sample_keys[:2])) if sample_keys
               else ("客户端 IP %s" % "、".join(sample_ips[:2])) if sample_ips
               else "失败超出日志保留期或采样为空，来源 Key 需抓客户端请求日志补证"),
            "具体问题：%s%s" % (evidence[0],
                                ("；" + evidence[-1]) if len(evidence) > 1 else ""),
            "改法：%s。" % (cause["fix"] or "按错误码总览文档核对后处理"),
            "验证：处理后重跑同窗口研判，失败率回落到 1% 以下算修好。",
            "参考文档：%s" % links[0],
        ]
        recommendations.append({
            "level": level, "title": "%s（%s）→ %s" % (name, _pct(m["failed_percent"]), cause["label"]),
            "problem": "近 %d 天该模型失败 %s 次，定性：%s。" % (days, format(m["failed"], ","), cause["label"]),
            "tags": [str(te["http_status"]) if te else "unknown",
                     (te or {}).get("code") or "no-error-code", cause["key"]],
            "caution": cause["caution"],
            "evidence": evidence, "links": links,
            "process": (["monitor models --days %d" % days,
                         "monitor errors --model %s --days %d" % (name, days)]
                        + (["monitor metrics --metric model_call_429_count --step 3600",
                            "log audit/inference list --status-code CLIENT_ERROR/SERVER_ERROR 各跑一次"]
                           if l2 else [])),
            "actionSteps": steps, "diagnostics": diagnostics,
        })

        # todos：偶发模型需占 429 总量 >=5% 才入待办
        share_ok = (global_429 and model_429 / float(global_429) >= th["todo_429_share"])
        if not sporadic or share_ok:
            prio = "P0" if level == "alert" else ("P1" if level == "warning" else "P2")
            todos.append({"priority": prio,
                          "title": "定位 %s 峰值调用方并确认业务性质" % name,
                          "action": "核对峰值时段来源 Key/客户端，确认批量任务或重试风暴后错峰/改批量推理",
                          "owner": "业务研发",
                          "evidence": evidence[-1] if len(evidence) > 1 else evidence[0],
                          "links": []})
            if cause["key"] in ("quota_exhausted",):
                todos.append({"priority": "P1", "title": "评估 %s 提额或 PTU" % name,
                              "action": "提额/PTU 为写操作，由人执行；先核对 quota history 有无下调记录",
                              "owner": "平台运维", "evidence": evidence[0],
                              "links": [data.LINKS["rate_limit"]]})
            elif cause["key"] in ("not_activated", "permission"):
                todos.append({"priority": "P1", "title": "处理 %s 的开通/权限" % name,
                              "action": cause["fix"] or "开通模型或修正 API Key 权限",
                              "owner": cause["owner"], "evidence": evidence[0], "links": links})

    # 交叉核对类 todos
    if cross:
        rules = nz.alert_rules(cross.get("alert_list"))
        covered = {mm for r in rules for mm in r["models"]}
        uncovered = [m["model"] for m in failed_rows if m["model"] not in covered]
        if uncovered:
            todos.append({"priority": "P1", "title": "为 %s 补建 429/5xx/失败率告警" % "、".join(uncovered[:3]),
                          "action": "补建告警规则为写操作，由人执行",
                          "owner": "平台运维",
                          "evidence": "现有 %d 条规则均未覆盖上述失败模型" % len(rules),
                          "links": [data.LINKS["model_telemetry"]]})
        if nz.delivery_switch(cross.get("delivery")) == "Off":
            todos.append({"priority": "P2", "title": "开启监控投递并接入云监控",
                          "action": "开启投递为写操作，由人执行", "owner": "平台运维",
                          "evidence": "monitor delivery status: Delivery Switch Off",
                          "links": [data.LINKS["cloud_monitor"]]})
        low = [r for r in nz.free_quota_rows(cross.get("free"))
               if r["total"] and r["remaining"] / float(r["total"]) <= th["free_quota_show"]]
        for r in low[:2]:
            todos.append({"priority": "P2", "title": "%s 免费额度剩余 %s" % (
                r["model"], _pct(r["remaining"] / float(r["total"]))),
                "action": "提醒使用方额度将尽，评估充值或切换", "owner": "采购财务",
                "evidence": "usage free：剩余 %s / %s" % (format(r["remaining"], ","),
                                                         format(r["total"], ",")),
                "links": [data.LINKS["new_free_quota"]]})

    todos.sort(key=lambda t: PRIO_ORDER.get(t["priority"], 9))
    todos = todos[:th["todos_max"]]

    # headline / summary
    if failed_rows:
        top = failed_rows[0]
        top_cause = recommendations[0]["title"].split("→ ")[-1] if recommendations else "待定"
        headline = "近 %d 天失败集中在 %s（失败率 %s），定性 = %s" % (
            days, top["model"], _pct(top["failed_percent"]), top_cause)
    else:
        headline = "近 %d 天无失败调用，稳定性正常" % days
    ov = layer1.get("overview") or {}
    ov_calls = nz.pick(ov, ["callCount", "totalCalls"], 0) or 0
    ov_failed = nz.pick(ov, ["callFailedCount", "failedCalls"], 0) or 0
    ov_rate = _pct(ov_failed / float(ov_calls)) if ov_calls else "—"
    summary = "总调用 %s，失败 %s，失败率 %s；下钻模型 %d 个；待办 %d 条。" % (
        format(ov_calls, ","), format(ov_failed, ","), ov_rate,
        len(drilled), len(todos))

    switches = nz.log_switches(cross.get("log_status")) if cross else {"audit": None, "inference": None}
    coverage = {
        "workspaces": [workspace or "默认空间"],
        "alert_rules": len(nz.alert_rules(cross.get("alert_list"))) if cross else None,
        "log_switches": switches,
        "delivery_switch": nz.delivery_switch(cross.get("delivery")) if cross else None,
        "audit_sampling": "默认 20 行 / 最多 168 小时，非全量",
    }
    analysis = {
        "days": days, "fast_mode": fast,
        "models_drilled": drilled,
        "deepDiveMissing": deep_missing,
        "fetch_errors": [],
    }
    return {"headline": headline, "summary": summary,
            "recommendations": recommendations, "todos": todos,
            "coverage": coverage, "analysis": analysis}


def validate(d, thresholds=None):
    """硬约束校验；返回违规列表（空 = 通过）。"""
__all__ = ['StabilityInsightData', 'validate']

    th = thresholds or data.THRESHOLDS
    v = []
    if not d.get("headline"):
        v.append("headline 为空")
    allowed = set(data.LINKS.values())
    for i, r in enumerate(d.get("recommendations", [])):
        n = len(r.get("actionSteps", []))
        if not th["action_steps_min"] <= n <= th["action_steps_max"]:
            v.append("recommendations[%d].actionSteps=%d 超出 %d-%d"
                     % (i, n, th["action_steps_min"], th["action_steps_max"]))
        for link in r.get("links", []):
            if link not in allowed:
                v.append("recommendations[%d] 链接不在白名单: %s" % (i, link))
        for j, dg in enumerate(r.get("diagnostics", [])):
            if "contentAvailable" not in dg:
                v.append("recommendations[%d].diagnostics[%d] 缺 contentAvailable" % (i, j))
    todos = d.get("todos", [])
    if len(todos) > th["todos_max"]:
        v.append("todos=%d 超过 %d" % (len(todos), th["todos_max"]))
    order = [PRIO_ORDER.get(t.get("priority"), 9) for t in todos]
    if order != sorted(order):
        v.append("todos 未按优先级排序")
    for t in todos:
        for link in t.get("links", []):
            if link not in allowed:
                v.append("todos 链接不在白名单: %s" % link)
    return v
if __name__ == "__main__":
    import sys
    print("schema: library module imported by stability_insight.py, not a standalone script", file=sys.stderr)
    sys.exit(0)

