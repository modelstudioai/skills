# get started with agents

百炼平台提供从 Agent 构建、上下文增强到治理优化的全链路能力，支持托管会话、工作流编排及沙箱隔离执行等多种模式。开发者可通过控制台快速体验或 API 接入业务系统，按需组合知识库、工具服务及安全组件以构建生产级智能体应用。

### 核心架构与运行模式

根据 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 的定义，Agent 的运行环境主要分为三类，开发者需根据业务场景选择：

*   **Managed Agent**：适用于需要托管会话状态、执行环境及工具调用的标准场景，简化运维复杂度。
*   **Flow Agent**：侧重于多智能体协作与工作流编排，适合复杂逻辑的任务分解与调度。
*   **Harness Agent**：提供隔离的执行环境，专门用于处理代码执行、浏览器自动化操作及文件解析等高风险或高资源消耗任务。

### 上下文增强能力

为提升 Agent 的任务处理能力，平台提供了丰富的上下文连接组件。依据 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)，主要包含以下模块：

1.  **RAG (检索增强生成)**：连接私有知识库，实现基于文档的精准问答。
2.  **Memory (记忆库)**：保存并检索[长期记忆](../concepts/long-term-memory.md)，维持跨会话的用户偏好与历史上下文。
3.  **Connector (连接器)**：打通企业现有系统与外部数据源，实现实时数据交互。
4.  **ParseX**：专注于非结构化文档的解析与关键字段抽取，为后续处理提供结构化输入。

### 工具扩展与安全治理

在功能扩展方面，Agent 支持通过 **MCP** (Model Context Protocol) 接入官方或自定义的工具服务，以及通过 **Skill** 添加预定义的能力包。这些机制允许开发者灵活地赋予 Agent 搜索、计算或特定业务逻辑处理能力。

在治理层面，平台集成了 **Evolution** 模块用于观测运行效果、进行评测与优化；同时提供 **Security** 能力，涵盖内容安全、运行时防护及供应链风险管理，确保 Agent 在生产环境中的合规性与稳定性。

### 接入方式与注意事项

开发者可以通过两种主要途径开始构建 Agent：
*   **控制台体验**：直接访问百炼控制台的 Playground，通过对话式界面快速创建和测试 Agent。
*   **API 集成**：参考 Managed Agents API 文档，将 Agent 能力嵌入自有业务系统。

> **注意**：原始文档中关于“开始使用”的指引较为简略，仅指向了概览页面。实际开发中，请务必查阅各子模块（如 RAG、MCP、Sandbox）的具体 Quick Start 指南，因为不同运行模式（Managed vs Harness）对资源配额和安全策略的要求存在显著差异。此外，[开始使用](../../raw/application-user-guide/get-started-with-agents.md) 页面本身未包含具体参数配置细节，所有关键参数（如超时时间、Token 限制、并发数）均需在对应的 API 参考或子模块文档中确认。

## 来源文档

- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)
- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)


