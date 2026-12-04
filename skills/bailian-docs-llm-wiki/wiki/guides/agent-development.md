# agent development

百炼平台的 Agent 开发运行能力按运行形态划分为 Managed Agent、Flow Agent、Harness Agent 三类，并提供应用广场作为现成应用的入口。开发者可根据「是否需要平台托管运行时」「是否需要编排多步流程」「是否需要沙箱环境执行代码/工具」来选择合适的形态。本页汇总入口结构与选型要点，具体 API、参数与配额以各形态的子文档为准。

## 支持的 Agent 形态

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 的目录结构，平台提供以下四个入口：

| 形态 | 文档路径 | 定位 |
| --- | --- | --- |
| Managed Agent | `agent-development/managed-agents.md` | 托管式 Agent，由平台负责运行时与生命周期管理 |
| Flow Agent | `agent-development/llm-application.md` | 以 LLM 应用/流程编排方式组织的 Agent |
| Harness Agent | `agent-development/sandbox.md` | 基于沙箱（sandbox）运行环境的 Agent |
| 应用广场 | `agent-development/application-gallery.md` | 浏览与复用已发布的应用 |

> **注意**：上表中「定位」一列依据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中的条目名称与文档路径归纳，原文为目录页，未给出各形态的功能定义、支持模型清单与能力边界。选型前请以对应子文档为准。

## 关键参数

原始文档未列出任何参数定义。开发时需要关注的参数（如模型 ID、会话/记忆配置、工具与插件声明、沙箱运行时规格、超时与并发限制等）分散在各形态的子文档中，请分别从 `managed-agents.md`、`llm-application.md`、`sandbox.md` 获取。

> **注意**：不要跨形态复用参数假设。Managed / Flow / Harness 三条链路的请求结构与运行时约束可能不一致，[Agent 开发运行](../../raw/application-user-guide/agent-development.md) 仅做导航聚合，不代表三者共享同一套接口。

## 使用方式

1. 确认运行形态：需要平台托管运行时选 Managed Agent；需要按流程编排 LLM 调用选 Flow Agent；需要在隔离环境中执行代码或工具选 Harness Agent。
2. 进入对应子文档，按其中的创建、配置、调用流程接入。
3. 若目标是复用现成能力而非从零构建，先查阅应用广场（`agent-development/application-gallery.md`）。

## 限制和注意事项

- 本页信息来源于目录型文档，**不包含**可执行的接口示例、参数取值范围与计费/配额说明，不能直接作为集成依据。
- 子文档链接在原文中为同级相对路径（`agent-development/xxx.md`），迁移或引用时需按实际目录层级换算，避免断链。
- 应用广场属于应用分发入口，与前三类开发形态不是同一层级的概念，不要将其视为第四种 Agent 运行时。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


