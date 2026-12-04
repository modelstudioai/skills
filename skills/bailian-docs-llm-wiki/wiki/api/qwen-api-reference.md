# qwen api reference

百炼平台提供多种协议调用 Qwen 系列模型：OpenAI 兼容的 Chat Completions 与 Responses、Anthropic 兼容的 Messages，以及原生 DashScope API。本页汇总各协议的接入地址、核心参数、调用方式与已知限制，便于开发者选型和迁移。具体模型清单与计费以百炼控制台为准。

## 协议选型

| 协议 | 端点路径 | 适用场景 |
| --- | --- | --- |
| OpenAI Chat Completions | `/compatible-mode/v1/chat/completions` | 已有 OpenAI 应用迁移，通用文本/多模态对话 |
| OpenAI Responses | `/compatible-mode/v1/responses` | 需要内置工具（联网搜索、代码解释器等）、服务端上下文管理 |
| Anthropic Messages | `/apps/anthropic/v1/messages` | 已有 Anthropic 应用迁移 |
| DashScope | `/api/v1/services/aigc/text-generation/generation`（纯文本）<br>`/api/v1/services/aigc/multimodal-generation/generation`（多模态） | 需要 DashScope 独有能力（如 Qwen-Audio） |

Responses 相比 Chat Completions 的主要增益见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)：内置工具、支持字符串直接作为 `input`、通过 `previous_response_id` 串联多轮而无需手动拼消息历史、请求头 `x-dashscope-session-cache: enable` 开启服务端上下文缓存。

## 接入地址与鉴权

所有协议统一使用业务空间专属域名，`{WorkspaceId}` 替换为控制台「业务空间详情」中的业务空间 ID：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com
```

支持的 region：`cn-beijing`、`ap-southeast-1`（新加坡）、`us-east-1`（弗吉尼亚）、`eu-central-1`（法兰克福）、`ap-northeast-1`（东京）、`cn-hongkong`。

> **注意**：各地域覆盖并不一致。[OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) 与 Responses 列出全部 6 个地域；[Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) 未列出中国香港；[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) 与 [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) 仅给出华北2（北京）地址。跨地域使用前请确认目标接口是否可用。

> **注意**：旧域名 `https://dashscope.aliyuncs.com` / `https://dashscope-intl.aliyuncs.com` 仍可用但官方建议迁移；Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须改用 `/compatible-mode/v1/responses`。

鉴权：

- OpenAI 兼容 / DashScope：`Authorization: Bearer $DASHSCOPE_API_KEY`，SDK 中设置 `api_key` + `base_url`。
- Anthropic 兼容：`x-api-key` 或 `Authorization: Bearer` 二选一。
- 各地域 API Key 不通用，需分别获取。

## 支持的模型

- **Qwen 商业版**：Max / Plus / Flash 三条线（qwen4-max、qwen3.8-max、qwen3.7-plus、qwen3.8-flash 等），以及带日期后缀的快照版本。
- **Qwen 开源版**：qwen4-35b-a3b、qwen3.8-27b、qwen3.5-397b-a17b、qwen3.5-122b-a10b 等。
- **专用系列**：Qwen-VL（视觉）、Qwen-Omni（全模态）、Qwen-Coder、Qwen-Math、QwQ / QVQ（推理）、Qwen-Audio。
- **第三方直供**：DeepSeek、Kimi、GLM、MiniMax，含阿里云直供与厂商直供两种来源。

限制要点：

- 三方直供模型仅在华北2（北京）可用，且需先在控制台开通对应服务并确认授权。
- Qwen-Audio 不支持 OpenAI 兼容协议，只能走 DashScope。
- Responses API 中，非阿里云百炼直供的文本模型仅有基础兼容能力，内置工具等 Agent 能力受限。
- QwQ 不建议设置 System Message；QVQ 设置 System Message 不生效。

## 关键参数

### Chat Completions

- `model`（必选）、`messages`（必选）。
- `messages[].content` 为 string（纯文本）或 array（多模态 / 显式缓存）。array 元素 `type` 取值：`text`、`image_url`、`input_audio`、`video`（图片列表形式的视频）、`video_url`（视频文件）。
- 图像处理：`detail` 取 `high`（默认，上限 16777216 像素）/ `low` / `auto`（等同 low，上限 2621440 像素）；显式传入 `max_pixels` 时以其为准。自 Qwen4 起 Max/Plus/Flash 支持 `detail`。
- 视频抽帧：`fps` 范围 [0.1, 10]，默认 2.0；MiniMax-M3 / M3.1-Flash 为 [0.2, 5]，默认 1。图片列表形式视频公网 URL 最多 8000 张、Base64 最多 250 张。
- `min_pixels` 按模型族区分默认值（VL 系列 65536，Omni 系列 24576）。

### Responses

