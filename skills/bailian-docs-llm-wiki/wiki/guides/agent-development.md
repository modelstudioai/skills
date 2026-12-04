# agent development

百炼平台的 Agent 开发运行模块提供多种智能体构建方式，涵盖托管式、流程编排式和沙箱执行式三种核心模式。开发者可根据业务场景选择合适的 Agent 类型，快速搭建具备工具调用、多轮对话和流程控制能力的智能应用。

## 支持的 Agent 类型

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，平台支持以下四种能力入口：

| 类型 | 说明 |
|------|------|
| **Managed Agent** | 托管式智能体，由平台管理运行时生命周期，适合标准对话与工具调用场景 |
| **Flow Agent** | 基于 LLM 的流程编排智能体，支持多节点串联、条件分支等复杂工作流 |
| **Harness Agent** | 沙箱环境执行的智能体，适用于需要隔离运行环境的代码执行或外部系统交互场景 |
| **应用广场** | 提供预置应用模板，开发者可直接复用或二次定制 |

## 使用方式

1. **选择 Agent 类型**：根据任务复杂度与运行环境需求，从 Managed / Flow / Harness 中选取合适类型。
2. **配置与编排**：在对应模块中完成模型绑定、工具注册、提示词设定及流程节点编排。
3. **调试与发布**：利用平台内置调试能力验证 Agent 行为，确认无误后发布为可调用服务。

详细配置步骤参见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中各子模块的独立文档。

## 限制和注意事项

- 不同 Agent 类型的运行时资源配额和计费方式可能存在差异，上线前需确认对应类型的约束条件。
- Harness Agent 的沙箱环境对网络访问和文件系统有隔离限制，涉及外部依赖时需提前验证可用性。
- 应用广场中的模板可能随平台迭代更新，建议关注版本变更以保持兼容性。

> **注意**：当前原始文档仅提供了模块导航结构，各 Agent 类型的具体参数、API 接口及配额细节需参考其子页面（如 `managed-agents.md`、`llm-application.md`、`sandbox.md`）。若子页面内容与本概述存在出入，以子页面为准。更多开发指引请查阅 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)



