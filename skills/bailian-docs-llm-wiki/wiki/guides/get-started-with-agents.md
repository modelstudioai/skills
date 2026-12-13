# get started with agents

百炼 Agent 服务把「构建与运行 Agent」拆成四层能力：开发与运行、上下文、工具与能力包、治理与进化，开发者按需组合即可，而不必一次性接入全部组件。本文基于 [开始使用](../../raw/application-user-guide/get-started-with-agents.md) 与 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 整理能力边界、接入路径与注意事项，作为选型和起步的索引页。

## 支持的能力与组件

### 开发与运行（运行时选型）

三种运行形态互斥性不强，但职责不同，先确定运行时再挂其他能力：

| 组件 | 职责 | 适用场景 |
| --- | --- | --- |
| Managed Agent | 托管会话、执行环境与工具执行 | 需要平台维护会话状态、由平台调度工具调用 |
| Flow Agent | 编排智能体与工作流应用 | 多步骤、有分支或固定流程的任务 |
| Harness Agent | 隔离执行代码、浏览器操作与文件处理 | 代码执行、网页自动化、文件批处理等需沙箱隔离的操作 |

> **注意**：[Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中该组件对外名称为 **Harness Agent**，但其入口文档路径为 `sandbox-start-using/sandbox-quick-start`。检索文档或 SDK 时请同时使用 “Harness” 与 “Sandbox” 两个关键词，避免因命名不一致漏查。

### 上下文（任务输入）

| 组件 | 职责 |
| --- | --- |
| RAG | 知识库检索与问答 |
| Memory | 保存并检索长期记忆 |
| Connector | 连接企业系统与外部工具 |
| ParseX | 文档解析与字段抽取 |

典型组合：ParseX 负责把非结构化文档转成字段/切片，RAG 提供检索召回，Memory 提供跨会话状态，Connector 提供业务系统的实时数据。

### 工具与能力包

- **MCP**：接入官方或自定义工具服务，是 Agent 调用外部动作的主要协议入口。
- **Skill**：以能力包形式为智能体添加成套能力，粒度高于单个工具。

### 治理与进化

- **Evolution**：观测、评测与优化 Agent，用于上线后的效果回归。
- **Security**：资产查询、防护与风险告警，覆盖内容安全、运行时安全与供应链安全。

## 关键参数

> **注意**：两篇原始文档均为导航型概览页，**未给出支持的模型清单、请求参数、配额与计费信息**。请勿以本页作为参数依据；具体字段（如会话标识、工具声明、模型选择等）需查阅对应组件的快速入门与 Managed Agents API 参考文档。

在参数层面可先按以下维度做设计决策，再落到具体 API 字段：

1. **会话与环境**：由 Managed Agent 托管，还是自行维护会话状态。
2. **工具执行位置**：平台侧执行（Managed Agent / MCP），还是沙箱内执行（Harness Agent）。
3. **上下文来源**：RAG 知识库、Memory 长期记忆、Connector 外部系统三者的取舍与优先级。
4. **观测与防护开关**：Evolution 的评测接入、Security 的告警与防护策略。

## 使用方式

### 路径一：控制台快速体验

通过对话方式创建 Agent，入口为百炼控制台 Playground（`bailian.console.aliyun.com/cn-beijing/playground`，概览页给出的链接携带固定模板 ID `template_01M4QREF0RGXZVYRF49DQMSBJ8`）。适合先验证任务可行性，再决定是否走 API。

> **注意**：该链接固定指向 `cn-beijing` 区域与一个具体模板 ID，属于易失效的深链。若模板下线或所在区域不匹配，请从控制台 Playground 首页重新进入，不要硬编码该 URL。

### 路径二：API 接入业务系统

通过 Managed Agents API 调用 Agent 并集成到自有系统，入口见 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 的「开始构建 → 通过 API 接入」，指向 `application-api-reference/managed-agents-api/managed-agents-api-overview`。

### 推荐起步顺序

1. 用控制台体验确认任务形态与提示词策略。
2. 选定运行时：纯对话/工具调用 → Managed Agent；有流程编排 → Flow Agent；需执行代码或操作浏览器/文件 → Harness Agent。
3. 按需挂上下文（RAG / Memory / Connector / ParseX）与工具（MCP / Skill），不要一次全开。
4. 切换到 API 接入，并同步接入 Evolution 评测与 Security 防护。

## 限制与注意事项

- **文档层级**：[开始使用](../../raw/application-user-guide/get-started-with-agents.md) 本身只包含一条指向概览页的链接，不含操作步骤；实际能力清单与入口全部在 [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) 中，排查“找不到步骤”时请直接跳转概览页。
- **组件非必选**：概览页明确为“按需接入”，各组件有独立的快速入门文档，接入成本与依赖需逐个评估。
- **信息时效**：概览页未标注版本与更新时间，组件名称（如 Harness Agent）与目录结构可能已调整；以控制台与最新 API 参考为准。
- **区域与模板依赖**：体验入口绑定特定区域与模板，跨区域部署前需确认目标区域是否提供对应能力。

## 来源文档

- [开始使用](../../raw/application-user-guide/get-started-with-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-agents)
- [Agent 服务概览](../../raw/application-user-guide/get-started-with-agents/agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-overview)


