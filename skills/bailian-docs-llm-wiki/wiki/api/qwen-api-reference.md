# qwen api reference

百炼平台为 Qwen 系列及第三方文本生成模型提供四套调用接口：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages 和 DashScope 原生接口。本页汇总各接口的适用场景、接入地址、关键参数与已知限制，便于快速选型和迁移。完整的参数枚举与示例代码请查阅对应的原始文档。

## 接口选型

根据 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)，四种接口的定位如下：

| 接口 | 端点路径（相对 base_url） | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat Completions | `POST /compatible-mode/v1/chat/completions` | 直接复用 OpenAI SDK，迁移成本最低；支持多模态输入 |
| OpenAI 兼容 Responses | `POST /compatible-mode/v1/responses` | 需要内置工具（联网搜索、代码解释器等）、服务端托管对话历史 |
| Anthropic 兼容 Messages | `POST /apps/anthropic/v1/messages` | 迁移现有 Anthropic 应用，支持思考与工具调用 |
| DashScope | `POST /api/v1/services/aigc/text-generation/generation`（纯文本）<br>`POST /api/v1/services/aigc/multimodal-generation/generation`（多模态） | 需要最完整的功能集与参数支持 |

> **注意**：Qwen-Audio 不支持 OpenAI 兼容协议，只能通过 DashScope 接口调用（见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)）。此外，[DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) 的支持列表包含"千问Audio、数学模型"，而 Chat 文档列出的是 Qwen-Omni、Qwen-Math 且未含 Audio，两份列表口径不一致，实际可用模型请以百炼控制台模型市场为准。

## 接入地址与鉴权

### 地域与域名

所有接口均使用业务空间专属域名，格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，`{WorkspaceId}` 替换为控制台"业务空间详情"中的业务空间 ID。

| 地域 | region 标识 |
| --- | --- |
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 美国（弗吉尼亚） | `us-east-1` |
| 德国（法兰克福） | `eu-central-1` |
| 日本（东京） | `ap-northeast-1` |
| 中国香港 | `cn-hongkong` |

> **注意**：旧域名 `https://dashscope.aliyuncs.com`（北京）与 `https://dashscope-intl.aliyuncs.com`（新加坡）目前仍可用，但官方建议迁移至业务空间专属域名以获得更好的性能与稳定性。Responses API 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` **已停止维护**，必须迁移到 `/compatible-mode/v1/responses`（见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)）。

> **注意**：Anthropic 兼容接口的接入信息只列出了北京、新加坡、弗吉尼亚、法兰克福、东京五个地域，未包含中国香港；而 Chat / Responses / DashScope 均支持六个地域。跨地域部署时需确认目标地域是否支持所选协议。

### 鉴权

- OpenAI 兼容与 DashScope：使用百炼 API Key，OpenAI SDK 通过 `api_key` / `apiKey` 传入，HTTP 使用 `Authorization: Bearer <API_KEY>`。
- Anthropic 兼容：支持 `x-api-key` 或 `Authorization: Bearer` 请求头，二者任选其一。
- **各地域的 API Key 不通用**，需按调用地域分别获取。

## 支持的模型

- **Chat Completions / DashScope**：Qwen 大语言模型（商业版、开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。
- **Responses**：明确列举了 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列，以及 `deepseek-v4.1-flash`、`deepseek-v4-pro`、`glm-5.3`、`glm-5.2`、`kimi-k3.1-pro`、`kimi-k3` 等。非列表内的直供文本模型仅具备基础兼容能力，Agent 能力（内置工具）受限。
- **Anthropic Messages**：千问 Max / Plus / Flash / Coder / VL、千问开源模型，以及 DeepSeek、Kimi、GLM、MiniMax-M2.5 等第三方模型。

第三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）**仅在华北2（北京）地域可用**，且需先在控制台开通对应服务并完成授权。

## 关键参数

### Chat Completions

参见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

- `model`（必选）、`messages`（必选）。消息角色包括 `system`、`user`、`assistant`。
- `content` 为 string（纯文本）或 array（多模态 / 显式缓存）。array 元素 `type` 取值：`text`、`image_url`、`input_audio`、`video`（图片列表形式的视频）、`video_url`（视频文件）。
- 图像处理：`detail` 取 `high` / `low` / `auto`，自 Qwen4 起 Max、Plus、Flash 支持。未传 `max_pixels` 时 `high` 上限 16777216 像素，`low` 与 `auto` 上限 2621440 像素；显式传入 `max_pixels` 时以其为准。Chat 协议中 `max_pixels` 与 `image_url` 同级，DashScope 中与 `image` 同级。
- 视频抽帧：`fps` 默认 2.0，范围 [0.1, 10]；MiniMax-M3.1-Flash / M3 为 [0.2, 5]，默认 1。图片列表形式视频支持 4–8000 张公网 URL 图片，Base64 最多 250 张。
- QwQ 不建议设置 System Message；QVQ 设置 System Message 不生效。

### Responses

- `model`、`input`（必选）。`input` 可为字符串或消息数组，角色支持 `user`、`assistant`、`system`、`developer`。
- 内容项类型：`input_text`、`input_image`、`input_file`（PDF，最大 100 MB；`ocr_options.task=document_parsing` 时最多 50 页，否则 10 页）。
- `previous_response_id`：串联多轮对话，无需手动拼接历史。
- `reasoning.effort`：控制思考强度；推理 Token 计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费。
- `store`：默认 `true`，只有已存储的响应才能被查询、删除或作为 `previous_response_id` 引用。
- 缓存：请求头 `x-dashscope-session-cache: enable` 开启服务端上下文缓存；`prompt_cache_breakpoint.mode=explicit` 手动标记断点（支持 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3`）。
- 内置工具对应的输出项类型：`web_search_call`、`code_interpreter_call`、`web_extractor_call`（需配合 `web_search`）、`web_search_image_call`、`image_search_call`、`mcp_call`、`file_search_call`、`function_call`。

