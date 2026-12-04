# get started with agents

百炼平台的 Agent 服务提供从构建、运行到治理的完整能力栈，涵盖托管执行、工作流编排、知识接入、工具集成和安全防护等模块。开发者可根据业务场景选择合适的 Agent 类型，按需组合上下文与工具能力，快速将智能体接入生产系统。本文基于 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 梳理核心架构与入门路径。

## Agent 类型与开发模式

平台提供三种 Agent 运行模式，适用于不同复杂度的任务场景：

| 类型 | 定位 | 适用场景 |
|------|------|----------|
| **Managed Agent** | 托管会话、环境与工具执行 | 标准对话式智能体，需要平台管理生命周期和工具调用 |
| **Flow Agent** | 编排智能体与工作流应用 | 多步骤流程编排、条件分支、多 Agent 协作 |
| **Harness Agent** | 隔离执行代码、浏览器操作与文件处理 | 需要沙箱环境的代码执行、网页交互、文件操作类任务 |

- **Managed Agent** 适合大多数常规场景，平台负责会话管理和工具调度，开发者聚焦于 [prompt](prompt.md) 和工具配置。
- **Flow Agent** 面向需要可视化编排的复杂工作流，支持节点间的数据流转与逻辑控制。
- **Harness Agent** 提供安全隔离的执行环境，适合不可信代码运行或需要浏览器自动化的场景。

详细接入方式参见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中各模块的快速开始链接。

## 上下文能力

为 Agent 提供任务所需的知识和数据，包含四个子模块：

### RAG（知识库检索）
将文档导入知识库，Agent 运行时自动检索相关片段作为上下文，实现基于私有知识的问答。

### Memory（长期记忆）
跨会话保存和检索用户偏好、历史交互等信息，使 Agent 具备持续学习能力。

### Connector（外部连接）
连接企业系统（如数据库、CRM、ERP）与外部工具，让 Agent 能读写业务数据。

### ParseX（文档解析）
对上传文档进行结构化解析与字段抽取，适用于合同审查、表单处理等场景。

## 工具与能力包

通过标准化接口为 Agent 扩展能力：

- **MCP（Model Context Protocol）**：接入官方预置或自定义的工具服务，遵循统一协议规范，支持第三方 MCP Server 集成。
- **Skill（能力包）**：以打包形式为智能体添加复合能力，可包含多个工具和预设逻辑。

> **注意**：MCP 与 Skill 的区别在于粒度——MCP 是单个工具服务的标准接入协议，Skill 是面向特定任务的能力组合包。选择时根据需求复杂度决定：单工具调用用 MCP，复合能力用 Skill。

## 治理与进化

生产环境中需要对 Agent 进行持续观测和安全管控：

- **Evolution**：提供运行观测、效果评测与优化建议，帮助开发者迭代提升 Agent 表现。
- **Security**：覆盖内容安全、运行时安全与供应链安全，支持资产查询、防护策略配置和风险告警。

## 快速开始

有两条入门路径：

1. **控制台体验**：通过百炼控制台的 Playground，以对话方式创建和调试 Agent，无需编写代码即可验证效果。
2. **API 接入**：通过 Managed Agents API 将 Agent 集成到业务系统，适合需要程序化调用的生产场景。API 文档入口见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中的"通过 API 接入"部分。

建议先在 Playground 中完成原型验证，确认 Agent 行为符合预期后再通过 API 接入线上系统。

## 来源文档

- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)


