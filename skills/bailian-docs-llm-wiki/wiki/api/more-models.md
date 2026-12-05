# more models

百炼平台除通用文本生成模型外，还提供一组面向特定任务的专用模型，包括意图理解、深入研究、文字提取（OCR）和界面交互（GUI 自动化）。这些模型的调用方式与通用模型基本一致（[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope API），但在 System Message 约定、图像参数、地域可用性和 SDK 支持范围上各有差异。本页汇总各模型的适用场景、关键参数与使用限制，便于开发者快速选型和接入。

## 支持的模型一览

| 能力 | 模型名称 | 调用方式 | 可用地域 |
| --- | --- | --- | --- |
| 意图理解 / 工具选择 | `tongyi-intent-detect-v3` | OpenAI 兼容、DashScope Python SDK | 华北2（北京）、新加坡 |
| 深入研究 | `qwen-deep-research` | 仅 DashScope Python SDK / HTTP | 仅华北2（北京） |
| 文字提取（OCR） | `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr-2024-10-28`、`qwen-vl-ocr` | OpenAI 兼容、DashScope | 华北2（北京）、新加坡、美国（弗吉尼亚） |
| 界面交互（GUI 自动化） | `gui-plus`、`gui-plus-2026-02-26` | OpenAI 兼容、DashScope | 华北2（北京） |

模型清单入口见 [更多模型](../../raw/model-api-reference/more-models.md)。

## 通用接入前提

1. 获取并配置 API Key，建议写入环境变量 `DASHSCOPE_API_KEY`；各地域的 API Key 不通用。
2. 使用 SDK 时先安装对应 SDK（OpenAI SDK 或 DashScope SDK）。
3. 推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
# OpenAI 兼容 base_url
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1

# DashScope base_http_api_url
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1
```

> **注意**：旧域名 `https://dashscope.aliyuncs.com` 与 `https://dashscope-intl.aliyuncs.com` 仍可使用，但官方建议迁移至专属域名以获得更好的性能与稳定性。新代码请直接使用专属域名。

## 意图理解（tongyi-intent-detect-v3）

用于在百毫秒级延迟内解析用户意图并选择工具，适合做 Agent 的前置路由层。规格与用法详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。

**规格与计费**

- 上下文长度 8,192 Token，最大输入 8,192，最大输出 1,024。
- 输入 0.4 元 / 百万 Token，输出 1 元 / 百万 Token。
- 免费额度 100 万 Token，有效期为百炼开通后 90 天内。

**两种工作模式（由 System Message 决定）**

1. **同时输出意图与函数调用信息**：System Message 中必须包含 `Response in INTENT_MODE.`，并以 JSON 数组形式内联工具定义（`name` / `description` / `parameters`）。

```text
You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{工具信息}
Response in INTENT_MODE.
```

响应为带标签的文本，需要自行解析：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

用正则分别提取 `<tags>`、`<tool_call>`、`<content>`，其中 `tool_call` 需再做一次 `json.loads`。

2. **只输出意图标签**：System Message 中给出「标签 → 描述」的 JSON 字典，并要求 `Just reply with the chosen tag.`，模型仅返回一个标签字符串（如 `alarm_set`）。

**注意事项**

- 工具信息通过 System Message 传入，而非标准 `tools` 参数；输出也不是标准 `tool_calls` 结构，需要自定义解析逻辑。
- 最大输出仅 1,024 Token，工具列表不宜过长。

> **注意**：原文档在 DashScope 示例后附带了 `dashscope.Understanding.call(model='opennlu-v1', ...)` 的说明，该接口属于早期的 NLU 能力，与 `tongyi-intent-detect-v3` 不是同一模型，请勿混用。新项目统一使用 `chat.completions` 方式调用。

## 深入研究（qwen-deep-research）

自动完成研究规划、网络搜索与报告撰写，采用**两阶段调用**流程，完整参数见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

**调用流程**

1. 第一步（反问确认）：传入较宽泛的研究主题，模型流式返回澄清式问题。
2. 第二步（深入研究）：将「原始问题 + assistant 澄清问题 + 用户补充回答」三条消息一起回传，模型输出研究报告。

```python
import os, dashscope
dashscope.base_http_api_url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1"

messages = [
    {'role': 'user', 'content': '研究一下人工智能在教育中的应用'},
    {'role': 'assistant', 'content': step1_content},   # 第一步返回的澄清问题
    {'role': 'user', 'content': '我主要关注个性化学习和智能评估'},
]
responses = dashscope.Generation.call(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    model="qwen-deep-research",
    messages=messages,
    stream=True,
)
```

**关键参数与响应字段**

- `output_format`：`model_detailed_report`（默认，约 6000 Token 详尽报告）或 `model_summary_report`（约 1500–2000 Token 摘要报告）。
- `output.message.phase`：`answer`（反问/回答）、`ResearchPlanning`（研究规划）、`WebResearch`（网络搜索）、`KeepAlive`（连接保持）。
- `output.message.status`：`typing`、`finished`、`streamingQueries`、`streamingWebResult`、`WebResultFinished`。
- `extra.deep_research.research`：包含 `researchGoal`、`query`、`id`（搜索轮次，1–15）、`learningMap`；`references` 仅在回答阶段返回，`webSites` 仅在搜索阶段返回，可用于渲染引用来源。
- `usage.input_tokens` / `output_tokens`：Token 消耗。

**限制**

- 仅支持华北2（北京）地域，需使用该地域的 API Key。
- 仅支持 Python DashScope SDK 与 HTTP（curl）调用，不支持 Java SDK 和 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。
- 建议使用流式（`stream=True` 或 HTTP 头 `X-DashScope-SSE: enable`），否则长时间无输出易触发超时；`KeepAlive` 阶段即用于保活。

> **注意**：原文档第二步的 Python 示例未传 `stream=True`，却按迭代器遍历 `responses`，与第一步写法不一致。实际实现请两步都显式开启流式。另外响应示例中的 `fininshed` / `fininshed_reason` 为文档拼写错误，字段名应以 `finished` / `finished_reason` 为准，建议对两种拼写做兼容处理。

## 文字提取（qwen-vl-ocr 系列）

从图像中提取文字或按 Prompt 抽取结构化字段（如票据信息），参数细节见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。

**消息结构**

仅使用 User Message，`content` 为数组，元素类型为 `image_url` 或 `text`：

```python
{
  "role": "user",
  "content": [
    {"type": "image_url",
     "image_url": {"url": "https://xxxx.jpg"},
     "min_pixels": 32 * 32 * 3,
     "max_pixels": 32 * 32 * 8192},
    {"type": "text", "text": "请提取车票中的发票号码、车次……以 json 输出"}
  ]
}
```

不传 `text` 时使用默认 Prompt：`Please output only the text content from the image without any additional descriptions or formatting.`（即提取全部文字）。图片支持 URL 或 Base64 Data URL。

**像素与 Token 换算**

| 模型 | 每 Token 像素 | min_pixels 默认/最小 | max_pixels 默认 | max_pixels 上限 |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072（3×32×32） | 8388608（8192×32×32） | 30720000 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136（4×28×28） | 6422528（8192×28×28） | 23520000 |

小于 `min_pixels` 会放大图像，大于 `max_pixels` 会缩小图像，区间内按原图识别。

**输出长度与其他参数**

- `max_tokens`：`qwen3.5-ocr` 默认与上限均为 32768；`qwen-vl-ocr-2025-11-20` / `qwen-vl-ocr-2024-10-28` 为各自模型的最大输出长度；`qwen-vl-ocr` 默认与上限为 4096，如需 4097–8192 需联系商务经理申请（提供主账号 ID、图像类型、模型名称、预计 QPS 与日请求量、超长请求占比）。
- 采样参数默认值偏确定性：`temperature=0.01`、`top_p=0.001`、`top_k=1`、`repetition_penalty=1.0`、`presence_penalty=0.0`，OCR 场景建议保持默认。
- 支持 `stream` / `stream_options.include_usage`、`logprobs` / `top_logprobs`（0–5）、`seed`、`stop`。
- `top_k` 非 OpenAI 标准参数：Python SDK 放入 `extra_body`，Node.js SDK 与 HTTP 作为顶层参数传递。

## 界面交互（gui-plus）

面向 GUI 自动化，输入截图与任务指令，输出 `computer_use` 工具调用（点击、输入、滚动等动作），参数见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。

**使用方式**

- 在 System Message 中以 `<tools></tools>` XML 包裹 `computer_use` 函数定义，声明屏幕分辨率（示例为 1000×1000）与可用动作。
- 动作枚举包括：`key`、`type`、`mouse_move`、`left_click`、`left_click_drag`、`right_click`、`middle_click`、`double_click`、`triple_click`、`scroll`、`hscroll`、`wait`、`terminate`、`answer`、`interact`。
- User Message 的 `content` 为数组，混合传入 `image_url`（当前截图）与 `text`（任务指令）；多轮时把上一轮动作结果以 Assistant Message 回传。

**图像与思考相关参数**

- `min_pixels`：默认与最小值均为 3136。
- `vl_high_resolution_images`（默认 `false`）：为 `true` 时启用固定高分辨率策略，像素上限固定为 12845056 并忽略 `max_pixels`；为 `false` 时 `max_pixels` 默认 1003520、最大 12845056。
- `enable_thinking`：仅 `gui-plus-2026-02-26` 为混合思考模型，开启后思考内容通过 `reasoning_content` 返回；Python SDK 需放入 `extra_body`。
- 采样默认值：`temperature=0.01`、`top_p=0.01`、`top_k=1`、`repetition_penalty=1.0`、`presence_penalty=1.5`。

> **注意**：GUI-Plus 文档中 `max_tokens` 的说明链接指向了 Qwen-OCR 的「模型选型」章节，属于文档交叉引用错误；实际最大输出长度请以 GUI-Plus 自身的模型选型说明为准。此外 GUI-Plus 与 Qwen-OCR 的 `top_p`（0.01 vs 0.001）、`presence_penalty`（1.5 vs 0.0）默认值不同，跨模型复用参数配置时需留意。

## 通用限制与排障建议

- **地域与 Key 必须匹配**：`qwen-deep-research` 只在北京可用；OCR 额外支持弗吉尼亚；跨地域调用会因 Key 或模型不可用而失败。
- **非标准参数传递位置**：`top_k`、`enable_thinking`、`vl_high_resolution_images` 等在 OpenAI Python SDK 中必须放进 `extra_body`，否则会被忽略。
- **输出解析**：意图理解返回自定义标签文本，GUI-Plus 返回工具调用，OCR 建议用 Prompt 约束为 JSON；三者都不要直接当作纯自然语言处理。
- **成本控制**：图像类模型的 Token 消耗与像素强相关，合理设置 `max_pixels` 可显著降本；流式场景开启 `stream_options.include_usage` 以便统计。
- **长耗时任务**：深入研究等长流程务必使用流式并处理 `KeepAlive` 阶段，避免连接中断。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)



