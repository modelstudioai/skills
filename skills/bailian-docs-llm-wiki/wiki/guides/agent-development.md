# agent development

百炼平台的 Agent 开发运行模块提供了多种智能体构建方式，涵盖托管式 Agent、流程编排 Agent、沙箱运行环境及应用广场。开发者可根据业务场景选择合适的 Agent 类型进行开发与部署。

## 支持的 Agent 类型与功能

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，平台提供以下核心能力：

| 类型 | 说明 |
|------|------|
| **Managed Agent** | 托管式智能体，由平台管理运行时生命周期，适合快速构建和部署 |
| **Flow Agent** | 基于流程编排的智能体（LLM Application），支持多步骤工作流串联 |
| **Harness Sandbox** | 沙箱运行环境，为 Agent 提供隔离的代码执行与工具调用空间 |
| **应用广场** | 预置应用模板市场，可浏览和复用已有的 Agent 应用 |

## 使用方式

1. **Managed Agent**：通过平台控制台或 API 创建托管 Agent，配置模型、工具和提示词后即可运行。详见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中的 Managed Agent 子文档。
2. **Flow Agent**：以 LLM Application 形式组织多节点流程，适用于需要条件分支、循环或多模型协作的复杂场景。
3. **Harness Sandbox**：在沙箱中执行 Agent 生成的代码或外部工具调用，确保运行安全隔离。
4. **应用广场**：从模板快速启动项目，减少重复开发工作。

## 限制和注意事项

- 原始文档为目录索引页，各 Agent 类型的具体参数、配额及 API 细节需参阅对应子文档。
- Flow Agent 与 Managed Agent 的定位不同：前者侧重流程编排，后者侧重单体托管，选型时应根据任务复杂度决定。

> **注意**：当前索引页未列出各模块的版本要求或模型兼容性信息，开发前请确认子文档中的最新约束条件。更多入口信息见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


