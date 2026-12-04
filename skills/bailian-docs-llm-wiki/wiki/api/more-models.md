# more models

百炼平台除通用文本生成模型外，还提供一组面向特定任务的专用模型：意图理解（tongyi-intent-detect-v3）、机器翻译（Qwen-MT）、深度研究（Qwen-Deep-Research）、文字提取（Qwen-OCR）和界面交互（GUI-Plus）。这些模型大多复用 `chat/completions` 接口形态，但通过专属参数（如 `translation_options`、`min_pixels`/`max_pixels`、`output_format`）扩展能力，且在地域与 SDK 支持上存在明显差异。本页汇总各模型的调用方式、关键参数与限制，便于快速选型和接入。

## 支持的模型与能力概览

| 能力 | 模型名称 | 调用接口 | 可用地域 |
| --- | --- | --- | --- |
| 意图理解 / 工具选择 | `tongyi-intent-detect-v3` | OpenAI 兼容、DashScope | 北京、新加坡等（按业务空间域名） |
| 机器翻译 | `qwen-mt-plus` | OpenAI 兼容、DashScope | 北京、新加坡、美国（弗吉尼亚） |
| 深度研究报告 | `qwen-deep-research` | 仅 DashScope（Python SDK / HTTP） | 仅华北2（北京） |
| 图像文字提取 | `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr-2024-10-28`、`qwen-vl-ocr` | OpenAI 兼容、DashScope | 北京、新加坡、美国（弗吉尼亚） |
| GUI 界面交互 | `gui-plus`、`gui-plus-2026-02-26` | OpenAI 兼容、DashScope | 文档示例为北京地域 |

意图理解模型的规格与计费见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)：上下文长度 8,192 Token，最大输入 8,192、最大输出 1,024；输入 0.4 元/百万 Token，输出 1 元/百万 Token；开通百炼后 90 天内赠送 100 万 Token 免费额度。

> **注意**：[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 的说明区块中出现了 `Understanding.call(model='opennlu-v1', ...)` 的旧版 NLU 示例，与正文主推的 `tongyi-intent-detect-v3` + `chat.completions` 调用方式不一致。新接入请统一使用 `tongyi-intent-detect-v3`，`opennlu-v1` 属遗留接口，不建议在新项目中使用。

## 接入准备与请求地址

所有模型均需先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时还需安装对应 SDK。**各地域的 API Key 不通用**。

推荐使用业务空间专属域名（性能与稳定性更好），`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
# OpenAI 兼容 base_url
北京：      https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：    https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：  https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1

# DashScope base_http_api_url（北京）
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1
```

旧域名 `https://dashscope.aliyuncs.com`、`https://dashscope-intl.aliyuncs.com` 仍可用，但建议迁移。

## 各模型的关键参数与用法

### 意图理解：tongyi-intent-detect-v3

通过 System Message 切换两种工作模式，无需额外请求字段。

**模式一：同时输出意图标签与函数调用**。System Message 必须包含工具 JSON 列表并以 `Response in INTENT_MODE.` 结尾：

```text
You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{工具信息JSON}
Response in INTENT_MODE.
```

工具信息采用 `name` / `description` / `parameters`（JSON Schema）结构。响应为带标签的文本，需自行解析：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

用正则分别提取 `<tags>`、`<tool_call>`、`<content>`，再对 `tool_call` 做 `json.loads`。注意这是**纯文本输出**，不是 OpenAI 标准的 `tool_calls` 字段。

**模式二：只输出意图标签**。System Message 传入 `{"意图key": "意图描述"}` 字典，并要求 `Just reply with the chosen tag.`，模型直接返回单个标签字符串（如 `alarm_set`）。适合做路由分流。

### 机器翻译：Qwen-MT

核心参数是 `translation_options`，详见 [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md)。待翻译文本放在最后一条 User Message 中。

| 字段 | 说明 |
| --- | --- |
| `source_lang` | 源语言，如 `Chinese`；支持 `auto` 自动检测 |
| `target_lang` | 目标语言，如 `English` |
| `terms` | 术语干预，数组元素为 `{"source": "...", "target": "..."}` |
| `tm_list` | 翻译记忆，提供历史平行句对以对齐风格与译法 |

Python SDK 需放入 `extra_body`；Node.js SDK 与 curl 作为顶层参数传递：

```python
completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "我看到这个视频后没有笑"}],
    extra_body={"translation_options": {
        "source_lang": "Chinese",
        "target_lang": "English",
        "terms": [{"source": "石墨烯", "target": "graphene"}]
    }}
)
```

### 深度研究：Qwen-Deep-Research

两阶段调用流程，参数与响应结构见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)：

1. **反问确认**：传入宽泛的研究主题，模型流式返回澄清式问题。
2. **深入研究**：将第一步的 assistant 回复与用户的补充回答一并回传，模型执行规划 → 联网搜索 → 生成报告。

