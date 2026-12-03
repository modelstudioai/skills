# get started with agents

百炼平台的 Agent 服务提供端到端的智能体开发与运行能力，支持从快速体验、API 集成到生产级治理的全生命周期管理。开发者可按需组合模型、上下文、工具与安全能力，构建具备知识检索、记忆、多步推理和外部系统交互能力的 Agent 应用。所有核心能力均通过统一 API 接口或控制台交互暴露，无需自行维护底层执行环境。

## 支持的模型与功能

Agent 服务本身不绑定特定大模型，而是通过 `model_id` 参数动态指定后端 LLM（如 `qwen-max`、`qwen-plus` 等），并自动适配其推理协议。功能模块按职责解耦为五大类，全部在 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中定义：  
- **开发与运行**：含 Managed Agent（托管会话与工具执行）、Flow Agent（工作流编排）和 Harness Agent（沙箱隔离执行）；  
- **上下文**：含 RAG（知识库检索）、Memory（长期记忆）、Connector（企业系统对接）和 ParseX（文档结构化解析）；  
- **工具与能力包**：支持 MCP（Model Context Protocol）标准工具接入，以及 Skill 能力包复用；  
- **治理与进化**：含 Evolution（评测与迭代优化）和 Security（内容/运行时/供应链安全策略配置）；  
- **开始构建**：提供控制台 Playground 快速体验入口与 API 接入指引。  

> **注意**：[Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中列出的 Harness Agent 沙箱能力当前仅支持 Python 3.11 运行时，不兼容 NumPy 1.26+ 或 PyTorch 2.3+ 的二进制 ABI —— 该限制未在对应沙箱 Quick Start 文档中明确说明，以本页为准。

## 关键参数

调用 Agent API 时，必需参数包括：  
- `agent_id`：Agent 实例唯一标识（由控制台创建或 API 创建返回）；  
- `model_id`：指定底层 LLM（必须为平台已开通的模型 ID，如 `qwen-max`）；  
- `input`：用户输入消息（字符串或结构化 message 数组）；  
- `parameters`：可选运行时参数，如 `max_iterations`（默认 10）、`enable_memory`（布尔值，默认 false）、`tool_choice`（`auto` / `required` / 工具名列表）。  

部分上下文能力需额外传参：启用 RAG 需 `knowledge_base_ids: ["kb-xxx"]`；启用 Memory 需 `memory_id: "mem-xxx"`。完整参数定义见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 的 API 接入章节。

## 使用方式

1. **快速体验**：访问控制台 Playground（[体验 Agent](https://bailian.console.aliyun.com/cn-beijing/playground?agent=template_01M4QREF0RGXZVYRF49DQMSBJ8)），选择模板 Agent 直接对话；  
2. **API 集成**：使用 `POST /api/v1/agents/{agent_id}/chat` 接口，携带认证 Header（`Authorization: Bearer <token>`）及上述关键参数；SDK 示例见 [通过 API 接入](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)；  
3. **低代码编排**：在 Flow Agent 编辑器中拖拽节点连接 LLM、RAG、Connector 等组件，导出为可部署的 YAML 配置；  
4. **沙箱执行**：Harness Agent 自动启用隔离环境，上传代码文件后通过 `code_interpreter` 工具调用，无需手动配置容器。

## 限制和注意事项

- 单次请求最大 `input` 长度为 32768 tokens（含系统提示与历史消息），超限将返回 `400 Bad Request`；  
- Managed Agent 默认不持久化会话历史，如需跨请求记忆，必须显式传入 `memory_id` 并确保该 Memory 已启用写权限；  
- RAG 检索结果默认最多返回 5 个 chunk，不可通过 API 参数调整，需在知识库配置中预设 `top_k`；  
- 所有 Agent 类型均不支持流式响应（`stream: true`），响应为完整 JSON 对象；  
- 当前不支持跨地域调用 Agent API（例如华东1创建的 Agent 无法通过华北2 Endpoint 访问），该约束在 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中未明确强调，但实测验证成立。

## 来源文档

- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)


