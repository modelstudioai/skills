# RAG 与知识检索

RAG（Retrieval-Augmented Generation，检索增强生成）是百炼平台把私有数据接入大模型的核心机制：文档导入后由平台完成解析、切片、向量化与索引，问答时先召回相关切片再交给模型生成带引用的回答。在百炼中，"知识库"负责存储与索引，"知识检索服务 / 知识问答服务"负责对外提供召回与生成能力，二者通过 ID 关联但配置相互独立。

## 核心链路与实体

处理链路固定为：**解析 → 切片（Chunking）→ 向量化（Embedding）→ 索引 → 检索 → 重排（Rerank）→ 生成**。其中切片方式与向量模型在导入数据时确定，**创建后不可更改**，更换需重建知识库。

| 实体 | 标识 | 作用 |
| --- | --- | --- |
| 业务空间 | `workspace_id` | 资源隔离顶层容器；API Key、知识库、服务必须同属一个空间 |
| 数据集（Connector） | `docIds` / `categoryIds` / `tableIds` | 外部数据接入通道（文件 / 表格 / 数据库） |
| 知识库 | `pipeline_id`（部分接口叫 `indexId`） | 一组文档 + 共享的切片、嵌入、索引配置 |
| 检索 / 问答服务 | `agent_id` | 对外调用入口，可绑定多个知识库并独立调参 |

> **易错点**：检索接口的 `agent_id` 是**服务实例 ID**，不是知识库 ID。服务必须在控制台**发布**后才能调用，未发布会返回 Agent 未发布错误。

## 在百炼各场景中的使用方式

### 1. Knowledge API（原 RAG API）直接调用

通过 DashScope 应用网关以 HTTP REST 编程接入，适合自建后端。

