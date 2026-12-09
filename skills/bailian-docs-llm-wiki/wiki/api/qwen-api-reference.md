# qwen api reference

百炼平台提供四种接口协议调用 Qwen 系列及第三方文本生成模型：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages，以及百炼原生 DashScope。四者共享同一套 API Key 与业务空间域名体系，差异主要体现在参数命名、上下文管理方式和内置工具能力上。本页汇总各接口的接入地址、核心参数与已知限制，便于选型和迁移。

## 接口选型

| 接口 | 端点路径 | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat | `/compatible-mode/v1/chat/completions` | 迁移现有 OpenAI 应用、接入第三方工具链，成本最低 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 需要内置联网搜索/代码解释器、服务端托管对话历史 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 迁移 Anthropic SDK 应用，支持思考块与工具调用 |
| DashScope | `/api/v1/services/aigc/{text-generation\|multimodal-generation}/generation` | 需要最完整的参数集与功能覆盖 |

完整入口说明见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。Responses 协议的子接口清单（创建/获取/删除响应、获取输入项列表）见 [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)。

## 接入地址与鉴权

所有接口统一使用业务空间专属域名，格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，`{WorkspaceId}` 在控制台「业务空间详情」页查看。

支持地域：华北2（北京）`cn-beijing`、新加坡 `ap-southeast-1`、美国（弗吉尼亚）`us-east-1`、德国（法兰克福）`eu-central-1`、日本（东京）`ap-northeast-1`、中国香港 `cn-hongkong`。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用但不再推荐；Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须迁移到 `/compatible-mode/v1/responses`。此外，Anthropic 兼容接口未列出中国香港地域，删除响应与获取输入项列表两个接口目前仅文档化了华北2（北京）地址。

鉴权方式：

- OpenAI 兼容 / DashScope：`Authorization: Bearer $DASHSCOPE_API_KEY`
- Anthropic 兼容：`x-api-key` 或 `Authorization: Bearer`，二选一
- 各地域 API Key 不通用，需按地域分别获取

DashScope Python SDK 通过 `workspace` + `region` 参数配置，Java SDK 通过 `Constants.baseHttpApiUrl` 或构造函数传入 base URL，详见 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

## 支持的模型

Chat Completions 与 DashScope 覆盖 Qwen 商业版/开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、千问 Audio，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。Responses 与 Anthropic Messages 的支持列表更窄且各自独立枚举，例如 Responses 支持 `qwen3.8-omni-flash`、`glm-5.3`、`kimi-k3.1-pro`，Anthropic Messages 额外支持 `qwen3-coder-flash`、`qwen3-vl-plus`、`kimi-k2.x` 系列、`MiniMax-M2.5`。

> **注意**：三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在中国站华北2（北京）可用，且需先在控制台开通对应服务。Chat Completions 文档列出的直供渠道比 DashScope 文档更多（如快手万擎），两份列表不完全一致，实际可用性以控制台模型市场为准。Responses 中非阿里云直供的模型仅具备基础兼容能力，内置工具等 Agent 能力受限。

## 关键参数

### Chat Completions

- `model`（必选）、`messages`（必选）。消息角色为 `system` / `user` / `assistant`。
- 多模态输入时 `content` 为数组，`type` 取 `text`、`image_url`、`input_audio`、`video`（图片列表）、`video_url`（视频文件）。
- `image_url.detail`：自 Qwen4 起 Max/Plus/Flash 支持，默认 `high`（上限 16777216 像素），`low`/`auto` 上限 2621440 像素。显式传入 `max_pixels` 时优先级高于 `detail`。
- `fps`：视频抽帧频率，范围 [0.1, 10]，默认 2.0；同时用于告知模型帧间时间间隔。

> **注意**：`max_pixels` 与 `detail` 的位置在两种协议下不同——Chat Completions 中 `max_pixels` 与 `image_url` 同级（`detail` 可放在 `image_url` 内或同级），DashScope 中与 `image` 同级。MiniMax-M3/M3.1-Flash 的 `fps` 范围为 [0.2, 5]、默认 1，与 Qwen 默认值不同。

参数与多模态输入的完整定义见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

### Responses

