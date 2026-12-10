# qwen api reference

百炼平台提供四种接口协议调用 Qwen 系列文本生成模型：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages，以及百炼原生 DashScope。四者共享同一套模型与 API Key 体系，差异主要体现在参数命名、内置工具能力和上下文管理方式上。本页汇总各接口的接入地址、关键参数与限制，便于选型和迁移。

## 接口选型

| 接口 | 端点路径 | 适用场景 |
| --- | --- | --- |
| [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) | `/compatible-mode/v1/chat/completions` | 直接复用 OpenAI SDK，迁移成本最低；多模态输入支持最完整 |
| [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) | `/compatible-mode/v1/responses` | 需要内置工具（联网搜索、代码解释器等）与服务端上下文托管 |
| [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) | `/apps/anthropic/v1/messages` | 已有 Anthropic 应用迁移，支持思考块回传与工具调用 |
| [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) | `/api/v1/services/aigc/{text-generation\|multimodal-generation}/generation` | 需要最完整的原生参数集，或使用 DashScope Python/Java SDK |

接口总览另见[文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 支持的模型

- **Qwen 商业版**：Max / Plus / Flash 三条产品线（如 `qwen4-max`、`qwen3.8-max`、`qwen3.7-plus`、`qwen3.8-flash`），以及带日期后缀的快照版本。
- **Qwen 开源版**：`qwen4-35b-a3b`、`qwen3.8-2.4t-a95b`、`qwen3.5-397b-a17b`、`qwen3.5-27b` 等。
- **专用模型**：Qwen-VL（视觉）、Qwen-Coder、Qwen-Omni（全模态）、千问 Audio（仅 DashScope）。
- **第三方模型**：DeepSeek、Kimi、GLM、MiniMax。阿里云直供版本各地域可用；硅基流动、月之暗面、快手万擎、稀宇科技等**三方直供**版本仅限中国站华北2（北京），且需先在控制台开通对应服务并确认授权。

各接口的模型白名单并不一致：Responses 与 Anthropic Messages 文档给出了显式枚举列表，未列出的模型即使可调用也仅具备基础兼容能力，Agent/内置工具能力受限。具体名称与计费以百炼控制台模型市场为准。

> **注意**：Chat Completions 文档声明支持 Qwen-Omni，而 DashScope 文档的支持列表中为「千问 Audio」而未列出 Qwen-Omni；Responses 的支持列表则包含 `qwen3.8-omni-flash`。跨接口切换时请以目标接口自身的模型列表为准，不要假设三者等价。

## 接入地址与鉴权

所有接口均使用业务空间专属域名，格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，`{WorkspaceId}` 替换为控制台「业务空间详情」中的业务空间 ID。

支持地域：华北2（北京）`cn-beijing`、新加坡 `ap-southeast-1`、美国（弗吉尼亚）`us-east-1`、德国（法兰克福）`eu-central-1`、日本（东京）`ap-northeast-1`、中国香港 `cn-hongkong`。

- [OpenAI 兼容接口](../concepts/openai-compatible-api.md)：`base_url` 设为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1`，通过 `Authorization: Bearer <API Key>` 鉴权。
- Anthropic 兼容接口：`base_url` 设为 `.../apps/anthropic`，`x-api-key` 或 `Authorization: Bearer` 二选一。
- DashScope：Python SDK 通过 `dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")` 配置；Java 可通过构造参数或 `Constants.baseHttpApiUrl` 指定。

各地域 API Key 不通用。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至专属域名以获得更好的性能与稳定性。

> **注意**：Responses API 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，不再保证可用性，须迁移到 `/compatible-mode/v1/responses`。

## 关键参数

### Chat Completions

- `model`（必选）、`messages`（必选）。消息角色为 `system` / `user` / `assistant`。
- `content` 为字符串（纯文本）或数组（多模态、显式缓存）。数组元素 `type` 取值：`text`、`image_url`、`input_audio`、`video`（图片列表形式的视频）、`video_url`（视频文件）。
- 图像处理：`detail` 取 `high`（默认，上限 16777216 像素）、`low` / `auto`（上限 2621440 像素），自 Qwen4 起 Max/Plus/Flash 支持。显式传入 `max_pixels` 时其优先级高于 `detail`。Chat Completions 中 `max_pixels` 与 `image_url` 同级，DashScope 中与 `image` 同级。
- 视频抽帧：`fps` 范围 [0.1, 10]，默认 2.0；MiniMax-M3.1-Flash / M3 为 [0.2, 5]，默认 1。图片列表形式视频在 Qwen4-Max、Qwen3.8/3.7/3.6/3.5 系列下支持 4–8000 张公网 URL 图片，Base64 形式最多 250 张。
- Qwen-VL 只理解视频的视觉信息，Qwen-Omni 可同时理解视觉与音频。

### Responses

详见[创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

- `input` 支持纯字符串或消息数组；角色可为 `user` / `assistant` / `system` / `developer`。内容项类型包括 `input_text`、`input_image`、`input_file`（PDF，最大 100 MB；`ocr_options.task=document_parsing` 时最多 50 页，否则 10 页）。
- `previous_response_id`：串联上一轮响应，无需手动拼接历史。
- `reasoning.effort`：控制思考强度，替代 OpenAI 的同名语义差异实现。
- `store`：默认为 `true`，只有已存储的响应才能被查询、删除或作为 `previous_response_id` 引用。
- 请求头 `x-dashscope-session-cache: enable`（默认 `disable`）开启服务端上下文缓存，降低多轮对话延迟与成本。
- `prompt_cache_breakpoint`（`mode: explicit`）用于显式缓存断点，支持 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3`。
- 内置工具输出项类型：`web_search_call`、`code_interpreter_call`、`web_extractor_call`（需配合 `web_search`）、`web_search_image_call`、`image_search_call`、`mcp_call`、`file_search_call`，自定义函数为 `function_call`。

### Anthropic Messages

- `max_tokens`（必选）语义因模型而异：`qwen4-max`、`qwen3.8-max/flash`、DeepSeek v4 系列、`glm-5.3` 计入「回复 + 思维链」总量；`glm-5.2` 在传入 `thinking.budget_tokens` 时仅计回复部分；其余模型仅限制回复长度，思考长度由 `thinking.budget_tokens` 单独控制。
- `temperature` 取值范围为 **[0, 2)**，与 Anthropic 官方 [0.0, 1.0] 不同。
- `output_config.effort` 为百炼扩展参数，官方 SDK 类型定义中不存在，需在请求体中透传。
- `cache_control`（`type: ephemeral`，`ttl` 支持 `5m` / `1h`，默认 `5m`）用于显式缓存；`ttl` 仅 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3` 支持。
- `qwen4-max` 支持 `thinking` 内容块（含 `signature`），需原样回传至后续请求。

> **注意**：`thinking.budget_tokens` 即将废弃，新接入请改用 `output_config.effort`；`glm-5.3` 会直接忽略 `thinking.budget_tokens`。

## 响应管理（仅 Responses）

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /responses` | 返回 `resp_xxx` |
| 获取 | `GET /responses/{response_id}` | 见[获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)，可轮询后台任务状态 |
| 删除 | `DELETE /responses/{response_id}` | 见[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)，返回 `{deleted, id}` |
| 输入项列表 | `GET /responses/{response_id}/input_items` | 见[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)，支持 `after` / `limit`（1–100，默认 20）/ `order`（默认 `desc`）分页 |

后台任务轮询：`status` 为 `queued` / `in_progress` 时继续查询，`completed` / `failed` / `incomplete` / `cancelled` 时停止并从 `output` 读取结果。正文位于 `message` 项 `content` 中 `type=output_text` 的 `text`。

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.responses.create(model="qwen3.8-max", input="你好")
print(client.responses.retrieve(resp.id).status)
```

## 限制与注意事项

- **未文档化参数被忽略**：Responses 只处理文档明确列出的参数，其他 OpenAI 参数静默丢弃，不会报错。
- **上下文缓冲**：Responses 最大输入上下文约为模型窗口的 80%（预留约 20% 给内置工具与推理），超出部分自动截断而非报错。
- **input 条目上限**：开启存储时单次请求主动传入的 `input` 最多 1000 个 item（一问一答计 2 个），通过 `previous_response_id` / `conversation` 回溯的历史不计入。超限时请求仍正常返回，但该响应不被存储，后续无法查询或引用。
- **查询接口不支持流式**：获取响应时传入 `stream=true` 或 `starting_after` 会返回 HTTP 400。
- **接口范围**：Anthropic 兼容层仅提供 `/v1/messages`，不提供 `/v1/models`，客户端的模型发现请求会返回 404。
- **错误格式**：Response ID 不存在时统一返回 `InvalidParameter` 与 `Response with id 'resp_xxx' not found.`。

> **注意**：`created_at` 单位不一致——创建响应/获取响应返回**秒**级 Unix 时间戳，而获取输入项列表返回**毫秒**级。跨接口做时间计算时需显式换算。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)


