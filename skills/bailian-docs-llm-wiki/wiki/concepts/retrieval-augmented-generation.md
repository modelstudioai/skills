# 检索增强生成（RAG）

检索增强生成（Retrieval-Augmented Generation，RAG）是把外部知识检索结果注入大模型提示词，再由模型生成答案的技术范式，用于弥补大模型在私有知识、时效性和事实准确性上的不足。在百炼平台，RAG 既体现为托管式的知识库与知识问答服务（Knowledge，原 RAG），也体现为可自由拼装的 Embedding + Rerank + LLM 模型链路。

## 标准处理链路

```
文档 → 解析(Parse) → 切片(Chunking) → 向量化(Embedding) → 索引(Index)
     → 检索(向量 + 关键词多路召回) → 重排(Rerank) → 生成(LLM)
```

典型规模：Embedding 召回 50–100 个候选切片 → Rerank 精排取 Top 5–10 → 拼入 Prompt 交给大模型。托管知识库自动完成解析、切片、向量化与索引；自建链路则需自行维护向量库与召回逻辑。

## 在百炼平台的不同场景

### 1. 托管知识库（Agent Context / Knowledge）

上传文档后由平台完成全链路处理，创建时选择知识库类型，类型决定数据形态与检索方式：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | 自然语言转 SQL（NL2SQL） |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding，以图搜图、图文问答 |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

仅**文档搜索**需再选使用场景：基础文档问答、视觉理解（富文本不切片）、极速问答。版本分标准版（0.03 元/小时）与旗舰版（0.2 元/RCU/小时）。旗舰版文档库可开启 **Wiki 与本体知识图谱**：大模型抽取摘要、实体、概念生成 Wiki Page 并建独立索引参与召回；图谱仅用于关系展示，不参与检索，Wiki 也不替代切片索引。

### 2. 知识检索服务 / 知识问答服务

在控制台把多库权重、知识路由、混排模型等策略配置好并**发布**为服务实例，调用方只传意图与 `agent_id`：

| 能力 | 接口 | 特点 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 跨多库联合语义检索，返回按相关性排序的切片 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | SSE 流式，输出规划 / 工具调用 / 生成三阶段与引用切片 |

### 3. 应用中的 RAG（Flow Agent）

- **Agent 2.0**：知识库与 MCP 统一为「工具」，由模型自主规划是否检索、何时检索，完整展示「规划-执行-反思」链路。
- **Agent 1.0**：先检索知识库再决策是否调用其他工具，只展示最终结果；可设置知识调用方式为「必定调用」。分享渠道（魔笔 UI、钉钉、微信等）仅支持 1.0。
- **工作流应用**：通过「知识库」节点显式编排检索步骤，检索结果作为变量供下游大模型节点引用（`${节点名.变量名}`）。

### 4. 渠道集成（AppFlow）

网站 AI 助手、企业微信、微信公众号、钉钉机器人共用同一链路：

```
用户消息 → 渠道应用 → AppFlow（持有百炼 API Key + 应用 ID）
        → 百炼应用（规划模型 + 知识库检索）→ 原路返回
```

前提是应用已在控制台**发布**，并准备好应用 ID 与 API Key。

### 5. 框架集成与自建 RAG

| 路径 | 组件 | 说明 |
| --- | --- | --- |
| LlamaIndex（Python 3.9–3.12） | `DashScopeParse` / `DashScopeJsonNodeParser` | 云端文档解析与切分 |
| LlamaIndex | `DashScopeEmbedding` / `DashScopeRerank` | 本地向量索引 + 重排 |
| LlamaIndex | `DashScopeCloudIndex` / `DashScopeCloudRetriever` | 直接操作百炼云端知识库 |
| Spring AI Alibaba（JDK 17+ / Spring Boot 3.x） | `DashScopeDocumentRetriever` | 检索百炼知识库并接入 `ChatClient` |
| Spring AI Alibaba | `DashScopeAgent` | 调用智能体 / 工作流应用 |

本地知识库 RAG 方案（Python + LlamaIndex/Gradio）把检索留在本地向量库，仅生成环节调用云端千问 API；Embedding 可用百炼 API，也可换成本地部署模型。

