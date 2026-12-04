# get started with agents

百炼平台的 Agent 服务提供从构建、运行到治理的完整能力栈，涵盖托管会话、知识检索、工具接入和安全防护等核心模块。开发者可以按需组合各模块，快速搭建具备上下文感知和工具调用能力的智能体应用。本文梳理 Agent 服务的整体架构与关键组件，帮助你选择适合的接入路径。

## 服务架构总览

Agent 服务按职责划分为四个层次：**开发与运行**、**上下文**、**工具与能力包**、**治理与进化**。各层独立可用，也可自由组合。详细的服务分层说明参见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

### 开发与运行

负责构建应用、管理会话与执行环境，提供三种 Agent 运行模式：

| 模式 | 定位 | 适用场景 |
|------|------|----------|
| **Managed Agent** | 托管会话、环境与工具执行 | 需要平台全托管的标准对话型 Agent |
| **Flow Agent** | 编排智能体与工作流应用 | 多步骤流程编排、条件分支、多 Agent 协作 |
| **Harness Agent** | 隔离执行代码、浏览器操作与文件处理 | 需要沙箱环境的代码执行或文件操作任务 |

- **Managed Agent** 适合快速上手，平台自动管理会话状态和工具调度。
- **Flow Agent** 面向复杂业务逻辑，支持可视化工作流编排。
- **Harness Agent** 提供安全隔离的执行沙箱，适用于不可信代码运行场景。

### 上下文

为 Agent 提供任务所需的知识、记忆和数据连接：

| 组件 | 功能 |
|------|------|
| **RAG** | 知识库检索与问答，将私有文档注入 Agent 上下文 |
| **Memory** | 保存并检索长期记忆，实现跨会话信息持久化 |
| **Connector** | 连接企业系统与外部工具（数据库、API 等） |
| **ParseX** | 文档解析与字段抽取，将非结构化文档转为结构化数据 |

### 工具与能力包

按任务需求为 Agent 接入外部工具服务：

- **MCP（Model Context Protocol）**：接入官方或自定义工具服务，遵循标准化协议对接第三方能力。
- **Skill**：为智能体添加预封装的能力包，降低重复开发成本。

### 治理与进化

保障 Agent 运行质量与安全：

- **Evolution**：观测运行效果、评测与优化 Agent 表现，支持持续迭代。
- **Security**：资产查询、防护配置与风险告警，覆盖内容安全、运行时安全和供应链安全。

## 使用方式

根据 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 的引导，有两条主要接入路径：

### 1. 控制台体验（零代码）

通过百炼控制台的 Playground，以对话方式创建和调试 Agent，无需编写代码即可验证效果。

入口：[百炼控制台 - 体验 Agent](https://bailian.console.aliyun.com/cn-beijing/playground?agent=template_01M4QREF0RGXZVYRF49DQMSBJ8)

### 2. API 接入（面向开发者）

通过 Managed Agents API 调用 Agent 并集成到业务系统。适用于需要将 Agent 能力嵌入自有产品的场景。

典型接入流程：

1. 在控制台创建并配置 Agent（选择模型、挂载知识库/工具）。
2. 获取 API Key 和 Agent ID。
3. 通过 API 发起会话请求，传入用户消息。
4. 处理返回结果，管理多轮会话状态。

> **注意**：API 接入目前主要围绕 Managed Agent 模式，Flow Agent 和 Harness Agent 的 API 调用方式可能有所不同，请以各模式的专属文档为准。

## 关键参数与选型建议

选择 Agent 运行模式时，考虑以下因素：

| 决策维度 | Managed Agent | Flow Agent | Harness Agent |
|----------|:---:|:---:|:---:|
| 需要多轮对话管理 | ✅ | ✅ | ❌ |
| 需要工作流编排 | ❌ | ✅ | ❌ |
| 需要代码/文件沙箱执行 | ❌ | ❌ | ✅ |
| 上手复杂度 | 低 | 中 | 中 |

上下文组件按需挂载：
- 有私有文档 → 启用 **RAG** + **ParseX**
- 需要跨会话记忆 → 启用 **Memory**
- 需要对接企业内部系统 → 配置 **Connector**

## 限制与注意事项

- 各组件（RAG、Memory、MCP 等）独立计费，使用前确认配额与费用。
- Harness Agent 的沙箱环境有资源上限（CPU、内存、执行时长），不适合长时间运行的任务。
- MCP 工具接入需遵循 Model Context Protocol 规范，自定义工具需按协议格式注册。
- Security 模块的安全策略需在 Agent 发布前完成配置，运行时变更可能需要重新部署。

> **注意**：原始文档中各组件的详细参数说明和 API 规格分散在子页面中，本页面仅做架构级梳理。具体接口参数、SDK 用法和配额限制请查阅对应组件的专属文档。更多入门引导见 [开始使用](../../raw/application-user-guide/get-started-with-agents.md)，完整服务列表见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)
- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)



