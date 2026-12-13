# qwen api reference

百炼平台为 Qwen 系列及第三方文本生成模型提供四套调用接口：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages，以及百炼原生 DashScope。四套接口共享同一套模型与 API Key 体系，但在参数命名、上下文管理方式和功能覆盖上存在差异。本页汇总接口选型、接入地址、关键参数与已知限制，便于开发者快速接入与迁移。

## 接口选型

根据 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)，四类接口定位如下：

| 接口 | 路径后缀 | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat Completions | `/compatible-mode/v1/chat/completions` | 迁移现有 OpenAI 应用、接入第三方工具，成本最低 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 需要内置工具（联网搜索、代码解释器、网页提取等）与自动上下文管理 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 迁移 Anthropic 应用，支持思考与工具调用 |
| DashScope | `/api/v1/services/aigc/...` | 需要最完整的功能集与参数支持 |

Responses 接口另提供响应管理子接口，见 [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)。

## 接入地址与鉴权

### 业务空间专属域名

所有接口的域名形如 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，`{WorkspaceId}` 为业务空间 ID，可在百炼控制台「业务空间详情」页查看。支持地域：

| 地域 | region |
| --- | --- |
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 美国（弗吉尼亚） | `us-east-1` |
| 德国（法兰克福） | `eu-central-1` |
| 日本（东京） | `ap-northeast-1` |
| 中国香港 | `cn-hongkong` |

> **注意**：旧域名 `https://dashscope.aliyuncs.com`（北京）与 `https://dashscope-intl.aliyuncs.com`（新加坡）仍可用，但官方建议迁移至业务空间专属域名。另外，Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，须改用 `/compatible-mode/v1/responses`。

> **注意**：[Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) 的接入信息中未列出中国香港地域；[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) 与 [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) 仅给出北京地域地址。跨地域使用前建议实测确认。

### 鉴权

- [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)：`Authorization: Bearer $DASHSCOPE_API_KEY`，SDK 中设置 `api_key` 与 `base_url`。
- Anthropic 兼容接口：`x-api-key` 或 `Authorization: Bearer`，二者任选其一。
- DashScope：Python SDK 通过 `dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")` 配置；Java SDK 通过 `Protocol.HTTP` + base URL 或 `Constants.baseHttpApiUrl` 配置。

各地域 API Key 不通用，需分别获取。

## 支持的模型

- **Chat Completions**（见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)）：Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型（含阿里云直供与厂商直供）。
- **DashScope**（见 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)）：Qwen 大语言模型、Qwen-VL、Qwen-Coder、千问 Audio，以及 DeepSeek、Kimi、GLM、MiniMax。
- **Responses**（见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)）：以显式白名单列出，如 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.5-flash`、`deepseek-v4-pro`、`glm-5.3`、`kimi-k3.1-pro` 等。
- **Anthropic Messages**：千问 Max/Plus/Flash/Coder/VL、千问开源模型，以及 DeepSeek、Kimi、GLM、MiniMax 部分型号。

> **注意**：各接口支持列表并不一致。例如 Chat Completions 列出 Qwen-Omni 与「快手万擎直供 DeepSeek」「月之暗面直供 Kimi」，而 DashScope 文档列出的是「千问 Audio」且未包含这些直供渠道。以控制台模型市场的实际可用列表为准。

约束提示：
- 第三方直供模型仅在中国站华北2（北京）可用，调用前需在控制台开通对应服务并确认授权。
- Responses 中，非白名单内的百炼直供文本模型仅具备基础兼容能力，内置工具等 Agent 能力受限。

## 关键参数

### Chat Completions

- `model`（必选）、`messages`（必选，按对话顺序排列）。
- 消息角色：`system`（设定角色/约束，通常置首）、`user`、`assistant`。
- `content` 为 string（纯文本）或 array（多模态、显式缓存）。array 元素 `type` 取值：`text`、`image_url`、`input_audio`、`video`（图片列表形式的视频）、`video_url`（视频文件）。
- `image_url.detail`：`high`（默认，像素上限 16777216）、`low` / `auto`（上限 2621440）。自 Qwen4 起 Max/Plus/Flash 支持。显式传入 `max_pixels` 时以该值为准，优先于 `detail`。
- `fps`：视频抽帧频率，范围 [0.1, 10]，默认 2.0；同时用于告知模型帧间时间间隔。MiniMax-M3.1-Flash / M3 的范围为 [0.2, 5]，默认 1。

> **注意**：`max_pixels` 与 `detail` 的层级在两套接口中不同——Chat Completions 中 `max_pixels` 与 `image_url` 同级（`detail` 可放在 `image_url` 内或同级），DashScope 中二者均与 `image` 同级。

### Responses

- `input`（必选）：可为纯文本 string，或消息数组（`role` 支持 `user`/`assistant`/`system`/`developer`；内容项类型 `input_text`、`input_image`、`input_file`）。
- `previous_response_id`：串联上一轮响应，免手工拼接历史。
- `reasoning.effort`：控制思考强度；非 `none` 时输出中含 `reasoning` 项，推理 Token 计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费。
- `store`：默认 `true`，决定响应是否可被查询/删除/引用。
- `prompt_cache_breakpoint`（`mode: explicit`）：手动标记显式缓存断点，优先级高于顶层缓存模式，支持 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3`。
- Session 缓存：请求头 `x-dashscope-session-cache: enable`（默认 `disable`），服务端自动缓存上下文。
- 内置工具：`web_search`、`web_extractor`（需配合 `web_search`）、`code_interpreter`、`web_search_image`、`image_search`、`mcp`、`file_search`，以及自定义 `function`。