### 6. 模型层自建链路

直接调用向量与排序模型自行实现 RAG：文本 Embedding（同步 / 批处理）、多模态 Embedding、文本 / 多模态 Rerank。批处理接口适合大规模离线建库（单次最多 100,000 行，文件 ≤ 200 MB）。

## 关键参数与配置

### 索引与切片（建库时确定，事后不可改）

| 参数 | 默认值 | 范围 / 可选值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| 向量模型 | `qwen3.7-text-embedding` | 另有 `text-embedding-v4` |
| 向量存储 | 平台存储 | ADB-PG 自购引擎 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线；取值：常量 / 变量（`file_name`、`cat_name`）/ 大模型 / 正则 |
| Excel 表头拼装 | 关 | 开 / 关 |

切片选型经验：FAQ 按长度 256 token；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。**向量模型与切片策略在创建/导入后不可更改**，需在建库前定好。

### 检索参数（检索服务 / 问答服务通用）

全局：知识库路由（开关，依赖大模型判定，产生模型调用费用）、混排模型及模式（问答 / 相似 / 自定义高级）、最大召回数量（1–20）、单库权重（0.5–2，默认 1，仅检索服务）。

单库独立参数：

| 参数 | 范围 | 说明 |
| --- | --- | --- |
| Query 改写 | 开 / 关 | 极速模式手动开关；多轮智能检索由 Agent 自动改写 |
| 初步向量检索 TopK | 1–200 | 新建库默认 100 |
| 初步关键词检索 TopK | 1–200 | 新建库默认 100 |
| 排序模型模式 | 问答 / 相似 | 仅开启排序模型时可用 |
| 相似度阈值 | 0.01–1.0 | 过滤精排后低分切片（应用侧为 0 表示不剔除） |
| 最大召回数量 | 1–20 | 单库精排后返回数量 |
| 标签过滤 | — | 按文档标签缩小范围，API 中对应 `tags` |

检索模式分**极速**（单轮直检，延迟最低）与**多轮智能检索**（Agentic 多轮规划，自动意图识别、Query 改写、知识库路由，可配 ReAct 最大轮次）。图片问答类型不展示 Query 改写与 TopK。

### 生成控制（问答服务 / 应用侧）

文件预解析（全文引用 / 切片检索）、拒答话术、防泄漏回复；应用侧还有温度、最大回复长度、携带上下文轮数、召回片段数等。召回片段数越大信息越全但噪声越多，需与相似度阈值配合调参。

### 检索 API 请求参数

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `agent_id` | 是 | 已发布的检索/问答服务实例 ID（`aid-xxxx`） |
| `agent_version` | 否 | agent 版本 |
| `query` | 条件必填 | 文本意图；与 `images` 至少传一个，纯图搜可传空串 |
| `images` | 条件必填 | 公网可访问的图片 URL，可与 `query` 组合做多模态检索 |
| `kb_search_configs[].id` | 是（如传该数组） | 知识库 ID，须已绑定该 agent，同请求内不可重复 |
| `kb_search_configs[].search_filters` | 否 | 运行时过滤条件 |

`search_filters` 支持文档、标签、数值区间、模糊匹配与逻辑组合：

```json
"search_filters": [
  { "doc_id": ["file_abc_123", "file_def_456"] },
  { "tags": ["合同", "2024年"] },
  { "price": { "gte": 100, "lte": 500 } },
  { "name": { "like": "张%" } },
  { "_operator": "OR",
    "_conditions": [ { "status": "active" }, { "priority": { "gte": 5 } } ] }
]
```

约束：可过滤字段须在入卷时声明于 `index_config.fields`；非结构化知识库仅允许 `tags`、`meta` 两种 key，数组长度 ≤ 1000，`search_filters` 总字节数 ≤ 80,000。**在线条件追加到离线 filters 末尾，两者 AND 生效而非替换**——若只想用在线条件，离线配置就不要设 filters。

响应以 `success` 为主判定，`data` 含 `total`、`nodes`、`cost_time`；`nodes[]` 提供 `score`（0~1）、`text`、`metadata`（`doc_id`、`doc_name`、`title`、`hier_title`、`pipeline_id`、`page_number`、`doc_url` 等），可用于生成引用溯源。

