# get started with agents

百炼平台的 Agent 服务提供从构建、运行到治理的完整能力栈，开发者可按需组合知识检索、工具调用、安全防护等模块。本文梳理 Agent 服务的核心组件与接入路径，帮助你快速选定技术方案并开始开发。

## 服务架构总览

Agent 服务按职责划分为四个层次：**开发与运行**、**上下文**、**工具与能力包**、**治理与进化**。各层独立可用，按需组合。详细的服务全景可参阅 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

### 开发与运行

平台提供三种 Agent 运行模式，适用于不同场景：

| 模式 | 定位 | 典型场景 |
|------|------|----------|
| **Managed Agent** | 托管会话、环境与工具执行 | 需要平台管理完整生命周期的对话式 Agent |
| **Flow Agent** | 编排智能体与工作流应用 | 多步骤任务编排、条件分支、多 Agent 协作 |
| **Harness Agent** | 隔离执行代码、浏览器操作与文件处理 | 需要沙箱环境的安全代码执行场景 |

- **Managed Agent** 适合快速启动，平台负责会话管理和工具调度，开发者聚焦业务逻辑。
- **Flow Agent** 适合复杂流程，支持可视化编排多个智能体节点和工作流步骤。
- **Harness Agent** 提供隔离沙箱，适用于代码生成执行、网页自动化、文件解析等需要安全边界的任务。

### 上下文能力

为 Agent 注入外部知识和数据，包含四个子模块：

- **RAG**：知识库检索与问答，将文档切片后通过向量检索为 Agent 提供事实依据。
- **Memory**：长期记忆的保存与检索，使 Agent 能跨会话记住用户偏好和历史交互。
- **Connector**：连接企业系统与外部工具（数据库、API、SaaS 服务等），打通数据孤岛。
- **ParseX**：文档解析与字段抽取，将非结构化文档转为结构化数据供 Agent 消费。

### 工具与能力包

- **MCP（Model Context Protocol）**：接入官方或第三方工具服务，也可注册自定义 MCP Server，扩展 Agent 的外部操作能力。
- **Skill**：预封装的能力包，可直接挂载到智能体上，减少重复开发。

关于工具接入的具体协议和配置方式，参见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中工具与能力包章节的链接。

### 治理与进化

- **Evolution**：提供 Agent 运行观测、评测与优化闭环，帮助持续改进 Agent 表现。
- **Security**：覆盖内容安全、运行时安全与供应链安全，支持资产查询、防护策略配置和风险告警。

## 接入方式

平台提供两条主要接入路径：

1. **控制台体验**：通过百炼控制台的 Playground，以对话方式快速创建和调试 Agent，无需编写代码即可验证效果。
2. **API 接入**：通过 Managed Agents API 将 Agent 集成到业务系统。API 支持会话管理、消息发送、工具调用等完整交互流程。

> **注意**：控制台 Playground 创建的 Agent 模板与 API 创建的 Agent 在配置管理上可能存在差异，建议在生产环境中统一使用 API 方式管理 Agent 生命周期，以确保配置的可追溯性和一致性。

对于大多数开发者，推荐的起步路径是：先在 Playground 中验证 Agent 的 prompt 和工具配置，确认可行后再通过 API 接入生产系统。完整的 API 参考见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中"开始构建"部分提供的 API 文档入口。

## 限制与注意事项

- **运行模式选择**：三种 Agent 模式（Managed / Flow / Harness）面向不同场景，不支持在同一 Agent 实例中混用。如需同时具备工作流编排和沙箱执行能力，需在 Flow Agent 中将 Harness 作为工具节点调用。
- **上下文模块独立性**：RAG、Memory、Connector、ParseX 各自独立计费和管理，按需开通，未开通的模块不会影响 Agent 基础运行。
- **MCP 工具注册**：自定义 MCP Server 需符合 Model Context Protocol 规范，平台对工具的超时时间和并发调用数有默认限制，具体阈值以 API 文档为准。
- **安全能力前置**：建议在 Agent 上线前完成 Security 模块的基础配置，尤其是内容安全过滤和运行时权限边界，避免生产环境出现未预期的工具调用或输出风险。

## 来源文档

- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)


