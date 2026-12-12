# more models

「更多模型」是百炼平台中一组面向特定任务的专用模型集合，涵盖意图理解、深入研究、图像文字提取和 GUI 界面交互四类能力。这些模型在调用方式、参数约束和地域支持上差异较大：部分兼容 OpenAI 接口，部分仅支持 DashScope SDK。本页汇总各模型的接入方式、关键参数与已知限制，便于开发者快速选型和集成。

## 模型总览

根据 [更多模型](../../raw/model-api-reference/more-models.md) 的目录，该分类包含以下四个子能力：

| 能力 | 模型名称 | 调用接口 | 地域支持 |
| --- | --- | --- | --- |
| 意图理解 | `tongyi-intent-detect-v3` | OpenAI 兼容 / DashScope Python SDK | 北京、新加坡等（按业务空间域名） |
| 深入研究 | `qwen-deep-research` | 仅 DashScope（Python SDK / HTTP） | 仅华北2（北京） |
| 文字提取 | `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr` 等 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| 界面交互 | `gui-plus`、`gui-plus-2026-02-26` | OpenAI 兼容 / DashScope | 华北2（北京） |

## 通用接入准备

1. 获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时需先安装对应 SDK。
2. 配置业务空间专属域名（推荐）。`{WorkspaceId}` 为业务空间 ID，可在控制台「业务空间详情」页查看：

| 地域 | OpenAI 兼容 base_url | DashScope base_http_api_url |
| --- | --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | 同域名 + `/api/v1` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | 同域名 + `/api/v1` |

> **注意**：旧域名 `https://dashscope.aliyuncs.com`（北京）与 `https://dashscope-intl.aliyuncs.com`（新加坡）仍可用，但官方建议迁移至业务空间专属域名。各地域 API Key 不通用，跨地域调用需更换 Key 与 base_url。

## 意图理解（tongyi-intent-detect-v3）

用于在百毫秒级延迟内解析用户意图并选择工具，适合做 Agent 的前置路由。详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。

**规格与计费**

| 上下文长度 | 最大输入 | 最大输出 | 输入价格 | 输出价格 | 免费额度 |
| --- | --- | --- | --- | --- | --- |
| 8,192 | 8,192 | 1,024 | 0.4 元/百万 Token | 1 元/百万 Token | 100 万 Token（开通后 90 天内） |

**两种工作模式**（均通过 System Message 控制，不使用标准 `tools` 参数）

- **意图 + 函数调用**：System Message 中嵌入工具 JSON 数组（`name` / `description` / `parameters`），并以 `Response in INTENT_MODE.` 结尾。
- **仅意图分类**：System Message 中嵌入 `{"意图标签": "意图描述"}` 字典，并要求 `Just reply with the chosen tag.`，模型只返回标签字符串。

**响应格式与解析**

INTENT_MODE 返回的是带标签的纯文本，而非 OpenAI 的 `tool_calls` 结构：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

需用正则分别提取 `<tags>`、`<tool_call>`、`<content>` 三段，再对 `tool_call` 做 `json.loads`。建议对未匹配到标签的情况做兜底处理。

> **注意**：原文在 DashScope 示例后附带了 `Understanding.call(model='opennlu-v1', ...)` 的旧接口片段，与正文主推的 `tongyi-intent-detect-v3` + `chat.completions` 调用方式不一致，属于遗留内容，新接入请以 `tongyi-intent-detect-v3` 为准。此外 dashscope CLI 不支持 `understanding` 子命令。

## Qwen-Deep-Research

生成带联网检索与引用的研究报告，参数定义见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

**两阶段调用流程**

1. **反问确认**：传入宽泛的研究主题（User Message），模型返回澄清式问题。
2. **深入研究**：将「原始问题 → 模型反问（Assistant Message）→ 用户补充（User Message）」三条消息按序回传，模型执行规划、检索与撰写。

**关键请求参数**

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string（必选） | 固定 `qwen-deep-research` |
| `messages` | array（必选） | 按对话顺序排列，第二步必须带上第一步的 assistant 反问 |
| `output_format` | string（可选） | `model_detailed_report`（默认，约 6000 Token）/ `model_summary_report`（约 1500–2000 Token） |

**流式响应结构**

- `output.message.phase`：`answer`（反问与回答）、`ResearchPlanning`（研究规划）、`WebResearch`（网络搜索）、`KeepAlive`（连接保持）。
- `output.message.status`：`typing`、`finished`、`streamingQueries`、`streamingWebResult`、`WebResultFinished`。
- `output.message.extra.deep_research.research`：包含 `researchGoal`、`query`、`id`（搜索轮次，1–15）、`learningMap`；`references` 仅在回答阶段返回，`webSites` 仅在搜索阶段返回，二者均含 `title` / `url` / `description` / `index_number` / `icon`。
- `output.text` 当前固定为 `null`，正文内容从 `output.message.content` 读取。
- `usage` 返回 `input_tokens` / `output_tokens`。

> **注意**：文档声明「仅支持 Python DashScope SDK，暂不支持 Java SDK 与 OpenAI 兼容接口」，但同一页又给出了 curl 示例（`POST /api/v1/services/aigc/text-generation/generation`，需带 `X-DashScope-SSE: enable`）。实际可用的是 DashScope 原生 HTTP 协议，"仅 SDK"应理解为"仅 DashScope 通道"。

