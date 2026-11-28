# get started with agents

百炼平台的 Agent 服务提供端到端的智能体开发与运行能力，支持从快速体验、API 集成到生产级治理的全生命周期管理。开发者可按需组合模型、工具、知识和安全模块，构建具备上下文感知与自主执行能力的 Agent 应用。本文档聚焦核心使用路径，涵盖能力范围、关键配置项、接入方式及已知约束。

## 支持的模型与功能

Agent 服务本身不绑定特定大模型，而是通过 `model_id` 参数动态指定底层 LLM（如 `qwen-max`、`qwen-plus`），并支持多模型协同编排。功能模块按用途划分为四类：  
- **开发与运行层**：提供 `Managed Agent`（托管会话与工具执行）、`Flow Agent`（可视化工作流编排）和 `Sandbox`（隔离式代码/浏览器/文件执行环境）；  
- **上下文层**：集成 `RAG`（知识库检索）、`Memory`（[长期记忆](../concepts/long-term-memory.md)存储）、`Connector`（企业系统对接）和 `ParseX`（文档结构化解析）；  
- **工具与能力层**：支持基于 [MCP](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 协议接入官方或自定义工具，以及复用预置 `Skill` 能力包；  
- **治理与进化层**：提供 `Evolution`（效果评测与迭代优化）和 `Security`（内容/运行时/供应链安全管控）能力。

> **注意**：原始文档中 `Sandbox` 的能力描述为“隔离执行代码、浏览器操作与文件处理”，但当前 API 文档明确指出 Sandbox **不支持浏览器操作**（仅支持 Python 代码沙箱与轻量文件处理），请以 [../agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中的最新限制说明为准。

## 关键参数

调用 Agent 接口时，以下参数为必需或强相关：  
- `agent_id`：Agent 实例唯一标识（由控制台创建或 API 创建返回）；  
- `model_id`：指定底层推理模型（必须与 Agent 所支持的模型列表兼容，详见 [../agent-development/managed-agents/managed-agents-start-using/managed-agents-quick-start.md](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)）；  
- `input`：用户输入文本，部分 Agent 支持结构化输入（如 JSON 格式的 `files` 或 `context` 字段）；  
- `stream`：布尔值，控制是否启用流式响应（默认 `false`）；  
- `tools`：显式声明启用的工具列表（如 `["rag", "memory"]`），未声明则不触发对应上下文能力。

## 使用方式

1. **快速体验**：访问 [体验 Agent](https://bailian.console.aliyun.com/cn-beijing/playground?agent=template_01M4QREF0RGXZVYRF49DQMSBJ8) 控制台 Playground，无需编码即可对话创建并调试 Agent；  
2. **API 集成**：调用 `POST /v1/agents/{agent_id}/chat` 接口（参考 [../application-api-reference/managed-agents-api/managed-agents-api-overview.md](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)），传入 `agent_id` 与 `input` 即可获得响应；  
3. **低代码编排**：使用 Flow Agent 在控制台拖拽节点，连接 RAG、Skill、Connector 等模块，导出为可部署的 YAML 配置。

## 限制和注意事项

- 单次请求最大 `input` 长度为 32768 token，超出将被截断（非报错）；  
- Managed Agent 默认会话超时时间为 15 分钟，超时后 `session_id` 失效，需重新初始化；  
- RAG 检索结果默认最多返回 5 个 chunk，不可在请求中覆盖该限制；  
- 当前所有 Agent 类型均**不支持跨区域调用**（例如在 cn-hangzhou 创建的 Agent 仅能通过同地域 API Endpoint 访问）；  
- `ParseX` 的文档解析能力依赖文件类型与大小（仅支持 PDF/DOCX/TXT，单文件 ≤ 50MB），详细约束见 [../agent-context/getting-started-overview/parse-start-using/quickstart.md](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

## 来源文档

- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)


