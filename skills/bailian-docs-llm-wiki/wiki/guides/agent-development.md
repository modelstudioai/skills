# agent development

百炼平台提供多种 Agent 开发模式，帮助开发者构建和运行智能体应用。平台支持 Managed Agent、Flow Agent 和 Harness Agent 三种核心开发范式，并通过应用广场提供可复用的模板与示例，降低开发门槛。

## 支持的 Agent 类型

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，百炼平台当前支持以下四种 Agent 开发与使用方式：

| Agent 类型 | 说明 |
|---|---|
| **Managed Agent** | 托管式智能体，由平台管理运行时生命周期，适合快速部署场景 |
| **Flow Agent** | 基于流程编排的智能体，通过可视化或代码方式定义多步骤工作流（对应 LLM 应用能力） |
| **Harness Agent** | 沙箱环境中的智能体，提供隔离的执行环境，适用于需要安全运行自定义代码的场景 |
| **应用广场** | 提供预构建的应用模板和示例，开发者可直接复用或二次开发 |

## 关键概念与使用方式

### Managed Agent

Managed Agent 是平台托管的智能体运行模式。开发者无需自行管理底层基础设施，平台负责 Agent 的调度、执行和资源管理。详细配置与使用方法参见 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中 Managed Agent 子章节。

### Flow Agent

Flow Agent 基于 LLM 应用能力构建，允许开发者将多个模型调用、工具调用和逻辑判断编排为一条完整的执行流程。适合需要多步推理、条件分支或外部 API 集成的复杂任务场景。

### Harness Agent

Harness Agent 运行在沙箱（Sandbox）环境中，为 Agent 提供隔离的代码执行能力。当 Agent 需要执行用户提交的代码、访问文件系统或进行网络请求时，沙箱机制可有效控制安全风险。

> **注意**：原始文档仅提供了各 Agent 类型的导航入口，具体的参数配置、API 接口和限制条件需参考各子文档获取完整信息。建议开发者根据实际业务需求选择对应的 Agent 类型后，深入阅读相关子页面。

## 应用广场

应用广场提供社区和官方发布的 Agent 应用模板，开发者可以浏览、搜索并直接使用已有应用，也可以将其作为起点进行定制化开发。这是快速验证想法和了解平台能力的推荐入口。

## 选型建议

- **快速上线、无需复杂编排** → 优先考虑 Managed Agent
- **多步骤流程、条件分支、工具链集成** → 选择 Flow Agent
- **需要执行自定义代码或操作外部资源** → 使用 Harness Agent（沙箱模式）
- **探索灵感、复用现有方案** → 从应用广场开始

更多技术细节和完整功能列表，请参阅 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 及其关联子文档。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md)


