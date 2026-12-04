# more models

百炼平台在通用文本生成模型之外，提供了一组面向特定任务的专用模型：意图理解（tongyi-intent-detect）、文字提取（Qwen-OCR）、界面交互（GUI-Plus）和深入研究（Qwen-Deep-Research）。本页汇总这四类模型的调用方式、关键参数与已知限制，便于开发者快速选型和接入。各模型的能力说明与完整参数表以对应的原始 API 参考文档为准。

## 模型总览

| 模型 | 用途 | 调用接口 | 可用地域 | 参考文档 |
| --- | --- | --- | --- | --- |
| `tongyi-intent-detect-v3` | 百毫秒级意图识别 + 工具选择 | OpenAI 兼容 / DashScope | 北京、新加坡等 | [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr-2024-10-28`、`qwen-vl-ocr` | 图像文字提取、票据/文档结构化 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） | [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) |
| `gui-plus`、`gui-plus-2026-02-26` | 屏幕截图理解与 GUI 操作决策 | OpenAI 兼容 / DashScope | 北京（文档仅给出北京 endpoint） | [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) |
| `qwen-deep-research` | 多轮澄清 + 联网检索 + 研究报告生成 | 仅 DashScope | 仅华北2（北京） | [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) |

意图理解模型的规格：上下文 8,192 Token，最大输入 8,192，最大输出 1,024；输入 0.4 元/百万 Token，输出 1 元/百万 Token；开通百炼后 90 天内有 100 万 Token 免费额度。

## 接入方式与域名

除 Qwen-Deep-Research 外，其余模型均可通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用：

```
base_url: https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
endpoint: POST {base_url}/chat/completions
```

- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`
- 美国（弗吉尼亚，Qwen-OCR）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1`
- DashScope HTTP：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation`

`{WorkspaceId}` 为业务空间 ID，可在控制台**业务空间详情**页查看。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但推荐迁移到业务空间专属域名。调用前需完成 API Key 获取与环境变量配置（`DASHSCOPE_API_KEY`），各地域 API Key 不通用。

> **注意**：域名迁移公告在不同文档中覆盖的地域不一致——[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 列出北京、新加坡、中国香港，而 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) 列出北京、新加坡（正文另提供弗吉尼亚 endpoint）。以控制台实际可用的业务空间域名为准。

## 意图理解：tongyi-intent-detect-v3

模型行为完全由 System Message 控制，分两种模式。

**模式一：同时输出意图与函数调用**。System Message 中必须包含 `Response in INTENT_MODE.`，并内嵌工具列表（JSON 数组，字段为 `name` / `description` / `parameters`）：

```text
You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{工具信息}
Response in INTENT_MODE.
```

响应为带标签的文本，而非标准 `tool_calls` 字段：

```text
<tags>[function call, json response]</tags><tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call><content></content>
```

需自行用正则解析 `<tags>`、`<tool_call>`、`<content>` 三段（原文提供了 `parse_text` 参考实现），再据此分发工具调用。

**模式二：只输出意图标签**。System Message 中给出 `{"意图名": "意图描述"}` 字典，并要求 `Just reply with the chosen tag.`，模型仅返回一个标签字符串，适合做路由分类。

> **注意**：[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 中"dashscope CLI 暂不支持 understanding 子命令"的说明示例仍使用旧模型 `opennlu-v1` 与 `Understanding.call`，与本文支持的 `tongyi-intent-detect-v3`（走 `chat.completions`）不一致，属过时内容，请勿照搬。

## Qwen-OCR：图像文字提取

`messages` 中 User Message 的 `content` 为数组，元素类型 `image_url`（传 URL 或 Base64 Data URL）与 `text`（提取指令）。不传 `text` 时使用默认 Prompt：`Please output only the text content from the image without any additional descriptions or formatting.`，即提取全部文字；传入自定义 Prompt 可实现票据字段抽取并输出 JSON。

分辨率控制参数随模型版本不同：

| 参数 | `qwen3.5-ocr` / `qwen-vl-ocr-2025-11-20` | `qwen-vl-ocr` 及更早版本 |
| --- | --- | --- |
| 每 Token 像素 | 32×32 | 28×28 |
| `min_pixels` 默认/最小 | 3072（3×32×32） | 3136（4×28×28） |
| `max_pixels` 默认 | 8388608（8192×32×32） | 6422528（8192×28×28） |
| `max_pixels` 最大 | 30720000 | 23520000 |
| `max_tokens` 默认/最大 | `qwen3.5-ocr`：32768；`2025-11-20`/`2024-10-28`：模型最大输出长度 | `qwen-vl-ocr`：4096 |

图像像素低于 `min_pixels` 会被放大，高于 `max_pixels` 会被缩小，区间内按原图识别。`qwen-vl-ocr` 若需将 `max_tokens` 提升到 4097~8192，需联系商务经理申请（提供主账号 ID、图像类型、模型名称、预计 QPS 与日请求量、超长输出占比）。

其他可用参数：`stream` / `stream_options.include_usage`、`logprobs` / `top_logprobs`（0~5）、`temperature`、`top_p`、`top_k`、`repetition_penalty`、`presence_penalty`、`seed`、`stop`。OCR 场景建议保持采样参数默认值（`temperature=0.01`、`top_p=0.001`、`top_k=1`）以保证识别确定性。

## GUI-Plus：界面交互

模型名 `gui-plus`。System Message 中以 `<tools></tools>` XML 包裹 `computer_use` 函数定义，User Message 传入屏幕截图（`image_url`）与任务文本，模型输出动作决策。支持的 `action` 包括：`key`、`type`、`mouse_move`、`left_click`、`left_click_drag`、`right_click`、`middle_click`、`double_click`、`triple_click`、`scroll`、`hscroll`、`wait`、`terminate`、`answer`、`interact`；坐标基于 1000×1000 的屏幕分辨率约定。

关键参数：

- `vl_high_resolution_images`（默认 `false`）：为 `true` 时启用固定分辨率策略，像素上限固定为 12845056 并忽略 `max_pixels`；为 `false` 时 `max_pixels` 默认 1003520、最大 12845056。
- `min_pixels`：默认与最小值均为 3136。
- `enable_thinking`：仅 `gui-plus-2026-02-26` 为混合思考模型，开启后思考内容通过 `reasoning_content` 返回。非 OpenAI 标准参数，Python SDK 需放入 `extra_body`。
- `presence_penalty` 默认 1.5，`top_p` 默认 0.01，与 OCR 的默认值不同，跨模型复用配置时需注意。

> **注意**：[GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) 中 `max_tokens` 的说明链接指向 Qwen-OCR 的"模型选型"章节，属交叉引用错误；GUI-Plus 的最大输出长度请以界面交互专用模型文档为准。

## Qwen-Deep-Research：深入研究

仅支持华北2（北京）地域，且**仅支持 Python DashScope SDK**，不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)。调用为两阶段流程：

1. **反问确认**：传入宽泛的研究主题，模型返回澄清式问题（建议 `stream=True` 累积 `output.message.content`）。
2. **深入研究**：将第一步的问题以 `assistant` 消息回传，再追加一条 `user` 消息给出聚焦方向，模型执行规划、联网检索并生成报告。

```python
messages = [
    {'role': 'user', 'content': '研究一下人工智能在教育中的应用'},
    {'role': 'assistant', 'content': step1_content},
    {'role': 'user', 'content': '我主要关注个性化学习和智能评估这两个方面'}
]
```

`output_format` 控制报告篇幅：`model_detailed_report`（默认，约 6000 Token）或 `model_summary_report`（约 1500–2000 Token）。

流式响应通过 `output.message.phase` 区分阶段：`answer`（反问与回答）、`ResearchPlanning`（研究规划）、`WebResearch`（网络搜索）、`KeepAlive`（连接保持）；`status` 取值包括 `typing`、`finished`、`streamingQueries`、`streamingWebResult`、`WebResultFinished`。检索来源在 `extra.deep_research.research` 中：`webSites` 仅网络搜索阶段返回，`references` 仅回答阶段返回，均含 `title`、`url`、`description`、`icon`、`index_number`；搜索轮数 `id` 取值 1–15。客户端需处理 `KeepAlive` 阶段以避免长连接超时误判。

> **注意**：[Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) 声明"仅支持 Python DashScope SDK"，但同文又给出 curl HTTP 示例；此外响应示例中的字段拼写为 `fininshed` / `fininshed_reason`，与参数表的 `finished` / `finished_reason` 不一致。集成时建议对两种拼写做兼容读取，并以实际返回为准。

## 通用限制与注意事项

- **非 OpenAI 标准参数**：`top_k`、`enable_thinking`、`vl_high_resolution_images` 等在 Python OpenAI SDK 中必须放入 `extra_body`；Node.js SDK 与 HTTP 调用作为顶层参数传递。
- **`stop` 数组**：不可混用字符串与 `token_id`，如 `["你好", 104307]` 非法。
- **采样参数**：`temperature` 与 `top_p` 建议只设置其一；OCR / GUI 等确定性任务保持默认值，`repetition_penalty` 对效果影响较大，不建议随意调整。
- **流式用量统计**：需设置 `stream=true` 且 `stream_options={"include_usage": true}`，Token 消耗仅出现在最后一个数据块。
- **地域与 API Key 绑定**：跨地域调用需更换 endpoint 与对应地域的 API Key，Deep-Research 与 GUI-Plus 不要按 OCR 的多地域列表假定可用。
- **输出解析**：意图理解返回自定义标签文本、GUI-Plus 返回动作结构、Deep-Research 返回分阶段流式对象，均不能直接套用通用 `chat.completions` 的解析逻辑。

## 来源文档

- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)


