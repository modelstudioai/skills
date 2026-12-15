# agent context

Agent 上下文是百炼平台中用于增强智能体（Agent）能力的核心组件集合，旨在通过外部知识、记忆存储及工具连接来扩展模型的表现边界。它主要包含 Knowledge（原 RAG）、Memory、Connector 和 ParseX 四大模块，帮助开发者构建具备长期记忆、实时数据检索及多源信息处理能力的复杂应用。

### 核心功能模块

根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的定义，该体系由以下四个关键部分组成：

1.  **Knowledge（原 RAG）**
    提供基于检索增强生成（Retrieval-Augmented Generation）的能力，允许 Agent 访问私有知识库或特定领域文档，以解决大模型幻觉问题并提升回答的准确性。具体配置可参考 [Knowledge（原RAG）](../../raw/application-user-guide/agent-context/knowledge-base.md)。

2.  **Memory**
    负责管理 Agent 的短期与长期记忆状态，确保在多轮对话中保持上下文连贯性，并能记住用户偏好或历史交互细节。详细机制见 [Memory](../../raw/application-user-guide/agent-context/memory-library-overview.md)。

3.  **Connector**
    作为 Agent 与外部系统（如数据库、API、第三方服务）之间的桥梁，支持动态获取实时数据或执行操作指令。更多集成方式请查阅 [Connector](../../raw/application-user-guide/agent-context/overview.md)。

4.  **ParseX**
    专注于非结构化数据的解析与预处理，能够高效处理多种格式的文件内容，为后续的检索或推理提供标准化的输入数据。入门指南参见 [ParseX](../../raw/application-user-guide/agent-context/getting-started-overview.md)。

### 使用建议与注意事项

*   **模块协同**：在实际开发中，建议将 Knowledge 与 Memory 结合使用，前者提供静态事实支撑，后者维护动态对话状态，从而形成完整的上下文闭环。
*   **性能考量**：启用 Connector 进行实时 API 调用时，需注意网络延迟对响应速度的影响，建议在业务逻辑中设置合理的超时重试机制。
*   **术语更新**：请注意，部分早期文档可能仍使用 "RAG" 这一术语，而在当前架构中已统一整合至 "Knowledge" 模块下，迁移时需关注接口名称的变化。

> **注意**：原始文档仅列出了子模块链接，未提供具体的参数配置表或代码示例。开发者在深入使用前，务必点击上述链接进入各子模块的详细技术文档，以获取准确的 API 定义和最佳实践。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


