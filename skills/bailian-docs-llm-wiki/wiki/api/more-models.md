# [more](more.md) models

百炼平台除通用文本生成模型外，还提供一组面向特定任务的专用模型：意图理解（tongyi-intent-detect-v3）、深度研究（qwen-deep-research）、文字提取（Qwen-OCR）和界面交互（GUI-Plus）。这些模型的调用方式、支持地域与参数约束差异较大，本页汇总各模型的接入要点，便于快速选型与集成。

## 支持的模型概览

| 模型 | 用途 | 调用接口 | 支持地域 |
| --- | --- | --- | --- |
| `tongyi-intent-detect-v3` | 百毫秒级意图识别 + 工具选择 | OpenAI 兼容 / DashScope Python SDK | 华北2（北京）、新加坡等 |
| `qwen-deep-research` | 两阶段深度研究报告生成 | 仅 DashScope Python SDK / HTTP | **仅**华北2（北京） |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr-2024-10-28`、`qwen-vl-ocr` | 图像文字提取与结构化抽取 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| `gui-plus`、`gui-plus-2026-02-26` | GUI 截图理解与操作指令生成 | OpenAI 兼容 / DashScope | 华北2（北京） |

意图理解模型的规格与计费见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)：上下文长度 8,192 Token，最大输入 8,192、最大输出 1,024；输入 0.4 元/百万 Token，输出 1 元/百万 Token；开通百炼后 90 天内有 100 万 Token 免费额度。

## 使用方式

### 通用前提

所有模型均需先获取并配置 API Key（建议写入环境变量 `DASHSCOPE_API_KEY`），使用 SDK 时还需安装对应 SDK。注意各地域 API Key 不通用。

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页查看：

- 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- 弗吉尼亚：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`

OpenAI 兼容路径追加 `/compatible-mode/v1`，DashScope HTTP 路径追加 `/api/v1`。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用。

### 意图理解：两种 System Message 模式

模型行为完全由 System Message 决定，无需额外参数：

**模式一：同时输出意图标签与函数调用**。System Message 中放入 JSON 格式的工具列表（`name` / `description` / `parameters`），并以 `Response in INTENT_MODE.` 结尾。响应为带标签的文本：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

需用正则分别提取 `<tags>`、`<tool_call>`、`<content>` 三段内容，再对 `tool_call` 做 `json.loads`。**不要**按标准 OpenAI `tool_calls` 字段解析。

**模式二：只输出意图标签**。System Message 中放入 `{"意图名": "意图描述"}` 字典，并要求 `Just reply with the chosen tag.`，模型直接返回单个标签字符串（如 `alarm_set`）。

### Qwen-Deep-Research：两阶段调用

详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。流程为：

1. **反问确认**：传入宽泛的研究主题（单条 user message），流式接收模型的澄清式问题。
2. **深入研究**：将「原始问题 + assistant 澄清问题 + user 补充回答」三条消息一起回传，获取报告。

关键参数 `output_format`：

- `model_detailed_report`（默认）：完整报告，约 6000 Token。
- `model_summary_report`：摘要报告，约 1500–2000 Token。

响应通过 `output.message.phase` 区分阶段：`answer`（反问/回答）、`ResearchPlanning`（研究规划）、`WebResearch`（网络搜索）、`KeepAlive`（连接保持）。搜索轮数 `research.id` 取值 1–15；引用来源在 `extra.deep_research.research.references`（回答阶段）与 `webSites`（搜索阶段）中返回，含 `title`、`url`、`description`、`index_number`。以 `finished=true` 判断流结束。

### Qwen-OCR：图像 + Prompt

按 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)，user message 的 `content` 为数组，包含 `image_url`（URL 或 Base64 Data URL）与可选 `text`。未传 `text` 时使用默认 Prompt：`Please output only the text content from the image without any additional descriptions or formatting.`，即提取全部文字。传入自定义 Prompt 可要求按 JSON 结构抽取指定字段（如票据关键字段）。

像素控制参数随模型版本不同：

| 模型 | 每 Token 像素 | `min_pixels` 默认/最小 | `max_pixels` 默认 | `max_pixels` 上限 |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072 | 8388608 | 30720000 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136 | 6422528 | 23520000 |

