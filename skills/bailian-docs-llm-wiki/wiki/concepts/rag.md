# 检索增强生成（RAG）

检索增强生成（Retrieval-Augmented Generation，RAG）是在大模型生成回答前，先从外部知识源检索相关片段并注入提示词上下文的技术，用于解决模型知识有截止时间、无法覆盖私域数据、易产生幻觉的问题。在百炼平台，RAG 既是一项托管服务（Knowledge 模块，原 RAG），也是一条可由开发者自行组装的流水线（Embedding 召回 → Rerank 精排 → 大模型生成）。

> **命名说明**：控制台与文档中该能力已更名为 **Knowledge（原 RAG）**，但 API 路径、字段名与示例代码中仍大量保留 `rag` 字样（如 `/api/v1/indices/rag/index/list`）。二者指同一能力，编码时以实际 API 字段为准，不要按文档标题猜测字段名。

## 流水线组成

一条完整的 RAG 链路在百炼上通常拆成以下环节，各环节可托管也可自建：

| 环节 | 托管能力 | 自建替代 |
| --- | --- | --- |
| 文档解析 | ParseX / 文档智能解析 / Qwen-VL 解析 | LlamaIndex `DashScopeParse` |
| 切片 | 知识库导入时的切分策略 | `DashScopeJsonNodeParser` 或本地切分 |
| 向量化 | 知识库内置 Embedding | Embedding API（同步 / 批处理） |
| 召回 | 知识库检索、知识检索服务 | 本地向量库 + Embedding API |
| 精排 | 单库排序 / 多库混排模型 | Rerank API |
| 生成 | 知识问答服务、智能体应用 | 直接调用文本生成模型 |

典型自建配比：**Embedding 召回 50–100 条 → Rerank 筛选 Top 5–10 → 送入大模型**。

## 在百炼平台的不同场景中如何使用

### 1. 托管知识库（Agent 上下文 · Knowledge）

上传文档后自动完成解析、切片、向量化与索引构建，通过控制台或 API 提供多路召回与流式问答。知识库按数据形态分四类：

| 类型 | 适用数据 | 检索方式 |
| --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 |
| 数据查询 | CSV / Excel / RDS 表格 | NL2SQL |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding，以图搜图 |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 |

文档搜索还需选择使用场景（基础文档问答 / 视觉理解 / 极速问答）；版本分标准版（共享算力）与旗舰版（按 RCU 计费，可提升算力与检索 QPS）。

在 Agent 上下文四模块中，Knowledge 负责**静态私域知识**，Memory 负责**动态会话状态**，二者不可互相替代。推荐集成顺序：ParseX → Knowledge → Memory → Connector。

### 2. 知识检索 / 知识问答 API（DashScope 应用网关）

把多个知识库组合成**服务实例**后对外提供能力，检索策略在服务端预先发布，请求侧只传意图与少量运行时过滤：

| 接口 | 路径 | 响应形式 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 一次性 JSON |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | SSE 流式（规划／工具调用／生成三阶段） |

**前置条件**：必须先在控制台创建并**发布**服务，取得 `agent_id`。`agent_id` 是服务实例 ID，**不是知识库 ID（`pipeline_id`）**，误传会返回 `RagAgentGroupNotExist`。

### 3. Knowledge API（原 RAG API）编程管理

通过 HTTP REST 管理知识库全生命周期，路径分三组：`/api/v1/indices/`（知识库、文档、切片、检索、Wiki、Agent）、`/api/v1/connector/dash/`（类目、上传租约、OSS 导入）、`/api/v2/apps/knowledge/`（检索与问答）。

标准接入流程：申请上传租约 → 上传 OSS 预签名 URL → 注册文件 → `create_v2` 创建知识库并导入 → 轮询任务状态 → 调用检索/问答。切片可增删改（批量删除单次最多 10 个）用于精调召回内容。

