# -*- coding: utf-8 -*-
"""CAUSE_META 执行体：按 SKILL「必须具体到哪个模型、哪个参数」的 9 条优先级定性，
只看该模型最高频错误码；URL 类报错先按报错原文分流。"""

from . import data
from .normalize import pick

__all__ = ['classify_model']


def top_error(error_rows):
    """最高频错误码行（按 count 取最大），避免个别错误码盖过整体。"""

    rows = [r for r in error_rows if r.get("count")]
    return max(rows, key=lambda r: r["count"]) if rows else None


def _has(msg, markers):
    low = (msg or "").lower()
    return any(m.lower() in low for m in markers)


def url_field_diagnosis(modality_key, request_body):
    """URL 文件类报错：按模态锁定字段；拿不到请求体时列候选并声明。"""
    if modality_key == "Multimodal" or modality_key is None:
        return {
            "parameter": "/".join(data.MULTIMODAL_CANDIDATE_FIELDS),
            "issue": "文件 URL 问题；模型同时支持图片和视频",
            "fix": "平台未保留请求体时无法判断本次带的是哪个，逐个核对 "
                   + "/".join(data.MULTIMODAL_CANDIDATE_FIELDS),
        }
    fields = data.MODALITY_URL_FIELDS.get(
        data.TYPE_TO_MODALITY.get(modality_key, "text_only"), ["base_url"])
    if request_body:
        hit = [f for f in fields if isinstance(request_body, dict) and f in request_body]
        if hit:
            return {"parameter": hit[0], "issue": "该字段当前值不合法或不可达",
                    "fix": "核对 %s 当前值与可访问性" % hit[0]}
    return {"parameter": "/".join(fields), "issue": "文件 URL 问题",
            "fix": "核对 %s 字段取值" % "/".join(fields)}


