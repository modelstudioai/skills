# RAG 检索增强生成

RAG（Retrieval-Augmented Generation，检索增强生成）是一种先从外部知识库中召回与问题相关的片段、再交由大模型基于这些片段生成答案的技术范式，用于缓解模型幻觉、注入私域与时效性知识。在百炼平台，该能力由 **Knowledge（原 RAG）** 模块承载：上传文档后平台自动完成解析、切片、向量化与索引，并通过控制台或 API 对外提供多路召回检索与流式问答。

> **命名说明**：早期文档与部分 API 字段中的 "RAG" 与当前的 "Knowledge" 指同一能力，跨版本迁移时需核对字段名与接口路径。

## 处理链路

| 阶段 | 作用 |
| --- | --- |
| 解析 | 识别标题、段落、表格、图片与公式，结构化存储 |
| 切片（Chunking） | 拆分为最小检索单元，通常 256–4096 token |
| 向量化（Embedding） | 文本转向量，用于语义匹配 |
| 索引（Index） | 存储切片与向量 |
| 检索 / 重排 | 向量 + 关键词双路召回，Rerank 精排并过滤低分 |
| 生成 | 大模型基于召回切片生成带引用的回答 |

核心实体层级：**业务空间** → **数据集** → **知识库** → **检索服务 / 问答服务**（通过 `agent_id` 标识）。

## 在百炼平台的使用场景

### 1. 托管知识库（Knowledge）

最完整的开箱即用路径。创建知识库时先选类型：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

仅「文档搜索」需进一步选择使用场景：**基础文档问答**（默认推荐）、**视觉理解**（不切片，大模型直接理解富文本文档）、**极速问答**（低延时）。

版本上，标准版 0.03 元/小时（共享算力，适合验证），旗舰版 0.2 元/RCU/小时（可配更高 QPS，独享 Wiki 与本体知识图谱）。首次登录控制台自动开通并发放 720 小时免费额度。

### 2. Agent 上下文中的知识增强

Knowledge 是 Agent 上下文四大子模块之一（另有 Memory、Connector、ParseX），负责把外部文档知识注入智能体回答。典型接入顺序：创建知识库并上传文件 → 创建并发布知识检索服务 → 在应用配置页关联该检索服务 → 重新发布应用。旧版智能体则在应用配置中直接打开知识库开关、添加知识库，调用方式可选「必定调用」。

### 3. API 直接集成

两个核心接口构成编程侧的 RAG 入口：

| 接口 | 路径 | 用途 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 跨多个知识库联合语义检索，返回排序后的切片 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | SSE 流式输出「规划 → 工具调用 → 生成」三阶段结果 |

Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，`Authorization: Bearer <API-Key>` 鉴权。两者均要求先在控制台创建并**发布**服务实例；`agent_id` 是服务实例 ID，不是知识库 ID（`pipeline_id`），误传会报 `RagAgentGroupNotExist`。

问答阶段的可用工具：`semantic_search`、`obtain_file`、`execute_sql`、`section_browse`、`section_peruse`。

### 4. 自建 RAG（框架集成）

需要自控检索链路时，用 LlamaIndex（Python）或 Spring AI Alibaba（Java）组合百炼的 Embedding、文档解析（DashScopeParse）、Rerank 与 LLM 组件。本地知识库 RAG 教程即采用「检索在本地、生成调用千问 API」的模式，可替换切分策略、嵌入模型（默认百炼 Embedding API，可换本地 GTE）与 `prompt_template`。也可通过 `DashScopeCloudIndex` / `DashScopeCloudRetriever` 直接使用云端知识库检索。

### 5. 渠道落地与全妙方案

网站 AI 助手、企业微信、微信公众号、钉钉机器人等渠道集成，均在「创建智能体 → AppFlow 连接流对接渠道 → 关联知识库」的模式下实现私域 RAG 问答。妙搜则以 multi-agent 架构提供多模态搜索，问答式搜索支持通用 / 深度 / 研究 / 自动四档检索深度，属于更重的检索增强形态。

## 关键参数与配置

### 索引设置（导入时配置，创建后不可更改）

| 参数 | 默认值 | 范围 / 选项 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线 |
| Excel 表头拼装 | 关 | 将表头拼入切片内容 |

切片选型经验：FAQ 按长度 256；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。向量模型在创建时选定且不可更改（默认 `qwen3.7-text-embedding`，可选 `text-embedding-v4`）。

### 检索参数（服务级，可随时调整）

| 参数 | 默认值 | 范围 | 层级 |
| --- | --- | --- | --- |
| 绑定知识库数 | — | ≤ 15，须同一业务空间 | 服务 |
| 知识库权重 | 1 | 0.5–2 | 单库 |
| 知识库路由 | 关 | 开/关，依赖大模型判定，产生调用费用 | 全局 |
| Query 改写 | 关 | 开/关，多轮对话补全省略上下文 | 单库 |
| 初步向量 / 关键词 TopK | 100 | 1–200 | 单库 |
| 相似度阈值 | — | 0.01–1.0，越高越精确但可能漏召回 | 单库 |
| 最大召回数量 | 5 | 1–20 | 全局 / 单库 |
| 标签过滤 | — | 按文档 `tags` 缩小范围 | 单库 |

运行时可通过 `kb_search_configs` 追加过滤：`doc_id`（多值 IN）、`tags`、自定义 meta 字段（`gte`/`lte`/`like` 及嵌套 OR 分组）。在线传入的 `search_filters` 会**追加**到离线配置末尾（AND 关系），而非替换。

### 问答服务专属

- **检索模式**：`极速`（单轮检索直接生成）/ `多轮智能检索`（Agentic 多轮规划，自动意图识别、Query 改写与知识库路由，可配 ReAct 最大轮次）。
- **生成控制**：文件预解析（全文引用 / 切片检索）、拒答、防泄漏、多模态回复、引用来源展示。
- **模型参数**：`temperature`、`enable_thinking`；问答接口 `stream` **必须为 true**，`input.messages` 需携带完整对话历史（平台不保存状态）。

### 底层模型选型

| 环节 | 推荐模型 | 要点 |
| --- | --- | --- |
| 文本 Embedding | `qwen3.7-text-embedding` | 131,072 token，维度 256–2560（默认 1024）；成本敏感用 `-flash`（1/4 价格） |
| 多模态 Embedding | `qwen3-vl-embedding` | 支持融合向量（`enable_fusion=true`）与独立向量 |
| Rerank | `qwen3.7-text-rerank` / `qwen3-rerank` | 最多 500 文档；`instruct` 可切换问答检索与语义相似度模式 |
| 生成 | `qwen3.8-max`（默认）等 | 以控制台下拉列表为准 |

典型精排流程：Embedding 召回 50–100 候选 → Rerank 取 Top 5–10 → 传入 LLM。非对称检索建议区分 `text_type` 的 `query` / `document`。

## 开发者注意事项

- **限流

## 关联主题页

- [knowledge base](../guides/knowledge-base.md)
- [rag api](../api/rag-api.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [vector and sort](../api/vector-and-sort.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [frameworks](../api/frameworks.md)
- [agent context](../guides/agent-context.md)
- [application use cases](../guides/application-use-cases.md)
- [get started with models model list embedding reranking](../guides/get-started-with-models-model-list-embedding-reranking.md)
- [agent development miaosou and miaodu](../guides/agent-development-miaosou-and-miaodu.md)


