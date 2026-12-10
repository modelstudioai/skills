# qwen api reference

百炼（Model Studio）为 Qwen 系列及第三方文本生成模型提供四套调用接口：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages 以及原生 DashScope。四套接口共享同一套模型与 API Key，但在参数命名、上下文管理方式和功能覆盖上存在差异。本页汇总接口选型、接入地址、关键参数与已知限制，便于开发者快速接入或迁移。

## 接口选型

根据 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)，四种接口的定位如下：

| 接口 | 端点后缀 | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat Completions | `/compatible-mode/v1/chat/completions` | 直接复用 OpenAI SDK 与第三方工具，迁移成本最低 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 需要内置工具（联网搜索、代码解释器等）、服务端自动管理对话历史 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 迁移已有 Anthropic 应用，支持思考与工具调用 |
| DashScope | `/api/v1/services/aigc/...` | 百炼原生接口，功能集与参数支持最完整 |

Responses 接口除创建响应外，还提供获取、删除、获取输入项列表等管理接口，见 [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)。

## 接入信息

### 地域与 Base URL

[OpenAI 兼容接口](../concepts/openai-compatible-api.md)的 `base_url` 统一为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1`，`{WorkspaceId}` 为控制台「业务空间详情」中的业务空间 ID。可用 region：

- `cn-beijing`（华北2 北京）
- `ap-southeast-1`（新加坡）
- `us-east-1`（美国 弗吉尼亚）
- `eu-central-1`（德国 法兰克福）
- `ap-northeast-1`（日本 东京）
- `cn-hongkong`（中国香港）

Anthropic 兼容接口的 `base_url` 为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com/apps/anthropic`（未列出中国香港）。DashScope 需按模型类型选择端点：纯文本模型走 `text-generation/generation`，多模态模型走 `multimodal-generation/generation`，详见 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

> **注意**：`https://dashscope.aliyuncs.com` / `https://dashscope-intl.aliyuncs.com` 为旧域名，官方建议迁移至业务空间专属域名 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`。旧域名目前仍可用，但新代码应直接使用新域名。

> **注意**：Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，不再保证可用性，须迁移至 `/compatible-mode/v1/responses`。

### 鉴权

- OpenAI 兼容 / DashScope：使用百炼 API Key（推荐配置到环境变量 `DASHSCOPE_API_KEY`），HTTP 侧为 `Authorization: Bearer $DASHSCOPE_API_KEY`。
- Anthropic 兼容：`x-api-key` 或 `Authorization: Bearer` 二选一。
- 各地域的 API Key 不通用，需使用对应地域的 Key。

## 支持的模型

- **Chat Completions / DashScope**：Qwen 大语言模型（商业版、开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni / 千问 Audio，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。
- **Responses**：`qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.5-*` 等千问系列，以及 `deepseek-v4-pro`、`glm-5.3`、`kimi-k3` 等。非列表中的百炼直供文本模型仅具备基础兼容能力，内置工具等 Agent 能力受限。
- **Anthropic Messages**：千问 Max/Plus/Flash/Coder/VL、千问开源模型，以及 DeepSeek、Kimi、GLM、MiniMax 部分型号。

> **注意**：各接口的模型支持列表并不一致（例如 `qwen3-vl-plus`、`qwen-plus-latest` 出现在 Anthropic 兼容列表中，但不在 Responses 的支持列表内；Chat 文档列出 Qwen-Omni，DashScope 文档列出「千问Audio」）。接入前应以对应接口文档及百炼控制台模型市场的实际列表为准。

第三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在中国站华北2（北京）可用，且需先在控制台开通对应服务并确认授权。

## 关键参数

### OpenAI 兼容 Chat Completions

参见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

- `model`（必选，string）：模型名称。
- `messages`（必选，array）：按对话顺序排列的消息数组，支持 `system` / `user` 等角色。`content` 为纯文本时用 string；包含多模态数据或启用显式缓存时用 array。
- 多模态 `content` 元素 `type`：`text`、`image_url`、`input_audio`、`video`（图片列表形式的视频）、`video_url`（视频文件）。
- `image_url.detail`：图片处理精度，自 Qwen4 起 Max/Plus/Flash 支持，默认 `high`。未传 `max_pixels` 时，`high` 上限 16777216 像素，`low`/`auto` 上限 2621440 像素；显式传入 `max_pixels` 时以其为准（最大 16777216）。Chat 中 `max_pixels` 与 `image_url` 同级，DashScope 中与 `image` 同级。
- `fps`：视频抽帧频率，取值 [0.1, 10]，默认 2.0；同时用于告知模型帧间时间间隔。MiniMax-M3.1-Flash / MiniMax-M3 取值范围为 [0.2, 5]，默认 1。
- 视频图片列表：Qwen4-Max、Qwen3.8/3.7/3.6/3.5 系列以公网 URL 传入支持 4–8000 张，以 Base64 传入最多 250 张。

### OpenAI 兼容 Responses

参见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)。

- `model`（必选）、`input`（必选）：`input` 可为纯文本 string，也可为消息数组（`role` 支持 `user`/`assistant`/`system`/`developer`）。
- 内容项类型：`input_text`、`input_image`（`image_url` 支持公网 URL 或完整 Base64 Data URI）、`input_file`（PDF 公网 URL）。
- `previous_response_id`：串联上一轮响应，无需手动拼接历史消息。
- `store`：默认 `true`，决定响应是否可被查询/删除/引用。
- `reasoning.effort`：控制思考强度（替代 Chat 侧的思考开关写法）。
- `prompt_cache_breakpoint`：手动标记显式缓存断点，`mode` 仅支持 `explicit`，优先级高于顶层缓存模式；支持 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3`。
- 请求头 `x-dashscope-session-cache: enable`（默认 `disable`）：开启服务端上下文自动缓存，降低多轮对话延迟与成本。
- 内置工具：`web_search`、`web_extractor`（需配合 `web_search`）、`code_interpreter`、`web_search_image`、`image_search`、`file_search`、`mcp`，以及自定义 `function`。