def classify_model(model, in_catalog, error_rows, modality_key=None, request_body=None):
    """返回 {key, label, owner, link, caution, parameter, value, issue, fix}。"""
    te = top_error(error_rows)
    code = (te or {}).get("code") or ""
    msg = (te or {}).get("message") or ""
    status = (te or {}).get("http_status")

    def cause(key, **extra):
        meta = data.CAUSE_BY_KEY[key]
        out = {"key": key, "label": meta["label"], "owner": meta["owner"],
               "link": meta["link"], "caution": meta["caution"],
               "parameter": None, "value": None, "issue": None, "fix": None}
        out.update(extra)
        return out

    # 1 模型目录查不到
    if not in_catalog:
        return cause("model_not_found", issue="模型不在 monitor models 目录中",
                     fix="核对模型名/地域，给最接近的在售模型名")
    # 2 欠费/停用
    if code in ("Arrearage", "OUT_OF_SERVICE"):
        return cause("arrearage")
    # 3 未开通
    if _has(msg, data.NOT_ACTIVATED_MARKERS):
        return cause("not_activated", issue="报错原文：%s" % msg[:120],
                     fix="先开通模型，改参数无效")
    # 4 权限
    if code in data.PERMISSION_CODES or "permission" in code.lower():
        return cause("permission")
    # 5 音频内容
    if code in ("ASR_RESPONSE_HAVE_NO_WORDS",) or _has(msg, ("have no audio",)):
        return cause("audio_content")
    # 6 格式
    if code in data.FORMAT_CODES:
        return cause("format")
    # URL 分流（优先于 7/8，因为 url 类报错常挂 InvalidParameter/400）
    if _has(msg, data.URL_ENDPOINT_MARKERS):
        return cause("url_endpoint",
                     parameter="base_url / 调用端点",
                     issue="模型类型与调用端点不匹配，不是文件地址错",
                     fix="多模态用 MultiModalConversation.call()/multimodal-generation，"
                         "纯文本用 Generation.call()/text-generation；同时检查 DashScope SDK 版本")
    if _has(msg, data.URL_FILE_MARKERS):
        d = url_field_diagnosis(modality_key, request_body)
        return cause("url_file", **d)
    # 7 429 / 5xx
    if status == 429 or code.startswith("Throttling") or code in ("limit_requests", "insufficient_quota"):
        if code in data.QUOTA_EXHAUSTED_MARKERS or _has(msg, data.QUOTA_EXHAUSTED_MARKERS):
            return cause("quota_exhausted", issue="错误码 %s：额度或 TPM 用尽" % (code or "429(无错误码)"),
                         fix="提额或 PTU（写操作，人执行）；或错峰/批量推理")
        if code in data.RATE_OVERLOAD_MARKERS or _has(msg, data.RATE_OVERLOAD_MARKERS):
            return cause("rate_overload", issue="错误码 %s：瞬时过载或超频" % code,
                         fix="退避重试、削峰")
        # 429 但无明确子语义（含平台未返回错误码）：按该模型 429 子码构成再分
        if code and ("Token" in code):
            return cause("quota_exhausted", issue="错误码 %s：token 限流" % code,
                         fix="提额或 PTU（写操作，人执行）；或压缩输入输出长度")
        if not code:
            quota_family = sum(r["count"] for r in error_rows
                               if r["code"] in data.QUOTA_EXHAUSTED_MARKERS
                               or (r["code"] and "Token" in r["code"]))
            rate_family = sum(r["count"] for r in error_rows
                              if r["code"] in data.RATE_OVERLOAD_MARKERS
                              or r["code"] == "limit_requests")
            if quota_family and quota_family >= rate_family:
                return cause("quota_exhausted",
                             issue="最高频为 429(平台未返回错误码)；429 子码构成中额度/token 限流 %s 次 ≥ 超频 %s 次"
                                   % (format(quota_family, ","), format(rate_family, ",")),
                             fix="提额或 PTU（写操作，人执行）；或错峰/批量推理/压缩长度")
            if rate_family:
                return cause("rate_overload",
                             issue="最高频为 429(平台未返回错误码)；429 子码构成中超频 %s 次主导"
                                   % format(rate_family, ","),
                             fix="退避重试、削峰")
            return cause("throttling_unspecified",
                         issue="429 且平台未返回错误码，子码构成无有效信号",
                         fix="结合 quota history 判断：无下调记录多为默认配额触顶，错峰或提额")
        return cause("rate_overload", issue="429 族（%s）：限流或额度不足" % (code or "平台未返回错误码"),
                     fix="结合 quota history 判断：无下调记录多为默认配额触顶，错峰/提额")
    if isinstance(status, int) and status >= 500:
        return cause("platform_error", issue="%s 平台侧异常" % status)
    # 8 参数不符
    if code in ("InvalidParameter", "BadRequest"):
        return cause("param_mismatch", issue="错误码 %s，报错原文：%s" % (code, msg[:120]),
                     fix="按报错指名的参数核对当前值")
    # 9 只有 400 且无错误码
    if status == 400 and not code:
        return cause("no_detail",
                     issue="平台无错误明细",
                     fix="WebSocket 场景重连并抓建连响应头与首个 error，核对 URL 里的 model 与鉴权头；"
                         "异步任务场景查任务详情")
    # 兜底：有失败但语义不明
    return cause("no_detail", issue="错误码 %s 语义未覆盖" % (code or status),
                 fix="按错误码总览文档人工核对")


def severity_level(failed_percent, failed_count, th):
    if failed_percent >= th["alert_level_percent"] or failed_count >= 10000:
        return "alert"
    if failed_percent >= th["warn_level_percent"] or failed_count >= th["sporadic_abs"]:
        return "warning"
    return "info"


def is_sporadic(failed_percent, failed_count, th):
    return failed_percent < th["sporadic_percent"] and failed_count < th["sporadic_abs"]
if __name__ == "__main__":
    import sys
    print("classify: library module imported by stability_insight.py, not a standalone script", file=sys.stderr)
    sys.exit(0)

