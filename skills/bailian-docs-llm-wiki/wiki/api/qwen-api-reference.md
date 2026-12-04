# qwen api reference

百炼平台提供四种协议调用千问（Qwen）系列模型：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages，以及原生 DashScope API。四者共享同一套模型与 API Key 体系，但在端点路径、参数命名和能力覆盖上存在差异。本页汇总各协议的接入方式、关键参数与已知限制，便于选型和迁移。

## 协议选型

| 协议 | 端点路径（相对 base_url） | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat | `/compatible-mode/v1/chat/completions` | 已有 OpenAI SDK 代码，通用文本/多模态对话 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 需要内置工具（联网搜索、代码解释器等）、服务端上下文管理 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 从 Anthropic SDK / Claude Code 类客户端迁移 |
| DashScope | `/api/v1/services/aigc/text-generation/generation`（纯文本）<br>`/api/v1/services/aigc/multimodal-generation/generation`（多模态） | Java/Python 原生 SDK；Qwen-Audio 等仅支持此协议的模型 |

Responses 相关接口共四个，见 [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)：创建响应、获取响应、删除响应、获取输入项列表。

## 接入地址与鉴权

各地域 `base_url` 统一形如 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，`{WorkspaceId}` 为业务空间 ID（控制台「业务空间详情」页查看）。已支持地域：

- 华北2（北京）`cn-beijing`
- 新加坡 `ap-southeast-1`
- 美国（弗吉尼亚）`us-east-1`
- 德国（法兰克福）`eu-central-1`
- 日本（东京）`ap-northeast-1`
- 中国香港 `cn-hongkong`

鉴权：Chat / Responses / DashScope 使用 `Authorization: Bearer <API Key>`；Anthropic 兼容接口额外支持 `x-api-key` 请求头，二者任选其一。各地域 API Key 不通用。

> **注意**：旧域名 `https://dashscope.aliyuncs.com`（北京）与 `https://dashscope-intl.aliyuncs.com`（新加坡）仍可用，但官方建议迁移至业务空间专属域名。另外 Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` **已停止维护**，必须改用 `/compatible-mode/v1/responses`。

## 支持的模型

- **Chat / DashScope**：Qwen 商业版与开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。三方直供（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在华北2（北京）可用，且需先在控制台开通对应服务。
- **Responses**：明确列举的模型清单包含 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 及部分 `deepseek-v4*`、`glm-5.x`、`kimi-k3*`。非清单内的直供文本模型仅有基础兼容能力，Agent（内置工具）能力受限。详见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
- **Anthropic Messages**：千问 Max/Plus/Flash/Coder/VL、开源系列，以及 DeepSeek、Kimi、GLM、MiniMax-M2.5 等。

> **注意**：Qwen-Audio **不支持** OpenAI 兼容协议，只能通过 DashScope 调用。而 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) 的支持列表未列出 Qwen-Omni，与 Chat 文档不一致，实际以控制台模型市场为准。

## 关键参数

### 通用输入

- `model`（必选）：模型名称。
- Chat / DashScope 用 `messages` 数组（`system` / `user` / `assistant`）；DashScope 走 HTTP 时需把 `messages` 包在 `input` 对象内。
- Responses 用 `input`，可直接传字符串，也可传消息数组；元素类型为 `input_text` / `input_image` / `input_file` / `input_audio` / `input_video`，角色支持 `user`、`assistant`、`system`、`developer`。
- Anthropic 用 `system` + `messages`，`max_tokens` 为**必选**。

### 多模态输入（Chat）

`content` 数组中通过 `type` 区分：`text`、`image_url`、`input_audio`、`video`（图片列表）、`video_url`（视频文件）。

- `detail`：图片精度，自 Qwen4 起 Max/Plus/Flash 支持。`high` 上限 16777216 像素，`low`/`auto` 上限 2621440 像素。显式传入 `max_pixels` 时以其为准。
- `fps`：抽帧频率，范围 [0.1, 10]，默认 2.0；同时用于告知模型帧间时间间隔。MiniMax-M3 系列范围为 [0.2, 5]，默认 1。
- 图片列表形式的视频：公网 URL 支持 4–8000 张，Base64 最多 250 张。
- `min_pixels` 默认值随模型不同：Qwen4/Qwen3.8/Qwen3-VL 系列为 65536，Omni 系列 24576，Qwen2.5-VL 开源与 QVQ 系列 3136。

Responses 侧的 `input_file` 目前支持 PDF（最大 100 MB），页数上限取决于 `ocr_options.task`：`document_parsing` 为 50 页，其他情况 10 页。

### 思考强度与输出长度

- Responses：`reasoning.effort` 控制思考强度；推理内容以 `reasoning` 输出项返回，计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费。
- Anthropic：推荐用扩展参数 `output_config.effort`；`thinking.budget_tokens` 即将废弃。`max_tokens` 语义按模型分三类——`qwen4-max`、`qwen3.8-max/flash`、DeepSeek-v4 系列、`glm-5.3` 计「回复+思维链」总和；`glm-5.2` 视是否传 `budget_tokens` 而定；其余模型仅限回复内容。迁移时务必确认，详见 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

### 缓存

- Responses：请求头 `x-dashscope-session-cache: enable` 开启服务端会话缓存（默认 disable）；也可用 `prompt_cache_breakpoint.mode = explicit` 手动打断点（支持 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3`）。
- Anthropic：内容块上的 `cache_control: {type: "ephemeral", ttl: "5m"|"1h"}`，`ttl` 仅上述四个模型支持。
- 命中情况通过 `usage.input_tokens_details.cached_tokens` 观察。

