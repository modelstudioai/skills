# agent context

Agent 上下文是百炼平台为智能体应用提供的外部信息接入能力集合，用于在模型推理之外补充知识、记忆与外部数据。它由 Knowledge（原 RAG）、Memory、Connector、ParseX 四个模块组成，分别覆盖知识检索、长期记忆、外部系统连接和文档解析场景。开发者可按需组合这些模块，为 Agent 构建可持久化、可扩展的上下文来源。

## 模块构成

根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，Agent 上下文包含以下四个子能力：

| 模块 | 定位 | 典型用途 |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库检索增强 | 将私有文档切片入库，在对话时召回相关片段作为上下文 |
| Memory | 记忆库 | 跨会话保存用户偏好、历史事实等长期信息 |
| Connector | 外部连接器 | 对接外部服务/数据源，扩展 Agent 可调用的能力边界 |
| ParseX | 文档解析 | 将非结构化文件转换为可供检索或推理使用的结构化内容 |

> **注意**：Knowledge 模块在文档中已标注为「原 RAG」。若在旧版控制台或历史代码中见到 RAG 相关命名，应理解为同一能力的更名，而非新增独立功能。

## 关键概念

- **上下文来源分层**：Knowledge 面向静态知识，Memory 面向动态积累的用户/会话状态，两者互补而非替代。
- **解析与检索解耦**：ParseX 负责把原始文件转成可用文本，Knowledge 负责索引与召回；文档质量直接影响检索效果。
- **Connector 作为出口**：当所需信息不在本地知识库中时，通过 Connector 访问外部系统获取实时数据。

## 使用方式

1. 明确上下文需求：判断当前 Agent 缺的是「领域知识」「用户记忆」还是「实时外部数据」。
2. 按模块选择入口，参考 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中列出的各子文档：
   - Knowledge：`knowledge-base.md`
   - Memory：`agent-context/memory-library-overview.md`
   - Connector：`agent-context/overview.md`
   - ParseX：`agent-context/getting-started-overview.md`
3. 先完成数据准备（上传文档 / 配置连接器 / 初始化记忆库），再在 Agent 编排中引用对应上下文能力。
4. 联调验证召回内容与记忆写入是否符合预期，再上线。

## 限制与注意事项

- 本页所依据的原始文档为目录型页面，仅给出模块划分与子文档链接，**未包含具体参数、配额、计费与 API 字段**。涉及模型支持范围、切片策略、记忆过期策略、Connector 鉴权方式等细节，需进入对应子文档确认，不要基于本页推断。
- 各模块的开通条件与地域可用性可能不同，集成前请在控制台核对当前账号的可用状态。
- 上下文注入会占用模型的上下文窗口，Knowledge 召回条数与 Memory 注入长度需与所选模型的最大输入长度一起权衡。

> **注意**：由于 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 本身不含版本与更新时间信息，无法判断各子模块文档的新旧一致性。若子文档与本概述在模块命名或归属上出现冲突，以子文档的最新描述为准。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


