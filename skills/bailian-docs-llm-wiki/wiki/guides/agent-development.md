# agent development

百炼平台的 Agent 开发运行模块提供多种智能体构建方式，涵盖托管式、流程编排式和沙箱执行式三种核心模式。开发者可根据业务场景选择合适的 Agent 类型，快速搭建具备工具调用、多步推理和流程控制能力的智能应用。

## Agent 类型与功能

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，平台支持以下四种能力入口：

| 类型 | 说明 |
|------|------|
| **Managed Agent** | 托管式智能体，由平台管理运行时生命周期，适合标准对话与工具调用场景 |
| **Flow Agent** | 基于 LLM 的流程编排智能体，支持多节点串联、条件分支等复杂工作流 |
| **Harness Agent** | 沙箱环境执行的智能体，适用于需要隔离运行环境的代码执行或外部交互任务 |
| **应用广场** | 预置应用模板市场，可快速复用已有 Agent 方案 |

## 使用方式

1. **选择 Agent 类型**：根据任务复杂度与隔离需求，在 Managed Agent、Flow Agent、Harness Agent 中选型。
2. **配置与编排**：通过平台控制台完成模型绑定、工具注册、流程节点编排等配置。
3. **调试与发布**：利用平台提供的调试能力验证 Agent 行为，确认后发布上线。
4. **复用模板**：可通过应用广场浏览和导入已有的 Agent 模板，加速开发。

详细接入步骤参见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中各子模块的独立文档。

## 限制与注意事项

- 各 Agent 类型的模型支持范围、并发限制及计费方式可能存在差异，需查阅对应子模块文档确认。
- Harness Agent 的沙箱执行环境有资源配额约束，长时间运行或高资源消耗任务需提前评估。
- Flow Agent 的节点编排复杂度受平台限制，建议在设计阶段参考官方最佳实践。

> **注意**：当前原始文档为目录索引页，各 Agent 类型的具体参数、API 接口及配额细节需进入对应子页面获取。如子页面信息与本页描述存在出入，以子页面为准。更多技术细节请参照 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 及其下属文档。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


