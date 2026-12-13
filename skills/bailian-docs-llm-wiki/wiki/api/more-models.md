# more models

「更多模型」是百炼平台中一组面向特定任务的专用模型集合，包括意图理解（tongyi-intent-detect-v3）、深入研究（qwen-deep-research）、文字提取（Qwen-OCR）和界面交互（GUI-Plus）。这些模型不属于通用对话模型，各自有独立的输入结构、参数约束和地域限制，本文汇总其调用方式与关键参数，便于开发者快速集成。模型清单见 [更多模型](../../raw/model-api-reference/more-models.md)。

## 支持的模型与能力

| 能力 | 模型名称 | 主要用途 | 接口支持 |
| --- | --- | --- | --- |
| 意图理解 | `tongyi-intent-detect-v3` | 百毫秒级解析用户意图，输出意图标签或函数调用信息 | OpenAI 兼容 / DashScope |
| 深入研究 | `qwen-deep-research` | 两阶段（反问确认 → 联网研究）生成研究报告 | DashScope（Python SDK） |
| 文字提取 | `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr`、`qwen-vl-ocr-2024-10-28` | 图像 OCR、结构化字段抽取 | OpenAI 兼容 / DashScope |
| 界面交互 | `gui-plus`、`gui-plus-2026-02-26` | 截图理解 + GUI 操作决策（computer_use） | OpenAI 兼容 / DashScope |

意图理解模型规格：上下文 8,192 Token，最大输入 8,192、最大输出 1,024；输入 0.4 元/百万 Token，输出 1 元/百万 Token；开通百炼后 90 天内有 100 万 Token 免费额度。详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。

## 通用调用准备

1. 获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时先安装 OpenAI SDK 或 DashScope SDK。
2. 配置 Endpoint。百炼已为部分地域推出业务空间专属域名，`{WorkspaceId}` 为控制台「业务空间详情」中的业务空间 ID：

| 地域 | OpenAI 兼容 base_url |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` |

DashScope HTTP 路径为 `.../api/v1/services/aigc/text-generation/generation`，流式需加 `X-DashScope-SSE: enable` 头。

> **注意**：旧域名 `https://dashscope.aliyuncs.com`、`https://dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至业务空间专属域名。各地域 API Key 不通用，跨地域调用需更换 Key 与 base_url。Qwen-OCR 支持北京/新加坡/弗吉尼亚三地域，GUI-Plus 文档仅给出北京地域配置，Qwen-Deep-Research 仅支持华北2（北京）。

## 意图理解（tongyi-intent-detect-v3）

模型行为完全由 System Message 控制，分两种模式。

**模式一：同时输出意图与函数调用信息。** System Message 中必须包含工具列表 JSON 与 `Response in INTENT_MODE.`：

```text
You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{工具信息}
Response in INTENT_MODE.
```

工具信息为数组，每项含 `name`、`description`、`parameters`（JSON Schema，含 `properties`/`required`）。

响应为带标签的文本，需自行解析：

```text
<tags>[function call, json response]</tags><tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call><content></content>
```

用正则提取 `<tags>`、`<tool_call>`、`<content>` 三段，`tool_call` 再做 `json.loads`，即可得到工具名与参数。

**模式二：只输出意图标签。** System Message 传入 `{"意图名": "意图描述"}` 字典，并要求 `Just reply with the chosen tag.`，模型直接返回单个标签（如 `alarm_set`）。

调用示例（OpenAI 兼容）：

```python
client = OpenAI(api_key=os.getenv("DASHSCOPE_API_KEY"),
                base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
resp = client.chat.completions.create(model="tongyi-intent-detect-v3", messages=messages)
```

> **注意**：[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 中同时出现了 `dashscope.Client(...).chat.completions.create` 与旧的 `Understanding.call(model='opennlu-v1', ...)` 两种写法，后者属于早期 NLU 接口，与 `tongyi-intent-detect-v3` 不是同一模型，不要混用；dashscope CLI 不支持 `understanding` 子命令。

## Qwen-Deep-Research

两阶段调用流程，参数与响应结构见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

**请求参数**

- `model`（必选）：`qwen-deep-research`
- `messages`（必选）：
  - 第一步：仅一条 User Message，提出宽泛研究主题，模型返回澄清式反问；
  - 第二步：`user(原主题) → assistant(第一步反问内容) → user(澄清回答)`，触发深入研究。
- `output_format`（可选）：`model_detailed_report`（默认，约 6000 Token 完整报告）或 `model_summary_report`（约 1500–2000 Token 摘要报告）。

**响应关键字段**（`output.message`）

- `phase`：`answer`（反问/回答）、`ResearchPlanning`（研究规划）、`WebResearch`（联网搜索）、`KeepAlive`（连接保持）。
- `status`：`typing`、`finished`、`streamingQueries`、`streamingWebResult`、`WebResultFinished`。
- `extra.deep_research.research`：`researchGoal`、`query`、`id`（搜索轮次，1–15）、`learningMap`；`references` 仅回答阶段返回，`webSites` 仅搜索阶段返回，均含 `title`/`url`/`description`/`icon`/`index_number`。
- `output.finished` / `finished_reason`：流式是否结束及原因；`usage.input_tokens` / `output_tokens` 为计费 Token。
- `output.text` 当前固定为 `null`，内容从 `output.message.content` 读取。

```python
dashscope.base_http_api_url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1"
responses = dashscope.Generation.call(model="qwen-deep-research", messages=messages, stream=True)
```

> **注意**：文档声明「仅支持 Python DashScope SDK，暂不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)」，但同一页又给出了 curl HTTP 示例。以「不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)」为准；HTTP 直调属于未承诺稳定性的用法，生产环境建议使用 Python SDK。另外响应示例 JSON 中存在 `fininshed`/`fininshed_reason` 拼写，与参数表的 `finished`/`finished_reason` 不一致，解析时建议做兼容处理。