- `input`：可为纯字符串，也可为消息数组；角色支持 `user`、`assistant`、`system`、`developer`。内容项类型包括 `input_text`、`input_image`、`input_file`。
- `previous_response_id`：串联上一轮响应，服务端自动回溯历史，无需手动拼消息数组。
- `store`：默认 `true`，只有已存储的响应才能被查询、删除或作为 `previous_response_id` 引用。
- `reasoning.effort`：控制思考强度。
- `prompt_cache_breakpoint.mode = "explicit"`：手动标记缓存断点，支持 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3`。
- 请求头 `x-dashscope-session-cache: enable` 开启服务端上下文缓存（默认 disable）。
- `input_file` 仅支持 PDF 公网 URL，最大 100 MB；`ocr_options.task = document_parsing` 时最多 50 页，否则最多 10 页。

内置工具输出项类型：`web_search_call`、`code_interpreter_call`、`web_extractor_call`（需配合 `web_search`）、`web_search_image_call`、`image_search_call`、`mcp_call`、`file_search_call`、`function_call`、`reasoning`。详见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

### Anthropic Messages

- `max_tokens`（必选）：语义随模型变化。`qwen4-max`、`qwen3.8-max/flash`、DeepSeek v4 系列、`glm-5.3` 计入回复+思维链之和；`glm-5.2` 取决于是否传 `thinking.budget_tokens`；其他模型仅限制回复内容。
- `temperature` 取值范围 [0, 2)，与 Anthropic 官方 [0.0, 1.0] 不同。
- `output_config.effort`：百炼扩展参数，官方 SDK 类型定义中不存在，需在请求体透传。
- `cache_control: { type: "ephemeral", ttl: "5m" | "1h" }`：显式缓存断点，`ttl` 仅部分模型支持。
- `thinking` 内容块（含 `signature`）需原样回传到后续请求。

> **注意**：`thinking.budget_tokens` 即将废弃，新接入应使用 `output_config.effort`；`glm-5.3` 会直接忽略 `thinking.budget_tokens`。该接口不提供 `/v1/models`，客户端的模型发现请求会返回 404。迁移要点见 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

## 响应管理

Responses 协议提供服务端响应存储与查询能力：

| 操作 | 方法与路径 | SDK |
| --- | --- | --- |
| 获取响应 | `GET /responses/{response_id}` | `client.responses.retrieve()` |
| 删除响应 | `DELETE /responses/{response_id}` | `client.responses.delete()` / `openai.responses.del()` |
| 获取输入项列表 | `GET /responses/{response_id}/input_items` | `client.responses.input_items.list()` |

后台任务轮询依据 `status`：`queued` / `in_progress` 继续轮询，`completed` / `failed` / `incomplete` / `cancelled` 停止并从 `output` 读取结果。获取响应接口不支持 `stream=true` 或 `starting_after`，传入会返回 HTTP 400。

输入项列表支持分页参数 `after`（item ID，格式 `msg_xxx`）、`limit`（[1, 100]，默认 20）、`order`（`asc`/`desc`，默认 `desc`）；用上一次返回的 `last_id` 作为下次 `after` 即可翻页。用法见 [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) 与 [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.responses.retrieve("resp_xxx")
items = client.responses.input_items.list("resp_xxx", limit=10, order="asc")
```

## 限制与注意事项

- **上下文预算**：Responses API 最大输入上下文约为模型窗口的 80%（预留 20% 给内置工具与推理），超出部分自动截断且不报错。
- **input 条目上限**：开启存储时单次请求主动传入的 `input` 最多 1000 个 item（一问一答计 2 个），`previous_response_id` 回溯的历史不计入。超限时请求仍成功，但该响应不被存储，后续无法查询或引用。
- **未文档化参数被忽略**：Responses 只处理文档明确列出的参数，其他 OpenAI 参数静默忽略，不会报错。
- **视频输入规模**：Qwen4-Max、Qwen3.8/3.7/3.6/3.5 系列以公网 URL 图片列表传入支持 4–8000 张，Base64 列表最多 250 张。Qwen-VL 仅理解视频视觉信息，Qwen-Omni 可同时理解音频。
- **推理计费**：`reasoning` 输出项的 Token 计入 `output_tokens_details.reasoning_tokens`，按推理 Token 计费。
- **错误格式不统一**：删除响应返回 `{"error": {"message", "type"}}`，获取输入项列表返回 `{"request_id", "code", "message"}`，客户端需兼容两种结构。

> **注意**：`created_at` 单位在不同接口不一致——创建响应/获取响应返回**秒**级 Unix 时间戳，获取输入项列表返回**毫秒**级。跨接口做时间计算时必须先归一化。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)


