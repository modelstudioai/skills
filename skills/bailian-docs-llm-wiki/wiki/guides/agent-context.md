# agent context

Agent 上下文是百炼平台为智能体应用提供的外部信息接入能力集合，用于在模型推理时补充私有知识、历史记忆和外部数据。它由 Knowledge（原 RAG）、Memory、Connector、ParseX 四个模块组成，分别覆盖知识检索、长期记忆、数据源连接和文档解析场景。

## 模块构成

根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，Agent 上下文包含以下四个子模块：

| 模块 | 定位 | 参考文档 |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库检索增强，将私有文档切片、向量化后供 Agent 召回 | `knowledge-base.md` |
| Memory | 记忆库，保存跨会话的用户信息与交互历史 | `agent-context/memory-library-overview.md` |
| Connector | 连接器，对接外部数据源与服务 | `agent-context/overview.md` |
| ParseX | 文档解析，将非结构化文件转为可供检索的结构化内容 | `agent-context/getting-started-overview.md` |

> **注意**：Knowledge 模块在旧版文档中称为 RAG，两者指同一能力。检索历史资料或旧 API 字段时需注意名称映射，避免误认为是两套独立功能。

## 关键概念

- **Knowledge**：以知识库为单位组织文档，Agent 在回答前先做检索，把命中片段作为上下文注入提示词。适合 FAQ、产品手册、规章制度等相对静态的知识。
- **Memory**：以记忆库为单位存储与特定用户/会话绑定的信息，解决多轮、跨会话的连续性问题，与 Knowledge 的"共享静态知识"定位互补。
- **Connector**：负责打通外部系统，让 Agent 能读取业务侧的动态数据，而不是把所有数据都预先导入知识库。
- **ParseX**：位于数据入库链路的前置环节，解析质量直接决定 Knowledge 的召回效果。

## 使用方式

典型接入顺序如下：

1. 用 ParseX 解析原始文件，得到结构化文本；参见 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中指向的 ParseX 入门文档。
2. 将解析结果写入 Knowledge 知识库，完成切片与索引构建。
3. 按业务需要开启 Memory，配置记忆的归属维度（用户 / 会话）。
4. 通过 Connector 接入需要实时查询的外部数据源。
5. 在 Agent 应用配置中挂载上述上下文组件，运行时由平台完成检索与上下文拼装。

各模块的具体开通步骤、参数与配额，请查阅 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 所链接的对应子文档。

## 限制和注意事项

- 本页依据的原始文档为目录型页面，仅给出模块划分与子文档入口，**未包含**支持模型清单、接口参数、计费与配额等信息。涉及具体取值时请以各子模块文档为准，不要据此页推断。
- Knowledge 与 Memory 的边界要划清：共享且稳定的内容放 Knowledge，随用户变化的内容放 Memory，混用会导致召回噪声和记忆污染。
- ParseX 的解析结果建议在入库前抽检，表格、扫描件、多栏排版等复杂版式容易丢失结构，进而影响检索准确率。
- Connector 引入的是外部实时依赖，需考虑超时与失败降级策略，避免外部服务不可用时阻塞整个 Agent 响应。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


