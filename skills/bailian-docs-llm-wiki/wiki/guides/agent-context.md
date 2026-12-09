# agent context

Agent 上下文是百炼平台为智能体应用提供的上下文管理能力集合，用于在对话过程中为 Agent 补充外部知识、历史记忆和工具连接能力。它由 Knowledge（原 RAG）、Memory、Connector、ParseX 四个子模块组成，开发者可按需组合使用。

## 模块组成

根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，Agent 上下文包含以下四个核心模块：

| 模块 | 说明 |
| --- | --- |
| **Knowledge（原 RAG）** | 知识库检索增强能力，原名 RAG，用于将外部文档知识注入 Agent 回答 |
| **Memory** | 记忆库，用于持久化和管理 Agent 的长期/短期记忆 |
| **Connector** | 连接器，用于打通 Agent 与外部系统、数据源或工具的连接 |
| **ParseX** | 文档解析能力，为知识库等场景提供结构化内容提取 |

> **注意**：Knowledge 模块在早期文档中称为 "RAG"，当前已更名为 "Knowledge"。若参考旧版资料或 API 字段时遇到 RAG 命名，应视为同一能力。

## 使用方式

Agent 上下文以模块化方式组织，各子模块拥有独立的入门与配置文档。建议按以下路径接入：

1. **知识增强场景**：参考 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中的 Knowledge 入口（`knowledge-base.md`），配置知识库并绑定到 Agent。
2. **记忆管理场景**：通过 Memory 模块（`agent-context/memory-library-overview.md`）了解记忆库概览与写入/读取方式。
3. **外部集成场景**：通过 Connector 模块（`agent-context/overview.md`）配置外部连接。
4. **文档解析场景**：通过 ParseX 模块（`agent-context/getting-started-overview.md`）快速上手文档解析流程。

## 限制和注意事项

- 原始索引页仅列出模块入口，未给出统一的模型支持列表、参数字段或调用示例；具体参数与限制需进入对应子模块文档查阅。
- 各子模块的能力边界、计费方式和配额可能不同，集成前请分别确认。
- 由于 Knowledge 存在新旧命名（RAG → Knowledge），跨版本迁移时应核对字段名与接口路径是否一致。

更多模块划分与导航信息见 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


