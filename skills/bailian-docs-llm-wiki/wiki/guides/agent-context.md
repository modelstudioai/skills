# agent context

Agent 上下文（Agent Context）是百炼平台中为智能体提供外部信息与状态能力的模块集合，用于解决模型自身知识截止、会话无状态、无法访问外部系统等问题。根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md)，该能力目前由 Knowledge、Memory、Connector、ParseX 四个子模块组成，各自独立提供文档入口。

## 功能组成

[Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构如下：

| 模块 | 说明 | 子文档路径（相对原文） |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库检索增强，为 Agent 提供领域知识 | `agent-context/knowledge-base.md` |
| Memory | 记忆库，为 Agent 提供跨轮次/跨会话的状态保持 | `agent-context/memory-library-overview.md` |
| Connector | 连接器，对接外部系统与数据源 | `agent-context/overview.md` |
| ParseX | 文档解析相关能力 | `agent-context/getting-started-overview.md` |

> **注意**：Knowledge 模块的旧称为 **RAG**。检索历史资料、旧版控制台截图或旧 API 示例时，遇到 "RAG" 字样应按 Knowledge 模块理解，命名以 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中的当前写法为准。

## 关键参数

原始文档为目录型页面，仅列出四个子模块的入口，**未包含模型支持列表、请求参数、返回结构或配额信息**。因此本页不列出具体参数，避免与子文档实际定义冲突。

集成时请以下列子文档中的定义为准：

- 检索/召回相关参数（如切片策略、召回数量、相似度阈值等）→ Knowledge 子文档
- 记忆的写入、读取与作用域参数 → Memory 子文档
- 外部系统的鉴权与调用配置 → Connector 子文档
- 解析任务的输入格式与输出结构 → ParseX 子文档

## 使用方式

1. 先根据需求确定模块：补知识用 Knowledge，补状态用 Memory，接外部系统用 Connector，处理文档用 ParseX。
2. 从 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的对应入口进入子文档，按其中的开通、配置与调用步骤操作。
3. 在 Agent/应用配置中挂载已创建的上下文资源，再进行端到端联调。

四个模块可组合使用，但具体的挂载方式与生效顺序需查阅各子文档，目录页未作说明。

## 限制和注意事项

- **信息完整性**：本页内容来源于目录页，属于导航性描述；任何参数、限额、计费与模型兼容性问题都不要在本文档中推断，须回到子文档核实。
- **命名迁移**：Knowledge 与 RAG 为同一模块的不同时期名称，编写内部文档或代码注释时建议统一为 Knowledge，避免歧义。
- **模块边界**：Knowledge/ParseX 偏向数据侧（知识入库与解析），Memory/Connector 偏向运行时侧（状态与外部调用），排查问题时先定位所属模块再查对应文档。
- **版本漂移**：子文档路径可能随文档结构调整而变化，若链接失效，请从 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 重新获取当前入口。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


