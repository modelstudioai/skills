# RAG 与知识检索增强

RAG（Retrieval-Augmented Generation，检索增强生成）是百炼平台为模型推理补充私域知识的核心能力：先将文档解析、切分并向量化存入知识库，在用户提问时语义召回相关切片并注入上下文，由大模型基于召回内容生成回答。在百炼的 Agent 服务分层中，它属于「上下文」层的 Knowledge 模块（文档中已标注为「原 RAG」），与 Memory、Connector、ParseX 并列，按需挂载、独立计费。

## 核心链路

```
文档上传 → ParseX/内置解析 → 文本切分 → Embedding 向量化 → 向量存储
                                                              ↓
用户 query → 多知识库并行检索 → Rerank 精排 → topN 切片 → 注入 Prompt → LLM 生成
```

- **多知识库并行检索**：按各知识库的用户配置独立检索，再根据得分统一选取 topN 结果。
- **适用场景**：问答系统、对话系统、文本摘要、知识图谱构建与推理、客户服务、智能搜索与推荐。

## 在百炼平台的使用场景

### 1. Agent 应用挂载知识库（零代码）

在控制台创建智能体应用后挂载知识库，平台在推理时自动注入召回内容。**新旧版路径不同，不要混用**：

| 应用版本 | 挂载路径 |
|---|---|
| 新版智能体（Agent 2.0） | 创建知识库 → 创建并发布**知识检索服务** → 应用内关联检索服务 |
| 旧版智能体 | 数据连接上传文件 → 创建标准版知识库 → 应用内直接添加知识库并设为「必定调用」 |

Managed Agent / Flow Agent 均可挂载；工作流应用中「知识库」节点按实际执行路径计费。

### 2. Knowledge API（原 RAG API）编程接入

通过 DashScope 网关的 HTTP REST 接口管理全生命周期，Base URL 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权用 `Authorization: Bearer <API-Key>`。

| 接口组 | 路径前缀 | 用途 |
|---|---|---|
| 知识库管理 | `/api/v1/indices/` | 建库、文档/切片 CRUD、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目、上传租约、文件注册 |
| 知识问答 | `/api/v2/apps/knowledge/` | SSE 流式问答 |
| Agent 管理 | `/api/v1/indices/rag/app/` | 检索/问答服务实例的创建与发布 |

关键接口：

- `POST /api/v1/indices/rag/index/create_v2`：一步建库 + 导入，返回 `pipelineId`（知识库 ID）与 `ingestionId`（任务 ID）。
- `POST /api/v1/indices/knowledge/search`：跨库联合语义检索，需传 `agent_id` + `query`/`images`。
- `POST /api/v2/apps/knowledge/chat`：知识问答，依次返回规划、工具调用、生成三阶段。

> **注意**：`search` 与 `chat` 都要求先在控制台（或 Agent 管理 API）创建并发布服务拿到 `agent_id`。Agent 生命周期为 `create`(draft/beta) → `update` → `deploy` → `delete`；`agent_config` 只能改 beta 草稿，已发布版本需重新 update + deploy。场景分 `chat` 与 `search`，配置字段不同。

> **注意**：Knowledge API 与阿里云 OpenAPI（`bailian/2023-12-29`）是两套独立体系，凭证与签名方式不同。后者采用 ROA 签名，提供 `AddCategory`、`ApplyFileUploadLease`、`AddFile`、`DeleteIndexDocument` 等接口，推荐用官方 SDK。

### 3. 框架集成

| 框架 | 组件 | 作用 |
|---|---|---|
| LlamaIndex (Python 3.9–3.12) | `DashScopeParse` | 云端文档智能解析 |
| | `DashScopeJsonNodeParser` | 解析结果切分 |
| | `DashScopeEmbedding` | 文本向量化 |
| | `DashScopeCloudIndex` / `DashScopeCloudRetriever` | 云端知识库构建与检索 |
| | `DashScopeRerank` | 召回结果重排 |
| Spring AI Alibaba (JDK 17+) | 知识库检索组件 | Java 侧接入百炼知识库 |

使用云端知识库组件需额外配置 `DASHSCOPE_WORKSPACE_ID`。

