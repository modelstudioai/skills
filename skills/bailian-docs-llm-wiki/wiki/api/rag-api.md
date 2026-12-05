# rag api

Knowledge API（原 RAG API）是百炼平台通过 DashScope 网关提供的 HTTP REST 接口，用于以编程方式管理知识库、导入文档、执行语义检索和调用知识问答服务。所有接口使用 API Key Bearer 鉴权，Base URL 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，其中 `{workspace_id}` 为业务空间 ID。该 API 与阿里云 OpenAPI（bailian 2023-12-29）是两套独立体系，鉴权方式和调用协议不同，详见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

## 接口分组与路径前缀

| 接口组 | 路径前缀 | 功能范围 |
|--------|----------|----------|
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD、文档管理、切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、文件上传、数据集配置 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识问答服务（SSE 流式） |
| Agent 管理 | `/api/v1/indices/rag/app/` | Agent 生命周期管理（创建、发布、删除等） |

## 认证

每个请求通过 `Authorization: Bearer <API-Key>` Header 携带凭证。API Key 在百炼控制台 [API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key) 获取。RAM 子账号需具备 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。建议使用环境变量存储 API Key，按应用拆分并定期轮转。详见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

```bash
curl "$BASE_URL/api/v1/indices/rag/index/list?page_number=1&page_size=10" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

## 核心功能

### 知识库管理

- **创建知识库并导入**：`POST /rag/index/create_v2`，一步完成创建和首次导入，返回 `data.pipelineId`（知识库 ID）和 `data.ingestionId`（任务 ID）。支持非结构化（document/image/multimedia）和结构化（table）两种类型。关键参数包括 `structureType`、`sinkType`（向量存储）、`sourceType`（导入模式）、`embeddingModelName`（嵌入模型）。
- **查询列表**：`GET /rag/index/list`，分页查询，支持按名称模糊过滤。
- **更新**：`POST /rag/index/update`，修改名称、描述、重排序阈值及 Wiki 配置。
- **删除**：`POST /rag/index/delete`，不可逆操作，连同文档和切片一并移除。
- **监控**：`POST /rag/index/monitor`，查询存储用量和 QPS 数据，时间戳为秒级 Unix 时间戳。

> **注意**：创建接口的文件 ID 参数名为 `docIds`，但校验失败时错误信息中显示为 `file_ids`；更新接口的知识库 ID 参数名为 `id`，而删除接口为 `index_id`，各接口命名不一致，请严格按文档传参。

### 文档与切片管理

- **文档列表**：`GET /rag/index/files`（snake_case 参数）
- **文件详情**：`POST /rag/list/index/file/details`（camelCase 参数，如 `pageNumber`、`pageSize`）
- **删除文档**：`POST /rag/index/delete_file`（snake_case：`index_id`、`doc_ids`）
- **新增切片**：`POST /rag/index/chunk/create`，支持 document/table/image 类型知识库，不支持 multimedia
- **查询切片**：`POST /rag/index/chunklist`
- **更新切片**：`POST /rag/index/chunk/update`，内容长度 10–6000 字符
- **删除切片**：`POST /rag/index/chunk/delete`，单次最多 10 个

> **注意**：[查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) 使用 camelCase 命名（`indexId`、`pageNumber`），而 [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) 使用 snake_case（`index_id`、`doc_ids`）。混用会导致参数校验失败。

### 数据导入

文件上传采用三步流程：

1. **申请租约**：`POST /connector/dash/applyFileUploadLease` → 获取 OSS 预签名 URL 和 `leaseId`
2. **PUT 上传到 OSS**：使用返回的 URL 和 Headers 上传文件二进制内容
3. **注册文件**：`POST /connector/dash/addFile` → 将文件注册到数据中心

其他数据导入接口包括：类目 CRUD（`listCategory`/`addCategory`/`deleteCategory`）、文件查询与删除、批量标签更新、ACL 管理、OSS 批量导入（`addFilesFromAuthorizedOss`，需 SLR 授权）、数据集管理。

> **注意**：`applyFileUploadLease` 和 `addFile` 的类目参数名为 `category`（不是 `categoryId`），而 `listFile` 和 `addFilesFromAuthorizedOss` 使用 `categoryId`。`sizeBytes` 必须以字符串格式传入。`maxResult` 为单数形式，传 `maxResults` 会被静默忽略。

### 同步任务

- **提交导入任务**：`POST /rag/index/job/create`，向已有知识库追加文档。支持 `chunkMode`（h1–h5/length/page/regex）自定义切片策略。不传 `sourceType` 时默认导入全部文件。
- **查询任务状态**：`GET /rag/index_job/status`，`index_id` 和 `job_id` 必须同时传入。

### 知识检索与问答

这两个接口需要先通过 Agent 管理 API 或控制台创建并发布服务实例，获取 `agent_id`。

- **知识检索**：`POST /api/v1/indices/knowledge/search`，跨多知识库联合语义检索，返回按相关性排序的切片。传入 `agent_id` + `query`（文本）或 `images`（图片 URL），可选 `kb_search_configs` 指定过滤条件。
- **知识问答**：`POST /api/v2/apps/knowledge/chat`，SSE 流式输出，依次返回规划、工具调用、生成三阶段。`stream` 必须为 `true`。平台不保存对话状态，每次请求需传入完整 `messages` 历史。

详见 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

### Agent 管理

Agent 是检索/问答服务的运行主体，承载模型配置和检索策略。生命周期：`create`（draft/beta）→ `update`（编辑草稿）→ `deploy`（发布，版本号自增）→ `delete`（软删除，幂等）。

所有端点为 POST + JSON，路径前缀 `/api/v1/indices/rag/app/`。`agent_scene` 分为 `chat`（问答）和 `search`（检索），`agent_config` 结构因场景而异。已发布版本仅能修改描述，配置变更须先更新 beta 草稿再重新发布。

## 关键参数速查

| 参数 | 说明 |
|------|------|
| `embeddingModelName` | 向量嵌入模型，如 `text-embedding-v4` |
| `rerankModelName` | 重排序模型，如 `qwen3-rerank` |
| `rerankMinScore` | 重排序最低分数阈值 [0, 1] |
| `sinkType` | 向量存储：`DEFAULT`/`BUILT_IN`（内置）或 `ADB`（AnalyticDB） |
| `structureType` | `unstructured` 或 `structured` |
| `knowledgeType` | `document`/`table`/`image`/`multimedia` |
| `chunkMode` | 切片模式：`h1`–`h5`/`length`/`page`/`regex` |
| `chunkSize` | 切片大小 1–6000 字符 |
| `agent_policy` | Agent 策略：`turbo`（极速）或 `agentic`（智能体） |

## 限流规则

知识库管理和数据导入接口按 QPS 限流，超限返回 HTTP 429。主要限制：

| 接口类别 | QPS 上限 |
|----------|----------|
| 检索 `/rag/index/retrieve` | 2,000 |
| 创建/更新/删除知识库 | 10 |
| 查询任务状态 | 20 |
| 监控数据 | 1 |
| 数据导入类接口 | 10 |

知识检索与问答接口按实例绑定的知识库并发能力限流：标准版 1 QPS（每 10 秒最多 10 次），旗舰版按 RCU 配置（1 RCU = 50 QPS）。绑定多个知识库时取最低并发。详见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

## 错误处理

统一错误响应结构包含 `error.code`、`error.message`、`request_id`。常见业务错误码：

| code | HTTP | 含义 |
|------|------|------|
| `INVALID_PARAMETER` | 400 | 参数缺失或格式错误 |
| `UNAUTHORIZED` | 401 | API Key 无效 |
| `KB_NOT_FOUND` | 404 | 知识库不存在 |
| `KB_NAME_CONFLICT` | 409 | 名称重复 |
| `RATE_LIMITED` | 429 | 接口限流 |
| `RETRIEVAL_TIMEOUT` | 504 | 检索超时 |

建议对 429/500/503 实施指数退避重试。排查问题时提供 `request_id`。

## 注意事项

1. **参数命名不一致**：不同接口混用 snake_case 和 camelCase，且同一概念在不同接口中参数名不同（如知识库 ID 可能是 `id`、`index_id`、`indexId`、`pipelineId`）。务必按各接口文档严格传参。
2. **删除操作不可逆**：知识库删除会连带移除所有文档和切片；数据中心的 `deleteFile` 仅删除源文件，不影响已导入知识库的索引，需另行调用删除文档接口。
3. **Wiki 功能限制**：开启 Wiki 要求旗舰版知识库且场景为 `basic_document_qa`，配置字段使用 camelCase 但错误信息中为 snake_case。
4. **知识问答仅支持流式**：`stream` 必须为 `true`，否则请求失败。
5. **Agent 未发布不可调用**：检索和问答接口要求 Agent 已发布，否则返回错误。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)
- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)
- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)
- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-create)
- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agents)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-overview)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-update)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-delete)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-list)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-copy)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-get)