- Base URL：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`
- 鉴权：`Authorization: Bearer <API-Key>`，仅 HTTPS，JSON（UTF-8）
- 三组路径前缀：`/api/v1/indices/`（知识库、文档、切片、检索）、`/api/v1/connector/dash/`（数据导入）、`/api/v2/apps/knowledge/`（流式问答）

两个核心能力接口：

| 接口 | 路径 | 说明 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 跨多知识库联合语义检索，返回按相关性排序的切片 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | SSE 流式输出「规划 → 工具调用 → 生成」三阶段 |

> **注意**：百炼知识库另有一套阿里云 OpenAPI（bailian 2023-12-29，如 `CreateIndex`、`Retrieve`），使用 AccessKey + SDK 签名，与 Knowledge API 的鉴权方式和 Base URL 完全不同，**不要混用**。

### 2. 智能体与工作流应用（Flow Agent）

- **Agent 2.0**：知识库与 MCP 统一为工具，由模型自主决定调用时机；需先创建并发布**知识检索服务**，再在应用的检索策略中关联。
- **Agent 1.0**：先检索知识库再决策其他工具，直接在应用配置页开关知识库。分享渠道（魔笔 UI、钉钉、微信、组件等）目前仅 1.0 支持，2.0 仅支持 API 调用。
- **工作流知识库节点**：三种调用方式——必定调用、智能调用（需填写知识库描述供模型判断）、旧版调用（混合召回，topK 1–50，默认 10）；支持文档 / 表格 / 图片三类知识库，可通过 CodeList 动态引入，并可开启大模型二次过滤。

### 3. 渠道集成（AppFlow 零代码）

网站 AI 助手、企业微信、微信公众号、钉钉机器人均遵循同一流程：创建并发布百炼应用 → 获取应用 ID 与 API Key → AppFlow 建立凭证与连接流 → 配置渠道回调 → 挂载知识库。上传文档后需等待解析就绪（通常 1–6 分钟）再引用，测试后重新发布。

### 4. 开发框架集成

- **LlamaIndex（Python 3.9–3.12）**：`DashScopeParse` 解析 → `DashScopeJsonNodeParser` 切分 → `DashScopeEmbedding` 向量化 → `DashScopeRerank` 精排；也可用 `DashScopeCloudIndex` / `CloudRetriever` 直接操作云端知识库，实现端到端 RAG。
- **Spring AI Alibaba（JDK ≥17，Spring Boot 3.x）**：知识库检索 + ChatClient 问答，以及百炼应用（智能体 / 工作流）调用。

### 5. 本地 RAG 与模型级自建

本地示例工程基于 LlamaIndex/LangChain + Gradio，嵌入模型默认调用百炼 API，也可切换本地 ModelScope GTE。若完全自建检索链路，可直接调用 Embedding 与 Rerank 模型 API：典型做法是 Embedding 粗召回 50–100 条 → Rerank 精排 Top 5–10 → 传入 LLM。

## 关键参数与配置

### 索引侧（创建知识库时确定，之后锁定）

| 参数 | 默认 | 范围 / 说明 |
| --- | --- | --- |
| `structureType` | — | `unstructured` / `structured`，必填 |
| `knowledgeType` / `knowledgeScene` | — | 必须同时提供或同时省略 |
| `chunkMode`（切片方式） | `auto`（智能切分） | `length` / `page` / `regex` / `h1`~`h5` |
| `chunkSize`（最大分段长度） | 500（控制台默认 600 token） | 1–6000 |
| `embeddingModelName` | `text-embedding-v3` / `qwen3.7-text-embedding` | 见下方模型表 |
| `multimodalEmbeddingModelName` | — | 视觉理解 / 图片问答场景必填，如 `qwen3-vl-embedding` |
| `sinkType` | `DEFAULT` | `DEFAULT`/`BUILT_IN`（平台存储）或 `ADB`（需 `sinkInstanceId`、`sinkRegion`） |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线 |
| `pipelineCommercialType` | `standard` | `enterprise` 须传 `pipelineCommercialCu`（1–200） |

知识库类型与场景对应关系：

| knowledgeType | structureType | 可用 knowledgeScene |
| --- | --- | --- |
| `document` 文档搜索 | unstructured | `basic_document_qa`、`visual_perception_qa`、`lite_document_qa` |
| `table` 数据查询（NL2SQL） | structured | `basic_table_qa` |
| `image` 图片问答 | unstructured | `image_qa` |
| `multimedia` 音视频搜索 | unstructured | `basic_multimedia_qa` |

约束：`lite_document_qa` 要求 `sinkType=BUILT_IN`；`visual_perception_qa` 与 `image_qa` 必须传多模态向量模型。`visual_document_qa`（图文并茂回复）API 仍接受但控制台已下线入口，不建议新建时使用。

切片选型经验：FAQ 用按长度 256 token；产品手册用智能切分 600；长篇报告用智能切分 2048；法律合同用按标题 512。

### 检索侧（服务配置，可随时调整）

全局：知识库路由开关（依赖大模型判定，产生模型费用）、混排模型及模式（问答 / 相似 / 自定义高级）、最大召回数量 1–20。单服务最多绑定 **15 个知识库**，每库权重 0.5–2（默认 1）。

单库独立参数：

| 参数 | 默认 | 范围 |
| --- | --- | --- |
| Query 改写 | 关 | 多轮智能模式下由 Agent 自动改写 |
| 初步向量检索 TopK | 100 | 1–200 |
| 初步关键词检索 TopK | 100 | 1–200 |
| 相似度阈值 | — | 0.01–1.0（0 表示不剔除召回片段） |
| 最大召回数量 | 5 | 1–20 |
| 标签过滤 | — | 按文档标签缩小范围 |

检索流程：Query 改写 → 向量 + 关键词双路召回 → Rerank 精排并过滤低分 → 加权分数倒序返回。

### 检索接口运行时参数

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `agent

## 关联主题页

- [rag api](../api/rag-api.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [rag api rag api knowledge base](../api/rag-api-rag-api-knowledge-base.md)
- [rag api rag api chunks](../api/rag-api-rag-api-chunks.md)
- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [vector and sort](../api/vector-and-sort.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [get started with models model list embedding reranking](../guides/get-started-with-models-model-list-embedding-reranking.md)
- [application use cases](../guides/application-use-cases.md)
- [frameworks](../api/frameworks.md)
- [agent development llm application](../guides/agent-development-llm-application.md)


