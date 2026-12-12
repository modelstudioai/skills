# qwen api reference

百炼（Model Studio）为 Qwen 及其他文本生成模型提供四套调用接口：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages，以及百炼原生 DashScope。四套接口共享同一套 API Key 与模型名称，差异主要体现在参数命名、内置工具能力和上下文管理方式上。本页汇总接口选型、接入地址、关键参数与已知限制，便于快速接入与迁移。

## 接口选型

| 接口 | 端点路径 | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat Completions | `/compatible-mode/v1/chat/completions` | 直接复用 OpenAI SDK 与第三方工具，迁移成本最低 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 需要内置联网搜索、代码解释器、网页抽取等工具；自动管理对话历史 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 迁移 Anthropic 应用，支持思考与工具调用 |
| DashScope | `/api/v1/services/aigc/text-generation/generation`（纯文本）<br>`/api/v1/services/aigc/multimodal-generation/generation`（多模态） | 需要最完整的参数与功能集 |

接口总览见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 接入地址与鉴权

所有接口均使用**业务空间专属域名**，格式为：

```
https://{WorkspaceId}.<region-id>.maas.aliyuncs.com
```

`{WorkspaceId}` 为业务空间 ID，可在百炼控制台「业务空间详情」页查看。支持的 region：

| 地域 | region-id |
| --- | --- |
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 美国（弗吉尼亚） | `us-east-1` |
| 德国（法兰克福） | `eu-central-1` |
| 日本（东京） | `ap-northeast-1` |
| 中国香港 | `cn-hongkong` |

鉴权：

- OpenAI 兼容接口与 DashScope：`Authorization: Bearer $DASHSCOPE_API_KEY`，SDK 中通过 `api_key` / `apiKey` 传入。
- Anthropic 兼容接口：`x-api-key` 或 `Authorization: Bearer` 二选一。
- **各地域的 API Key 不通用**，需使用对应地域的 Key。

> **注意**：旧域名 `https://dashscope.aliyuncs.com`（北京）与 `https://dashscope-intl.aliyuncs.com`（新加坡）仍可用，但官方建议迁移至业务空间专属域名。此外 Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` **已停止维护**，必须迁移到 `/compatible-mode/v1/responses`。

> **注意**：Anthropic 兼容接口目前**未列出中国香港地域**的接入地址，且仅提供 `/v1/messages`，不提供 `/v1/models`（客户端的模型发现请求会返回 404）。

## 支持的模型

- **Chat Completions / DashScope**：Qwen 大语言模型（商业版、开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni / 千问 Audio，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。
- **Responses**：`qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.7-flash`、`qwen3.5-*` 系列开源模型，以及 `deepseek-v4-pro`、`glm-5.3`、`kimi-k3` 等。非列表中的百炼直供文本模型仅支持基础兼容能力，Agent（内置工具）能力受限。
- **Anthropic Messages**：千问 Max / Plus / Flash / Coder / VL / 开源系列，以及 DeepSeek、Kimi、GLM、MiniMax 部分型号。

具体模型名与计费以百炼控制台模型市场为准。

> **注意**：各接口文档列出的模型集合并不一致。例如 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) 列出「快手万擎直供」DeepSeek，而 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) 未列出该渠道；Chat 侧称 Qwen-Omni，DashScope 侧称千问 Audio。接入前请以控制台实际可用模型为准。

> **注意**：三方直供模型（硅基流动、月之暗面、稀宇科技等）**仅在中国站华北2（北京）地域可用**，且需先在控制台对应模型卡片点击「立即开通」并确认授权。

## 关键参数

### 通用输入

| 参数 | 接口 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 必选，模型名称 |
| `messages` | Chat / Anthropic | 必选，按对话顺序排列的消息数组；角色 `system` / `user` / `assistant`（Chat 另支持工具消息） |
| `input` | Responses | 必选，可为纯字符串，或消息数组（角色支持 `user`/`assistant`/`system`/`developer`） |
| `system` | Anthropic | 可选，字符串或内容块数组；需标记显式缓存断点时必须用数组 |
| `max_tokens` | Anthropic 必选 | 语义随模型不同，见下文 |

Responses 的 array 输入项内容类型包括 `input_text`、`input_image`（仅 `user`）、`input_file`（仅 `user`，PDF）；`assistant` 角色使用 `output_text`。

### 多模态输入（Chat Completions）

`user` 消息的 `content` 为数组时，`type` 可取：

- `text`：文本。
- `image_url`：`{url, detail}`。`url` 支持公网 URL 或 Base64 Data URL。`detail` 自 Qwen4 起由 Max/Plus/Flash 支持，默认 `high`（像素上限 16777216），`low`/`auto` 上限 2621440；显式传入 `max_pixels` 时以其为准。Chat 中 `max_pixels` 与 `image_url` 同级，DashScope 中与 `image` 同级。
- `input_audio`：`{data, format}`，`format` 如 `mp3`、`wav`。
- `video`：图片列表形式的视频。公网 URL 列表支持 4–8000 张，Base64 列表最多 250 张。
- `video_url`：`{url}`，直接传视频文件。Qwen-VL 仅理解视觉信息，Qwen-Omni 可同时理解音轨；Qwen-VL 仅部分模型支持直传视频文件。
- `fps`：抽帧频率，范围 [0.1, 10]，默认 2.0；同时用于告知模型帧间时间间隔。MiniMax-M3 / M3.1-Flash 范围为 [0.2, 5]，默认 1。

### 思考与输出控制

- Responses：`reasoning.effort` 控制思考强度；推理内容以 `reasoning` 输出项返回，推理 Token 计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费。
- Anthropic：`output_config.effort` 为百炼扩展参数（官方 SDK 类型定义中不存在，需在请求体透传），同时用于结构化输出。

> **注意**：`thinking.budget_tokens` **即将废弃**，新接入建议改用 `output_config.effort`；但 `glm-5.2` 的 `max_tokens` 语义仍依赖该参数（传入时 `max_tokens` 仅限制回复内容），`glm-5.3` 则直接忽略它。迁移时需按模型分别验证。

`max_tokens` 语义差异（Anthropic 接口）：

- `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`deepseek-v4*`、`glm-5.3`：限制「回复 + 思维链」总长度，开启思考时需 `max_tokens > thinking.budget_tokens`。
- 其他模型：仅限制回复内容长度，思考长度由 `thinking.budget_tokens` 单独控制。
- 超限时提前停止，`stop_reason` 为 `max_tokens`。