### Anthropic Messages

参见 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

- `model`、`max_tokens`、`messages` 均为必选（与 OpenAI 协议不同，`max_tokens` 不可省略）。
- `temperature` 取值范围为 **[0, 2)**，与 Anthropic 官方的 [0.0, 1.0] 不同。
- `max_tokens` 语义因模型而异：
  - `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、DeepSeek v4 系列、`glm-5.3`：限制"回复 + 思维链"总长度；
  - `glm-5.2`：不传 `thinking.budget_tokens` 时限制总长度，传入后仅限制回复长度；
  - 其他模型：仅限制回复长度，思考长度由 `thinking.budget_tokens` 单独控制。
- `output_config.effort` 为百炼扩展参数，官方 SDK 类型定义中不存在，需在请求体中透传。
- 显式缓存通过内容块的 `cache_control: {type: "ephemeral", ttl: "5m"|"1h"}` 标记，`ttl` 仅部分模型支持。

> **注意**：`thinking.budget_tokens` 即将废弃，新接入应改用 `output_config.effort`；`glm-5.3` 会直接忽略 `thinking.budget_tokens`。

### DashScope

Python SDK 通过 `dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")` 配置地域；Java SDK 可通过构造 `MultiModalConversation` 时传入 base URL，或设置 `Constants.baseHttpApiUrl`。注意纯文本模型与多模态模型使用**不同的 HTTP 路径**。

## 响应管理（Responses API）

Responses 接口除创建外还提供三个管理端点，均要求原创建请求 `store=true`：

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 获取响应 | `GET /responses/{response_id}` | 返回完整 Response 对象，可用于轮询后台任务 |
| 删除响应 | `DELETE /responses/{response_id}` | 返回 `{deleted: true, id: "resp_xxx"}` |
| 获取输入项列表 | `GET /responses/{response_id}/input_items` | 返回本次及历史轮次的输入项，支持分页 |

**后台任务轮询**：`status` 为 `queued` / `in_progress` 时继续查询；`completed` / `failed` / `incomplete` / `cancelled` 时停止，从 `output` 读取结果。超时原因见 `error.message`。详见 [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。

**输入项分页**：`limit` 范围 [1, 100]，默认 20；`order` 默认 `desc`；将上次返回的 `last_id` 作为下次的 `after` 即可翻页，`has_more` 指示是否还有数据。详见 [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)。

> **注意**：`created_at` 单位在不同接口间不一致——创建响应与获取响应返回**秒**级 Unix 时间戳，而获取输入项列表返回**毫秒**级。跨接口比较时间时需换算。

> **注意**：获取响应接口传入 `stream=true` 或 `starting_after` 会返回 HTTP 400，该接口只返回 JSON。

> **注意**：Response ID 不存在时，删除接口返回 `{"error": {"message": ..., "type": "InvalidParameter"}}` 嵌套结构，而输入项列表接口返回 `{"request_id": ..., "code": "InvalidParameter", "message": ...}` 扁平结构。错误处理逻辑需兼容两种格式。

## 限制与注意事项

1. **未文档化参数会被忽略**。Responses API 的核心原则是只处理文档明确列出的参数，任何未提及的 OpenAI 参数不会报错但也不生效。
2. **Responses 上下文自动截断**。最大输入上下文约为模型窗口的 80%（预留约 20% 给内置工具与推理），超出部分自动截断，**不报错**。长上下文场景需自行监控。
3. **input 条目上限 1000**。开启存储时单次请求主动传入的 `input` 最多 1000 个 item（一问一答计 2 个），通过 `previous_response_id` / `conversation` 回溯的历史不计入。超限时请求仍正常返回，但**本次响应不被存储**，后续无法查询或引用。建议适时开启新会话。
4. **Anthropic 兼容接口不提供 `/v1/models`**，客户端的模型发现请求会返回 404，需关闭或绕过 SDK 的自动模型列表拉取。
5. **PDF 与图像规格**：`input_file` 单文件 ≤ 100 MB；图像 `max_pixels` 上限 16777216；高分辨率 `detail=high` 会显著增加输入 Token 用量。
6. **地域隔离**：API Key、业务空间 ID、模型可用性均按地域区分，第三方直供模型限北京地域。

## 快速上手

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# Chat Completions
resp = client.chat.completions.create(
    model="qwen3.7-plus",
    messages=[{"role": "user", "content": "你好"}],
)

# Responses：用 previous_response_id 串联多轮
r1 = client.responses.create(model="qwen3.7-plus", input="你好")
r2 = client.responses.create(
    model="qwen3.7-plus",
    input="继续",
    previous_response_id=r1.id,
)
```

调用前需完成：获取并配置对应地域的 API Key → 安装 SDK（OpenAI SDK 或 DashScope SDK）→ 在控制台确认模型已开通。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)