- `model`、`input`（string 或消息数组）。角色支持 `user` / `assistant` / `system` / `developer`。
- 输入项类型：`input_text`、`input_image`、`input_file`（PDF，≤100 MB；`ocr_options.task=document_parsing` 时 ≤50 页，否则 ≤10 页）、`input_audio`、`input_video`。
- `reasoning.effort` 控制思考强度；推理 Token 计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费。
- `store` 默认 `true`；`previous_response_id` 用于串联上下文。
- `prompt_cache_breakpoint.mode = "explicit"` 标记显式缓存断点，支持 qwen4-max、qwen4-35b-a3b、kimi-k3.1-pro、kimi-k3。
- 输出项 `type` 包括 `message`、`reasoning`、`function_call`、`web_search_call`、`code_interpreter_call`、`web_extractor_call`、`web_search_image_call`、`image_search_call`、`mcp_call`、`file_search_call`。正文读取路径：`output[] → type=message → content[] → type=output_text → text`。

### Anthropic Messages

- `model`、`max_tokens`（必选）、`messages`（必选）、`system`（可选，string 或内容块数组）。
- `temperature` 取值 **[0, 2)**，与 Anthropic 官方 [0.0, 1.0] 不同。
- `cache_control: {type: "ephemeral", ttl: "5m"|"1h"}` 标记显式缓存断点，`ttl` 仅部分模型支持。
- `output_config`（结构化输出与 `effort`）为百炼扩展参数，官方 SDK 类型定义不含，需在请求体透传。
- 仅提供 `/v1/messages`，不提供 `/v1/models`，客户端模型发现请求会返回 404。

> **注意**：`max_tokens` 语义在不同模型间不一致。qwen4-max、qwen3.8-max/flash、deepseek-v4 系列、glm-5.3 计入「回复 + 思维链」总和；其他模型仅限制回复长度，思考长度由 `thinking.budget_tokens` 单独控制；glm-5.2 取决于是否传入 `thinking.budget_tokens`；glm-5.3 直接忽略该参数。另 `thinking.budget_tokens` 即将废弃，新接入建议改用 `output_config.effort`。

### DashScope

HTTP 调用时 `messages` 需放入 `input` 对象内，这是与 OpenAI 兼容格式最容易踩坑的结构差异。Python SDK 通过 `dashscope.Client(api_key=..., workspace=..., region=...)` 配置；Java 可通过构造 `MultiModalConversation` 时传入 base URL，或设置 `Constants.baseHttpApiUrl`。详见 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

## 响应管理（Responses 专有）

Responses 提供一组围绕 Response ID（`resp_xxx`）的管理接口，入口见 [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)：

| 操作 | 方法与路径 | SDK |
| --- | --- | --- |
| 创建 | `POST /responses` | `client.responses.create(...)` |
| 获取 | `GET /responses/{id}` | `client.responses.retrieve(id)` |
| 删除 | `DELETE /responses/{id}` | Python `responses.delete` / Node `responses.del` |
| 输入项列表 | `GET /responses/{id}/input_items` | `responses.input_items.list(id)` |

后台任务轮询：`status` 为 `queued` / `in_progress` 时继续查询，`completed` / `failed` / `incomplete` / `cancelled` 时停止；超时原因在 `error.message`。获取响应接口只返回 JSON，传入 `stream=true` 或 `starting_after` 会返回 HTTP 400。

输入项列表分页参数：`after`（item ID，`msg_xxx`）、`limit`（[1,100]，默认 20）、`order`（`asc`/`desc`，默认 `desc`）；`has_more=true` 时把 `last_id` 作为下次 `after`。多轮对话会一并返回历史轮次的用户输入与模型回复。

> **注意**：`created_at` 单位不统一——创建响应 / 获取响应返回**秒**，获取输入项列表返回**毫秒**。跨接口做时间计算时需先归一化。

## 限制与注意事项

1. **上下文预算**：Responses API 最大输入上下文约为模型窗口的 80%（预留约 20% 给内置工具与推理），超出自动截断且不报错，长上下文场景需自行核对是否被截断。
2. **input 条目上限**：开启存储时单次请求主动传入的 `input` 最多 1000 个 item（一问一答计 2 个），通过 `previous_response_id` / `conversation` 回溯的历史不计入。超限时请求仍成功，但该响应不被存储，后续无法查询或引用。
3. **未文档化参数被忽略**：Responses 只处理文档明确列出的参数，其他 OpenAI 参数静默忽略，不会报错——迁移时不要依赖未列出的行为。
4. **存储前提**：获取、删除、输入项列表均要求原创建请求 `store=true`（默认值）。ID 不存在时返回 `InvalidParameter`，message 形如 `Response with id 'resp_xxx' not found.`。
5. **错误结构不一致**：删除响应的错误包在 `error` 对象内，获取输入项列表的错误为顶层 `request_id` / `code` / `message`，客户端解析需兼容两种形态。
6. **多模态能力边界**：Qwen-VL 只理解视频的视觉信息，Qwen-Omni 可同时理解视觉与音频；`video_url` 仅部分 Qwen-VL 模型支持。

## 来源文档

- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)


