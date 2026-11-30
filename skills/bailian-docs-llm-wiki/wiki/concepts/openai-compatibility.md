# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一套标准化 RESTful API 协议层，完全遵循 OpenAI v1.x 的请求/响应格式（如 `/chat/completions`、`/embeddings`、`/batches` 等端点），使开发者能复用现有 OpenAI SDK、工具链和代码逻辑，零改造接入百炼托管的 Qwen 系列及全模态模型。

## 在百炼平台的不同场景中，这个概念如何使用

- **SDK 快速迁移**：Python/Node.js/Java 开发者可直接使用官方 `openai` SDK（≥1.0.0），仅需替换 `base_url` 和 `api_key`，无需修改调用方法（如 `client.chat.completions.create()`）；DashScope Python SDK 2.0 也原生支持该协议，推荐新项目统一采用。
- **第三方开发工具集成**：Qoder、WorkBuddy、Cherry Studio、VS Code 插件等客户端，通过配置 OpenAI 兼容 Base URL 和百炼 API Key，即可调用 `qwen4-max`、`qwen3.8-flash` 等模型，支持[流式输出](streaming.md)、图像输入（部分工具）、`thinking_budget` 等高级参数。
- **LangChain 等框架嵌入**：通过 `BailianChatModel` 或 `BailianEmbeddings` 封装类，将百炼作为 LangChain 的 LLM/Embeddings 后端，无缝接入 Chains、Agents 和 RAG 流程。
- **CLI 工具统一入口**：`bl` 命令行工具底层默认走 OpenAI 兼容协议（如 `bl text chat` 实际调用 `/chat/completions`），并自动处理 Workspace 路由、文件上传、异步轮询等细节，对用户透明。
- **批量与异步任务**：`/batches` 接口支持上传 `.jsonl` 文件批量提交请求（每行一个标准 OpenAI 格式 `chat/completions` 请求），适用于数据标注、A/B 测试等场景；结果通过 `GET /batches/{id}` 获取。
- **多模态与向量能力扩展**：除标准文本外，兼容接口还支持 `vision`（`qwen3-vl-plus`，要求 base64 图像）、`embeddings`（返回 1024 维向量，对应 `qwen-embedding`）、`files`（文件上传管理）等端点，覆盖主流 AI 工作流。

## 关键参数和配置

- **必需参数**：
  - `model`：必须为百炼平台真实模型 ID（如 `qwen3.8-max`、`qwen3-vl-plus`），**不支持 OpenAI 模型名（如 `gpt-4o`）**；大小写敏感，不可添加前缀/后缀。
  - `api_key`：使用百炼控制台生成的 API Key（按量计费、Token Plan 或 Coding Plan 对应不同 Key），通过请求头 `Authorization: Bearer <key>` 传递。
  - `base_url`：必须为百炼专属兼容域名，格式为 `https://{workspace-id}.{region}.maas.aliyuncs.com/compatible-mode/v1`（按量计费）、`https://token-plan.{region}.maas.aliyuncs.com/compatible-mode/v1`（Token Plan）或 `https://coding.dashscope.aliyuncs.com/v1`（Coding Plan）；路径末尾 `/v1` 不可省略。

- **通用模型参数**（行为与 Qwen 原生一致）：
  - `messages`：严格遵循 OpenAI 格式（`[{ "role": "user", "content": "..." }]`），多模态需按规范组织 text/image 字段。
  - `stream`：布尔值，默认 `false`；启用后返回 SSE 流，推荐生产环境开启以降低延迟。
  - `max_tokens`：最大输出长度，范围 `[1, 模型上限]`（如 `qwen4-max` 非思考模式上限为 131072）。
  - `temperature` / `top_p` / `top_k`：采样控制参数，取值范围同原生 API。

- **百炼专属参数**（仅在兼容接口中生效）：
  - `enable_thinking`：启用思考链模式，**必须配合 `stream=true` 和 `incremental_output=true`**，否则报错。
  - `thinking_budget`：思考步骤数上限（正整数），需 ≤ 模型允许最大值。
  - `enable_search`：仅在 OpenAI 兼容-Responses 接口可用（非标准 `/chat/completions`），用于自动联网搜索。
  - `response_format`：支持 `{"type": "json_object"}` 及 JSON Schema，强制模型输出结构化 JSON。

- **注意项**：
  - Vision 接口仅接受 base64 编码图像（不支持 URL），单次最多 1 张图；
  - Embedding 接口返回固定 1024 维向量（非 OpenAI 的 1536 维），调用方需适配；
  - `conversations` 接口为实验性功能，生产环境建议用无状态 `messages` 数组维护上下文。

## 关联主题页

- [preparations](../api/preparations.md)
- [capabilities](../guides/capabilities.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [more about models](../api/more-about-models.md)