### 上下文串联（Responses）

传 `previous_response_id` 即可复用历史，无需自行拼装消息数组。前提是创建时 `store=true`——只有存储的响应才能被检索、删除或引用。

## 使用方式

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# Chat
resp = client.chat.completions.create(model="qwen3.7-plus", messages=[...])

# Responses
r = client.responses.create(model="qwen3.8-max", input="你好", store=True)
client.responses.retrieve(r.id)
client.responses.input_items.list(r.id, limit=10, order="asc")
client.responses.delete(r.id)
```

Responses 管理类接口的方法与路径：

| 操作 | HTTP | SDK（Python / Node.js） |
| --- | --- | --- |
| 获取响应 | `GET /responses/{id}` | `responses.retrieve` / `responses.retrieve` |
| 删除响应 | `DELETE /responses/{id}` | `responses.delete` / `responses.del` |
| 输入项列表 | `GET /responses/{id}/input_items` | `responses.input_items.list` / `responses.inputItems.list` |

输入项列表支持 `after`（item ID，格式 `msg_xxx`）、`limit`（1–100，默认 20）、`order`（`asc`/`desc`，默认 `desc`）；翻页时把上次返回的 `last_id` 作为 `after`，直到 `has_more` 为 `false`。参见 [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) 与 [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)。

DashScope Python SDK 通过 `dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")` 配置；Java 可通过构造 `MultiModalConversation` 时传入 base URL，或设置 `Constants.baseHttpApiUrl`。

## 限制与注意事项

- **参数白名单**：Responses 只处理文档明确列出的参数，未提及的 OpenAI 参数会被静默忽略；`background`（异步执行）不支持，当前仅同步调用。
- **上下文截断**：Responses 最大输入约为模型窗口的 80%（预留 20% 给内置工具与推理），超出自动截断且不报错。
- **input 条目上限**：开启存储时单次主动传入的 `input` 最多 1000 个 item（一问一答算 2 个），`previous_response_id` 回溯的历史不计入。超限时请求仍成功，但该响应不被存储，后续无法查询或引用。
- **System Message**：QwQ 不建议设置；QVQ 设置后不生效。
- **temperature**：Anthropic 兼容接口取值范围为 [0, 2)，与 Anthropic 官方 [0.0, 1.0] 不同。
- **接口范围**：Anthropic 兼容层只提供 `/v1/messages`，不提供 `/v1/models`，客户端的模型发现请求会返回 404。
- **错误格式**：Response ID 不存在时，[获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) 系接口返回 `InvalidParameter` 与 `Response with id 'resp_xxx' not found.`。

> **注意**：`created_at` 单位在不同接口间不一致——创建响应/获取响应返回**秒**级 Unix 时间戳，而获取输入项列表返回**毫秒**级。跨接口比较时间时需换算。

> **注意**：错误响应结构也不统一：删除响应返回 `{"error": {"message", "type"}}` 嵌套形式，获取输入项列表返回 `{"request_id", "code", "message"}` 平铺形式。编写统一错误处理时需兼容两种结构。

## 来源文档

- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)


