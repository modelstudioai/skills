# 检索增强生成（RAG）

检索增强生成（Retrieval-Augmented Generation，RAG）是一种先从外部知识源检索相关片段、再将其作为上下文交给大模型生成回答的技术范式，用于解决模型知识过时、无法访问企业私有数据的问题。在百炼平台，RAG 已产品化为 **Knowledge（原 RAG）** 托管服务，同时在 Agent 上下文、应用编排、模型 API 与开发框架等多个层面提供可组合的检索增强能力。

## 标准链路

百炼知识库把 RAG 拆成七个可观测阶段，理解这条链路是调参的前提：

| 阶段 | 作用 |
| --- | --- |
| 解析（Parse） | 识别标题、段落、表格、图片、公式并结构化存储 |
| 切片（Chunking） | 拆成最小检索单元，通常 256–4096 token |
| 向量化（Embedding） | 文本/图片转向量，用于语义匹配 |
| 索引（Index） | 存储切片与向量 |
| 检索（Retrieval） | 向量 + 关键词多路召回 Top-K |
| 重排（Rerank） | 排序模型精排并过滤低分切片 |
| 生成（Generation） | 大模型基于召回内容生成回答 |

典型数量级：Embedding 召回 50–100 条 → Rerank 精排取 Top 5–10 → 送入大模型。

## 在百炼平台的使用场景

### 1. 托管知识库（Knowledge）

主路径。文档上传后平台自动完成解析、切片、向量化与索引，开发者只需管理内容并配置检索/问答服务。实体层级为：**业务空间**（资源隔离）→ **知识库**（文档 + 切片 + 索引配置）→ **检索服务 / 问答服务**（各自对应一个 `agent_id`）。

知识库类型决定检索方式：文档搜索（向量 + 关键词混合）、数据查询（NL2SQL）、图片问答（多模态 Embedding）、音视频搜索（转写 + 片段定位）。仅文档搜索需再选场景：基础文档问答（默认）、视觉理解（不切片，直接由大模型理解富文本文档）、极速问答（低延时）。

版本：标准版 0.03 元/小时（共享算力，适合验证）；旗舰版 0.2 元/RCU/小时（更高算力与检索 QPS，且只有旗舰版支持 Wiki）。首次登录自动开通并发放 720 小时免费额度。

### 2. Agent 上下文中的 Knowledge 组件

Agent 上下文由 Knowledge（原 RAG）、Memory、Connector、ParseX 四个**相互独立**的组件构成。静态领域知识选 Knowledge，会话级状态选 Memory，外部实时数据选 Connector；非结构化文件先经 ParseX 解析再写入 Knowledge。四者需显式配置，不存在"启用 Knowledge 即自动获得 Memory"的隐含依赖。

### 3. 应用编排中的知识库节点

- **Agent 2.0**：知识库与 MCP 统一为工具，由模型自主规划调用顺序；在「知识库 > 检索策略」中关联已发布的知识检索服务后重新发布应用。
- **Agent 1.0**：提示词驱动，先检索知识库再决策是否调用其他工具；调用方式可选「必定调用」。
- **工作流**：知识库节点支持固定选择或按上游变量动态引入；调用方式为必定调用 / 智能调用（需填知识库描述）/ 旧版调用（混合召回）。
- **文件问答**：全文引用（受上下文长度限制，超长截断）/ 切片检索（可处理超长文件，依赖切片与检索策略）/ 自定义处理（依赖插件或 MCP 工具）。

### 4. API 直调

Knowledge API 通过 DashScope 网关提供 REST 接口，Base URL 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`Authorization: Bearer <API-Key>` 鉴权。两个核心入口：

| 接口 | 路径 | 说明 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 跨知识库联合语义检索，返回排序切片 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | SSE 流式问答，规划 → 工具调用 → 生成三阶段 |

调用前必须在控制台创建并**发布**服务实例，请求中只传 `agent_id` 与检索意图，检索策略保存在服务端 `agent_config`。

### 5. 框架集成

- **LlamaIndex**（Python ≥3.9 且 ≤3.12）：`DashScopeParse` 解析 → `DashScopeJsonNodeParser` 切分 → `DashScopeEmbedding` 向量化 → `DashScopeRerank` 重排；或直接用 `DashScopeCloudIndex` / `DashScopeCloudRetriever` 走云端知识库。
- **Spring AI Alibaba**（JDK 17+、Spring Boot 3.x）：`DashScopeDocumentRetriever` 检索知识库并接入 Advisor 问答链路。

### 6. 本地检索 + 云端生成

自建向量库（或本地 ModelScope Embedding，如 `iic/nlp_gte_sentence-embedding_chinese-large`），检索在本地完成，仅生成调用百炼 API。适合数据不能出域的场景，可调召回片段数、相似度阈值、切分策略与 `prompt_template`。

### 7. 渠道分发

RAG 应用发布后可通过 AppFlow 无代码接入网站悬浮助手、企业微信、微信公众号、钉钉群机器人。注意这些分享渠道**仅 Agent 1.0 支持**，Agent 2.0 仅支持 API 调用。

## 关键参数与配置

### 索引与切片（导入数据时配置，创建后不可更改）

| 参数 | 默认 | 范围 / 取值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线 |
| Excel 表头拼装 | 关 | 将表头拼入切片内容 |

选型建议：FAQ 按长度 256；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。

> 切片策略在**导入数据**时定，向量模型与向量存储（平台存储 / 自购 ADB-PG）在**创建知识库**时定，两者时机不同且均不可改，规划时需分别确认。

