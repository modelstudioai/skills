# RAG 检索增强生成

RAG（Retrieval-Augmented Generation，检索增强生成）是一种先从知识库中检索与问题相关的文档片段、再将片段与问题一起送入大模型生成回答的技术范式，用于让模型基于私有知识给出有依据、可溯源的答案。在百炼平台，该能力由 Knowledge（原 RAG）模块承载，提供从文档解析到流式问答的托管式全链路服务。

## 核心处理链路

完整的 RAG 链路为：

**解析 → 切片（Chunking）→ 向量化（Embedding）→ 索引 → 检索 → 重排（Rerank）→ 生成**

- **解析**：将 PDF / Word / Markdown / HTML / Excel 等文件转为结构化内容（可经 ParseX 处理）。
- **切片**：把文档拆分为最小检索单元 Chunk，切片内容长度限制为 10–6000 字符。
- **向量化**：调用 Embedding 模型将切片映射到语义向量空间。
- **检索**：支持向量 + 关键词混合召回，可跨多个知识库联合检索。
- **重排**：用 Rerank 模型对召回结果二次精排，提升相关性。
- **生成**：大模型基于召回片段[流式输出](streaming-output.md)带引用的回答。

关键实体包括：知识库（共享切片/嵌入/索引配置的文档集合）、数据集（外部数据源接入通道）、检索服务（多库联合检索配置，发布后获得 `agent_id`）、问答服务（检索之上叠加生成）。API Key 与知识库须属于同一业务空间。

## 在百炼平台的使用场景

### 1. 托管知识库（Knowledge 控制台 / API）

开发者无需自建向量库，上传文档后平台自动完成解析、切片、向量化与索引构建。知识库按数据类型分为四类：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

文档搜索类型下可选使用场景：**基础文档问答**（切片召回后生成）、**视觉理解**（不切片，大模型直接理解富文本）、**极速问答**（结构化简单文档的低延时问答）。旗舰版还可开启 Wiki：大模型提取摘要与实体生成主题化 Wiki Page 并构建独立索引参与召回；但合同条款、错误码、精确数值等需核对原文的问题应同时保留切片检索。

### 2. Agent 上下文注入

Knowledge 是 Agent 上下文四大模块之一（另有 Memory、Connector、ParseX），为智能体提供领域文档问答依据。在 Agent 应用中引用已创建的知识库资源后，平台在推理时自动注入检索结果。注意新旧版智能体的挂载路径不同：新版（Agent 2.0）需通过**知识检索服务**间接关联知识库；旧版可在应用内直接添加知识库并设为必定调用。

### 3. 渠道集成应用

网站 AI 助手、微信公众号客服、企业微信应用、钉钉机器人等场景均遵循「创建并发布智能体应用 → AppFlow 连接渠道 → 挂载知识库补齐私域知识」的模式，RAG 是让这些渠道助手回答私域问题的核心机制。

### 4. 本地自建 RAG

通过 Python + Gradio + 通义千问 API 可搭建本地 RAG 应用：生成模型可选 `qwen-max` / `qwen-plus` / `qwen3.5-flash`，嵌入可调用百炼 Embedding API 或本地 ModelScope 模型，非结构化数据默认使用 LlamaIndex 切分。

### 5. 框架集成

- **LlamaIndex**（Python ≥ 3.9, ≤ 3.12）：提供 DashScopeParse（解析）、DashScopeJsonNodeParser（切分）、DashScopeCloudIndex / DashScopeCloudRetriever（云端知识库构建与检索）、DashScopeRerank（重排）等组件，覆盖完整 RAG 链路。
- **Spring AI Alibaba**（JDK 17+ / Spring Boot 3.x）：支持知识库检索与大模型应用调用。

### 6. Few-shot 样例检索（迁移场景）

原 Prompt 样例库（基于 Few-shot learning 检索问答对注入上下文）已停止维护，官方推荐迁移至 Knowledge 的**数据查询**类型表格库，无数量上限且支持丰富的检索配置。迁移时建议关闭 `answer` 字段的"参与检索"开关以匹配旧版仅基于问题列检索的行为。

## 关键参数与配置

