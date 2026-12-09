# agent development

百炼平台提供多种 Agent 开发模式，帮助开发者构建和运行智能体应用。平台支持 Managed Agent、Flow Agent 和 Harness Agent 三种核心开发范式，并通过应用广场提供可复用的模板与示例。开发者可根据业务场景选择合适的 Agent 类型进行快速搭建与部署。

## 支持的 Agent 类型

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，百炼平台当前支持以下四种能力入口：

| Agent 类型 | 说明 |
|---|---|
| **Managed Agent** | 托管式智能体，由平台管理运行时生命周期，适合标准对话与工具调用场景 |
| **Flow Agent** | 基于流程编排的智能体（对应 LLM Application），通过可视化或代码方式定义多步骤工作流 |
| **Harness Agent** | 沙箱环境中的智能体，提供隔离的代码执行与调试能力，适用于需要安全执行用户代码的场景 |
| **应用广场** | 提供预置的 Agent 模板和应用示例，开发者可直接复用或二次开发 |

## 关键概念与使用方式

### Managed Agent

托管式 Agent 是最常见的开发模式。开发者定义 Agent 的系统提示词、可用工具和模型配置后，平台负责调度与运行。详细配置方式参见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中 Managed Agent 子页面。

### Flow Agent

Flow Agent 将 LLM 调用与业务逻辑编排为有向流程图，支持条件分支、循环、并行等控制结构。适合需要多轮推理或多工具协作的复杂任务。其底层对应平台的 LLM Application 能力。

### Harness Agent

Harness Agent 运行在沙箱（Sandbox）环境中，为 Agent 提供安全的代码执行空间。典型用途包括数据分析、代码生成与自动验证等需要实际运行代码的场景。

### 应用广场

应用广场汇集社区与官方提供的 Agent 应用模板，开发者可以浏览、克隆并修改已有应用，降低从零搭建的成本。

## 限制与注意事项

- 各 Agent 类型的模型支持范围、并发限制和计费方式可能不同，开发前需确认所选类型的具体约束。
- Harness Agent 的沙箱环境存在资源上限（如执行时长、内存），超出限制的任务会被终止。
- Flow Agent 的流程节点数量和嵌套深度受平台配额限制。

> **注意**：原始文档 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 为目录索引页，各 Agent 类型的详细参数、API 接口及配额信息需参阅对应子文档（managed-agents、llm-application、sandbox、application-gallery）。建议开发者在进入具体开发前，先阅读目标 Agent 类型的完整文档以获取最新配置说明。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


