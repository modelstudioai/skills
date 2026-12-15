# qwen api reference

阿里云百炼平台提供多种兼容主流框架的 API 接口，用于调用 Qwen 系列及其他第三方大语言模型。开发者可根据现有应用架构选择 OpenAI 兼容、Anthropic 兼容或 DashScope 原生接口，以实现文本生成、多模态理解及工具调用等功能。本文档汇总了各接口的核心参数、接入地址及关键限制，帮助开发者快速完成迁移与集成。

## 支持的接口类型与模型

百炼平台主要提供以下四种 API 调用方式，不同接口在功能特性上有所侧重：

1.  **OpenAI 兼容 Chat Completions**：与 OpenAI 客户端库直接兼容，适合现有应用低成本迁移。支持 Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、DeepSeek、Kimi、GLM 等模型 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。
2.  **OpenAI 兼容 Responses**：内置联网搜索、代码解释器、网页内容提取等工具，自动管理对话历史。相较于 Chat Completions，它简化了上下文管理，支持通过 `previous_response_id` 串联多轮对话 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
3.  **Anthropic 兼容 Messages**：兼容 Anthropic Messages API，支持思考模式（Thinking）和工具调用。仅需替换 `api_key`、`base_url` 和 `model` 即可将原有 Anthropic 应用迁移至百炼 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。
4.  **DashScope 原生接口**：百炼官方提供的最完整功能集接口，针对纯文本和多模态模型分别提供不同的 HTTP 端点 [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)。

> **注意**：三方直供模型（如 SiliconFlow DeepSeek、月之暗面 Kimi 等）仅在中国站的华北2（北京）地域可用，且调用前需在百炼控制台开通对应服务并授权。

## 关键参数说明

### 通用必选参数
*   **model** (`string`)：指定调用的模型名称。不同接口支持的模型列表略有差异，具体请以控制台为准。
*   **messages / input** (`array` 或 `string`)：传递给模型的上下文信息。
    *   在 Chat Completions 和 Anthropic 接口中，通常为包含 `role` (system/user/assistant) 和 `content` 的消息数组。
    *   在 Responses 接口中，`input` 支持直接传入字符串或消息数组，且支持 `EasyInputMessage` 格式以简化结构 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

### 多模态输入参数
对于支持视觉或音频输入的模型（如 Qwen-VL, Qwen-Omni），`content` 字段需为数组，元素包含以下类型：
*   **text**：文本内容。
*   **image_url**：图片 URL 或 Base64 Data URL。自 Qwen4 起支持 `detail` 参数控制处理精度（high/low/auto）。
*   **video / video_url**：视频文件或图片列表形式的视频。需注意不同模型对视频帧数、分辨率的限制。
*   **input_audio**：音频数据，需指定 `format` (如 mp3, wav)。

### 高级功能参数
*   **reasoning.effort**：在 Responses 和 Anthropic 接口中，用于控制模型的思考强度。
*   **tools**：定义可供模型调用的函数或内置工具（如 web_search, code_interpreter）。Responses API 内置了多种工具，无需手动定义 schema 即可使用 [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。
*   **max_tokens**：限制输出 Token 数量。在 Anthropic 兼容接口中，部分模型（如 qwen4-max）的 `max_tokens` 同时限制回复内容和思维链长度，而其他模型仅限制回复内容 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

## 使用方式与接入地址

所有接口均支持通过 SDK（Python, Node.js, Java 等）或 HTTP 请求调用。调用时需配置正确的 `base_url` 和 `API Key`。

### 地域与域名配置
百炼已推出业务空间专属域名以提升稳定性和性能，建议优先使用新域名格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com`。

| 接口类型 | 路径示例 (以华北2-北京为例) | 备注 |
| :--- | :--- | :--- |
| **OpenAI Chat** | `/compatible-mode/v1/chat/completions` | 标准 OpenAI 路径 |
| **OpenAI Responses** | `/compatible-mode/v1/responses` | 旧版路径 `/api/v2/apps/...` 已停止维护 |
| **Anthropic** | `/apps/anthropic/v1/messages` | 注意路径中包含 `apps/anthropic` |
| **DashScope** | `/api/v1/services/aigc/text-generation/generation` | 纯文本模型专用路径 |

> **注意**：调用时请将 `{WorkspaceId}` 替换为真实的业务空间 ID。若仍使用旧域名 `dashscope.aliyuncs.com`，虽可正常访问，但无法享受专属域名的性能优化。

### 典型调用流程 (Responses API)
1.  **创建响应**：发送 POST 请求至 `/responses`，设置 `store=true` 以保存响应记录。
2.  **获取响应**：若任务耗时较长，可通过 GET 请求 `/responses/{response_id}` 轮询状态，直到 `status` 变为 `completed` [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md)。
3.  **删除响应**：如需清理存储，可发送 DELETE 请求 `/responses/{response_id}` [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md)。

## 限制与注意事项

1.  **上下文窗口限制**：
    *   Responses API 的最大输入上下文约为模型窗口大小的 80%，预留 20% 给工具调用和推理。超出部分会自动截断而不报错 [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。
    *   开启存储时，单次请求主动传入的 `input` 最多支持 1000 个 item。

2.  **兼容性差异**：
    *   **Responses API**：仅处理文档明确列出的参数，未提及的 OpenAI 参数会被忽略。
    *   **Anthropic API**：`temperature` 取值范围为 `[0, 2)`，与 Anthropic 官方的 `[0.0, 1.0]` 不同；不提供 `/v1/models` 接口 [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md)。

3.  **计费相关**：
    *   推理 Token（Reasoning Tokens）会计入 `output_tokens_details.reasoning_tokens` 并按推理 Token 计费。
    *   高分辨率图片使用 `detail=high` 时，Token 用量通常高于 `low`。

4.  **错误处理**：
    *   Responses API 查询不存在的 Response ID 会返回 `InvalidParameter` 错误。
    *   传入 `stream=true` 到非流式接口（如 Retrieve Response）会返回 HTTP 400。

## 来源文档

- [OpenAI兼容-Responses](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-responses)
- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-reference)
- [OpenAI兼容-Chat](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)
- [获取响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/retrieve-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/retrieve-a-response)
- [创建响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-responses)
- [删除响应](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/delete-a-response.md) · [官网](https://help.aliyun.com/zh/model-studio/delete-a-response)
- [获取输入项列表](../../raw/model-api-reference/qwen-api-reference/openai-compatible-responses/list-input-items.md) · [官网](https://help.aliyun.com/zh/model-studio/list-input-items)
- [DashScope API 参考](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-api-via-dashscope)
- [Anthropic兼容-Messages](../../raw/model-api-reference/qwen-api-reference/anthropic-api-messages.md) · [官网](https://help.aliyun.com/zh/model-studio/anthropic-api-messages)


