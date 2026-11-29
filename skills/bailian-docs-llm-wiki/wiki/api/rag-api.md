# rag api

RAG API 是百炼平台提供的知识库全生命周期管理与检索问答服务接口，涵盖知识库创建/更新/删除、文档与切片管理、数据导入、Agent 管理及运行时检索与问答能力。所有接口统一通过 DashScope 网关提供 HTTPS 服务，采用 API Key 鉴权，请求与响应均为 UTF-8 编码的 JSON 格式。

## 支持的模型/功能

RAG API 提供三类核心能力：

- **知识库管理**：支持 `unstructured`（文档搜索）、`structured`（数据查询）、`image`（图片问答）、`multimedia`（音视频搜索）四类知识库；嵌入模型支持 `text-embedding-v3`、`text-embedding-v4`、`qwen3.7-text-embedding` 等；重排序模型支持 `qwen3-rerank` 等 [原文标题](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。
- **知识检索与问答**：通过 `/api/v1/indices/knowledge/search` 实现跨知识库联合语义检索；通过 `/api/v2/apps/knowledge/chat` 提供 SSE 流式问答，支持多模态输入、会话文件临时上传与引用标注等高级功能 [原文标题](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。
- **Agent 全生命周期管理**：支持创建、更新、发布、复制、删除 Agent，并可按 `chat` 或 `search` 场景精细化配置策略（如 `turbo`/`agentic` 模式、防泄漏、知识库路由、混排模型等），所有配置均通过 `agent_config` 结构化定义 [原文标题](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

> **注意**：文档 4 中明确 `knowledgeType` 与 `knowledgeScene` 必须同时提供或同时省略，且 `lite_document_qa` 场景仅支持 `sinkType=BUILT_IN`；但文档 42 的 `agent_config` 结构说明中未对 `lite_document_qa` 做约束，实际调用应以创建知识库接口的校验逻辑为准。

## 关键参数

- **认证参数**：所有请求必须携带 `Authorization: Bearer <API-Key>` 头，API Key 在控制台 [API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key) 获取；业务空间 ID（`{workspace_id}`）用于构造 Base URL，格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。
- **知识库标识**：创建返回 `data.pipelineId`，该 ID 在多数接口中作为 `pipelineId`、`indexId` 或 `index_id` 使用；需特别注意命名差异——`delete_index` 接口要求 `index_id`，而 `update_index` 要求 `id`，`list_chunks` 要求 `indexId` [原文标题](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)。
- **Agent 标识**：运行时检索/问答必须传 `agent_id`，该 ID 由 Agent 管理 API（如 `/app/create` 或 `/app/list`）生成并发布后获得；`agent_version` 默认为 `beta`，已发布版本号为数字（如 `1`），仅 `beta` 版本允许修改 `agent_config`。
- **过滤与分页**：查询类接口广泛使用 `page_number`/`page_size`（如 `/rag/index/list`）或 `pageNum`/`pageSize`（如 `/rag/index/chunklist`）；文档/切片过滤常依赖 `index_id` + `doc_ids` 或 `indexId` + `docId`，命名不一致需严格对照各接口文档。

## 使用方式

1. **准备凭证**：获取 API Key 和业务空间 ID，构造 Base URL。
2. **构建知识库**：调用 `/api/v1/indices/rag/index/create_v2` 一步创建并导入，或先创建再通过 `/api/v1/indices/rag/index/job/create` 追加导入。
3. **配置检索/问答能力**：
   - 创建 Agent：调用 `/api/v1/indices/rag/app/create`，指定 `agent_scene=chat` 或 `search` 及 `agent_config`；
   - 发布 Agent：调用 `/api/v1/indices/rag/app/deploy` 获取可用 `agent_id`。
4. **运行时调用**：
   - 检索：`POST /api/v1/indices/knowledge/search`，传 `agent_id` 与 `query`/`images`；
   - 问答：`POST /api/v2/apps/knowledge/chat`，`stream=true`，`input.messages` 传完整对话历史。
5. **监控与维护**：通过 `/api/v1/indices/rag/index/monitor` 查看用量，`/api/v1/indices/rag/index/files` 查询文档状态，`/api/v1/indices/rag/index/chunklist` 检查切片。

## 限制和注意事项

- **限流规则**：知识库管理接口按 QPS 限流（如 `/rag/index/retrieve` 为 2000 QPS），检索/问答接口按每 10 秒请求数限流（默认 10 次）；超限返回 HTTP `429` 及错误码 `RATE_LIMITED` 或 `THROTTLING.pipelineQPSLimit` [原文标题](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。
- **参数命名不一致**：`delete_document` 接口要求 `index_id` 和 `doc_ids`（snake_case），而 `list_file_details` 要求 `indexId` 和 `pageNumber`（camelCase），传错将返回 `Index.InvalidParameter`；`addFile` 接口参数名为 `category`（非 `categoryId`），需严格区分 [原文标题](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)。
- **不可逆操作**：删除知识库（`/rag/index/delete`）、删除文档（`/rag/index/delete_file`）、删除切片（`/rag/index/chunk/delete`）均为永久删除，无回收站；删除类目（`/dash/deleteCategory`）会使文件变为未归类状态，关联关系不可恢复。
- **Wiki 与旗舰版强绑定**：开启 Wiki 功能要求知识库为 `enterprise` 版本且场景为 `basic_document_qa`；降配为标准版时若 Wiki 已开启，将触发 `WikiEditionNotSupported` 错误 [原文标题](../../raw/application-api-reference/rag-api/rag-api-errors.md)。

## 来源文档

- [概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md)
- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md)
- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md)
- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md)
- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md)
- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md)
- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)
- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md)


