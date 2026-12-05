# RAG 检索增强生成

RAG（Retrieval-Augmented Generation，检索增强生成）是在大模型生成回答前，先从外部知识源中语义召回相关片段并注入提示词的技术，用于弥补模型在私有知识、时效性和事实准确性上的不足。在百炼平台，RAG 由 Knowledge（原 RAG）模块承载：上传文档后平台自动完成解析、切片、向量化与索引，再通过检索服务或问答服务对外提供多路召回与带引用的流式回答。

## 处理链路

完整链路为：**解析 → 切片（Chunking）→ 向量化（Embedding）→ 索引 → 检索 → 重排（Rerank）→ 生成**。

- **切片**是最小检索单元，通常 256–4096 token；
- **Embedding** 将切片映射到语义空间，支持向量 + 关键词混合召回；
- **Rerank** 对初步召回的候选做交叉注意力精排，是提升准确率的关键环节；
- **Top-K** 常用 3–10，相关性分数范围 0–1。

关键实体关系：数据集（外部数据接入通道）→ 知识库（共享切片/嵌入/索引配置的文档集合）→ 检索服务 / 问答服务（对外调用入口，最多绑定 15 个知识库，发布后获得 `agent_id`）。API Key、知识库与服务须属于同一业务空间。

## 在百炼平台的使用场景

### 1. 托管知识库（Knowledge 模块）

零代码路径：控制台创建知识库并导入文档，发布为检索服务或问答服务。支持四种知识库类型：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

文档搜索需选择使用场景（基础文档问答 / 视觉理解 / 极速问答），版本分标准版（0.03 元/小时）与旗舰版（0.2 元/RCU/小时）。旗舰版可开启 Wiki：由大模型提取摘要与实体生成主题化 Wiki Page 并构建独立索引参与召回，但不替代切片索引——合同条款、错误码等需核对原文的场景应同时保留切片检索。

### 2. 智能体与工作流应用（Flow Agent）

- **Agent 2.0**：知识库与 MCP 统一为工具，由模型自主决定何时、以何顺序调用检索；需先创建知识检索服务并发布，再在应用的「知识库 → 检索策略」中关联。
- **Agent 1.0**：先检索知识库再决策是否调用其他工具，直接在应用中打开知识库开关添加。钉钉机器人、微信、魔笔 UI 等分享渠道仅支持 1.0。
- **工作流应用**：通过节点编排显式控制检索步骤，适合固定链路。

云端应用侧可配置文件处理方式（全文引用 / 切片检索 / 自定义处理）、知识调用方式（如「必定调用」）、单文档相似度阈值与权重。

### 3. REST API 编程接入

两套独立体系，鉴权方式不同：

- **Knowledge API（DashScope 网关）**：API Key Bearer 鉴权，Base URL 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。核心接口组：知识库管理 `/api/v1/indices/`、数据导入 `/api/v1/connector/dash/`、知识问答 `/api/v2/apps/knowledge/`（SSE 流式）。文件上传采用三步流程：申请租约 → PUT 上传 OSS → 注册文件。
- **应用组件 OpenAPI（bailian 2023-12-29）**：阿里云 AccessKey ROA 签名，推荐用官方 SDK；RAM 用户需 `AliyunBailianDataFullAccess` 策略并加入目标业务空间。

> **注意**：Knowledge API 各接口参数命名不一致（如删除文档用 snake_case 的 `index_id`/`doc_ids`，查询文件详情用 camelCase 的 `indexId`/`pageNumber`），混用会导致校验失败，请严格按各接口文档传参。

### 4. 框架集成与本地 RAG

- **LlamaIndex（Python ≥3.9, ≤3.12）**：`DashScopeParse` 云端解析（仅 .doc/.docx/.pdf 智能解析，单文件 ≤100MB、≤1000 页）、`DashScopeEmbedding` 向量化、`DashScopeCloudIndex`/`DashScopeCloudRetriever` 托管知识库检索。安装 `llama-index-core`、`llama-index-llms-dashscope`、`llama-index-indices-managed-dashscope` 即可构建云端 RAG；通过 `DASHSCOPE_WORKSPACE_ID` 指定业务空间。
- **Spring AI Alibaba（JDK ≥17）**：知识库检索与 RAG 问答。
- **本地 RAG**：Python + LlamaIndex/LangChain + Gradio，检索在本地、生成调用千问 API，可调召回片段数、相似度阈值、携带上下文轮数等。

### 5. 自建链路：直接调用 Embedding / Rerank 模型

不使用托管知识库时，可自行组合模型 API 实现 RAG：Embedding 向量化并检索候选 → Rerank 精排 → Top-K 传入 LLM 生成。文本向量支持 OpenAI 兼容端点 `/compatible-mode/v1/embeddings`，大批量离线向量化可用异步批处理模型（`text-embedding-async-v2`）。

## 关键参数与配置

### 索引设置（创建时确定，之后不可更改）

| 参数 | 默认值 | 范围 / 可选值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量模型 | qwen3.7-text-embedding | 另可选 text-embedding-v4 |
| Metadata 抽取 | 关 | 最多 5 个字段 |

切片选型建议：FAQ 按长度 256 token；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。

### 检索参数（服务级，可随时调整）

| 参数 | 范围 | 说明 |
| --- | --- | --- |
| Query 改写 | 开/关 | 结合会话历史补全查询 |
| 初步向量 / 关键词检索 TopK | 1–200（默认 100） | 各路初步召回数量 |
| 排序模型 | qwen3.7-text-rerank（默认）等 | 多模态库选 qwen3-vl-rerank |
| 相似度阈值 | 0.01–1.0 | 过滤低分切片 |
| 最大召回数量 | 1–20 | 最终返回切片数 |
| 知识库权重 | 0.5–2（默认 1） | 多库联合检索排序优先级 |
| 标签过滤 | — | 按文档标签缩小检索范围 |

全局层面可开启知识库路由（大模型判断查哪些库，产生模型调用费用）与混排模型。

### 问答服务参数

- **生成模型**：qwen3.8-max（默认）等，可配 `temperature`、`enable_thinking`；
- **检索模式**：极速（单轮）/ 多轮智能检索（Agentic，自动意图识别、Query 改写、库路由，可配 ReAct 最大轮次）；
- **生成控制**：文件预解析（全文引用 / 切片检索）、拒答、防泄漏、引用标注。

### 模型选型要点

- **Embedding**：通用场景推荐 `qwen3.7-text-embedding`（256~2560 维，131K token 输入）或 `text-embedding-v4`；成本敏感选 `qwen3.7-text-embedding-flash`（价格为标准版 1/4）；跨模态检索才用多模态 Embedding（如 `qwen3-vl-embedding`）。维度选择：存储受限用 256/512，通用 1024，高精度 1536/2048。
- **Rerank**：文本推荐 `qwen3.7-text-rerank`（500 文档，201 语种）；多模态用 `qwen3-vl-rerank`。`gte-rerank` 系列将于 2026-05-30 下线，需迁移。关键参数：`query`、`documents`、`top_n`、`return_documents`、`in

## 关联主题页

- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [rag api](../api/rag-api.md)
- [application component api reference](../api/application-component-api-reference.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [vector and sort](../api/vector-and-sort.md)
- [get started with models model list embedding reranking](../guides/get-started-with-models-model-list-embedding-reranking.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [frameworks](../api/frameworks.md)
- [use cases](../guides/use-cases.md)
- [application use cases](../guides/application-use-cases.md)
- [agent context](../guides/agent-context.md)