> 该体系用 **API Key Bearer** 鉴权，与基于 AccessKey 的阿里云 OpenAPI（bailian 2023-12-29，`CreateIndex`/`Retrieve` 等）是两套独立接入方式，**不要混用鉴权**。

### 4. 智能体应用与渠道集成

在应用中挂载知识库是最常见的 RAG 落地方式：创建并发布应用 → 获取应用 ID 与 API Key → AppFlow 建立渠道连接（网站、企业微信、公众号、钉钉）→ 挂载知识库 → 重新发布。

> **版本差异**：新版智能体（Agent 2.0）需先创建并发布**知识检索服务**，再在应用「知识库 > 检索策略」中关联；旧版智能体直接在应用配置中打开知识库开关并添加知识库。按新版控制台操作时不要照搬旧版步骤。

### 5. 框架集成

- **LlamaIndex（Python 3.9–3.12）**：`DashScopeEmbedding` + `VectorStoreIndex` 构建本地索引；`DashScopeParse` + `DashScopeJsonNodeParser` 做解析与语义切分；`DashScopeRerank` 做后处理；`DashScopeCloudIndex` / `DashScopeCloudRetriever` 直接操作云端知识库。
- **Spring AI Alibaba（JDK 17+ / Spring Boot 3.x）**：`DashScopeDocumentRetriever` + `DocumentRetrievalAdvisor` 检索知识库并拼接上下文；也可用 `RestClient`/`WebClient` 直连 Knowledge API。

> 环境变量命名不统一：应用集成用 `DASHSCOPE_API_KEY` / `DASHSCOPE_WORKSPACE_ID`，知识库检索示例工程用 `AI_DASHSCOPE_API_KEY` / `AI_DASHSCOPE_WORKSPACE_ID`。按对应示例的 `application.yml` 占位符配置。

### 6. 本地检索 + 云端生成

检索完全在本地执行（自定义切分、自选嵌入模型、文档体积过大时适用），仅调用百炼生成 API。官方示例基于 Python + Gradio/FastAPI，目录约定 `File/Structured`、`File/Unstructured`、`VectorStore`；嵌入模型默认走百炼 API，可切换为本地 ModelScope GTE 模型；提示词在 `chat.py` 的 `prompt_template` 中修改。

### 7. Wiki 与本体知识图谱（仅旗舰版）

用大模型从文档抽取摘要、实体、概念，生成主题化 Wiki Page 并构建**独立索引参与召回**；本体知识图谱仅供浏览，**不参与检索**。开启 Wiki 后会自动创建 Wiki 检索服务，通过「查询 Agent 列表」（`agent_scene=search` + `search_type=wiki`）取得 `agent_id`，调用同一个 search 接口。

> Wiki 不替代切片与向量索引。合同条款、错误码、精确数值等需逐字核对的问题，必须同时使用切片检索并查看来源文档。

## 关键参数与配置

### 索引与切片（导入时配置，创建后不可更改）

| 参数 | 默认 | 范围 / 取值 |
| --- | --- | --- |
| 切片方式 | 智能切分 | 按长度 / 按页 / 按标题 / 按正则 / 按符号 |
| 最大分段长度 | 600 token | 10–6000 |
| Metadata 抽取 | 关 | 最多 5 个字段，字段名仅英文与下划线 |
| Excel 表头拼装 | 关 | 开 / 关 |
| 向量存储 | 平台存储 | ADB-PG 自购引擎 |

选型建议：FAQ 按长度 256；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。

### 模型选型

| 环节 | 常用模型 | 默认 |
| --- | --- | --- |
| Embedding | `qwen3.7-text-embedding`、`text-embedding-v4`；多模态用 `qwen3-vl-embedding` 等 | `qwen3.7-text-embedding` |
| Rerank | `qwen3.7-text-rerank`、`qwen3-rerank`；多模态用 `qwen3-vl-rerank` | `qwen3.7-text-rerank` |
| 生成 | `qwen3.8-max`、`qwen3.8-flash`、`qwen4-max` 等 | `qwen3.8-max` |