## Qwen-OCR

通过多模态 `messages` 传入图像与 Prompt，参数详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。

**输入结构**：`content` 为数组，元素 `type` 取 `text` 或 `image_url`；`image_url.url` 支持公网 URL 或 Base64 Data URL。未传 `text` 时使用默认 Prompt：`Please output only the text content from the image without any additional descriptions or formatting.`；传入自定义 Prompt 可实现票据、证照等结构化 JSON 抽取。

**图像像素控制**（`min_pixels` / `max_pixels`，与 `image_url` 同级）：

| 模型 | 每 Token 像素 | min_pixels 默认/最小 | max_pixels 默认 | max_pixels 最大 |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072（3×32×32） | 8388608（8192×32×32） | 30720000 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136（4×28×28） | 6422528（8192×28×28） | 23520000 |

小于 `min_pixels` 会放大图像，大于 `max_pixels` 会缩小图像，区间内按原图识别。

**其他参数**：`max_tokens`（`qwen3.5-ocr` 默认与上限 32768；`qwen-vl-ocr` 为 4096，4097–8192 需联系商务申请）、`stream` / `stream_options.include_usage`、`logprobs` / `top_logprobs`（0–5）、`temperature`（默认 0.01）、`top_p`（默认 0.001）、`top_k`（默认 1）、`repetition_penalty`（1.0）、`presence_penalty`（0.0）、`seed`、`stop`。OCR 场景建议采样类参数全部保持默认。

> **注意**：`top_k`、`enable_thinking` 等非 OpenAI 标准参数，Python SDK 需放入 `extra_body`，Node.js SDK 与 HTTP 调用则作为顶层参数传递。`stop` 为数组时不可混用字符串与 `token_id`。

## GUI-Plus

用于 GUI Agent：输入屏幕截图与任务指令，模型输出 `computer_use` 工具调用（`left_click`、`type`、`key`、`scroll`、`wait`、`terminate`、`answer`、`interact` 等动作及坐标）。工具定义写在 System Message 的 `<tools></tools>` 中，屏幕分辨率按 1000×1000 归一化描述。完整参数见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。

**关键参数**

- `model`：`gui-plus`
- `min_pixels`：默认与最小值均为 3136。
- `max_pixels`：`vl_high_resolution_images=false` 时默认 1003520、最大 12845056。
- `vl_high_resolution_images`（默认 `false`）：为 `true` 时启用固定分辨率策略，像素上限固定为 12845056（约 16384 Token），此时 `max_pixels` 失效。
- `enable_thinking`：仅 `gui-plus-2026-02-26` 为混合思考模型，开启后思考内容通过 `reasoning_content` 返回；Python SDK 需放入 `extra_body`。
- 采样参数默认值：`temperature=0.01`、`top_p=0.01`、`top_k=1`、`repetition_penalty=1.0`、`presence_penalty=1.5`。

> **注意**：GUI-Plus 与 Qwen-OCR 的默认值不同（`top_p` 0.01 vs 0.001，`presence_penalty` 1.5 vs 0.0），迁移代码时不要直接复制参数。此外 GUI-Plus 文档中 `max_tokens` 的说明链接指向 Qwen-OCR 的「模型选型」章节，属于文档链接错误，实际最大输出长度应以 GUI-Plus 自身的模型列表为准。

## 限制与注意事项

- **地域绑定**：Qwen-Deep-Research 仅限华北2（北京），必须使用该地域的 API Key 与北京域名；其他模型按上表选择地域，Key 与域名需成套更换。
- **接口差异**：Deep-Research 走 DashScope 原生接口且必须流式读取；意图理解、OCR、GUI-Plus 可用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，便于复用现有代码。
- **输出解析**：意图理解返回的是带 `<tags>/<tool_call>/<content>` 标签的文本，不是标准 `tool_calls` 字段，需要自行解析；Deep-Research 需按 `phase`/`status` 分阶段处理流式块。
- **长耗时与连接保持**：Deep-Research 会经历规划、最多 15 轮搜索等阶段，期间可能返回 `KeepAlive` 空内容块，客户端需容忍长连接与空 content。
- **成本控制**：OCR 通过 `max_pixels` 控制图像 Token 消耗；Deep-Research 通过 `output_format` 控制报告长度；GUI-Plus 高分辨率模式会显著增加输入 Token。
- **参数稳定性**：OCR/GUI-Plus 的 `temperature`、`top_p`、`top_k`、`repetition_penalty` 官方均建议保持默认，随意调整会明显影响识别与定位准确率。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)


