# get started with agents

百炼平台的 Agent 服务提供从构建、运行到治理的完整能力栈，涵盖托管执行、工作流编排、知识接入、工具扩展和安全防护等模块。开发者可以按需组合这些能力，快速搭建具备上下文感知和工具调用能力的智能体应用。本文基于 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 和 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 整理核心概念与入口。

## 核心架构

Agent 服务按职责分为四层：

| 层级 | 说明 |
|------|------|
| **开发与运行** | 构建应用，管理会话与执行环境 |
| **上下文** | 连接知识、记忆和数据，为 Agent 提供任务上下文 |
| **工具与能力包** | 按任务接入工具服务，扩展 Agent 能力 |
| **治理与进化** | 观测运行效果，评测优化，配置安全防护 |

## 开发与运行

平台提供三种 Agent 运行模式，适用于不同场景：

- **Managed Agent** — 托管会话、环境与工具执行。适合需要平台全权管理生命周期的场景，开箱即用。
- **Flow Agent** — 编排智能体与工作流应用。适合多步骤、有分支逻辑的复杂任务流程。
- **Harness Agent** — 隔离执行代码、浏览器操作与文件处理。适合需要沙箱环境的安全敏感型任务。

> **注意**：三种模式并非互斥，实际项目中可组合使用。例如用 Flow Agent 编排主流程，在特定节点调用 Harness Agent 执行代码。具体组合方式请参考各模式的快速入门文档。

## 上下文能力

为 Agent 注入外部知识和状态，包含四个子模块：

| 模块 | 功能 | 典型用途 |
|------|------|----------|
| **RAG** | 知识库检索与问答 | 企业文档问答、产品手册查询 |
| **Memory** | 保存并检索长期记忆 | 跨会话用户偏好、历史交互摘要 |
| **Connector** | 连接企业系统与外部工具 | 对接 CRM、ERP、数据库等业务系统 |
| **ParseX** | 文档解析与字段抽取 | 合同关键信息提取、表格结构化 |

详细接入方式见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中各模块的快速入门链接。

## 工具与能力包

- **MCP（Model Context Protocol）** — 接入官方或第三方工具服务，也可注册自定义工具。遵循 MCP 协议标准，支持动态发现和调用。
- **Skill** — 为智能体添加预封装的能力包，降低重复开发成本。

## 治理与进化

- **Evolution** — 提供 Agent 运行观测、评测与优化闭环。用于持续迭代 Agent 表现。
- **Security** — 覆盖内容安全、运行时安全与供应链安全，支持资产查询、防护策略配置和风险告警。

## 快速上手路径

1. **体验优先**：通过控制台 Playground 以对话方式创建 Agent，零代码验证想法。
2. **API 接入**：通过 Managed Agents API 将 Agent 集成到业务系统，适合生产环境部署。

建议先通过 Playground 熟悉 Agent 行为，再切换到 API 模式进行工程化集成。API 文档入口见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 页面的"通过 API 接入"部分。

## 限制与注意事项

- 各子模块（RAG、Memory、Connector 等）有独立的配额和计费规则，使用前需确认已开通对应服务。
- Harness Agent 的沙箱执行存在资源上限（CPU / 内存 / 执行时长），超限任务会被终止。
- MCP 工具的可用性取决于服务端状态，建议在 Flow Agent 中加入超时和降级逻辑。
- Security 模块的防护策略需主动配置，默认不启用全部规则。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)
- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)


