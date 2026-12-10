# agent development

百炼平台的 Agent 开发运行模块提供了多种智能体构建方式，涵盖托管式 Agent、流程编排式 Agent 以及沙箱运行环境。开发者可以根据业务场景选择合适的 Agent 类型，快速搭建具备工具调用、流程编排和多轮对话能力的智能应用。

## 支持的 Agent 类型与功能

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，平台提供以下核心能力：

| 类型 | 说明 |
|------|------|
| **Managed Agent** | 托管式智能体，由平台管理运行时生命周期，适合快速部署标准对话或工具调用场景 |
| **Flow Agent** | 基于 LLM 的流程编排应用，支持将多个节点（模型调用、条件判断、工具执行等）串联为有向图，实现复杂业务逻辑 |
| **Harness Sandbox** | 沙箱运行环境，为 Agent 提供隔离的代码执行和工具调用空间，适用于需要安全边界的场景 |
| **应用广场** | 预置应用模板市场，开发者可浏览和复用已有的 Agent 应用方案 |

## 使用方式

1. **选择 Agent 类型**：根据需求复杂度选择 Managed Agent（简单场景）或 Flow Agent（多步骤编排场景）。详细的类型划分与入口见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。
2. **配置与调试**：在百炼控制台中完成 Agent 的模型选择、工具绑定、提示词设置等配置，并通过内置调试界面验证效果。
3. **沙箱集成**：如需代码执行或外部工具调用，可接入 Harness Sandbox 以获得隔离的运行环境。
4. **发布与复用**：调试完成后可发布为应用，也可参考应用广场中的模板加速开发。

## 关键参数与注意事项

- **Managed Agent vs Flow Agent**：Managed Agent 侧重开箱即用，Flow Agent 侧重灵活编排。两者在模型调用方式和状态管理上存在差异，选型时需评估业务流程的复杂度。
- **沙箱隔离**：Harness Sandbox 提供独立的执行上下文，Agent 的工具调用和代码运行不会直接影响宿主环境，但需注意沙箱的资源配额和执行超时限制。
- **应用广场模板**：广场中的应用为预置方案，实际使用时需根据自身业务调整提示词、工具配置和模型参数。

> **注意**：当前原始文档为目录索引页，各子模块（Managed Agent、Flow Agent、Harness Sandbox、应用广场）的详细参数说明、API 接口及配额限制请参阅对应的子文档。建议开发者在正式集成前，查阅 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 下各子页面的最新内容，以获取完整的配置项和约束条件。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


