# rag api

RAG API 是阿里云百炼平台提供的知识增强型服务接口，支持知识库全生命周期管理、数据导入、语义检索与智能问答。所有接口通过统一的业务空间 Endpoint 提供服务，采用 API Key 鉴权，遵循 RESTful 设计规范。核心能力分为三类：知识库管理（`/api/v1/indices/rag/`）、数据导入（`/api/v1/connector/dash/`）和运行时问答/检索（`/api/v2/apps/knowledge/` 与 `/api/v1/indices/knowledge/`）。

## 支持的模型/功能

- **知识库类型**：支持 `document`（文档搜索）、`table`（数据查询）、`image`（图片问答）、`multimedia`（音视频搜索）四类知识场景，对应不同 `knowledgeType` 与 `knowledgeScene` 组合 [原文标题](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。
- **嵌入与重排模型**：可指定 `embeddingModelName`（如 `text-embedding-v4`、`qwen3.7-text-embedding`）和 `rerankModelName`（如 `qwen3-rerank`），部分知识库还支持多模态嵌入模型 `multimodalEmbeddingModelName` [原文标题](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。
- **Wiki 功能**：旗舰版知识库支持 Wiki 自动构建与检索，需通过 `wikiEnabled`、`wikiConfig.extraction.synthesisModelId` 等参数配置，且仅限 `basic_document_qa` 场景 [原文标题](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md)。
- **Agent 封装能力**：通过 Agent 管理 API 可创建、配置并发布知识检索（`search`）或知识问答（`chat`）服务，将策略（如多库权重、混排模型、安全策略）封装为可调用的 `agent_id` [原文标题](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

> **注意**：文档 6 中提到 `visual_document_qa` 场景已“控制台不再提供该入口”，但未明确是否完全废弃；而文档 7 的 Wiki 配置说明中提及 `synthesisModelId` 可选值包含 `qwen3.8-flash` 等新模型，该列表与文档 6 中的 `embeddingModelName` 示例模型（如 `text-embedding-v4`）属于不同模型族，不可混用。

## 关键参数

- **通用认证**：所有请求必须携带 `Authorization: Bearer <API-Key>` 头，`API-Key` 在[控制台 API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key)获取 [原文标题](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。
- **Endpoint 构造**：Base URL 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，其中 `{workspace_id}` 是业务空间 ID，在[业务空间管理页面](https://bailian.console.aliyun.com/?tab=globalset#/efm/business_management)查看 [原文标题](../../raw/application-api-reference/rag-api/rag-api-overview.md)。
- **知识库标识**：多数接口使用 `index_id` 或 `pipelineId` 标识知识库，但命名不一致——`delete_file` 接口强制要求 `index_id`（snake_case），而 `list-chunks` 和 `add-chunk` 要求 `indexId`（camelCase）；`update-index` 接口则明确要求参数名为 `id` [原文标题](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)。
- **文件/切片标识**：`docIds`（非 `file_ids` 或 `fileIds`）用于创建知识库和提交导入任务；`chunkId` 从 `listChunks` 响应的 `node.metadata._id` 字段提取 [原文标题](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。
- **Agent 调用参数**：运行时接口（`/knowledge/search` 和 `/knowledge/chat`）均需传入 `agent_id`，该 ID 由 Agent 管理 API 创建并发布后获得，而非直接来自知识库 ID [原文标题](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

## 使用方式

1. **准备凭证**：获取 `API-Key` 和 `workspace_id`，构造 Base URL。
2. **管理知识库**：
   - 创建：调用 `POST /api/v1/indices/rag/index/create_v2`，传入 `name`、`structureType`、`sinkType`、`sourceType` 等 [原文标题](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。
   - 查询列表：`GET /api/v1/indices/rag/index/list`（支持分页与名称模糊过滤）。
   - 更新/删除：`POST /api/v1/indices/rag/index/update` 或 `POST /api/v1/indices/rag/index/delete`。
3. **导入数据**：
   - 文件上传：先 `POST /api/v1/connector/dash/applyFileUploadLease` 获取租约，再 PUT 到 OSS，最后 `POST /api/v1/connector/dash/addFile` 注册（注意 `category` 参数名非 `categoryId`）[原文标题](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)。
   - 批量导入：`POST /api/v1/connector/dash/addFilesFromAuthorizedOss`（需提前授权 SLR 角色）。
4. **配置与发布 Agent**：
   - 创建：`POST /api/v1/indices/rag/app/create`，指定 `agent_scene`（`chat` 或 `search`）和 `agent_config`。
   - 发布：`POST /api/v1/indices/rag/app/deploy`，使 beta 版本变为可调用的 `deployed` 状态。
5. **运行时调用**：
   - 检索：`POST /api/v1/indices/knowledge/search`，传 `agent_id` 和 `query`/`images`。
   - 问答：`POST /api/v2/apps/knowledge/chat`，`stream` 必须为 `true`，`input.messages` 传完整对话历史 [原文标题](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

## 限制和注意事项

- **限流规则**：知识库管理接口按 QPS 限流（如 `retrieve` 接口上限 2000 QPS），而知识检索/问答接口按“每 10 秒请求数”限流（默认 10 次）[原文标题](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。超限返回 HTTP `429`，错误码 `RATE_LIMITED` 或 `THROTTLING.pipelineQPSLimit`。
- **参数命名陷阱**：
  - `delete_document` 接口必须用 `index_id` 和 `doc_ids`（snake_case），传 `IndexId` 会报错；
  - `list-file-details` 接口使用 `indexId`、`pageNumber`（camelCase），与其他接口不一致；
  - `addFile` 接口的类目字段是 `category`，而 `listFile` 是 `categoryId`。
- **不可逆操作警告**：删除知识库（`/index/delete`）、删除文档（`/index/delete_file`）、删除切片（`/chunk/delete`）均为**永久删除，无法恢复**，调用前务必确认。
- **Agent 生命周期约束**：`agent_config` 仅允许修改 `beta` 草稿版本；已发布版本只能修改描述，如需更新配置，必须先 `update` 草稿再 `deploy` 新版本 [原文标题](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。
- **时间戳格式**：`get-index-monitor` 接口的 `startTimestamp`/`endTimestamp` 必须为**秒级 Unix 时间戳**（字符串或整数均可），非毫秒，否则导致解析失败。

## 来源文档

- [概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)
- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)
- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md)
- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)
- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md)
- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md)
- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)
- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md)


