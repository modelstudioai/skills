# agent development

百炼（Model Studio）的 Agent 开发运行能力在文档中以一个独立章节组织，涵盖 Managed Agent、Flow Agent、Harness Sandbox 与应用广场四个子模块。开发者可根据应用形态（托管式 Agent、流程编排式 Agent、代码/工具执行沙箱、现成应用模板）选择对应入口。本页基于 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 的章节结构，梳理模块划分与查阅路径。

## 模块构成

[Agent 开发运行](../../raw/application-user-guide/agent-development.md) 作为目录页，列出以下四个子文档：

| 子模块 | 文档路径（相对 raw 目录） | 定位 |
| --- | --- | --- |
| Managed Agent | `application-user-guide/agent-development/managed-agents.md` | 托管式 Agent 的开发与运行 |
| Flow Agent | `application-user-guide/agent-development/llm-application.md` | 以流程/编排方式组织的 LLM 应用 |
| Harness Sandbox | `application-user-guide/agent-development/sandbox.md` | Agent 运行所需的沙箱环境 |
| 应用广场 | `application-user-guide/agent-development/application-gallery.md` | 平台提供的应用集合与模板入口 |

> **注意**：[Agent 开发运行](../../raw/application-user-guide/agent-development.md) 本身仅为导航索引，不包含各子模块的能力边界、支持模型清单与 API 定义。上表中的“定位”依据子文档标题与命名归纳，实际能力范围请以对应子文档为准，不要据此推断功能支持情况。

## 使用方式

1. 从 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 章节进入，先确定应用形态：
   - 需要平台托管 Agent 生命周期 → 查阅 Managed Agent 子文档；
   - 需要按节点/流程编排模型与工具调用 → 查阅 Flow Agent（`llm-application.md`）子文档；
   - 需要隔离的执行环境（如代码执行、工具运行）→ 查阅 Harness Sandbox 子文档；
   - 希望基于已有应用起步 → 查阅应用广场子文档。
2. 在对应子文档中确认该形态的创建流程、运行时接口与配置项。
3. 若涉及模型选择、计费与配额，需另行查阅模型相关章节，索引页未覆盖这部分内容。

## 关键参数

原始文档未列出任何请求参数、字段默认值或取值范围。开发时应注意：

- **不要在本层级假设参数**：模型 ID、工具定义、会话/记忆配置、超时与并发等参数均需在 Managed Agent / Flow Agent / Harness Sandbox 各自的子文档中确认。
- **区分形态差异**：不同 Agent 形态的配置模型可能不通用，跨形态迁移配置前应逐项核对子文档说明。

## 限制与注意事项

- **文档层级限制**：本页信息来源于目录型文档，仅能反映模块划分，不能作为功能可用性依据。
- **命名与路径不一致**：Flow Agent 对应的文件名为 `llm-application.md`，而非 `flow-agent.md`；按名称检索文档时容易漏查，建议以 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中的链接为准。
- **版本与时效性**：索引页未标注更新时间或版本，子模块可能处于不同的发布阶段（如公测/正式商用），上线前请确认各子文档中的状态说明与地域支持范围。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


