# agent development

百炼平台提供多种 Agent 开发模式，涵盖从托管式智能体到自定义工作流及沙箱环境的全链路能力。开发者可根据业务复杂度选择 Managed Agent、Flow Agent 或 Harness Sandbox 等方案进行快速构建与部署。本文档旨在梳理各核心组件的功能定位与使用场景，帮助开发者高效落地 AI 应用。

### 核心开发模式

目前平台主要支持以下三种 Agent 开发形态，分别对应不同的技术栈与应用需求：

1.  **Managed Agent（托管智能体）**
    适用于希望快速集成大模型能力且无需关注底层运维的场景。该模式提供了标准化的接口与管理控制台，简化了 Prompt 工程与工具调用的配置流程。详细配置指南请参考 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中的子文档链接。

2.  **Flow Agent（工作流智能体）**
    针对需要复杂逻辑编排、多步骤任务分解的业务场景。通过可视化或代码方式定义节点流转，实现 LLM 与其他系统组件的灵活串联。此模式强调对执行路径的控制力，适合企业级自动化流程。

3.  **Harness Sandbox（沙箱环境）**
    为开发者提供隔离的代码执行与测试空间，特别适用于涉及外部 API 调用、文件处理或安全敏感操作的 Agent 调试。沙箱机制确保了生产环境的安全性与稳定性。

### 关键功能与支持

除了上述基础架构，平台还集成了**应用广场**功能，允许开发者浏览、复用社区或官方提供的成熟 Agent 模板。这一特性显著降低了从零开始开发的门槛，促进了最佳实践的共享。所有相关功能的入口与详细说明均汇总于 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 主页面中。

> **注意**：原始文档仅列出了子模块链接，未包含具体的参数配置表或 API 限制细节。在实际开发前，请务必点击对应的子文档链接（如 `managed-agents.md` 或 `sandbox.md`）获取最新的技术规格与版本兼容性信息，以免因文档层级过浅导致信息缺失。

### 使用建议

*   **选型策略**：简单问答类应用优先选择 Managed Agent；复杂业务流程推荐 Flow Agent；需执行不可信代码或高权限操作时使用 Harness Sandbox。
*   **资源复用**：在启动新项目前，建议先检索 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 关联的应用广场内容，避免重复造轮子。
*   **持续迭代**：由于 Agent 框架更新较快，请定期查阅各子模块的最新变更日志，确保依赖库与平台版本保持同步。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


