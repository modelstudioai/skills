# qwen api reference

百炼平台提供四种接口协议调用 Qwen 系列文本生成模型：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages，以及百炼原生 DashScope。四者共享同一套模型与 API Key，但在参数命名、上下文管理方式和功能覆盖上存在差异。本页汇总各协议的接入地址、关键参数与已知限制，便于选型和迁移。

## 协议选型

| 协议 | 端点路径 | 适用场景 |
| --- | --- | --- |
| OpenAI 兼容 Chat | `/compatible-mode/v1/chat/completions` | 迁移现有 OpenAI 应用、接入第三方工具，成本最低 |
| OpenAI 兼容 Responses | `/compatible-mode/v1/responses` | 需要内置联网搜索、代码解释器、网页抽取等工具；希望服务端托管对话历史 |
| Anthropic 兼容 Messages | `/apps/anthropic/v1/messages` | 迁移 Anthropic SDK 应用，支持思考与工具调用 |
| DashScope | `/api/v1/services/aigc/text-generation/generation`（纯文本）<br>`/api/v1/services/aigc/multimodal-generation/generation`（多模态） | 需要最完整的参数集；Qwen-Audio 仅支持此协议 |

协议清单见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 接入地址与鉴权

各地域统一使用业务空间专属域名，`{WorkspaceId}` 替换为控制台「业务空间详情」中的业务空间 ID：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com      # 华北2（北京）
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com  # 新加坡
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com       # 美国（弗吉尼亚）
https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com    # 德国（法兰克福）
https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com  # 日本（东京）
https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com     # 中国香港
```

- OpenAI 兼容协议的 `base_url` 为域名 + `/compatible-mode/v1`；Anthropic 兼容为域名 + `/apps/anthropic`。
- 鉴权：OpenAI/DashScope 使用 `Authorization: Bearer <API Key>`；Anthropic 兼容支持 `x-api-key` 或 `Authorization: Bearer`，二选一。
- 各地域 API Key 不通用，需按地域获取。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至业务空间专属域名。Responses API 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，须改用 `/compatible-mode/v1/responses`。

## 支持的模型

- **Chat Completions / DashScope**：Qwen 商业版与开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math、DeepSeek、Kimi、GLM、MiniMax。DashScope 额外支持 Qwen-Audio。
- **Responses**：以 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列为主，另含 `deepseek-v4*`、`glm-5.x`、`kimi-k3*`。非阿里云直供模型仅具备基础兼容能力，内置工具等 Agent 能力受限。
- **Anthropic Messages**：千问 Max/Plus/Flash/Coder/VL、千问开源模型，以及 DeepSeek、Kimi、GLM、MiniMax-M2.5 等第三方模型。

三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在华北2（北京）可用，且需先在控制台开通对应服务并确认授权。具体模型名与计费以百炼控制台模型市场为准。

## 关键参数

### Chat Completions

详见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。

- `model`（必选）、`messages`（必选）。消息角色为 `system` / `user` / `assistant`。
- 多模态输入时 `content` 为数组，`type` 取 `text`、`image_url`、`input_audio`、`video`（图片列表）、`video_url`（视频文件）。
- `image_url.detail`：`high`（默认，像素上限 16777216）、`low` / `auto`（上限 2621440）。自 Qwen4 起 Max/Plus/Flash 支持。显式传入 `max_pixels` 时优先于 `detail`。
- `fps`：视频抽帧频率，范围 [0.1, 10]，默认 2.0；同时用于告知模型帧间时间间隔。
- 视频以公网 URL 图片列表传入支持 4–8000 张，Base64 列表最多 250 张。

### Responses

详见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

- `input`：可为字符串或消息数组，角色支持 `user` / `assistant` / `system` / `developer`；内容项类型为 `input_text`、`input_image`、`input_file`（PDF，最大 100 MB）。
- `previous_response_id`：串联上一轮响应，无需手动拼接历史。
- `reasoning.effort`：控制思考强度。
- `store`：默认 `true`，决定是否可后续查询/删除该响应。
- 请求头 `x-dashscope-session-cache: enable` 开启服务端上下文缓存（默认 disable）。
- `prompt_cache_breakpoint.mode = explicit`：手动标记显式缓存断点，支持 `qwen4-max`、`qwen4-35b-a3b`、`kimi-k3.1-pro`、`kimi-k3`。

配套管理接口：[获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)（`GET /responses/{id}`）、[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)（`DELETE /responses/{id}`）、[获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)（`GET /responses/{id}/input_items`，支持 `after` / `limit` / `order` 翻页）。

后台任务通过 `status` 轮询：`queued`、`in_progress` 继续查询；`completed`、`failed`、`incomplete`、`cancelled` 停止。输出正文位于 `output[]` 中 `type=message` 项的 `content[].text`（`type=output_text`）。

### Anthropic Messages

详见 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

- `model`、`max_tokens`、`messages` 必选；`system` 可为字符串或内容块数组。
- `cache_control: { type: "ephemeral", ttl: "5m" | "1h" }` 标记显式缓存断点，`ttl` 仅部分模型支持。
- `output_config.effort` 为百炼扩展参数，官方 SDK 类型定义中不含，需在请求体透传。

> **注意**：`thinking.budget_tokens` 即将废弃，新接入请改用 `output_config.effort`。`temperature` 取值范围为 [0, 2)，与 Anthropic 官方的 [0.0, 1.0] 不同。该协议不提供 `/v1/models`，客户端模型发现请求会返回 404。

### DashScope

详见 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。Python SDK 通过 `dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")` 配置；Java SDK 通过 `Constants.baseHttpApiUrl` 或构造 `MultiModalConversation` 时指定 base URL。注意纯文本与多模态模型走不同的 HTTP 路径。

## 限制与注意事项

- **上下文截断**：Responses API 最大输入上下文约为模型窗口的 80%（预留约 20% 给内置工具与推理），超出自动截断且不报错。
- **未文档化参数被忽略**：Responses API 只处理文档明确列出的参数，其余 OpenAI 参数静默忽略。
- **input 条目上限**：Responses 开启存储时单次主动传入最多 1000 个 item（一问一答计 2 个），`previous_response_id` 回溯的历史不计入。超限时请求仍成功，但该响应不被存储，无法查询或引用。
- **System Message**：QwQ 不建议设置；QVQ 设置后不生效。
- **协议限制**：Qwen-Audio 不支持 OpenAI 兼容协议，仅 DashScope。
- **查询限制**：`retrieve` 接口传入 `stream=true` 或 `starting_after` 会返回 HTTP 400；只有 `store=true` 的响应可被查询或删除。

> **注意**：`created_at` 单位不一致——创建/获取响应返回**秒**级 Unix 时间戳，而获取输入项列表返回**毫秒**级。跨接口比较时间时需换算。

> **注意**：`max_tokens` 语义随模型变化。`qwen4-max`、`qwen3.8-max/flash`、`deepseek-v4*`、`glm-5.3` 计入回复+思维链之和；`glm-5.2` 在传入 `thinking.budget_tokens` 时仅计回复；其他模型仅限制回复长度，思考长度由 `thinking.budget_tokens` 单独控制。

> **注意**：错误响应结构在不同接口间不统一。获取输入项列表返回顶层 `{request_id, code, message}`，删除响应返回嵌套 `{error: {message, type}}`，错误处理逻辑需分别适配。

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