关键参数 `output_format`：

- `model_detailed_report`（默认）：完整深度报告，约 6000 Token。
- `model_summary_report`：摘要报告，约 1500–2000 Token。

响应中 `output.message.phase` 标识阶段：`answer`、`ResearchPlanning`、`WebResearch`、`KeepAlive`；`status` 取值包括 `typing`、`finished`、`streamingQueries`、`streamingWebResult`、`WebResultFinished`。引用来源在 `extra.deep_research.research` 下：`references`（回答阶段的引用）与 `webSites`（搜索阶段访问的网页），均含 `title`、`url`、`description`、`index_number`。搜索轮数 `id` 范围 1–15。

> **注意**：该模型**仅支持华北2（北京）地域**，且**仅支持 Python DashScope SDK 与 HTTP 调用**，不支持 Java SDK 和 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)——与其他 more models 的接入方式不同，不要直接套用 `OpenAI(base_url=...)` 的写法。另外原文响应示例中的字段拼写为 `fininshed` / `fininshed_reason`，而参数说明写作 `finished` / `finished_reason`，解析时建议对两种拼写做兼容处理。

### 文字提取：Qwen-OCR

User Message 的 `content` 为数组，混合 `image_url` 与 `text` 两类元素。若不传 `text`，默认 Prompt 为 `Please output only the text content from the image without any additional descriptions or formatting.`（提取全部文本）；传入自定义 Prompt 可做结构化抽取（如车票字段转 JSON）。完整参数见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。

像素阈值直接影响 Token 消耗与识别精度，**不同代际模型的换算基数不同**：

| 模型 | 每 Token 像素 | `min_pixels` 默认/最小 | `max_pixels` 默认 | `max_pixels` 上限 |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072（3×32×32） | 8388608（8192×32×32） | 30720000 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136（4×28×28） | 6422528（8192×28×28） | 23520000 |

`max_tokens` 默认值与上限：`qwen3.5-ocr` 为 32768；`qwen-vl-ocr` 为 4096（如需 4097–8192，须联系商务经理申请，并提供主账号 ID、图像类型、模型名称、预计 QPS 与日请求量、超长请求占比）；`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr-2024-10-28` 取模型最大输出长度。

采样参数默认值偏确定性：`temperature=0.01`、`top_p=0.001`、`top_k=1`、`repetition_penalty=1.0`、`presence_penalty=0.0`，OCR 场景建议保持默认。另支持 `logprobs` / `top_logprobs`（0–5）用于置信度分析。

### 界面交互：GUI-Plus

面向 GUI 自动化，输入截图 + 指令，输出 `computer_use` 工具调用（动作包括 `left_click`、`type`、`key`、`scroll`、`wait`、`terminate`、`answer`、`interact` 等），坐标基于 1000×1000 的屏幕分辨率约定。参数细节见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。

特有参数：

- `vl_high_resolution_images`（默认 `false`）：为 `true` 时启用固定高分辨率策略，像素上限锁定 12845056 并**忽略 `max_pixels`**；为 `false` 时由 `max_pixels` 决定（默认 1003520，最大 12845056）。`min_pixels` 默认与最小值均为 3136。
- `enable_thinking`：仅 `gui-plus-2026-02-26` 为混合思考模型，开启后思考内容通过 `reasoning_content` 返回。非 OpenAI 标准参数，Python SDK 需置于 `extra_body`。
- `presence_penalty` 默认 **1.5**（高于 OCR 的 0.0），用于抑制动作序列重复。

## 通用约定与注意事项

- **非标准参数的位置**：`top_k`、`enable_thinking`、`translation_options` 等在 Python OpenAI SDK 中必须放进 `extra_body`；Node.js SDK 与 HTTP 调用则作为顶层参数传递。混用会导致参数被静默忽略。
- **[流式输出](../concepts/streaming-output.md)**：`stream=true` 时配合 `stream_options.include_usage=true` 可在最后一个数据块拿到 Token 消耗。Qwen-Deep-Research 的 HTTP 调用需显式带上 `X-DashScope-SSE: enable` 头。
- **停止词**：`stop` 为数组时不可混用字符串与 `token_id`，例如 `["你好", 104307]` 非法。
- **采样参数**：`temperature` 与 `top_p` 建议只调其中一个；`repetition_penalty` 对效果影响较大，保持默认。
- **图像输入**：`image_url.url` 支持公网 URL 或 Base64 Data URL，本地文件需先转 Base64。
- **成本控制**：视觉类模型（OCR、GUI-Plus）的 Token 消耗主要由 `min_pixels`/`max_pixels` 决定，批量处理前先用小图估算单张成本。

## 来源文档

- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)


