# get started with agents

百炼平台的 Agent 服务提供从构建、运行到治理的完整能力栈，涵盖托管执行、工作流编排、知识检索、工具接入和安全防护等模块。开发者可按需组合各模块，快速搭建具备上下文感知和工具调用能力的智能体应用。本文基于 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 和 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 整理核心概念与入口。

## 架构总览

Agent 服务按职责分为四层：

| 层级 | 职责 | 核心模块 |
|------|------|----------|
| 开发与运行 | 构建应用，管理会话与执行环境 | Managed Agent、Flow Agent、Harness Agent |
| 上下文 | 连接知识、记忆和数据 | RAG、Memory、Connector、ParseX |
| 工具与能力包 | 按任务接入工具服务 | MCP、Skill |
| 治理与进化 | 观测、评测、优化与安全防护 | Evolution、Security |

## 开发与运行

平台提供三种 Agent 运行模式，适用于不同场景：

- **Managed Agent** — 托管会话、环境与工具执行。适合需要平台全权管理生命周期的场景，开发者只需定义 Agent 逻辑，无需关心底层调度。
- **Flow Agent** — 编排智能体与工作流应用。适合多步骤、多分支的复杂任务流程，支持可视化或代码化编排。
- **Harness Agent** — 隔离执行代码、浏览器操作与文件处理。提供沙箱环境，适合需要安全隔离执行的场景（如代码解释器、网页抓取）。

> **注意**：三种模式并非互斥，实际应用中可组合使用。例如 Flow Agent 编排流程中的某个节点可调用 Harness Agent 进行代码执行。具体组合方式请参考各模块的快速入门文档。

## 上下文能力

为 Agent 提供任务所需的知识和数据：

- **RAG**：知识库检索与问答。将企业文档向量化后供 Agent 检索引用，减少幻觉。
- **Memory**：保存并检索长期记忆。跨会话持久化用户偏好、历史摘要等信息。
- **Connector**：连接企业系统与外部工具。对接数据库、CRM、ERP 等内部系统。
- **ParseX**：文档解析与字段抽取。从非结构化文档中提取结构化字段，供下游消费。

## 工具与能力包

- **MCP（Model Context Protocol）**：接入官方或自定义工具服务。遵循 MCP 协议标准，支持第三方工具市场集成。
- **Skill**：为智能体添加能力包。预封装的功能单元，可直接挂载到 Agent 上扩展能力边界。

详细接入方式参见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中工具与能力包章节。

## 治理与进化

- **Evolution**：观测运行效果，评测与优化 Agent。提供 trace 追踪、自动化评测和迭代优化闭环。
- **Security**：查询资产、防护与风险告警；覆盖内容安全、运行时安全与供应链安全。

## 快速开始

有两条主要路径：

1. **控制台体验**：通过百炼控制台的 Playground 以对话方式创建 Agent，零代码快速验证想法。入口位于控制台 → Playground → Agent 模板。
2. **API 接入**：通过 Managed Agents API 调用 Agent 并接入业务系统。适合生产环境集成，支持会话管理、流式输出等能力。

建议先通过控制台体验理解 Agent 行为，再切换到 API 模式进行工程化集成。完整的入门导航见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)。

## 限制与注意事项

- 各模块独立计费，使用前需确认已开通对应服务并了解配额限制。
- Harness Agent 的沙箱环境有执行时长和资源上限，长时间运行的任务需自行拆分。
- MCP 工具接入需遵循协议规范，自定义工具需完成注册和鉴权配置后方可被 Agent 调用。
- Memory 的存储容量和检索延迟取决于所选规格，生产环境建议提前做容量规划。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)
- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)


