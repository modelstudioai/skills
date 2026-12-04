# agent development

百炼平台提供多种 Agent 开发模式，帮助开发者构建和运行智能体应用。平台支持 Managed Agent、Flow Agent 和 Harness Agent 三种核心开发范式，分别面向托管式智能体、流程编排型应用和沙箱执行环境等不同场景。开发者可根据业务需求选择合适的 Agent 类型进行开发与部署。

## 支持的 Agent 类型

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，平台当前支持以下三种 Agent 开发模式：

| Agent 类型 | 说明 |
|---|---|
| **Managed Agent** | 托管式智能体，由平台管理生命周期与运行环境 |
| **Flow Agent** | 基于 LLM 的流程编排型应用，适用于多步骤任务流 |
| **Harness Agent** | 沙箱环境中的智能体，提供隔离的执行空间 |

此外，平台还提供**应用广场**（Application Gallery），供开发者浏览和复用已有的 Agent 应用模板。

## 使用方式

1. **选择 Agent 类型**：根据应用场景，从上述三种模式中选择适合的类型。详细配置与接入方式参见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中各子模块的文档链接。
2. **参考应用广场**：如需快速启动，可前往应用广场查找可复用的模板或示例应用，降低开发门槛。
3. **开发与调试**：各 Agent 类型拥有独立的开发文档，开发者应进入对应子页面获取具体的 API 参数、SDK 用法及调试指南。

## 关键参数与配置

各 Agent 类型的关键参数和配置项分布在其各自的子文档中：

- **Managed Agent**：详见 `agent-development/managed-agents.md`
- **Flow Agent**：详见 `agent-development/llm-application.md`
- **Harness Agent**：详见 `agent-development/sandbox.md`

> **注意**：当前索引页仅列出各 Agent 类型的入口链接，具体的模型支持列表、参数规格及调用限制需参阅各子文档。建议开发者在集成前完整阅读对应类型的详细文档，以获取最新的接口规范与约束条件。

## 限制和注意事项

- 不同 Agent 类型的运行环境、资源配额和计费方式可能存在差异，请以各子文档中的说明为准。
- 应用广场中的模板仅供参考和快速验证，生产环境部署时需根据自身业务进行适配和安全审查。
- 如需了解各 Agent 类型的完整功能边界与已知限制，请逐一查阅 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 下对应的子页面文档。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