### 模型选型要点

| 用途 | 推荐 | 备注 |
| --- | --- | --- |
| 文本 Embedding | `qwen3.7-text-embedding`（默认 1024 维，131,072 token） | 长文本入库优先；`text-embedding-v4` 上下文仅 8,192 |
| 多模态 Embedding | `qwen3-vl-embedding`（`enable_fusion=true` 融合） | 纯文本场景不要用多模态模型 |
| Rerank | `qwen3.7-text-rerank` / `qwen3-rerank` | `gte-rerank` 系列 2026-05-30 下线，新项目勿选 |
| 多模态 Rerank | `qwen3-vl-rerank` | 多模态知识库排序必选 |
| 问答生成 | `qwen3.8-max`（默认） | 问答服务仅支持多模态模型 |

向量维度建议：大规模检索/存储受限用 256–512；通用 1024；高精度 1536–2048。

## 接入方式与鉴权

百炼知识库存在**两套互不兼容的 API**，凭证不可混用：

| 体系 | 入口 | 鉴权 | 典型接口 |
| --- | --- | --- | --- |
| Knowledge API（DashScope 网关） | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com` | `Authorization: Bearer <API-Key>` | `/api/v1/indices/...`、`/api/v2/apps/knowledge/chat` |
| 阿里云 OpenAPI（`bailian 2023-12-29`，ROA） | `bailian.cn-beijing.aliyuncs.com` | AccessKey + 签名（推荐官方 SDK） | `CreateIndex`、`ListIndices`、`SubmitIndexJob`、`Retrieve` |

- Knowledge API 仅支持 HTTPS，JSON/UTF-8，多数接口为 POST；问答接口需 `Accept: text/event-stream`。
- RAM 子账号需具备 `AliyunBailianDataFullAccess`（只读接口可用 `AliyunBailianDataReadOnlyAccess`）**并加入目标业务空间**。
- API Key / AK 使用环境变量存储，不入代码仓库，按应用拆分并定期轮转。

## 常见陷阱

- **`agent_id` ≠ 知识库 ID**：误传 `pipeline_id` 会返回 `RagAgentGroupNotExist`（`Agent application not found.`）。
- **服务/应用未发布**：检索、问答服务与应用都必须先发布才能被 API 调用。
- **分页参数不统一**：知识库/文档列表用 GET + `page_number`/`page_size`（放 query string）；切片列表用 POST + `pageNum`/`pageSize`；文件详情列表用 `pageNumber`/`pageSize`。放错位置会被忽略并按默认值返回。
- **内部打分字段不可依赖**：`_score`、`_rc_v_score`、`_rank_weight` 等以 `_` 开头的 metadata 字段版本间可能变化，不要写进业务逻辑。
- **跨地域维度差异**：`text-embedding-v3` 在北京支持 1024/768/512/256/128/64，新加坡仅 1024/768/512，迁移建库脚本需校验 `dimensions`。
- **框架环境变量名不一致**：`DASHSCOPE_API_KEY` / `AI_DASHSCOPE_API_KEY`、`WORKSPACE_ID` / `AI_DASHSCOPE_WORKSPACE_ID` / `DASHSCOPE_WORKSPACE_ID`，按所用示例实际读取的变量名配置。
- **Wiki 开启条件**：仅旗舰版且知识场景为 `basic_document_qa`；配置字段为 camelCase（`wikiAutoUpdate`、`synthesisModelId`、`extractionGranularity`），必须包含 `extraction` 组，`synthesisModelId` 需在候选清单内。

## 相关页面

Knowledge（原 RAG）API、知识检索与问答 API、Agent Context 知识库、向量与重排序模型、向量与排序 API、框架集成（LlamaIndex / Spring AI Alibaba）、Flow Agent 应用开发、应用组件 OpenAPI、应用实践教程。

## 关联主题页

- [rag api](../api/rag-api.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [vector and sort](../api/vector-and-sort.md)
- [frameworks](../api/frameworks.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [application use cases](../guides/application-use-cases.md)
- [application component api reference](../api/application-component-api-reference.md)