自建 Embedding 时注意：`dimensions` 默认 1024，存储受限用 256/512，高精度用 1536/2048；非对称检索用 `text_type` 区分 `query` 与 `document`；纯文本数据不要选多模态 Embedding。Rerank 侧 `top_n` 控制返回条数，`instruct` 需写**英文**排序指令（问答检索与 FAQ 语义等价场景指令不同）。

> `gte-rerank` 系列将于 **2026-05-30 下线**，新项目直接用 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

### 检索参数

全局（对所有绑定知识库生效）：知识库路由（开/关，由大模型判定查哪些库，产生模型调用费用）、混排模型与模式（问答/相似/自定义）、最大召回数量（1–20，混排后最终返回切片总数）。单库可独立配置 Query 改写等。

应用侧常见检索参数：召回片段数（越大信息越多、噪声也越多）、相似度阈值（取 0 表示不剔除）、文档处理方式（全文引用 / 切片检索 / 自定义处理，可配权重）。

### 运行时过滤 `search_filters`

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

- `kb_search_configs[].id` 必须是该 agent 已绑定的知识库，同一请求内不可重复。
- 在线条件**追加**到离线配置 filters 末尾，两者 **AND** 生效，不是替换；只想用在线条件时离线不要配 filters。
- 非结构化知识库仅允许 `tags`、`meta` 两种 key，`tags` 值必须是数组；同一条件内多标签 OR，多条件之间 AND。
- 可过滤字段须在入卷时声明于 `index_config.fields`，否则过滤不生效。
- 多库权重、知识路由、混排模型等策略在服务端 `agent_config` 中，**不在请求中暴露**。

### 服务地址与鉴权

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer <API-Key>
Content-Type: application/json
```

`{workspace_id}` 形如 `llm-xxxxxxxxxxxx`，在控制台「业务空间管理」查看，由 Endpoint 标识而非请求参数传递。主账号可直接调用；RAM 子账号需 `AliyunBailianDataFullAccess` 并加入目标业务空间。API Key 建议环境变量存放、按应用拆分、定期轮转。

## 常见坑与排查建议

- **判定成功看 `success` 字段**，不要只看 HTTP 状态码；报障时提供 `request_id`。响应中 `data.nodes[]` 为排序结果，`nodes[].metadata` 含 `doc_id`、`doc_name`、`hier_title`、`page_number`、`pipeline_id`；以 `_` 开头的打分字段（`_score`、`_rc_v_score` 等）版本间可能变化，**不要写进业务逻辑**。
- **分页参数命名不统一**：知识库/文档列表为 GET + `page_number`/`page_size`（query string）；切片列表为 POST + `pageNum`/`pageSize`；文件详情列表为 POST + `pageNumber`/`pageSize`。放错位置会被忽略并按默认值返回。
- **`search_filters` 文档自相矛盾**：语法示例中的 `doc_id`、`gte/lte/like`、`_operator: OR` 嵌套仅适用于结构化/表格型知识库，文档类知识库以 `tags`/`meta` 为准，使用前小流量验证。
- **Wiki 配置字段名映射**：请求体用 camelCase（`wikiAutoUpdate`、`synthesisModelId`），校验失败 message 回显 snake_case（`wiki_auto_update`）。开启 Wiki 要求旗舰版且知识场景为 `basic_document_qa`。
- **未发布不可调用**：应用与检索/问答服务都必须发布后才能被 API 调用。
- **召回质量排查顺序**：先验证 ParseX 解析产物 → 再看切片策略与 Metadata → 最后调检索参数与阈值。文档解析通常耗时 1~6 分钟，导入后需轮询任务状态。
- **效果优化顺序**：提示词 → 补充知识 → 调整切分策略；上线前组织业务人员做人工评测。

## 关联主题页

- [rag api](../api/rag-api.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [agent context](../guides/agent-context.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [vector and sort](../api/vector-and-sort.md)
- [frameworks](../api/frameworks.md)
- [application use cases](../guides/application-use-cases.md)


