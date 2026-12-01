# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组标准化 RESTful API，严格遵循 OpenAI 官方 API 协议规范（如 `/chat/completions`、`/embeddings`、`/responses` 等路径），支持使用标准 OpenAI SDK（Python/Node.js/Java/Go）直接调用百炼全系列模型，无需修改业务代码逻辑，仅需替换 `base_url` 和 `api_key` 即可完成迁移。

## 在百炼平台的不同场景中，这个概念如何使用

- **快速迁移与多框架复用**：开发者可复用现有基于 OpenAI SDK 的代码、LangChain / LlamaIndex / DSPy 等生态工具链，只需将 `base_url` 指向百炼业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`），即可调用 `qwen4-max`、`qwen3-vl-plus`、`text-embedding-v4` 等模型，显著降低接入成本。  
- **统一协议下的能力分层**：同一协议下提供不同语义层级的接口：  
  - `chat/completions`：标准对话接口，支持流式/非流式文本生成与基础多模态（图像/视频 URL 输入），但**不支持 `Qwen-Audio`**；  
  - `responses`：增强型 Agent 接口，内置联网搜索、代码解释器、网页抽取、知识库检索等工具，并通过 `previous_response_id` 实现服务端上下文缓存与多轮会话管理；  
  - `conversations`：轻量级会话管理接口，自动维护对话历史，适合聊天机器人等状态敏感场景；  
  - `embeddings` / `files` / `batches`：分别对应向量嵌入、文件上传分析、批量异步推理，覆盖 RAG、文档处理、离线任务等典型工作流。  
- **客户端与 IDE 集成**：Qoder、Cursor、Claude Code、VS Code 插件等主流 AI 编程客户端，均通过配置 OpenAI 兼容 `base_url` 和对应计费方案的 API Key（如 `tp-xxx`、`sk-xxx`）即可启用百炼模型，支持对话补全、代码生成、Agent 执行等全部功能。  
- **CLI 工具直通调用**：`bl text chat` 命令底层即封装 OpenAI 兼容 Chat 接口，支持 `--enable-search`、`--tool` 等参数透传，实现命令行一键调用带工具的智能体能力。

## 关键参数和配置

- **`base_url`（必需）**：必须使用**业务空间专属域名**，格式为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`。不可使用旧版 `dashscope.aliyuncs.com` 或通用域名，否则触发 `401 InvalidApiKey`。`{WorkspaceId}` 和 `{region}` 需与 API Key 所属地域及业务空间严格一致。  
- **`api_key`（必需）**：通过环境变量 `DASHSCOPE_API_KEY` 或 SDK 初始化参数传入。注意：不同计费方案（[Token](token.md) Plan / 按量计费 / Coding Plan）的 API Key 前缀不同（`tp-` / `sk-` / `cp-`），**不可跨方案混用**。  
- **`model`（必需）**：模型 ID 必须与控制台开通列表完全一致（大小写敏感），例如 `qwen4-max`、`qwen3-vl-plus`、`text-embedding-v4`。未开通模型将返回 `404 ModelNotFound`。  
- **`stream`（按需）**：部分模型（如思考模式模型）**仅支持[流式输出](streaming-output.md)**，设置 `stream=False` 将报错 `This model only support stream mode`。  
- **`store`（Responses 专属）**：设为 `true` 才能通过 `response_id` 后续调用 `GET /responses/{id}` 获取结果、删除或列出输入项。  
- **`purpose`（Files 接口必需）**：上传文件时必填，取值为 `"file-extract"`（文档解析）、`"batch"`（批量任务）、`"fine-tune"`（微调）之一。  
- **`dimensions`（Embedding 可选）**：仅 `text-embedding-v3/v4` 支持，用于指定输出向量维度（如 `1024`）。  

> ⚠️ 注意：`Qwen-Audio` 模型**明确不支持 OpenAI 兼容协议**，仅可通过 DashScope 原生协议调用；`qwen3.8-omni-flash` 等实时音视频模型也需使用 AOQ SDK，而非 OpenAI 接口。

## 面向开发者，简洁实用

- ✅ **推荐初始化方式（Python）**：
  ```python
  from openai import OpenAI
  client = OpenAI(
      api_key=os.getenv("DASHSCOPE_API_KEY"),  # 强烈建议用环境变量
      base_url="https://your-workspace-id.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
  )
  ```

- ✅ **流式 Chat 调用（生产环境首选）**：
  ```python
  response = client.chat.completions.create(
      model="qwen4-max",
      messages=[{"role": "user", "content": "你好"}],
      stream=True
  )
  for chunk in response:
      if chunk.choices[0].delta.content:
          print(chunk.choices[0].delta.content, end="", flush=True)
  ```

- ✅ **带工具的 Responses 调用（Agent 场景）**：
  ```python
  response = client.responses.create(
      model="qwen4-max",
      input="查一下今天北京的天气",
      store=True,
      tools=[{"type": "web_search"}]
  )
  # 后续用 response.id 调用 GET /responses/{id} 获取最终结果
  ```

- ❌ **避免踩坑**：  
  - 不要硬编码 `api_key`；  
  - 不要跨地域混用 `api_key` 与 `base_url`；  
  - 不要用 OpenAI 兼容接口调用 `Qwen-Audio` 或实时音视频模型；  
  - `qwen3.8-omni-flash` 等 Omni 模型请优先使用 `responses` 或 `conversations` 接口，而非基础 `chat/completions`。

## 关联主题页

- [preparations](../api/preparations.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [capabilities](../guides/capabilities.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [more about models](../api/more-about-models.md)


