# get started with agents

百炼平台的 Agent 服务提供从构建、运行到治理的完整能力栈，涵盖托管会话、工作流编排、知识检索、工具接入和安全防护等模块。开发者可按需组合这些能力，快速搭建具备上下文感知和工具调用能力的智能体应用。本文梳理核心模块与接入路径，帮助你选择适合的起点。

## 核心模块

Agent 服务按职责划分为四个层次：

### 开发与运行

负责 Agent 的构建、会话管理和执行环境，包含三种模式：

| 模式 | 定位 | 适用场景 |
|------|------|----------|
| **Managed Agent** | 托管会话、环境与工具执行 | 需要平台管理生命周期和工具调用的标准 Agent |
| **Flow Agent** | 编排智能体与工作流应用 | 多步骤流程、条件分支、多 Agent 协作 |
| **Harness Agent** | 隔离执行代码、浏览器操作与文件处理 | 需要沙箱环境的代码执行或文件操作任务 |

详细架构与选型说明见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

### 上下文（Context）

为 Agent 提供任务所需的知识和数据：

- **RAG** — 知识库检索与问答，将私有文档注入 Agent 上下文。
- **Memory** — 长期记忆的保存与检索，支持跨会话状态延续。
- **Connector** — 连接企业系统与外部工具，打通数据源。
- **ParseX** — 文档解析与字段抽取，处理非结构化输入。

### 工具与能力包

按任务需求为 Agent 扩展能力：

- **MCP（Model Context Protocol）** — 接入官方或自定义工具服务，标准化 Agent 与外部工具的交互协议。
- **Skill** — 为智能体添加预封装的能力包，降低集成成本。

### 治理与进化

保障 Agent 的运行质量与安全：

- **Evolution** — 观测运行效果、评测与优化 Agent 表现。
- **Security** — 资产查询、风险告警，覆盖内容安全、运行时安全与供应链安全。

## 接入方式

平台提供两种主要接入路径：

1. **控制台体验** — 通过对话界面直接创建和调试 Agent，适合快速验证想法。入口位于百炼控制台的 Playground 页面。
2. **API 接入** — 通过 Managed Agents API 调用 Agent 并集成到业务系统，适合生产环境部署。

> **注意**：[开始使用](../../raw/application-user-guide/get-started-with-agents.md) 页面当前仅包含指向 Agent 服务概览的导航链接，尚未提供独立的快速入门教程。建议直接从 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中各模块的快速开始文档入手。

## 限制与注意事项

- **模块独立性**：各模块（RAG、Memory、MCP 等）可独立使用，也可组合接入同一个 Agent，按需选配即可。
- **执行环境隔离**：涉及代码执行或浏览器操作的场景应使用 Harness Agent（沙箱），避免在 Managed Agent 中直接执行不可信代码。
- **安全配置**：生产环境上线前建议配置 Security 模块的内容安全与运行时防护策略，并通过 Evolution 模块建立评测基线。

## 来源文档

- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)
- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)



