# -*- coding: utf-8 -*-
"""单一事实源：链接表、阈值常量、CAUSE_META 定性规则、PARAM_RULES 参数级诊断规则、模态→URL 字段表。

SKILL.md 散文中的规则表是本文的人类可读镜像；两者不一致时以本文件（脚本）为准。
"""
__all__ = ['LINKS', 'THRESHOLDS', 'CAUSE_META', 'PARAM_RULES', 'MODALITY_URL_FIELDS']


# ---------------------------------------------------------------- 文档链接（links[] 白名单）
LINKS = {
    "rate_limit": "https://help.aliyun.com/zh/model-studio/rate-limit",
    "error_code": "https://help.aliyun.com/zh/model-studio/error-code",
    "model_telemetry": "https://help.aliyun.com/zh/model-studio/model-telemetry",
    "model_monitoring": "https://help.aliyun.com/zh/model-studio/model-monitoring",
    "new_free_quota": "https://help.aliyun.com/zh/model-studio/new-free-quota",
    "model_deployment": "https://help.aliyun.com/zh/model-studio/model-deployment-introduction",
    "context_cache": "https://help.aliyun.com/zh/model-studio/context-cache",
    "model_deprecation": "https://help.aliyun.com/zh/model-studio/model-deprecation",
    "cloud_monitor": "https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor",
}

# ---------------------------------------------------------------- 阈值常量
THRESHOLDS = {
    "sporadic_percent": 0.01,      # 偶发占比门槛：<1%
    "sporadic_abs": 100,           # 偶发绝对次数门槛：<100
    "todo_429_share": 0.05,        # 偶发模型写进 todos 需占 429 总量 >=5%
    "free_quota_show": 0.20,       # usage free 只展示剩余 <=20%
    "audit_max_hours": 168,        # 审计日志最多回溯小时
    "audit_sample_rows": 3,        # 每状态码采样条数（CLI 默认每页 20 行）
    "max_failed_models": 5,        # 下钻失败模型上限
    "todos_max": 8,
    "action_steps_min": 3,
    "action_steps_max": 6,
    "alert_level_percent": 0.05,   # 失败率 >=5% -> alert
    "warn_level_percent": 0.01,    # 失败率 >=1% -> warning
}

# ---------------------------------------------------------------- CAUSE_META：定性优先级（从高到低）
# key / label（定性结论）/ owner（待办该找谁）/ link（LINKS 键）/ caution（提醒）
CAUSE_META = [
    {"key": "model_not_found", "label": "模型名/地域不对", "owner": "业务研发",
     "link": "error_code", "caution": "模型目录查不到时给最接近的在售模型名，不要猜哈希后缀"},
    {"key": "arrearage", "label": "欠费/服务停用", "owner": "采购财务",
     "link": "error_code", "caution": "Arrearage(400) 才是欠费；429 不是欠费"},
    {"key": "not_activated", "label": "未开通", "owner": "业务研发",
     "link": "error_code", "caution": "未开通改参数无效，不要建议调参"},
    {"key": "permission", "label": "权限或 API Key 不对", "owner": "平台运维",
     "link": "error_code", "caution": None},
    {"key": "audio_content", "label": "音频内容不合格（无人声/空音频）", "owner": "业务研发",
     "link": "error_code", "caution": "素材问题，不要建议改请求参数"},
    {"key": "format", "label": "文件格式/编码不支持", "owner": "业务研发",
     "link": "error_code", "caution": "素材问题，不要建议改请求参数"},
    {"key": "quota_exhausted", "label": "额度或 TPM 用尽（限流）", "owner": "平台运维",
     "link": "rate_limit", "caution": "提额或 PTU 是写操作，只写进建议由人执行"},
    {"key": "rate_overload", "label": "瞬时过载或超频（限流）", "owner": "业务研发",
     "link": "rate_limit", "caution": "退避重试、削峰；不要建议提额"},
    {"key": "throttling_unspecified", "label": "限流或额度不足（429，平台未返回错误码）", "owner": "平台运维",
     "link": "rate_limit", "caution": "用 quota history 与 429 子码构成区分：Token/额度码主导=额度触顶，ServiceOverloaded 主导=瞬时过载"},
    {"key": "platform_error", "label": "平台侧异常", "owner": "阿里云技术支持",
     "link": "model_telemetry", "caution": None},
    {"key": "param_mismatch", "label": "请求参数不符", "owner": "业务研发",
     "link": "error_code", "caution": "InvalidParameter 只是错误类型，先排除未开通/素材语义"},
    {"key": "url_endpoint", "label": "base_url / 调用端点不匹配", "owner": "业务研发",
     "link": "error_code", "caution": "url error, please check url 是模型类型与端点不匹配，不是文件地址错"},
    {"key": "url_file", "label": "文件 URL 问题", "owner": "业务研发",
     "link": "error_code", "caution": "按模型输入模态锁定字段；拿不到请求体时列出候选字段并声明"},
    {"key": "no_detail", "label": "平台无错误明细", "owner": "阿里云技术支持",
     "link": "error_code", "caution": "WebSocket 场景抓建连响应头与首个 error；异步任务场景查任务详情"},
]

