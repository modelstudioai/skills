# get started with agents

百炼平台提供从 Agent 构建、运行到治理的全链路能力，支持托管会话、工作流编排及沙箱隔离执行等多种模式。开发者可通过控制台快速体验或 API 接入业务系统，并灵活组合知识库、记忆、工具及安全组件以增强 Agent 能力。

## 核心架构与运行模式

Agent 的开发与运行主要依赖以下三种模式，开发者需根据业务场景选择合适的架构：

*   **Managed Agent**：适用于需要托管会话状态、环境管理及工具执行的场景，简化了基础设施维护成本。
*   **Flow Agent**：侧重于智能体与工作流的可视化编排，适合复杂逻辑的任务流转。
*   **Harness Agent**：提供隔离的执行环境，专门用于处理代码执行、浏览器操作及文件处理等高风险或高资源消耗任务。

详细的功能介绍与快速入门指南请参考 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

## 上下文增强能力

为提升 Agent 的任务处理能力，平台提供了丰富的上下文连接组件：

1.  **RAG (检索增强生成)**：通过知识库实现精准检索与问答。
2.  **Memory (记忆库)**：保存并检索长期记忆，维持多轮对话的连贯性。
3.  **Connector (连接器)**：打通企业系统与外部工具数据源。
4.  **ParseX**：专注于文档解析与关键字段抽取。

这些组件共同构成了 Agent 的知识底座，具体配置方法可在 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中查阅各模块的快速开始链接。

## 工具扩展与治理

### 工具接入
Agent 的能力边界可通过以下两种方式扩展：
*   **MCP (Model Context Protocol)**：接入官方或自定义的工具服务，标准化模型与上下文的交互协议。
*   **Skill (技能包)**：为智能体添加预定义的能力包，快速复用常见功能。

### 安全与优化
在 Agent 上线后，需关注其运行效果与安全合规：
*   **Evolution**：提供观测、评测与优化工具链，帮助持续迭代 Agent 性能。
*   **Security**：涵盖资产查询、内容安全、运行时防护及供应链风险管理。

> **注意**：原始文档中关于“开始使用”的入口仅指向概览页，未直接列出 API 调用的具体参数细节。若需通过 API 接入业务系统，请务必参考 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中提供的 Managed Agents API 链接获取最新的接口规范与鉴权方式。

## 快速启动路径

开发者可根据需求选择以下两种启动方式：

1.  **控制台体验**：访问百炼控制台 Playground，通过对话式界面快速创建和测试 Agent 原型。
2.  **API 集成**：阅读 Managed Agents API 文档，将 Agent 能力嵌入现有业务系统中。

## 来源文档

- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)
- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)