### Anthropic 兼容 Messages

参见 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。迁移时只需替换 `api_key`、`base_url`、`model`。

- `max_tokens`（必选）：语义随模型不同——`qwen4-max`、`qwen3.8-max/flash`、DeepSeek v4 系列、`glm-5.3` 计入「回复 + 思维链」总和；`glm-5.2` 在传入 `thinking.budget_tokens` 时仅限制回复长度；其他模型仅限制回复长度，思考长度由 `thinking.budget_tokens` 单独控制。超限时 `stop_reason` 为 `max_tokens`。
- `system`：string 或内容块数组；需要标记显式缓存断点时必须用数组。
- `messages`：`role` 支持 `user`/`assistant`/`system`；`content` 支持 `text`、`image`、`thinking`（qwen4-max，需将完整思考块含 `signature` 原样回传）等块类型。
- `cache_control`：`type` 固定 `ephemeral`，`ttl` 支持 `5m`（默认）与 `1h`；`ttl` 仅 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3` 支持。
- `output_config`：百炼扩展参数（结构化输出、思考强度 `effort`），官方 SDK 类型定义中不存在，需在请求体中透传。

> **注意**：`thinking.budget_tokens` 即将废弃，新接入应改用 `output_config.effort`；但文档中 `max_tokens` 的语义说明仍大量依赖该参数，且 `glm-5.3` 会直接忽略它。迁移时需按模型逐一验证。

> **注意**：百炼 Anthropic 兼容接口的 `temperature` 取值范围为 [0, 2)，与 Anthropic 官方的 [0.0, 1.0] 不同；同时仅提供 `/v1/messages`，不提供 `/v1/models`，客户端的模型发现请求会返回 404。

### DashScope

Python SDK 通过 `dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")` 配置地域；Java SDK 可通过 `MultiModalConversation(Protocol.HTTP.getValue(), "https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1")` 或设置 `Constants.baseHttpApiUrl` 指定端点。

## 响应管理接口（Responses）

| 操作 | 方法与路径 | SDK |
| --- | --- | --- |
| 获取响应 | `GET /responses/{response_id}` | `client.responses.retrieve()` |
| 删除响应 | `DELETE /responses/{response_id}` | Python `responses.delete()` / Node `responses.del()` |
| 获取输入项列表 | `GET /responses/{response_id}/input_items` | `responses.input_items.list()` / `responses.inputItems.list()` |

- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) 返回与创建响应相同的 Response 对象。轮询后台任务时，`queued` / `in_progress` 表示继续查询，`completed` / `failed` / `incomplete` / `cancelled` 表示停止；正文在 `output` 中 `type=message` 项的 `content[].text`（`type=output_text`）。
- `output[].type` 还包括 `reasoning`、`function_call`、`web_search_call`、`code_interpreter_call`、`web_extractor_call`、`web_search_image_call`、`image_search_call`、`mcp_call`、`file_search_call`。`function_call` 通过 `call_id` 关联回传结果，`arguments` 为 JSON 字符串需自行解析。
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) 返回 `{ "deleted": true, "id": "resp_xxx" }`；ID 不存在时返回 `InvalidParameter` 错误。
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) 支持 `after`（item ID `msg_xxx`）、`limit`（[1,100]，默认 20）、`order`（`asc`/`desc`，默认 `desc`）；用 `has_more` + `last_id` 翻页。多轮对话会一并返回历史轮次的用户输入与模型回复。

以上三个接口均要求原创建请求 `store=true`。

## 限制与注意事项

- **上下文截断**：Responses API 最大输入上下文约为模型窗口的 80%（预留约 20% 给内置工具与推理），超出部分自动截断，不报错。
- **input 条目上限**：开启存储时单次请求主动传入的 `input` 最多 1000 个 item（一条消息计 1 个）。超限时请求仍正常返回，但本次响应不被存储，后续无法查询或用 `previous_response_id` 引用。
- **未列出的参数会被忽略**：Responses 只处理文档明确列出的参数，其他 OpenAI 参数静默忽略，不会报错。
- **PDF 输入**：`input_file` 仅 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-flash`、`qwen3.8-max`、`qwen3.5-ocr` 支持；文件最大 100 MB，`ocr_options.task=document_parsing` 时最多 50 页，否则最多 10 页。
- **视频理解差异**：Qwen-VL 只理解视频的视觉信息，Qwen-Omni 可同时理解视觉与音频；Qwen-VL 仅部分模型支持直接传入视频文件。
- **推理计费**：`reasoning` 输出的 Token 计入 `output_tokens_details.reasoning_tokens`，按推理 Token 计费。

> **注意**：`created_at` 单位不统一——创建响应/获取响应返回**秒**级 Unix 时间戳，而获取输入项列表返回**毫秒**级。跨接口做时间计算时必须换算。

> **注意**：获取响应接口只返回 JSON，传入 `stream=true` 或 `starting_after` 恢复事件流会返回 HTTP 400；流式输出只能在创建响应时指定。

## 最小调用示例

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

resp = client.responses.create(model="qwen3.8-max", input="你好")
print(resp.output)
```

```bash
curl -X DELETE https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses/resp_xxx \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

调用前需完成：获取并配置 API Key（建议写入环境变量）、安装对应 SDK（OpenAI SDK 或 DashScope SDK）、确认业务空间 ID 与地域。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)