`max_tokens`：`qwen3.5-ocr` 默认与上限均为 32768；`qwen-vl-ocr` 默认与上限为 4096（需 4097–8192 时须联系商务经理申请，提供主账号 ID、图像类型、模型名、预计 QPS 与日请求量、超长请求占比）。

### GUI-Plus：截图 + computer_use 工具

参见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。在 System Message 中以 `<tools></tools>` 包裹 `computer_use` 函数定义，user message 传入界面截图与任务描述，模型返回具体操作。支持的 `action` 包括 `key`、`type`、`mouse_move`、`left_click`、`left_click_drag`、`right_click`、`middle_click`、`double_click`、`triple_click`、`scroll`、`hscroll`、`wait`、`terminate`、`answer`、`interact`；坐标类动作需传 `coordinate`，按键类需传 `keys`，文本类需传 `text`。示例 System Prompt 中声明屏幕分辨率为 1000×1000，实际集成时应与截图缩放策略保持一致。

高分辨率开关 `vl_high_resolution_images`：

- `false`（默认）：像素上限由 `max_pixels` 决定，默认 1003520，最大 12845056。
- `true`：固定像素上限 12845056（约 16384 Token），`max_pixels` 失效。

`enable_thinking` 仅 `gui-plus-2026-02-26` 支持，开启后思考内容通过 `reasoning_content` 返回。

## 关键参数注意事项

- **非 OpenAI 标准参数**：`top_k`、`enable_thinking` 等在 Python OpenAI SDK 中必须放入 `extra_body`，例如 `extra_body={"top_k": 1}`；Node.js SDK 与 HTTP 调用则作为顶层参数传递。
- **采样参数默认值偏保守**：OCR 与 GUI-Plus 的 `temperature` 默认 0.01、`top_k` 默认 1，属于近确定性输出，适合抽取类任务，建议保持默认。`temperature` 与 `top_p` 只调整其中一个。
- **`stop` 数组**不可混用字符串与 `token_id`，如 `["你好", 104307]` 非法。
- **流式用量统计**：`stream=true` 时设置 `stream_options={"include_usage": true}`，Token 消耗仅在最后一个数据块返回。

> **注意**：`presence_penalty` 默认值在不同模型间不一致——Qwen-OCR 为 `0.0`，GUI-Plus 为 `1.5`；`top_p` 默认值也不同（OCR 为 `0.001`，GUI-Plus 为 `0.01`）。跨模型复用同一套参数配置时需显式覆盖，不要依赖默认值。

> **注意**：[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 正文的「支持的模型」仅列出 `tongyi-intent-detect-v3`，但文末说明中残留了 `Understanding.call(model='opennlu-v1', ...)` 的旧示例。`opennlu-v1` 属过时信息，新接入请统一使用 `tongyi-intent-detect-v3` 与 chat completions 接口。

> **注意**：[Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) 声明「仅支持 Python DashScope SDK，暂不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)」，但同页提供了 curl 示例。实际含义是：可用 DashScope 原生 HTTP 接口（需带 `X-DashScope-SSE: enable` 头），但不能走 OpenAI 兼容路径。此外该文档第二步 Python 示例调用 `Generation.call` 时遗漏了 `stream=True`，却按流式迭代结果，直接复制会报错，请自行补上。

> **注意**：Qwen-Deep-Research 响应示例中的字段拼写为 `fininshed` / `fininshed_reason`，与参数表中的 `finished` / `finished_reason` 不一致。解析时建议对两种拼写做兼容处理，并以实际返回为准。

## 限制汇总

- **地域限制**：`qwen-deep-research` 仅北京；`gui-plus` 文档仅提供北京 endpoint；Qwen-OCR 覆盖北京、新加坡、弗吉尼亚三地。跨地域调用需使用对应地域的 API Key 与域名。
- **接口限制**：`qwen-deep-research` 无 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)；意图理解模型的 dashscope CLI 不支持相关子命令，需用 Python SDK。
- **长度限制**：意图理解模型上下文仅 8,192 Token、输出 1,024 Token，工具列表过长会挤占用户输入空间，建议精简 `description`。
- **输出截断**：`max_tokens` 超限时响应被截断，`finish_reason` 返回 `length`，需据此判断是否重试或分段处理。

## 来源文档

- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)


