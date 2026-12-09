# get started with agents

百炼平台的 Agent 服务提供从构建、运行到治理的完整能力栈，涵盖托管会话、工作流编排、知识检索、工具接入和安全防护等模块。开发者可按需组合这些能力，快速搭建具备上下文感知和工具调用能力的智能体应用。本文梳理 Agent 服务的核心模块与使用入口，帮助你选择合适的技术路径。

## 核心模块总览

Agent 服务按职责划分为四大类：**开发与运行**、**上下文**、**工具与能力包**、**治理与进化**。详细的服务分类与说明参见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

### 开发与运行

负责构建应用、管理会话与执行环境，包含三种 Agent 类型：

| Agent 类型 | 定位 | 适用场景 |
|---|---|---|
| **Managed Agent** | 托管会话、环境与工具执行 | 需要平台托管运行时，快速上线对话式 Agent |
| **Flow Agent** | 编排智能体与工作流应用 | 多步骤任务编排、条件分支、多 Agent 协作 |
| **Harness Agent** | 隔离执行代码、浏览器操作与文件处理 | 需要沙箱环境执行不可信代码或操作文件系统 |

- **Managed Agent** 适合大多数标准场景，平台负责会话状态管理和工具调度，开发者只需定义 Agent 配置。
- **Flow Agent** 面向复杂业务流程，支持将多个智能体节点串联为工作流。
- **Harness Agent** 提供安全隔离的执行沙箱，适用于代码解释器、自动化浏览器操作等需要受控环境的任务。

### 上下文

为 Agent 提供任务所需的知识和数据连接：

| 模块 | 功能 |
|---|---|
| **RAG** | 知识库检索与问答，将文档切片后通过向量检索为 Agent 提供参考资料 |
| **Memory** | 保存并检索长期记忆，支持跨会话的用户偏好和历史上下文持久化 |
| **Connector** | 连接企业系统与外部工具，打通数据库、API 等外部数据源 |
| **ParseX** | 文档解析与字段抽取，从非结构化文档中提取结构化信息 |

### 工具与能力包

按任务需求为 Agent 扩展能力：

- **MCP（Model Context Protocol）**：接入官方或自定义工具服务，遵循标准化协议对接第三方能力。
- **Skill**：为智能体添加预封装的能力包，降低重复开发成本。

### 治理与进化

保障 Agent 的运行质量与安全合规：

- **Evolution**：观测运行效果、评测与优化 Agent，形成持续改进闭环。
- **Security**：查询资产、防护与风险告警，覆盖内容安全、运行时安全与供应链安全。

## 使用方式

根据 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 的指引，有两条主要入口：

### 1. 控制台体验

通过百炼控制台的 Playground 以对话方式创建和调试 Agent，无需编写代码即可验证效果。适合快速原型验证和非开发人员试用。

### 2. API 接入

通过 Managed Agents API 调用 Agent 并接入业务系统。典型流程：

1. 在控制台或通过 API 创建 Agent，配置模型、工具和知识库。
2. 调用会话接口发送用户消息，获取 Agent 响应。
3. 根据业务需求集成 RAG、Memory、MCP 等上下文与工具模块。

> **注意**：[Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中列出的各子模块（如 Harness Agent、ParseX、Evolution 等）各自有独立的快速入门文档，具体参数和限制以各模块文档为准。本页面为导航性质的总览，不包含各模块的详细 API 参数说明。

## 限制与注意事项

- **模块独立性**：各能力模块（RAG、Memory、Connector、MCP 等）可独立使用，也可组合接入同一个 Agent，但需注意各模块的配额和计费规则可能不同。
- **沙箱隔离**：Harness Agent 的代码执行在隔离环境中运行，文件系统和网络访问受沙箱策略约束，不适用于需要持久化存储或长时运行的任务。
- **安全合规**：生产环境部署前建议配置 Security 模块的内容安全防护，尤其是面向终端用户的 Agent 应用。
- **区域可用性**：部分功能可能存在地域限制，以控制台实际可用选项为准。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)
- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)


