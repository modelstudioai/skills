# agent development

百炼平台的 Agent 开发运行能力由四个相互独立的模块组成：Managed Agent、Flow Agent、Harness Sandbox 和应用广场。开发者可以根据"是否需要平台托管运行时""是否需要显式编排流程""是否需要隔离的代码/工具执行环境"来选择合适的入口。本页汇总模块划分与选型路径，具体 API 与参数以各子文档为准。

## 模块构成

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 的目录结构，Agent 开发运行包含以下四个子模块：

| 模块 | 文档路径（相对原文） | 定位 |
| --- | --- | --- |
| Managed Agent | `agent-development/managed-agents.md` | 平台托管的 Agent 运行形态 |
| Flow Agent | `agent-development/llm-application.md` | 以 LLM 应用/流程编排方式构建 Agent |
| Harness Sandbox | `agent-development/sandbox.md` | Agent 运行所需的沙箱环境 |
| 应用广场 | `agent-development/application-gallery.md` | 现成应用/模板的浏览与复用入口 |

> **注意**：[Agent 开发运行](../../raw/application-user-guide/agent-development.md) 本身是一个导航型索引页，仅列出上述四个子文档链接，未包含模型清单、参数表、请求示例或配额说明。上表中的"定位"依据模块命名与目录层级归纳，实际语义请以对应子文档为准，不要将本页描述当作接口契约。

## 支持的模型与功能

原文未给出模型列表与功能矩阵。开发时需要自行确认以下几类信息，且这些信息分散在四个子文档中：

- **模型支持范围**：Flow Agent 走 LLM 应用链路，模型选择通常在应用配置中完成；Managed Agent 的模型约束需查阅其独立文档。
- **工具与执行能力**：涉及代码执行、命令执行、外部工具调用的场景，需确认 Harness Sandbox 提供的运行时与依赖预装情况。
- **编排能力**：Flow Agent 对应 `llm-application.md`，表明其复用 LLM 应用的编排模型（节点/流程），而非纯代码式 Agent 循环。
- **复用能力**：应用广场用于查找可直接使用或二次改造的应用，避免从零搭建。

## 关键参数

索引页不含参数定义。建议在对应子文档中重点核对以下配置项，这些是 Agent 类接口最常见的必填/易错项：

1. 应用/Agent 标识（如 app id、agent id）与所属工作空间。
2. 模型名称与推理参数（温度、最大输出长度等）。
3. 会话与上下文管理方式（是否由平台保存多轮历史、session 标识如何传递）。
4. 工具/插件声明格式与鉴权方式。
5. 沙箱生命周期相关配置：超时时间、资源规格、并发上限、文件与网络访问策略。
6. 流式输出开关与返回结构。

> **注意**：以上清单为通用核对项，并非 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中已声明的参数。请勿据此拼写请求体字段名，字段名必须从子文档或 API 参考中获取。

## 使用方式

### 选型路径

- **需要显式控制多步骤流程、分支与节点编排** → 优先看 Flow Agent（LLM 应用）。
- **希望把 Agent 循环、状态与运行交给平台托管** → 看 Managed Agent。
- **Agent 需要执行代码或不可信工具调用** → 引入 Harness Sandbox 作为执行层。
- **只想快速验证业务效果、不想从零搭建** → 从应用广场取模板再改造。

### 接入步骤（通用流程）

1. 在百炼控制台确认工作空间与 API Key，并开通对应模块。
2. 按选型路径进入相应子文档，创建 Agent / LLM 应用 / 沙箱实例。
3. 配置模型、提示词、工具与运行参数。
4. 在控制台调试通过后，改用 API/SDK 调用，并处理流式响应与错误码。
5. 上线前补齐超时、重试、并发与成本控制的兜底逻辑。

## 限制与注意事项

- **文档粒度**：Agent 开发运行的能力细节全部下沉到子文档，索引页不承诺任何接口稳定性；集成前务必阅读对应子文档的完整版本。
- **模块边界**：Managed Agent 与 Flow Agent 是两条不同的构建路径，配置模型与调用方式可能不通用，跨模块迁移需要重新验证。
- **沙箱隔离**：涉及代码执行时，不要假设沙箱可长期持有状态或可任意访问外网，需按子文档声明的生命周期与网络策略设计。
- **模板可用性**：应用广场中的应用可能依赖特定模型或插件，复用前确认依赖是否在你的账号/地域下可用。

> **注意**：本页内容基于单一索引型原文整理，缺少版本与更新时间信息。若子文档中出现与本页归纳不一致的模型支持、参数或配额说明，一律以子文档为准。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


