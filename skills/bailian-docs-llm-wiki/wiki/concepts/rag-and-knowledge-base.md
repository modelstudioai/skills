# RAG 与知识库

RAG（Retrieval-Augmented Generation，检索增强生成）是在模型推理前先从外部知识源检索相关文本切片、再将其作为上下文注入 Prompt 的技术路径；知识库（Knowledge Base）则是承载这些文档的解析、切片、索引与召回的托管载体。在百炼平台，RAG 是能力，知识库是这条能力的数据与检索底座，二者共同解决"模型不知道私有领域知识"的问题。

> **命名说明**：Agent 上下文中的 **Knowledge 模块在文档中明确标注为"原 RAG"**。旧版控制台、SDK 或历史代码中的 RAG 命名与 Knowledge 指同一能力，迁移期以最新子文档为准。

## 概念边界

| 对比项 | 定位 | 不要混用 |
| --- | --- | --- |
| Knowledge（知识库 / RAG） | 静态领域知识，文档入库后检索 | 不用于存会话状态 |
| Memory（记忆库） | 跨轮次、跨会话的用户/会话状态 | 不用于替代领域知识检索 |
| Connector | 实时外部服务与数据源 | 非索引型知识 |
| ParseX | 入库前的文档解析，产出结构化内容 | 不负责召回 |

典型组合：**ParseX 解析 → Knowledge 切片索引与召回 → Memory 沉淀会话状态 → Connector 补实时数据**，由应用编排层在推理时统一注入。

## 在百炼平台的使用场景

### 1. 托管知识库 + 应用挂载（零代码 / 低代码）

在控制台创建知识库并上传文档，在智能体应用中挂载，模型以检索结果作为生成依据。适用于私有数据与垂直领域问答。旧版 Agent 1.0（Flow Agent）的「智能体能力」即由**知识库（RAG）+ 插件**构成。

- 检索到的切片会**占用模型上下文窗口并计入输入 Token**，需与"携带的上下文轮数""最长回复长度"一起权衡。
- 建议在系统提示词中显式约束「仅基于知识库内容回答」，降低模型自由发挥。

### 2. 本地知识库 RAG 应用（实践教程）

`application-use-cases/build-rag-application-based-on-local-retrieval.md` 给出的路径：本地文档 → 建库 → 应用编排 → 发布。产物是一个标准应用，可再叠加网站、企业微信、微信公众号、钉钉等渠道集成，即**先做 RAG，再接渠道**。

> **注意**：IM/公众号平台对被动回复有秒级超时约束，RAG 检索链路容易超时，建议「先应答、后异步推送」并对重复投递做去重。

### 3. 自建检索链路（模型 API 侧）

不使用托管知识库时，可用百炼的向量与排序模型自行搭建 RAG：

- **召回**：通用文本向量（同步 / 批处理）、多模态向量（文本/图片/视频统一语义空间）。
- **精排**：Rerank 模型对候选文档按与 Query 的相关性二次排序，提升 Top-N 准确率。
- **框架集成**：`use-cases/build-rag-applications-based-on-llamaindex.md` 演示 LlamaIndex + 百炼托管检索的组合。

### 4. 多知识库并行检索

挂载多个知识库时，检索为**并行执行**：各知识库按自身配置独立检索，随后按得分**统一选取 topN**。因此单个知识库的召回配置会直接影响它在全局竞争中的入选概率。

### 5. 不同 Agent 运行形态

Managed Agent / Flow Agent / Harness Agent 三条链路的请求结构与运行时约束不一致，知识库属于编排层的上下文供给，**不要跨形态复用参数假设**，以各形态子文档为准。

## 关键参数与配置

### 知识库与检索侧

| 配置 | 说明 |
| --- | --- |
| 知识库 ID | 应用调用时指定检索目标 |
| 文档切分（切片长度） | 影响召回粒度与注入 Token 量 |
| 召回参数 / topN | 多库场景下按得分全局取 topN |
| 引用返回开关 | 是否在回复中返回引用来源 |
| 命中测试 | 查看查询与切片的相似度得分，用于诊断"答非所问" |

> 上述字段名、默认值与取值上限未在目录型文档中定义，落地前须核对 `agent-context/knowledge-base.md` 与对应 API 参考。

### 数据上传侧

| 项目 | 约束 |
| --- | --- |
| 支持格式 | pdf / doc / docx |
| PDF 后缀 | 必须**小写** `pdf`，否则报错 `140010` |
| `MD5` | 上传接口**必填**，用于文件完整性校验 |
| 单业务空间文档上限 | 10 万个，超出需提交工单扩容 |
| 结构化数据空行 | 遇空行后**后续数据不再识别**；首行空行判定为空文件 |

## 关联主题页

- [agent context](../guides/agent-context.md)
- [application use cases](../guides/application-use-cases.md)
- [application support](../guides/application-support.md)
- [agent legacy](../guides/agent-legacy.md)
- [use cases](../guides/use-cases.md)
- [agent billing](../guides/agent-billing.md)
- [vector and sort](../api/vector-and-sort.md)
- [agent development](../guides/agent-development.md)