### 4. 本地自建 RAG

Python + Gradio + 通义千问 API 的轻量方案：生成模型可选 `qwen-max` / `qwen-plus` / `qwen3.5-flash`；Embedding 可调百炼 API，也可换本地 ModelScope 模型（如 `iic/nlp_gte_sentence-embedding_chinese-large`）；非结构化数据默认使用 LlamaIndex 切分策略，可自定义 `prompt_template`。

### 5. 渠道落地

网站悬浮助手、微信公众号、企业微信、钉钉机器人均遵循「创建并发布应用 → AppFlow 连接流接入渠道 → 挂载知识库补齐私域知识」的模式。钉钉场景可导入 AI 卡片模板展示引用文档来源。

## 关键参数与配置

### 建库参数（`create_v2`）

| 参数 | 说明 |
|---|---|
| `name` | 知识库名称 |
| `structureType` | `unstructured` / `structured` |
| `sinkType` | 向量存储类型（如 ADB-PG，便于多应用集中管理向量数据） |
| `sourceType` | 导入模式 |
| `embeddingModelName` | 嵌入模型 |
| `docIds` | 待导入文件 ID 列表 |

更新接口可修改名称、描述、**重排序阈值**及 Wiki 配置。

### 检索与生成参数

| 参数 | 说明 |
|---|---|
| 召回片段数（topN） | 多库检索后按得分截取的数量 |
| 相似度阈值 | 设为 `0` 时不做剔除 |
| 重排序阈值 | 知识库级配置，控制 Rerank 后的过滤强度 |
| 温度 / 最大回复长度 | 生成侧参数 |
| 携带上下文轮数 | 设为 `1` 表示不参考历史对话 |
| `stream` / `incremental_output` | 流式与增量输出；知识问答接口 `stream` 必须为 `true` |

### 向量与排序模型选型

| 类别 | 代表模型 | 要点 |
|---|---|---|
| 文本向量（同步） | `qwen3.7-text-embedding`、`text-embedding-v4/v3` | 支持自定义 `dimensions`（默认 1024）；v2/v1 固定 1536 维 |
| 文本向量（批处理） | `text-embedding-async-v2/v1` | 固定 1536 维；需 `X-DashScope-Async: enable`；结果仅保留 24 小时 |
| 多模态向量 | `qwen3-vl-embedding`、`multimodal-embedding-v1` | 图文视频统一语义空间 |
| Rerank | `qwen3-rerank`、`gte-rerank-v2`、`qwen3-vl-rerank` | 对召回候选二次精排 |

非对称检索任务建议区分 `parameters.text_type` 的 `query` 与 `document`；聚类等对称任务用默认值。

> **注意**：同一 Embedding 模型在不同地域规格不一致（如 text-embedding-v3 北京支持 64~1024 维，新加坡仅 1024/768/512），跨地域迁移前核对目标地域模型表。

## 数据导入流程

三步上传：

1. `applyFileUploadLease` → 获取 OSS 预签名 URL 和 `leaseId`
2. `PUT` 文件二进制到该 URL
3. `addFile` → 用 `leaseId` 注册到数据中心

也支持从已授权 OSS Bucket 批量导入（`addFilesFromAuthorizedOss`），需预先创建 `AliyunServiceRoleForBailian` 服务关联角色，Bucket 须同主账号、非归档存储类型。

## 限制与常见坑

- **切片长度** 10–6000 字符；新增切片要求目标文档状态为 `FINISH`；批量删除切片单次最多 10 个。
- **文档配额**：单业务空间上限 10 万文档，超出需提工单扩容。
- **文件格式**：pdf / doc / docx；PDF 后缀必须小写，否则报错 `140010`；上传接口 `MD5` 为必填。
- **

## 关联主题页

- [rag api](../api/rag-api.md)
- [agent context](../guides/agent-context.md)
- [application component api reference](../api/application-component-api-reference.md)
- [frameworks](../api/frameworks.md)
- [vector and sort](../api/vector-and-sort.md)
- [application use cases](../guides/application-use-cases.md)
- [use cases](../guides/use-cases.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [agent billing](../guides/agent-billing.md)
- [application support](../guides/application-support.md)


