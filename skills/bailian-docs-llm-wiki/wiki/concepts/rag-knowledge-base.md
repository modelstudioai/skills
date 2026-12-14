# 检索增强生成 (RAG) 与知识库

检索增强生成（RAG）是阿里云百炼平台提供的核心能力，通过结合私有知识库与大语言模型，实现基于外部数据的精准问答。它支持从文档、表格到多模态数据的全链路处理，涵盖数据接入、向量化索引、语义检索及流式生成，旨在解决大模型知识滞后和幻觉问题。

## 在百炼平台的应用场景

百炼的 Knowledge（原 RAG）服务根据数据类型和业务需求，提供四种主要知识库类型，适用于不同的垂直场景：

| 知识库类型 | 适用数据格式 | 核心机制 | 典型应用场景 |
| :--- | :--- | :--- | :--- |
| **文档搜索** | PDF, Word, Markdown, HTML, Excel | 向量 + 关键词混合检索 | 产品手册查询、合同条款核对、内部 Wiki 问答 |
| **数据查询** | CSV, Excel, RDS 表格 | 自然语言转 SQL (NL2SQL) | 订单数据分析、库存报表统计、业务指标查询 |
| **图片问答** | 商品图, 设计稿, 海报 | 多模态 Embedding / 以图搜图 | 视觉搜索、图文关联问答、电商导购 |
| **音视频搜索** | 会议录屏, 培训课程 | 语音转文本后片段定位 | 视频内容检索、会议纪要提取、培训资料查找 |

此外，旗舰版文档知识库支持开启 **Wiki 与本体知识图谱**功能，利用大模型提取摘要和实体关系，生成可阅读的主题知识页面，适合需要深度主题理解和关联召回的场景。

## 关键参数与配置

开发者在构建 RAG 应用时，需重点关注以下三个阶段的参数配置，这些设置直接决定检索精度和响应速度。

### 1. 数据预处理（切片与向量化）
*   **切片策略**：支持智能切分（默认）、按长度、按页、按标题等。**注意**：切片方式和最大分段长度在创建知识库或导入数据时确定，**创建后不可更改**。
    *   *建议*：FAQ 类短文本推荐“按长度”（约 256 token）；长篇报告推荐“智能切分”（约 2048 token）。
*   **向量模型**：默认使用 `qwen3.7-text-embedding`（支持 128k Token 输入，1024 维），也可选择 `text-embedding-v4`。
*   **文件大小限制**：云端知识库单文档最大 100MB 或 1000 页，单图片最大 20MB。解析耗时通常为 1-6 分钟。

### 2. 检索服务配置
*   **Top-K**：初步召回数量，范围 1–200，默认 100。值越大信息越全但噪音可能增加。
*   **混排模型 (Rerank)**：推荐启用 `qwen3.7-text-rerank` 对多路召回结果进行二次排序，显著提升相关性。
*   **相似度阈值**：范围 0.01–1.0。用于过滤低分切片，值越高结果越精确，但可能遗漏相关内容。
*   **知识库路由**：开启后系统自动判断查询哪些知识库，减少无效检索，但会产生额外模型调用费用。

### 3. 问答生成配置
*   **检索模式**：
    *   **极速模式**：单轮直接检索，延迟最低，适合简单事实性问题。
    *   **多轮智能模式**：模型驱动多轮规划搜索并改写查询，适合复杂推理问题。
*   **提示词 (Prompt)**：最多 50000 字符，用于约束回答风格和行为。
*   **温度 (Temperature)**：客服/严谨场景建议 0.1-0.3；创意场景可适当调高。

## API 集成与开发指南

百炼提供 REST API、SDK 及框架集成等多种接入方式。所有接口均通过 DashScope 网关访问，采用 HTTPS 协议和 JSON 格式。

### 基础规范
*   **服务地址**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`
*   **鉴权方式**：Header 中携带 `Authorization: Bearer <API-Key>`
*   **分页差异**：不同接口的分页参数命名不一致（如 `page_number` vs `pageNum`），且传递位置不同（Query String vs Request Body），开发时需严格参照文档。

### 核心接口组
1.  **知识库管理** (`/api/v1/indices/`)：CRUD 操作、文档上传、切片监控。
2.  **数据导入** (`/api/v1/connector/dash/`)：类目管理、文件租约申请、OSS 批量导入。
3.  **检索与问答** (`/api/v2/apps/knowledge/`)：
    *   **底层检索**：`POST /api/v1/indices/rag/index/retrieve`，返回原始切片，无重排。
    *   **应用级检索**：`POST /api/v1/indices/knowledge/search`，传入 `agent_id`，支持服务端配置的多库联合检索和重排。
    *   **流式问答**：`POST /api/v2/apps/knowledge/chat`，返回 SSE 事件流，包含带引用的自然语言回答。

### 限流与错误处理
*   **QPS 限制**：
    *   标准版知识库：固定 1 QPS（表现为每 10 秒最多 10 次请求）。
    *   旗舰版知识库：根据配置的 RCU 计算（1 RCU = 50 QPS）。若绑定多个库，取最低并发能力。
    *   写操作（创建/删除）通常限制为 10 QPS。
*   **重试策略**：针对 HTTP 429（限流）和 5xx（服务异常），建议采用指数退避策略（1s → 2s → 4s）重试。4xx 错误（除 429 外）需修正参数，不建议自动重试。
*   **排查技巧**：务必记录响应中的 `request_id`，以便技术支持快速定位问题。

### 框架集成
*   **LlamaIndex**：提供 `DashScopeParse`、`DashScopeCloudIndex`、`DashScopeEmbedding` 等组件，支持 Python 环境下的快速 RAG 构建。
*   **Spring AI Alibaba**：针对 Java 生态，通过 `DashScopeDocumentRetriever` 实现知识库检索，支持复杂的元数据过滤（`searchFilters`）。
*   **MCP Server**：支持 Qoder、Claude Code 等 AI 编码助手通过 MCP 协议直接调用百炼知识库工具。

## 关联主题页

- [rag api](../api/rag-api.md)
- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [frameworks](../api/frameworks.md)
- [vector and sort](../api/vector-and-sort.md)
- [application use cases](../guides/application-use-cases.md)


