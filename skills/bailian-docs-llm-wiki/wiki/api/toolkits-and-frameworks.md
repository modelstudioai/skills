# toolkits and frameworks

百炼平台提供多种主流工具包与框架的兼容支持，帮助开发者快速集成大模型能力。当前重点支持 [OpenAI 兼容接口](../concepts/openai-compatibility.md)（覆盖 Chat、Vision、Embedding、Batch、File 等场景）及 LangChain 生态，所有适配均基于标准协议封装，无需修改业务逻辑即可迁移。详细实现细节和行为差异请参考各子文档。

## 支持的模型/功能

- **[OpenAI 兼容接口](../concepts/openai-compatibility.md)**：完整支持 `chat/completions`、`embeddings`、`vision`（Qwen-VL）、`files`、`batches`（含 batch chat 和文件输入模式）、`conversations` 等端点，底层调用百炼托管的 Qwen 系列模型（如 qwen-max、qwen-plus）。  
- **LangChain 集成**：提供 `BailianChatModel` 和 `BailianEmbeddings` 等原生封装类，可直接作为 LangChain 的 LLM/Embeddings 后端使用，[LangChain](../../raw/toolkits-and-frameworks/use-bailian-in-langchain.md) 文档包含初始化示例与链式调用说明。  
- 所有 [OpenAI 兼容接口](../concepts/openai-compatibility.md)均默认启用流式响应（`stream=true`），且支持 `response_format`（仅限 JSON Schema）等 OpenAI v1.0+ 特性，具体字段兼容性见 [OpenAI兼容-Chat](../../raw/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。

## 关键参数

- `model`：必须指定，值为百炼平台模型 ID（如 `qwen-max`），不支持 OpenAI 模型名（如 `gpt-4o`）；该限制在 [OpenAI兼容-Chat](../../raw/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 中明确说明。  
- `api_key`：使用百炼平台生成的 API Key（非 OpenAI Key），需通过请求头 `Authorization: Bearer <your-api-key>` 传递。  
- `base_url`：应设为 `https://dashscope.aliyuncs.com/compatible-mode/v1`（注意路径末尾 `/v1`），此地址在 [OpenAI兼容-Responses](../../raw/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 中定义为唯一有效入口。  
- `temperature`、`top_p` 等采样参数行为与 Qwen 原生 API 一致，但部分参数（如 `frequency_penalty`）暂不生效，详见 [OpenAI兼容-Chat](../../raw/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。

## 使用方式

1. **HTTP 直连**：向 `base_url` 发送标准 OpenAI 格式 POST 请求（如 `curl -X POST https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions ...`）；  
2. **SDK 调用**：使用官方 OpenAI Python SDK（≥1.0.0），仅需替换 `base_url` 和 `api_key`，无需修改代码结构；  
3. **LangChain 集成**：初始化 `BailianChatModel(model='qwen-max', api_key='xxx')` 即可接入 Chain 或 Agent，[LangChain](../../raw/toolkits-and-frameworks/use-bailian-in-langchain.md) 提供完整配置示例；  
4. **批量处理**：`batches` 接口支持异步提交 `.jsonl` 文件（每行一个 `/chat/completions` 请求），结果通过 `GET /batches/{id}` 获取，[OpenAI兼容-Batch（文件输入）](../../raw/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 描述了文件格式与状态轮询逻辑。

## 限制和注意事项

- **模型映射硬约束**：所有请求必须显式指定 `model` 参数，且仅接受百炼平台已发布的模型 ID；尝试传入 `gpt-4` 等非支持值将返回 400 错误，[OpenAI兼容-Chat](../../raw/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 明确列出可用模型列表。  
- **Vision 接口特殊要求**：`qwen-vl` 的 OpenAI 兼容接口仅支持 base64 编码图像（不支持 URL），且单次请求最多 1 张图，该限制比原生 Qwen-VL API 更严格，详见 [OpenAI兼容-Vision](../../raw/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。  
- > **注意**：`conversations` 接口（用于多轮会话管理）在 [OpenAI兼容-Conversations](../../raw/toolkits-and-frameworks/openai-compatible-conversations.md) 中声明为“实验性功能”，其会话持久化机制与 `chat/completions` 的 `messages` 数组语义不完全等价，生产环境建议优先使用无状态 `messages` 方式维护上下文。  
- **Embedding 维度固定**：`text-embedding-ada-002` 兼容接口实际返回 1024 维向量（对应 `qwen-embedding` 模型），而非 OpenAI 的 1536 维，调用方需适配维度检查逻辑，该差异在 [OpenAI兼容-Embedding](../../raw/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) 中注明。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)


