# agent development

百炼平台提供多种 Agent 开发模式，涵盖从低代码编排到全托管运行及沙箱隔离环境，旨在满足不同复杂度场景下的智能体构建需求。开发者可根据业务逻辑的灵活性与安全性要求，选择 Managed Agent、Flow Agent 或 Harness Sandbox 等方案进行快速迭代与部署。

### 核心开发模式

平台主要支持以下三种 Agent 开发与运行形态，具体技术细节请参考 [Agent 开发运行](../../raw/application-user-guide/agent-development.md)：

1.  **Managed Agent**：适用于需要高度自动化运维和标准化管理的场景，提供开箱即用的 Agent 生命周期管理。
2.  **Flow Agent**：基于可视化流程编排（LLM Application），适合通过拖拽节点定义复杂工作流的应用开发。
3.  **Harness Sandbox**：提供隔离的沙箱环境，主要用于执行代码解释器或需要严格安全边界控制的工具调用任务。

此外，平台还集成了应用广场功能，便于开发者复用社区或官方提供的成熟 Agent 模板。

### 使用方式与注意事项

*   **选型建议**：若需快速验证想法且逻辑简单，推荐使用 Flow Agent；若涉及敏感数据或自定义代码执行，务必使用 Harness Sandbox 以确保隔离性。
*   **文档查阅**：各子模块的具体参数配置、API 接口定义及最佳实践，请分别参阅对应的详细文档链接，这些链接均在 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 中列出。
*   **资源复用**：在开始从零开发前，建议先浏览应用广场中的现有案例，避免重复造轮子。

> **注意**：原始文档仅提供了入口索引，未包含具体的模型列表或关键参数详情。实际开发时，请以各子页面（如 `managed-agents.md`、`llm-application.md`）中的最新说明为准，因为不同模式的底层模型支持和计费策略可能存在差异。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


