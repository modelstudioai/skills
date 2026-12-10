# get started with agents

百炼 Agent 服务面向开发者提供从构建、运行到治理的完整能力集合，按「开发与运行」「上下文」「工具与能力包」「治理与进化」四层组织。你可以按需组合托管运行环境、知识检索、工具调用与安全评测能力，快速搭建可上线的 Agent 应用。本文基于 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 与 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 整理入口与选型路径。

## 支持的服务与功能

[Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 将能力划分为四层，各层服务可独立接入、按需组合：

| 分层 | 服务 | 用途 |
| --- | --- | --- |
| 开发与运行 | Managed Agent | 托管会话、环境与工具执行 |
| 开发与运行 | Flow Agent | 编排智能体与工作流应用 |
| 开发与运行 | Harness Agent | 隔离执行代码、浏览器操作与文件处理 |
| 上下文 | RAG | 知识库检索与问答 |
| 上下文 | Memory | 保存并检索长期记忆 |
| 上下文 | Connector | 连接企业系统与外部工具 |
| 上下文 | ParseX | 文档解析与字段抽取 |
| 工具与能力包 | MCP | 接入官方或自定义工具服务 |
| 工具与能力包 | Skill | 为智能体添加能力包 |
| 治理与进化 | Evolution | 观测、评测与优化 Agent |
| 治理与进化 | Security | 资产查询、防护与风险告警；内容、运行时与供应链安全 |

> **注意**：上述两篇原始文档均为导航/概览页，未列出支持的模型清单、模型版本、上下文长度或计费规格。模型与规格信息需查阅各服务对应的快速入门子文档，不要以本页面作为选型依据。

## 关键选型项

概览页未给出 API 级参数定义，但从服务划分可提炼出接入前需要确定的几个决策点：

- **运行形态**：需要平台托管会话与工具执行选 Managed Agent；需要多节点编排、条件分支选 Flow Agent；需要执行不可信代码、浏览器自动化或文件处理选 Harness Agent（沙箱隔离）。
- **上下文来源**：静态知识用 RAG；跨会话的用户/任务状态用 Memory；企业系统数据用 Connector；非结构化文档入库前用 ParseX 做解析与字段抽取。
- **工具接入方式**：标准化外部工具走 MCP（官方或自定义服务）；封装好的复合能力走 Skill。
- **治理要求**：上线前后用 Evolution 做观测与评测，用 Security 做资产盘点与风险告警。

具体请求参数、鉴权方式与配额，以 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中各服务链接指向的子文档为准。

## 使用方式

### 路径一：控制台快速体验

通过对话方式创建 Agent，适合验证形态与效果：

- 体验入口：`https://bailian.console.aliyun.com/cn-beijing/playground?agent=template_01M4QREF0RGXZVYRF49DQMSBJ8`

### 路径二：API 接入业务系统

通过 Managed Agents API 调用 Agent 并集成到自有系统，接口说明见概览页「开始构建 → 通过 API 接入」指向的 Managed Agents API 概览文档。

### 推荐接入顺序

1. 选定运行形态（Managed / Flow / Harness），跑通最小可用 Agent。
2. 按需接入上下文：ParseX 解析文档 → RAG 建库 → Memory 持久化会话状态。
3. 挂载 MCP 工具或 Skill 能力包，扩展 Agent 可执行的动作。
4. 接入 Evolution 做观测与评测，配置 Security 防护后再放量。
5. 通过 API 集成到业务系统。

## 限制与注意事项

- **文档层级**：[开始使用](../../raw/application-user-guide/get-started-with-agents.md) 当前仅包含一条指向 Agent 服务概览的目录链接，实质内容全部在概览页及其子文档中。

  > **注意**：若你手中的旧版「开始使用」文档包含独立的入门步骤或参数说明，应以 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 的四层结构为准，旧结构已被导航化改写。

- **地域**：概览页给出的体验入口指向 `cn-beijing` 控制台，跨地域使用前请确认目标服务在该地域的可用性。
- **能力边界**：Harness Agent 的定位是隔离执行（代码、浏览器、文件），涉及不可信输入或副作用操作时应优先使用沙箱而非在托管环境内直接执行。
- **信息缺口**：开通条件、免费额度、并发与超时限制、模型支持范围均未在这两篇文档中说明，集成前必须逐项核对对应子文档。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)
- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)


