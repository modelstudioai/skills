# agent development

百炼平台的 Agent 开发运行模块提供了多种智能体构建方式，涵盖托管式、流程编排式和沙箱执行式三种核心模式。开发者可根据业务场景选择合适的 Agent 类型进行开发与部署，同时可通过应用广场获取预置模板加速开发。

## Agent 类型与功能

根据 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 文档，平台支持以下四种能力入口：

| 类型 | 说明 |
|------|------|
| **Managed Agent** | 托管式智能体，由平台管理运行时生命周期，适合快速搭建对话型或任务型 Agent |
| **Flow Agent** | 基于 LLM 应用的流程编排智能体，支持多步骤工作流定义与节点串联 |
| **Harness Agent** | 沙箱环境执行的智能体，提供隔离运行环境，适用于需要代码执行或工具调用的场景 |
| **应用广场** | 预置应用模板市场，可浏览和复用已有的 Agent 应用方案 |

## 使用方式

1. **选择 Agent 类型**：根据需求复杂度选择 Managed Agent（简单对话）、Flow Agent（多步编排）或 Harness Agent（沙箱执行）。
2. **配置与开发**：在对应模块中完成模型选择、Prompt 设计、工具绑定等配置。
3. **测试与发布**：利用平台提供的调试能力验证 Agent 行为，确认后发布上线。

详细子模块文档可参考 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中的各子页面链接。

## 限制和注意事项

- 当前原始文档为目录索引页，各 Agent 类型的具体参数、配额限制及 API 接口细节需查阅对应子文档（如 `managed-agents.md`、`llm-application.md`、`sandbox.md`）。
- Flow Agent 与 Harness Agent 的适用场景有明确区分：前者侧重逻辑编排，后者侧重安全隔离执行，选型时需注意匹配。

> **注意**：本页面基于 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 的目录结构整理，各子模块的详细技术规格尚未包含在当前源文档中，建议结合子页面文档获取完整信息。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)



