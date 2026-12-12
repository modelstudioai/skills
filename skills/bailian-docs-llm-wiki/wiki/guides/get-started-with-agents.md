# get started with agents

百炼 Agent 服务提供从构建、运行到治理的一整套能力，开发者可以按需为 Agent 接入知识、记忆、工具、安全与优化组件。整体能力分为四层：开发与运行、上下文、工具与能力包、治理与进化。本文汇总各层的组件职责与入口，帮助你在开始编码前确定需要组合哪些服务。

## 功能分层与组件

以下组件划分依据 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md)。

### 1. 开发与运行

负责应用的构建、会话管理与执行环境。

| 组件 | 职责 | 典型场景 |
| --- | --- | --- |
| Managed Agent | 托管会话、环境与工具执行 | 需要平台侧维护会话状态与工具调用生命周期 |
| Flow Agent | 编排智能体与工作流应用 | 多节点流程、条件分支、固定业务编排 |
| Harness Agent | 隔离执行代码、浏览器操作与文件处理 | 代码执行、网页自动化、文件读写等需要沙箱隔离的任务 |

### 2. 上下文

为 Agent 提供任务所需的知识、记忆与数据。

| 组件 | 职责 |
| --- | --- |
| RAG | 知识库检索与问答 |
| Memory | 保存并检索长期记忆 |
| Connector | 连接企业系统与外部工具 |
| ParseX | 文档解析与字段抽取 |

### 3. 工具与能力包

| 组件 | 职责 |
| --- | --- |
| MCP | 接入官方或自定义工具服务（Model Context Protocol） |
| Skill | 为智能体添加能力包 |

### 4. 治理与进化

| 组件 | 职责 |
| --- | --- |
| Evolution | 观测、评测与优化 Agent |
| Security | 查询资产、防护与风险告警；覆盖内容安全、运行时安全与供应链安全 |

## 使用方式

根据 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中「开始构建」的两条路径：

1. **控制台体验（无代码）**：在百炼控制台 Playground 中通过对话方式创建 Agent，适合快速验证提示词、工具组合与效果。入口为 `bailian.console.aliyun.com` 的 Playground 页面（模板 Agent）。
2. **API 接入（生产集成）**：通过 Managed Agents API 调用 Agent 并接入业务系统，适合需要会话托管、外部系统对接的场景。API 细节参见应用 API 参考中的 Managed Agents API 概览。

推荐的落地顺序：

- 先用 Playground 验证 Agent 行为；
- 按需挂载上下文组件（RAG / Memory / Connector / ParseX）与工具（MCP / Skill）；
- 需要代码或浏览器执行时引入 Harness Agent 沙箱；
- 通过 API 接入业务，并用 Evolution 做观测与评测、用 Security 配置防护。

## 关键参数与模型支持

> **注意**：[开始使用](../../raw/application-user-guide/get-started-with-agents.md) 与 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 属于导航型文档，未列出支持的模型清单、计费方式、配额或具体请求参数（如 `agent_id`、会话标识、超时与流式开关等）。这些信息需查阅对应子文档：Managed Agents 快速入门、Flow Agent 介绍、Sandbox 快速入门，以及 Managed Agents API 概览。请勿基于本页推断参数名或模型可用性。

## 限制与注意事项

- **组件按需组合，非强制全量接入**：上下文、工具、治理三层均为可选能力，未接入时 Agent 仍可运行，但会缺少检索、长期记忆或可观测性。
- **执行隔离**：涉及代码执行、浏览器操作、文件处理的任务应走 Harness Agent（沙箱），不要在托管会话环境中直接执行不可信代码。
- **区域差异**：概览中给出的体验入口指向 `cn-beijing` 区域，其他区域的控制台入口与可用组件可能不同，接入前确认目标区域。
- **文档时效性**：概览页中的所有链接均为相对路径的子文档入口，组件名称与目录结构可能随版本调整；以子文档的最新版本为准。
- **安全与评测建议前置**：Security 与 Evolution 属于运行期能力，建议在 API 接入生产流量之前完成配置，而非事后补齐。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)
- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)


