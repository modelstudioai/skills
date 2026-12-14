# 函数调用与工具集成

函数调用（Function Calling）与工具集成是百炼平台赋予大模型“行动能力”的核心机制，允许模型根据用户意图自主判断何时、如何调用外部 API、插件或 MCP 服务，从而突破纯文本生成的局限，实现实时信息获取、业务系统对接及复杂任务编排。

## 在百炼平台不同场景中的应用

### 1. OpenAI 兼容接口与 Responses API
在通过标准 Chat Completions 或新版 Responses API 调用模型时，开发者可在请求中定义 `tools` 参数。
*   **Chat Completions**：需手动解析模型返回的 `tool_calls` 字段，执行本地逻辑后，将结果以 `role: tool` 的消息形式回传给模型进行最终回答生成。
*   **Responses API**：作为演进版本，内置了联网搜索、代码解释器等常用工具。对于具备 Agent 能力的模型（如 `qwen4-max`, `qwen3.8-max`），该接口能更自然地处理多轮工具调用和状态管理，支持通过 `previous_response_id` 简化上下文维护。

### 2. Managed Agents API (智能体生命周期)
在构建可复用的智能体配置时，工具集成是核心组成部分。
*   **工具包类型**：支持挂载 `builtin_toolkit`（如 `bash`, `web_search`）和 `mcp_toolkit`（引用外部 MCP 服务器）。
*   **权限与控制**：可通过 `default_config` 设置工具包的默认开关和审批策略，或通过 `configs` 对单个工具进行细粒度覆盖（如传递专属参数 `params`）。
*   **知识检索集成**：若启用 `search_knowledgebases`，必须在配置中提供有效的 `knowledge_application_id`，否则创建失败。

### 3. Flow Agent 可视化开发 (Agent 2.0 & Workflow)
在低代码/零代码场景中，工具集成被抽象为节点或统一资源。
*   **Agent 2.0**：推荐模式。知识库、MCP 服务、插件均被视为“工具”，由模型自主决定调用时机和顺序，无需预先固定流程，适合开放式对话和复杂规划。
*   **Workflow**：适用于确定性流程。通过拖拽“API 节点”、“MCP 节点”、“插件节点”或“函数计算节点”串联执行。注意脚本节点运行在隔离沙箱中，无法直接访问公网，必须通过专用工具节点发起网络请求。

### 4. LangChain 框架集成
百炼原生支持 LangChain 生态。开发者可通过 `langchain_openai` 或 `langchain_community` (DashScope) 模块，利用标准的 Tool 定义方式接入百炼模型，实现 Python、JavaScript 和 Java 环境下的工具调用链构建。

## 关键参数与配置

| 参数/字段 | 所属场景 | 说明 |
| :--- | :--- | :--- |
| `tools` | Chat/Responses API | JSON 数组，定义可用函数的名称、描述及参数 Schema。 |
| `tool_choice` | Chat/Responses API | 控制模型是否强制调用工具 (`required`)、自动选择 (`auto`) 或禁用 (`none`)。 |
| `enable_thinking` | Responses/Batch | 布尔值。开启深度思考模式有助于提升复杂工具调用的规划准确性，但会增加 Token 消耗。 |
| `permission_policy` | Managed Agents | 定义工具调用的审批策略，用于安全管控敏感操作。 |
| `knowledge_application_id` | Managed Agents | 启用知识检索工具时必填的服务 ID。 |
| `base_url` | 所有 SDK/API | 建议使用包含 `{WorkspaceId}` 的业务空间专属域名以提升稳定性。 |

## 开发者最佳实践

1.  **优先使用 Responses API**：对于新开发的 Agent 应用，建议采用 Responses API 而非传统的 Chat Completions，以获得更好的内置工具支持和状态管理能力。
2.  **明确工具描述**：在定义自定义函数或 MCP 工具时，`description` 字段至关重要。清晰的功能边界和参数说明能显著降低模型幻觉和错误调用率。
3.  **区分 Agent 与 Workflow**：
    *   若任务步骤固定、逻辑确定，使用 **Workflow** 编排工具节点，确保执行可控且成本更低。
    *   若任务开放、需动态决策，使用 **Agent 2.0**，让模型自主调度工具和知识库。
4.  **生产环境文件存储**：若工具涉及文件上传（如文档解析），严禁在生产环境使用百炼提供的临时 URL（有效期仅 48 小时且限流严格），应接入阿里云 OSS 等稳定存储服务。
5.  **地域一致性**：确保 API Key、Base URL 以及所引用的 MCP 服务器或知识库服务位于同一地域，避免因跨地域绑定导致的鉴权失败或延迟增加。

## 关联主题页

- [more about models](../api/more-about-models.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [managed agents api agent api](../api/managed-agents-api-agent-api.md)
- [agent development llm application](../guides/agent-development-llm-application.md)


