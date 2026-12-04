# agent context

Agent 上下文（Agent Context）是百炼平台为智能体应用提供的上下文能力集合，用于在推理过程中为 Agent 补充外部知识与状态信息。它由 Knowledge、Memory、Connector、ParseX 四个模块组成，分别覆盖知识检索、记忆存储、外部连接与文档解析场景。各模块的详细说明见 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。

## 模块组成

根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，Agent 上下文包含以下四个子模块：

| 模块 | 说明 | 原文入口 |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库能力，原名 RAG | `agent-context/knowledge-base.md` |
| Memory | 记忆库能力 | `agent-context/memory-library-overview.md` |
| Connector | 连接器能力 | `agent-context/overview.md` |
| ParseX | 解析能力 | `agent-context/getting-started-overview.md` |

> **注意**：Knowledge 模块在文档中标注为「原 RAG」。如果你在旧版文档、SDK 或控制台截图中看到 RAG 相关命名，应理解为同一能力的历史名称，以 Knowledge 为准。

## 使用方式

原始文档 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 本身是一个索引页，仅列出四个子模块的入口链接，未包含调用示例或配置步骤。实际接入时请按需要的能力进入对应子文档：

- 需要为 Agent 挂载检索型知识 → 从 Knowledge（原 RAG）入手。
- 需要跨轮次/跨会话保留状态 → 从 Memory 入手。
- 需要对接外部系统或数据源 → 从 Connector 入手。
- 需要对输入文档做结构化解析 → 从 ParseX 入手。

## 关键参数

当前索引文档未提供任何参数定义、字段说明或取值范围。支持的模型列表、鉴权方式、配额与计费口径同样未在该页给出，需查阅各子模块文档确认，不要基于本页推断接口契约。

## 限制和注意事项

- **信息完整性**：本页内容来源于目录级文档，不能作为 API 参考使用；涉及参数、返回结构和错误码时，务必回到子模块原文核对。
- **命名迁移**：RAG → Knowledge 的更名可能尚未在所有周边材料中同步，遇到不一致时以最新子文档为准。
- **模块边界**：四个模块职责不同，Knowledge 侧重静态知识检索，Memory 侧重动态状态留存，二者不可互相替代；具体差异需在各自文档中确认。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


