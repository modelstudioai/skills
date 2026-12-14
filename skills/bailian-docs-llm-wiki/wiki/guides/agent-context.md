# agent context

Agent 上下文是百炼平台中用于增强智能体（Agent）感知与记忆能力的核心组件集合。它通过整合知识库、[长期记忆](../concepts/long-term-memory.md)、外部连接器及文档解析能力，使 Agent 能够基于实时数据和历史交互做出更准确的决策。开发者可通过配置这些模块，显著提升 Agent 在复杂场景下的回答质量与业务适配性。

### 核心功能模块

Agent 上下文主要由以下四个关键模块构成，分别解决不同维度的信息获取与处理需求：

1.  **Knowledge（原 RAG）**
    提供检索增强生成能力，允许 Agent 访问私有或非实时的结构化/非结构化数据。该模块支持多种向量数据库接入，确保 Agent 能基于最新的企业知识进行回答。详细配置请参考 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中的子链接指引。

2.  **Memory（记忆库）**
    负责管理 Agent 的短期对话历史和长期用户偏好。通过 Memory 模块，Agent 可以在多轮对话中保持上下文连贯性，并记住特定用户的个性化设置或过往交互关键点。

3.  **Connector（连接器）**
    实现 Agent 与外部系统（如 CRM、ERP、API 服务等）的实时数据互通。Connector 使得 Agent 不仅能“知道”静态知识，还能“查询”动态业务状态，例如实时库存、订单状态等。

4.  **ParseX（文档解析）**
    针对复杂格式文档（如 PDF、Word、Excel）的高精度解析引擎。ParseX 能够将非结构化文档转化为机器可读的结构化数据，为 Knowledge 模块提供高质量的数据源输入。

### 使用方式与集成

在百炼平台构建 Agent 时，开发者需在应用配置界面启用相应的上下文模块。通常建议遵循以下流程：

*   **数据准备**：首先使用 ParseX 对原始文档进行清洗和结构化处理。
*   **知识注入**：将处理后的数据导入 Knowledge 模块，建立索引。
*   **连接配置**：根据业务需求配置 Connector，定义 API 调用逻辑和数据映射规则。
*   **记忆策略**：设定 Memory 的保留周期和摘要策略，平衡存储成本与信息完整性。

所有模块的具体参数配置和最佳实践，均可在 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 提供的官方指南中找到入口。

### 限制与注意事项

> **注意**：各模块的性能表现受限于底层模型的处理能力及网络延迟。在高并发场景下，建议对 Connector 的调用频率进行限流保护，并对 Knowledge 的检索结果数量（Top-K）进行合理控制，以避免上下文窗口溢出导致响应变慢或成本激增。

此外，Memory 模块的数据隐私合规性需由开发者自行保障，特别是在处理敏感个人信息时，应结合平台的脱敏工具进行预处理。关于各子模块的详细技术边界，请查阅 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中对应的子文档链接。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


