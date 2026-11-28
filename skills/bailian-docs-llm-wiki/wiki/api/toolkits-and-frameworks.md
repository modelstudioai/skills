# toolkits and [frameworks](frameworks.md)

百炼平台提供多种主流工具包与框架的兼容支持，帮助开发者快速集成大模型能力。当前重点支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)（涵盖 Chat、Vision、Embedding、Batch 等多个子能力）及 LangChain 生态接入。所有兼容性实现均基于统一的底层模型抽象，确保行为一致性与可维护性。

## 支持的模型/功能

- **[OpenAI 兼容接口](../concepts/openai-compatible-api.md)**：支持 `chat/completions`、`vision`、`embeddings`、`files`、`batches`（含 Batch Chat 和文件输入模式）、`conversations` 等标准端点，对应 Qwen 系列模型（如 qwen-plus、qwen-max、qwen-vl）的能力映射。  
- **LangChain 集成**：提供 `BailianChatModel` 和 `BailianEmbeddings` 等原生封装类，适配 LangChain v0.1.x 接口规范。详细用法见 [LangChain](../../raw/toolkits-and-frameworks/use-bailian-in-langchain.md)。  
- 所有 OpenAI 兼容能力均通过统一网关路由，实际调用的底层模型由 `model` 参数指定，例如 `qwen-vl` 仅在 [OpenAI兼容-Vision](../../raw/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) 中启用，其他接口不支持该模型。

## 关键参数

- `model`：必需，指定实际调用的百炼模型 ID（如 `qwen-max`、`qwen-vl`），**不接受 OpenAI 模型名（如 `gpt-4o`）**；  
- `api_key`：使用百炼平台生成的 API Key，非 OpenAI Key；  
- `base_url`：需设为 `https://dashscope.aliyuncs.com/compatible-mode/v1`（注意路径末尾 `/v1`）；  
- `batch` 接口额外要求 `input_file_id` 或 `input_file` 字段，格式与 [OpenAI兼容-Batch（文件输入）](../../raw/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 一致。

## 使用方式

1. 设置环境变量或显式传入 `api_key` 和 `base_url`；  
2. 使用标准 OpenAI SDK（如 `openai==1.45.0`）或 LangChain 的 `BailianChatModel` 初始化客户端；  
3. 调用对应方法（如 `client.chat.completions.create()` 或 `llm.invoke("hello")`）。  
> **注意**：部分旧版文档（如 [OpenAI兼容-Responses](../../raw/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)）中提及的 `response_format` 参数在 v1.42+ SDK 中已被弃用，应改用 `response_format={"type": "json_object"}` 形式，以匹配 [OpenAI兼容-Chat](../../raw/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 当前实现。

## 限制和注意事项

- 不支持 OpenAI 的 `stream_options` 和 `parallel_tool_calls` 等非标准扩展参数；  
- `batches` 接口最大并发任务数为 10，单个 batch 最多处理 1000 个请求；  
- Vision 接口仅支持 JPEG/PNG 格式图片，且单图尺寸不超过 20MB；  
- LangChain 封装暂不支持 `structured_output` 功能，需自行解析响应；  
- 所有兼容接口均不继承 OpenAI 的 rate limit 策略，实际限流规则以百炼控制台配置为准。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)


