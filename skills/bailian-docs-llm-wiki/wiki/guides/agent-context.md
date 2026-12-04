# agent context

Agent 上下文（Agent Context）是百炼平台为智能体应用提供的一组上下文供给能力，用于解决"模型知道什么、记得什么、能连什么、能读什么"的问题。根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，该能力集由 Knowledge、Memory、Connector、ParseX 四个子模块组成，各自独立配置、在应用侧组合使用。

## 模块构成

| 模块 | 定位 | 参考文档 |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库 / 检索增强，为 Agent 提供外部领域知识 | [knowledge-base.md](../../raw/application-user-guide/agent-context/knowledge-base.md) |
| Memory | 记忆库，为 Agent 提供跨轮次、跨会话的持久化记忆 | [memory-library-overview.md](../../raw/application-user-guide/agent-context/memory-library-overview.md) |
| Connector | 连接外部服务与数据源，扩展 Agent 的可访问边界 | [overview.md](../../raw/application-user-guide/agent-context/overview.md) |
| ParseX | 文档解析，将非结构化文件转为可供下游使用的结构化内容 | [getting-started-overview.md](../../raw/application-user-guide/agent-context/getting-started-overview.md) |

四个模块的并列关系见 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。典型组合是：ParseX 负责入库前的解析，Knowledge 负责入库后的检索，Memory 负责会话状态沉淀，Connector 负责实时外部数据获取。

> **注意**：Knowledge 在文档中明确标注为"原 RAG"。若你在旧版控制台、SDK 或历史代码中见到 RAG 相关命名，应视为同一能力的前代称谓，以 Knowledge 为准。

## 支持的模型与功能

[Agent 上下文](../../raw/application-user-guide/agent-context.md) 本身是能力目录页，**未列出适配模型清单、版本要求或功能开关**。上下文能力属于应用编排层，通常不绑定单一模型，但具体可用范围（如哪些模型支持工具调用、哪些支持长上下文注入）需以各子模块文档和模型详情页为准，不要基于本页做兼容性假设。

## 关键参数

本页不提供参数定义。集成时请按模块查阅对应子文档中的配置项：

- **Knowledge**：知识库创建、切片与召回相关配置 → `agent-context/knowledge-base.md`
- **Memory**：记忆库的开启、写入与读取策略 → `agent-context/memory-library-overview.md`
- **Connector**：连接目标、鉴权与调用配置 → `agent-context/overview.md`
- **ParseX**：解析入口与支持的文件类型 → `agent-context/getting-started-overview.md`

> **注意**：目录页中 Connector 指向 `overview.md`、ParseX 指向 `getting-started-overview.md`，文件名与模块名不一一对应。按路径检索文档时容易误取，建议始终从 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的链接跳转，而非猜测文件名。

## 使用方式

面向开发者的推荐接入顺序：

1. **准备数据**：通过 ParseX 解析原始文档，产出可入库的内容。
2. **建立知识**：将解析结果导入 Knowledge，完成切片与索引配置。
3. **开启记忆**：为需要多轮/长期状态的应用挂载 Memory。
4. **接入外部**：通过 Connector 打通实时数据源或业务系统。
5. **应用编排**：在 Agent 应用中启用上述上下文源，由编排层在推理时注入。

各步骤的具体 API、控制台路径与示例代码均在子文档中，本目录页不承载操作细节。

## 限制与注意事项

- 本页仅为导航结构，**任何参数默认值、配额、计费与地域限制都不在此定义**，落地前必须核对子文档。
- Knowledge 与 Memory 是两类不同存储：前者面向静态领域知识，后者面向会话/用户状态，不要互相替代使用。
- Connector 涉及外部系统鉴权，凭据管理需遵循应用侧的密钥规范，避免硬编码。
- 命名迁移期（RAG → Knowledge）可能出现文档、控制台与 SDK 表述不一致，以最新子文档为准。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