CAUSE_BY_KEY = {c["key"]: c for c in CAUSE_META}

# 429 细分：额度/TPM 用尽 vs 瞬时过载
QUOTA_EXHAUSTED_MARKERS = ("Throttling.ResourceExhausted", "insufficient_quota", "Allocated quota exceeded")
RATE_OVERLOAD_MARKERS = ("Throttling.ServiceOverloaded", "Requests rate limit exceeded")

# 未开通语义
NOT_ACTIVATED_MARKERS = ("The product is not activated", "please confirm that you have activated")
# 权限语义
PERMISSION_CODES = ("InvalidApiKey", "AccessDenied", "Forbidden", "PermissionDenied")
# 素材语义
AUDIO_MARKERS = ("ASR_RESPONSE_HAVE_NO_WORDS", "have no audio")
FORMAT_CODES = ("UNSUPPORTED_FORMAT",)
# URL 分流
URL_ENDPOINT_MARKERS = ("url error, please check url",)
URL_FILE_MARKERS = ("The provided URL does not appear to be valid", "Wrong Content-Type of multimodal url")

# ---------------------------------------------------------------- 模态 → URL 字段表
MODALITY_URL_FIELDS = {
    "realtime_audio": ["base_url"],          # 实时语音（WebSocket）
    "audio_file": ["audio_url", "file_urls"],  # 音频/文件输入
    "video_only": ["video_url"],
    "image_only": ["image_url"],
    "text_only": ["base_url"],
}
# usage free / 模型目录的 type 字段 → 模态键（拿不到时为 unknown，列候选字段并声明）
TYPE_TO_MODALITY = {
    "Audio": "audio_file",
    "Multimodal": "image_only",   # 多模态默认按图片+视频候选处理，见 classify
    "Text": "text_only",
}
MULTIMODAL_CANDIDATE_FIELDS = ["image_url", "video_url"]

# ---------------------------------------------------------------- PARAM_RULES：参数级诊断
# 每条：when（errorCode 精确或 message 包含）→ parameter / issue / fix。
# provenance 标注证据来源；含 "待补证" 的规则表示尚无真实请求体样本，仅按官方错误码文档模式建立。
PARAM_RULES = [
    {"when": {"code": "InvalidParameter", "msg_contains": "url"},
     "parameter": "<按模态锁定：image_url / video_url / audio_url / file_urls / base_url>",
     "issue": "URL 类参数与模型输入模态或调用端点不匹配",
     "fix": "按模态换字段或换端点（多模态 multimodal-generation，纯文本 text-generation）",
     "provenance": "官方错误码文档 error-code#error-url 模式；待真实请求体样本补证"},
    {"when": {"code": "InvalidParameter", "msg_contains": "max_tokens"},
     "parameter": "max_tokens", "issue": "超出模型允许范围", "fix": "按模型目录上限调整",
     "provenance": "官方错误码文档模式；待真实请求体样本补证"},
    {"when": {"code": "InvalidParameter", "msg_contains": "temperature"},
     "parameter": "temperature", "issue": "取值超出 [0, 2) 等模型允许范围", "fix": "调整到模型允许区间",
     "provenance": "官方错误码文档模式；待真实请求体样本补证"},
    {"when": {"code": "ASR_RESPONSE_HAVE_NO_WORDS"},
     "parameter": None, "issue": "音频无人声/空音频（素材问题）", "fix": "更换素材，不改请求参数",
     "provenance": "SKILL 研判口径（素材问题不改参数）"},
    {"when": {"code": "UNSUPPORTED_FORMAT"},
     "parameter": None, "issue": "文件格式/编码不支持（素材问题）", "fix": "转成模型支持格式，不改请求参数",
     "provenance": "SKILL 研判口径（素材问题不改参数）"},
]

# ---------------------------------------------------------------- owner 兜底
DEFAULT_OWNER = "平台运维"
if __name__ == "__main__":
    import sys
    print("data: library module imported by stability_insight.py, not a standalone script", file=sys.stderr)
    sys.exit(0)