> **注意**：Responses 仅处理文档明确列出的参数，任何未提及的 OpenAI 参数会被静默忽略，不会报错。迁移时不要假设官方 SDK 的全部参数生效。

### Anthropic Messages

- `model`、`max_tokens`（必选）、`messages`（必选）、`system`（可选，string 或内容块数组）。
- `temperature` 取值范围为 **[0, 2)**，与 Anthropic 官方 [0.0, 1.0] 不同。
- `cache_control`：`{type: "ephemeral", ttl: "5m"|"1h"}`，默认 `5m`；`ttl` 仅 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3` 支持。标记缓存断点时 `system` 必须传数组形式。
- `output_config`：百炼扩展参数（结构化输出、思考强度 `effort`），官方 SDK 类型定义中不存在，需在请求体中透传。

> **注意**：`max_tokens` 语义随模型变化。`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、DeepSeek v4 系列、`glm-5.3` 计入「回复 + 思维链」总和；`glm-5.2` 在传入 `thinking.budget_tokens` 时仅计回复部分；其他模型仅计回复部分，思考长度由 `thinking.budget_tokens` 单独控制。`glm-5.3` 会忽略 `thinking.budget_tokens`。

> **注意**：`thinking.budget_tokens` 即将废弃，新接入建议改用 `output_config.effort`。

### DashScope

按模型类型区分端点：
- 纯文本模型（如 `qwen-plus`）：`POST /api/v1/services/aigc/text-generation/generation`
- 多模态模型（如 `qwen3.7-plus`、`qwen3-vl-plus`）：`POST /api/v1/services/aigc/multimodal-generation/generation`

## 使用方式

### OpenAI SDK 调用 Chat / Responses

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

resp = client.responses.create(model="qwen3.8-max", input="你好")
print(resp.id)  # resp_xxx
```

Node.js 侧对应 `apiKey` / `baseURL`，Responses 方法为 `responses.retrieve`、`responses.del`、`responses.inputItems.list`（Python 为 `responses.input_items.list`）。

### 响应管理接口

| 操作 | HTTP | SDK（Python） |
| --- | --- | --- |
| 创建响应 | `POST /responses` | `responses.create` |
| 获取响应 | `GET /responses/{response_id}` | `responses.retrieve` |
| 删除响应 | `DELETE /responses/{response_id}` | `responses.delete` |
| 获取输入项列表 | `GET /responses/{response_id}/input_items` | `responses.input_items.list` |

**获取响应**：返回与创建响应相同的 Response 对象。轮询后台任务时，`status` 为 `queued`/`in_progress` 需继续查询；`completed`/`failed`/`incomplete`/`cancelled` 停止轮询，从 `output` 中 `type=message` 项的 `content[].text` 读取正文。超时原因见 `error.message`。

`output[].type` 枚举：`message`、`reasoning`、`function_call`、`web_search_call`、`code_interpreter_call`、`web_extractor_call`、`web_search_image_call`、`image_search_call`、`mcp_call`、`file_search_call`。`function_call` 通过 `call_id` 关联回传结果，`arguments` 为 JSON 字符串需自行解析。

**获取输入项列表**查询参数：`after`（item ID，形如 `msg_xxx`，用于翻页）、`limit`（[1,100]，默认 20）、`order`（`asc`/`desc`，默认 `desc`）。返回 `data`、`first_id`、`last_id`、`has_more`；`has_more=true` 时用 `last_id` 作为下次 `after`。使用 `previous_response_id` 串联时会一并返回历史轮次的用户输入与模型回复。

**删除响应**返回 `{ "deleted": true, "id": "resp_xxx" }`。

## 限制与注意事项

**上下文与条目**
- Responses 最大输入上下文约为模型窗口的 80%（预留约 20% 给内置工具与推理），超出部分**自动截断且不报错**。
- Responses 开启存储时，单次请求主动传入的 `input` 最多 1000 个 item（一条消息计 1 个，一问一答计 2 个）；通过 `previous_response_id` / `conversation` 回溯的历史不计入。超限时请求仍正常返回，但**该响应不被存储**，后续无法查询或引用。建议适时开启新会话。

**存储依赖**
- 获取响应、删除响应、获取输入项列表均要求原创建请求 `store=true`（默认值）。ID 不存在时返回 `InvalidParameter`，message 为 `Response with id 'resp_xxx' not found.`。
- 获取响应接口传入 `stream=true` 或 `starting_after` 会返回 HTTP 400（该接口只返回 JSON）。

**文件与视频**
- Responses `input_file` 仅支持 PDF 公网 URL，最大 100 MB；`ocr_options.task=document_parsing` 时最多 50 页，否则最多 10 页。目前支持 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-flash`、`qwen3.8-max`、`qwen3.5-ocr`。
- Chat Completions 以图片列表传视频：Qwen4-Max、Qwen3.8/3.7/3.6/3.5 系列公网 URL 支持 4–8000 张，Base64 最多 250 张。
- Qwen-VL 仅部分模型支持直接传视频文件，且只理解视觉信息；Qwen-Omni 可同时理解视频中的视觉与音频。

**接口差异**
- Anthropic 兼容接口仅提供 `/v1/messages`，不提供 `/v1/models`，客户端的模型发现请求会返回 404。
- Anthropic `messages[].role` 可选 `user`/`assistant`/`system`；Responses 额外支持 `developer`。

> **注意**：`created_at` 单位不统一——创建响应/获取响应返回**秒**级 Unix 时间戳，而获取输入项列表返回**毫秒**级。跨接口做时间计算时需先归一化。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)