> **注意**：`temperature` 在百炼 Anthropic 兼容接口的取值范围为 **[0, 2)**，与 Anthropic 官方的 [0.0, 1.0] 不同，迁移时需检查取值。

### 上下文与缓存

- Responses 通过 `previous_response_id`（或 `conversation`）串联多轮，无需自行拼接历史。
- 请求头 `x-dashscope-session-cache: enable`（默认 `disable`）可开启服务端 Session 缓存，降低多轮延迟与成本。
- 显式缓存：Responses 在内容块上加 `prompt_cache_breakpoint: {mode: "explicit"}`；Anthropic 在内容块上加 `cache_control: {type: "ephemeral", ttl: "5m"|"1h"}`（默认 `5m`）。两者均仅 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3` 支持（`ttl` 亦同）。

## Responses 响应管理

除创建外，Responses 还提供三个管理接口，详见 [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)。

| 操作 | HTTP | SDK（Python / Node.js） |
| --- | --- | --- |
| 创建响应 | `POST /responses` | `client.responses.create(...)` |
| 获取响应 | `GET /responses/{response_id}` | `responses.retrieve` / `responses.retrieve` |
| 删除响应 | `DELETE /responses/{response_id}` | `responses.delete` / `responses.del` |
| 获取输入项列表 | `GET /responses/{response_id}/input_items` | `responses.input_items.list` / `responses.inputItems.list` |

**获取响应**（[获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)）返回与创建一致的 Response 对象：

- `status`：`queued` / `in_progress` 需继续轮询；`completed` / `failed` / `incomplete` / `cancelled` 停止轮询。
- `output[]`：正文在 `type=message` 项的 `content[].text`（`type=output_text`）；工具调用对应 `function_call`、`web_search_call`、`code_interpreter_call`、`web_extractor_call`、`web_search_image_call`、`image_search_call`、`mcp_call`、`file_search_call`。
- `function_call` 的 `arguments` 为 JSON 字符串，需 `JSON.parse()`；通过 `call_id` 关联回传结果。
- 仅可查询已存储的响应，`store` 默认为 `true`；传入 `stream=true` 或 `starting_after` 会返回 HTTP 400。

**获取输入项列表**（[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)）支持分页：`after`（item ID，形如 `msg_xxx`）、`limit`（[1,100]，默认 20）、`order`（`asc`/`desc`，默认 `desc`）。返回 `data`、`first_id`、`last_id`、`has_more`；`has_more=true` 时将 `last_id` 作为下一次的 `after`。多轮对话会一并返回历史轮次的输入与回复。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

resp = client.responses.retrieve("resp_xxx")
items = client.responses.input_items.list("resp_xxx", limit=10, order="asc")
print(resp.status, items.data)
```

## 限制与注意事项

- **上下文预算**：Responses API 最大输入上下文约为模型窗口的 **80%**（预留约 20% 给内置工具与推理），超出部分**自动截断且不报错**。
- **参数白名单**：Responses 仅处理文档明确列出的参数，未提及的 OpenAI 参数会被**静默忽略**。
- **input 条目上限**：开启存储时单次请求主动传入的 `input` 最多 1000 个 item（一问一答计 2 个），自动回溯的历史不计入。超限时请求仍成功，但**该响应不被存储**，后续无法查询或用 `previous_response_id` 引用。
- **文件输入**：`input_file` 仅 `qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-flash`、`qwen3.8-max`、`qwen3.5-ocr` 支持；PDF 最大 100 MB，`ocr_options.task=document_parsing` 时最多 50 页，否则最多 10 页。
- **存储依赖**：`retrieve` / `delete` / `input_items` 均要求原创建请求 `store=true`；ID 不存在时返回 `InvalidParameter`。

> **注意**：`created_at` 单位在不同接口间不一致——创建响应与获取响应返回 **秒**级 Unix 时间戳，而获取输入项列表返回 **毫秒**级。跨接口做时间计算时必须先统一单位。

> **注意**：错误响应结构不统一——[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) 返回 `{"error": {"message", "type"}}`，而获取输入项列表返回 `{"request_id", "code", "message"}`。客户端错误解析需兼容两种格式。

- **图片成本**：`detail=high` 处理高分辨率图片时输入 Token 显著高于 `low`，对成本敏感的场景建议显式设置 `max_pixels`。
- **视频抽帧**：高速运动场景用较大 `fps`，长视频或静态内容用较小 `fps`；Base64 图像列表上限（250 张）远低于 URL 列表（8000 张）。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)