### 知识库创建（API）

`POST /api/v1/indices/rag/index/create_v2` 一步完成创建与导入：

| 参数 | 说明 |
| --- | --- |
| `name` | 知识库名称 |
| `structureType` | `unstructured` / `structured` |
| `sinkType` | 向量存储类型（如 ADB-PG） |
| `sourceType` | 导入模式 |
| `embeddingModelName` | 嵌入模型 |
| `docIds` | 文件 ID 列表（注意：校验失败时错误信息显示为 `file_ids`） |

### 检索与问答（API）

- **知识检索**：`POST /api/v1/indices/knowledge/search`，传入 `agent_id`（已发布的检索服务）和 `query` / `images`。
- **知识问答**：`POST /api/v2/apps/knowledge/chat`，SSE [流式输出](streaming-output.md)，依次返回规划、工具调用、生成三阶段；`stream` 必须为 `true`，平台不保存对话状态，每次需传完整 `messages` 历史。
- 两个接口均需先在控制台创建并发布服务获取 `agent_id`，也可通过 Agent 管理 API（create → update → deploy）编程完成。

### 检索调优参数

| 参数 | 说明 |
| --- | --- |
| 召回片段数 | 单次检索返回的 Chunk 数量 |
| 相似度阈值 | 低于阈值的片段被剔除，设为 0 时不做剔除 |
| 重排序阈值 | 可通过知识库更新接口修改 |
| 切分策略 | 可自定义，影响召回粒度 |

### Embedding 与 Rerank 模型选型

- **文本向量**：`text-embedding-v4/v3`（默认 1024 维，支持自定义维度）、`qwen3.7-text-embedding`（最高 2560 维，单行 128K Token）等；离线大批量可用 `text-embedding-async-v2/v1` 批处理接口（固定 1536 维，需 `X-DashScope-Async: enable` 请求头）。非对称检索任务建议区分 `text_type` 的 `query` 与 `document`。
- **多模态向量**：`multimodal-embedding-v1`、`tongyi-embedding-vision-plus` 等，用于图片问答类知识库。
- **Rerank**：`gte-rerank-v2`、`qwen3-rerank` 等，对候选片段按相关性精排。

### 鉴权与环境

- Knowledge API Base URL：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，请求携带 `Authorization: Bearer <API-Key>`。
- LlamaIndex 集成需配置环境变量 `DASHSCOPE_API_KEY`，云端知识库组件另需 `DASHSCOPE_WORKSPACE_ID`。
- RAM 子账号需 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。

## 版本与计费

| 版本 | 价格 | 特点 |
| --- | --- | --- |
| 标准版 | 0.03 元/小时 | 共享计算资源，适合实验验证；音视频库最多 10 个文件 |
| 旗舰版 | 0.2 元/RCU/小时 | 更高算力与检索 QPS，支持 Wiki 与本体知识图谱 |

首次登录控制台自动开通服务并发放 720 小时免费额度。Wiki 生成按所选大模型的实际输入/输出 Token 计费。

## 注意事项

- **命名变更**：文档中 Knowledge 已标注为「原 RAG」，代码或旧文档中的 RAG 称谓请以新命名为准；控制台知识库类型名（文档搜索/数据查询等）与部分文档中的旧称（文档知识库/数据知识库等）不一致，以创建页为准。
- **API 参数命名不一致**：创建用 `docIds`、更新用 `id`、删除用 `index_id`；上传租约接口用 `category` 而列表接口用 `categoryId`，请严格按各接口文档传参。
- **已下线能力**：控制台的"图文并茂回复"场景已下线，API 的 `knowledgeScene` 虽仍接受 `visual_document_qa`，新建知识库不建议使用。
- **数据同步**：定时同步的文件是独立副本，源

## 关联主题页

- [knowledge base](../guides/knowledge-base.md)
- [rag api](../api/rag-api.md)
- [agent context](../guides/agent-context.md)
- [frameworks](../api/frameworks.md)
- [vector and sort](../api/vector-and-sort.md)
- [application use cases](../guides/application-use-cases.md)
- [use cases](../guides/use-cases.md)
- [prompt](../guides/prompt.md)