### 检索参数

全局（对所有绑定知识库生效）：知识库路由（开/关，由大模型判定查哪些库，产生模型调用费用）、混排模型与模式（问答 / 相似 / 自定义高级）、最大召回数量 1–20（默认 5）、知识库权重 0.5–2（默认 1）。

单知识库：Query 改写、初步向量检索 TopK 1–200（默认 100）、初步关键词检索 TopK 1–200（默认 100）、排序模型与模式、相似度阈值 0.01–1.0、最大召回数量 1–20（默认 5）、标签过滤（API 参数 `tags`）。

应用侧：旧版知识库节点 `topK` 1–50（默认 10）；智能体创建节点最多选 5 个知识库，检索片段数 1–20（默认 5）。

### 模型选型

| 用途 | 推荐 | 默认 |
| --- | --- | --- |
| 文本 Embedding | `qwen3.7-text-embedding`（131,072 token，256–2560 维）；成本敏感用 `-flash` | `qwen3.7-text-embedding` |
| 多模态 Embedding | `qwen3-vl-embedding`（融合 + 独立向量）；纯文搜图用 `tongyi-embedding-vision-*` | — |
| Rerank | `qwen3.7-text-rerank`（500 文档 / 单条 30,000 token）；多模态用 `qwen3-vl-rerank` | `qwen3.7-text-rerank` |
| 问答生成 | `qwen3.8-max`、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus` 等 | `qwen3.8-max` |

维度建议：存储敏感的大规模检索用 256/512，通用场景用默认 1024，高精度用 1536/2048。纯文本数据不要用多模态 Embedding。`gte-rerank` 系列将于 **2026 年 5 月 30 日下线**，新项目直接用 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

Rerank 的 `instruct` 参数须用**英文**书写：问答检索用 `Given a web search query, retrieve relevant passages that answer the query.`；语义相似度（FAQ 匹配）用 `Retrieve semantically similar text.`。

### API 侧过滤与运行时配置

`kb_search_configs[].id` 必须是该 agent 已绑定的知识库 ID，同一请求内不可重复。`search_filters` 支持 `doc_id`（多值 IN）、`tags`、自定义 meta 字段，以及 `gte`/`lte`/`like` 操作符与 `_operator: OR` + `_conditions` 嵌套分组。

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "aid-xxxxxxxxxxxxxxxx",
    "query": "推荐一件适合秋冬的运动夹克",
    "kb_search_configs": [
      {"id": "kb_product_001", "search_filters": [{"tags": ["秋冬", "运动"]}]}
    ]
  }'
```

响应以顶层 `success`（boolean）为主判定，不要只看 HTTP 状态码；`data.nodes[]` 含 `score`（0~1）、`text`、`metadata`（`doc_id`、`doc_name`、`hier_title`、`page_number`、`doc_url` 等）。

## 常见陷阱

- **命名迁移**：RAG 已更名为 Knowledge，旧文档、旧控制台界面与旧接口中的 "RAG" 指同一能力，集成前核对当前接口版本。
- **`agent_id` ≠ 知识库 ID**：`agent_id` 是服务实例 ID，误传知识库 ID（`pipeline_id`）会返回 `RagAgentGroupNotExist`。
- **过滤条件合并是 AND 不是替换**：在线 `search_filters` 追加到离线条件末尾，两者 AND 生效；只想用在线条件时离线不要配置 filters。可过滤字段须在入卷时声明于 `index_config.fields`。
- **不要依赖内部字段**：`metadata` 中以 `_` 开头的字段（`_score`、`_rc_v_score`、`_rank_weight`）版本间可能变化。
- **检索超时**：出现 `RETRIEVAL_TIMEOUT`（504）时降低 `top_k` 或改用更小的重排模型。
- **鉴权体系不要混用**：DashScope 网关（API Key Bearer）与阿里云 OpenAPI（AccessKey 签名，`CreateIndex`/`Retrieve` 等 RPC 接口）是两套独立体系。
- **Wiki 检索限制**：开启 Wiki 后自动创建 Wiki 检索服务（`agent_scene=search` + `search_type=wiki` 查其 `agent_id`），走同一检索接口，但 `query` 必填、不支持 `doc_id`/`tags`/自定义元数据过滤，`search_filters` 仅支持 `page_type`。
- **已下线场景**：控制台已移除"图文并茂回复"入口，API 的 `knowledgeScene` 虽仍接受 `visual_document_qa`，不建议新建知识库使用。

## 延伸阅读

知识库配置见 [knowledge base](../guides/knowledge-base.md)；接口协议与分页差异见 [rag api](../api/rag-api.md)；检索/问答请求响应细节见 [rag api knowledge](../api/rag-api-knowledge.md)；Embedding 与 Rerank 规格见 [vector and sort](../api/vector-and-sort.md) 与 [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)；组件划分见 [agent context](../guides/agent-context.md)；应用编排见 [llm application](../guides/llm-application.md)；框架接入见 [frameworks](../api/frameworks.md)；渠道与本地部署见 [application use cases](../guides/application-use-cases.md)。

## 关联主题页

- [knowledge base](../guides/knowledge-base.md)
- [rag api](../api/rag-api.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [agent context](../guides/agent-context.md)
- [frameworks](../api/frameworks.md)
- [vector and sort](../api/vector-and-sort.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [get started with models model list embedding reranking](../guides/get-started-with-models-model-list-embedding-reranking.md)
- [application use cases](../guides/application-use-cases.md)
- [llm application](../guides/llm-application.md)


