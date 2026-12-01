# qwen api reference

阿里云百炼平台提供多种 API 协议兼容的 Qwen 模型调用方式，包括 OpenAI 兼容 Chat 和 Responses 接口、Anthropic 兼容 Messages 接口，以及原生 DashScope 协议。所有接口均支持多地域部署与业务空间专属域名，开发者可根据现有技术栈选择最适配的协议。

## 支持的模型/功能

Qwen 系列模型（如 `qwen4-max`、`qwen3.8-plus`、`qwen3.7-flash`、`qwen3-vl-plus`）是核心支持对象，同时兼容第三方直供模型（如 `deepseek-v4.1-flash`、`kimi-k3.1-pro`、`glm-5.3`）。不同协议支持的能力存在差异：

- **OpenAI 兼容 Chat**（[OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)）：支持标准 `chat/completions` 流式/非流式调用，适用于通用文本生成与基础多模态（图像、视频 URL、音频）输入；但明确不支持 `Qwen-Audio` 模型。
- **OpenAI 兼容 Responses**（[创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)）：在 Chat 基础上增强 Agent 能力，内置联网搜索、代码解释器、网页抽取、知识库检索等工具，并支持 `previous_response_id` 多轮上下文管理与服务端 Session 缓存。
- **Anthropic 兼容 Messages**（[Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)）：支持结构化 `content` 数组（含 `text`/`image`/`video`/`thinking` 类型），并提供 `output_config.effort` 控制思考强度；`temperature` 取值范围为 `[0, 2)`，与 Anthropic 官方 `[0.0, 1.0]` 不同。
- **DashScope 原生协议**（[DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)）：区分文本生成（`text-generation`）与多模态生成（`multimodal-generation`）两类 endpoint，支持 `Qwen-Audio` 等 DashScope 特有模型，且 `image_url.detail` 参数位置与 OpenAI 协议不同（详见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)）。

> **注意**：文档 1 与文档 8 对 `Qwen-Audio` 的支持描述存在矛盾——文档 1 明确指出“Qwen-Audio 不支持 OpenAI 兼容协议，仅支持 DashScope 协议”，而文档 8 在模型列表中包含 `千问Audio`，但未说明其是否支持其他协议。应以文档 1 的声明为准：`Qwen-Audio` 仅可通过 DashScope 协议调用。

## 关键参数

| 参数 | 协议支持 | 说明 |
|------|----------|------|
| `model` | 全部 | 必填。需使用百炼控制台实际开通的模型 ID（如 `qwen3.8-max`），非列表中模型可能受限于 Agent 能力。 |
| `messages` / `input` | Chat & DashScope 使用 `messages`；Responses 支持 `string` 或 `array` 格式的 `input` | `messages` 需按 `role`（`user`/`system`/`assistant`）组织；`input` 在 Responses 中更灵活，支持直接传入字符串或消息数组。 |
| `max_tokens` | Anthropic & DashScope | Anthropic 协议下语义因模型而异：对 `qwen4-max` 等指“回复+思考”总长；对 `glm-5.2` 等则仅限回复长度（思考由 `thinking.budget_tokens` 单独控制）。 |
| `detail`（图像精度） | OpenAI Chat & DashScope | 两者参数名相同但嵌套层级不同：Chat 中在 `image_url` 对象内；DashScope 中与 `image` 同级。详见 [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)。 |
| `store` | Responses 专属 | 请求中设为 `true` 才可后续通过 `response_id` 调用 [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)、[删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) 或 [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)。 |

## 使用方式

### 终端地址与认证
所有协议均采用业务空间专属域名，格式为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com`，其中 `{WorkspaceId}` 需替换为控制台获取的真实 ID，`{region}` 如 `cn-beijing`、`ap-southeast-1` 等。  
- **[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)**：路径为 `/compatible-mode/v1/{endpoint}`（如 `/chat/completions` 或 `/responses`）。  
- **Anthropic 兼容接口**：路径为 `/apps/anthropic/v1/messages`。  
- **DashScope 接口**：路径为 `/api/v1/services/aigc/{service}/generation`（`{service}` 为 `text-generation` 或 `multimodal-generation`）。  
认证统一使用百炼 API Key，通过 `Authorization: Bearer <key>` 或 `x-api-key` 请求头传递。

### SDK 配置示例
- **OpenAI SDK**：设置 `base_url` 为业务空间专属地址（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`）。  
- **DashScope SDK**：初始化 `Client` 时指定 `workspace` 和 `region`（如 `region="cn-beijing"`），无需拼接完整 URL。  
- **Anthropic SDK**：设置 `base_url` 为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/apps/anthropic`，并确保 `model` 字段使用百炼支持的名称。

## 限制和注意事项

- **地域可用性**：三方直供模型（如 SiliconFlow DeepSeek、MiniMax）**仅在中国站华北2（北京）地域可用**，且需在控制台单独开通服务。  
- **上下文长度**：Responses API 为内置工具预留约 20% 上下文缓冲区，实际可用输入长度约为模型窗口的 80%，超出部分自动截断（不报错）。  
- **存储与查询约束**：`store=true` 是启用响应持久化的前提；`input` 条目数上限为 1000（单次请求主动传入），超限时响应仍生成但不可存储或引用。  
- **缓存行为差异**：`QwQ` 模型不建议设置 `system` 消息；`QVQ` 模型的 `system` 消息无效；`Qwen4-max` 支持显式缓存断点（`prompt_cache_breakpoint`），其他模型不支持。  
- **旧版路径弃用**：OpenAI 兼容 Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须迁移至 `/compatible-mode/v1/responses`（见 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)）。

## 来源文档

- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)
- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)