> **注意**：原文 Python 示例第二步调用未传 `stream=True`，却按流式迭代 `responses`，直接复制会报错；第二步同样需要开启流式。另外响应示例中的字段拼写为 `fininshed` / `fininshed_reason`，与参数表中的 `finished` / `finished_reason` 不一致，解析时建议做兼容。

## Qwen-OCR

图像文字提取与结构化信息抽取，支持 OpenAI 兼容与 DashScope 两种接口，完整参数见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。

**输入构造**：`messages[].content` 为数组，元素 `type` 取 `image_url` 或 `text`。`image_url.url` 支持公网 URL 或 Base64 Data URL。若不传 `text`，默认 Prompt 为 `Please output only the text content from the image without any additional descriptions or formatting.`（提取全部文本）；传入自定义 Prompt 可实现票据、合同等字段抽取并输出 JSON。

**像素阈值（与模型版本强相关）**

| 模型 | 每 Token 像素 | `min_pixels` 默认/最小 | `max_pixels` 默认 | `max_pixels` 上限 |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072（3×32×32） | 8388608（8192×32×32） | 30720000 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136（4×28×28） | 6422528（8192×28×28） | 23520000 |

像素低于 `min_pixels` 会放大图像，高于 `max_pixels` 会缩小图像，区间内按原图识别。该参数直接影响图像 Token 消耗。

**输出长度 `max_tokens`**

- `qwen3.5-ocr`：默认与最大均为 32768。
- `qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr-2024-10-28`：默认与最大为模型最大输出长度。
- `qwen-vl-ocr`：默认与最大为 4096；需提升至 4097–8192 需联系商务申请（提供主账号 ID、图像类型、模型名、预计 QPS 与日请求量、超长请求占比）。

**采样参数默认值**：`temperature=0.01`、`top_p=0.001`、`top_k=1`、`repetition_penalty=1.0`、`presence_penalty=0.0`。OCR 场景建议全部保持默认。`top_k` 非 OpenAI 标准参数，Python SDK 需放入 `extra_body`，Node.js/HTTP 作为顶层参数传递。其余支持 `stream` / `stream_options.include_usage`、`logprobs` / `top_logprobs`（0–5）、`seed`、`stop`。

## GUI-Plus

面向 GUI 自动化，输入屏幕截图与任务指令，输出 `computer_use` 工具调用动作，参数见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。

**动作空间**：通过 System Message 中的 `computer_use` 工具定义声明，`action` 枚举包括 `key`、`type`、`mouse_move`、`left_click`、`left_click_drag`、`right_click`、`middle_click`、`double_click`、`triple_click`、`scroll`、`hscroll`、`wait`、`terminate`、`answer`、`interact`。坐标基于约定的屏幕分辨率（示例中为 1000×1000），需与实际截图尺寸做映射。

**关键参数**

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `min_pixels` | 3136（同时为最小值） | 图像像素下限 |
| `max_pixels` | 1003520 | 仅在 `vl_high_resolution_images=false` 时生效，上限 12845056 |
| `vl_high_resolution_images` | `false` | 为 `true` 时启用固定分辨率策略，像素上限锁定 12845056（约 16384 图像 Token），忽略 `max_pixels` |
| `enable_thinking` | — | 仅 `gui-plus-2026-02-26` 为混合思考模型；开启后思考内容通过 `reasoning_content` 返回。Python SDK 需放入 `extra_body` |
| `temperature` / `top_p` / `top_k` | 0.01 / 0.01 / 1 | 建议只调整 `temperature` 与 `top_p` 之一 |
| `presence_penalty` | 1.5 | 取值 [-2.0, 2.0] |

> **注意**：GUI-Plus 与 Qwen-OCR 的同名参数默认值不同（`top_p` 0.01 vs 0.001，`presence_penalty` 1.5 vs 0.0），跨模型复用配置时需逐项核对，不要直接套用。

> **注意**：GUI-Plus 文档中 `max_tokens` 的「模型选型」链接指向了 Qwen-OCR 页面，属于文档链接错误；GUI-Plus 的实际最大输出长度应以 GUI-Plus 自身的模型列表为准。

## 限制与注意事项

- **地域绑定**：`qwen-deep-research` 仅在北京地域可用，且必须使用北京地域 API Key；`gui-plus` 文档仅给出北京地域 endpoint。OCR 支持三地域，跨地域需同时更换 Key 与域名。
- **接口兼容性不统一**：Deep-Research 不支持 OpenAI 兼容接口；意图理解虽走 `chat.completions`，但工具信息需写进 System Message，返回体也不是标准 `tool_calls`，需要自行解析。
- **长耗时请求**：Deep-Research 存在 `KeepAlive` 阶段与最多 15 轮检索，客户端需按流式逐块读取并放宽超时；OCR/GUI 高分辨率输入会显著增加图像 Token 与耗时。
- **参数生效条件**：`stream_options` 仅在 `stream=true` 时生效；`top_logprobs` 仅在 `logprobs=true` 时生效；`max_pixels` 在 `vl_high_resolution_images=true` 时被忽略。
- **`stop` 数组约束**：不可混用字符串与 `token_id`，例如 `["你好", 104307]` 非法。
- **非标准参数传递**：`top_k`、`enable_thinking` 在 Python OpenAI SDK 中必须置于 `extra_body`，否则会被忽略。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)


