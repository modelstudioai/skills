# rag api

Knowledge API（原 RAG API）是百炼平台通过 DashScope 网关提供的 HTTP REST 接口，用于以编程方式管理知识库、导入文档、执行语义检索和调用知识问答服务。所有接口使用 API Key Bearer 鉴权，Base URL 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，其中 `{workspace_id}` 为业务空间 ID。该 API 与阿里云 OpenAPI（bailian 2023-12-29）是两套独立体系，鉴权凭证和调用方式不同，详见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

## 接口分组与路径前缀

| 接口组 | 路径前缀 | 功能范围 |
|--------|----------|----------|
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD、文档管理、切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、文件上传、数据集配置 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识问答服务（SSE 流式） |
| Agent 管理 | `/api/v1/indices/rag/app/` | Agent 创建、配置、发布、删除 |

## 认证

每个请求携带 `Authorization: Bearer <API-Key>` Header。API Key 在[百炼控制台 API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key)获取。RAM 子账号需先获取 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。建议使用环境变量存储 API Key，按应用拆分并定期轮转。详见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

## 核心功能

### 知识库生命周期

- **创建知识库并导入**：`POST /api/v1/indices/rag/index/create_v2`，一步完成创建和文件导入，返回 `data.pipelineId`（知识库 ID）和 `data.ingestionId`（任务 ID）。关键参数包括 `name`、`structureType`（`unstructured`/`structured`）、`sinkType`（向量存储类型）、`sourceType`（导入模式）、`embeddingModelName`（嵌入模型）。
- **查询列表**：`GET /api/v1/indices/rag/index/list`，支持分页和名称模糊过滤。
- **更新**：`POST /api/v1/indices/rag/index/update`，可修改名称、描述、重排序阈值及 Wiki 配置。
- **删除**：`POST /api/v1/indices/rag/index/delete`，不可逆操作，会移除所有文档和切片。

> **注意**：创建接口的文件 ID 参数名为 `docIds`，但校验失败时错误信息中显示为 `file_ids`；更新接口的知识库 ID 参数名为 `id`，而删除接口使用 `index_id`，各接口命名不一致，请严格按文档传参。

### 文档与切片管理

- **文档**：查询列表（`GET .../files`）、查询详情（`POST .../list/index/file/details`）、删除（`POST .../delete_file`）。
- **切片**：新增（`POST .../chunk/create`）、查询（`POST .../chunklist`）、更新（`POST .../chunk/update`）、批量删除（`POST .../chunk/delete`，单次最多 10 个）。

切片内容长度限制为 10–6000 字符。新增切片要求目标文档状态为 `FINISH`。

### 数据导入流程

文件上传分三步：
1. **申请租约**：`POST /api/v1/connector/dash/applyFileUploadLease` → 获取 OSS 预签名 URL 和 `leaseId`
2. **PUT 上传到 OSS**：使用返回的 URL 上传文件二进制内容
3. **注册文件**：`POST /api/v1/connector/dash/addFile` → 用 `leaseId` 注册到数据中心

也支持从已授权 OSS Bucket 批量导入（`addFilesFromAuthorizedOss`），需预先创建 `AliyunServiceRoleForBailian` 服务关联角色。详见 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)。

> **注意**：`applyFileUploadLease` 和 `addFile` 的类目参数名为 `category`（非 `categoryId`），而 `listFile` 等接口使用 `categoryId`；`sizeBytes` 必须以字符串格式传入。

### 知识检索与问答

- **知识检索**：`POST /api/v1/indices/knowledge/search`，跨多个知识库联合语义检索，需传入 `agent_id`（已发布的检索服务实例）和 `query`/`images`。
- **知识问答**：`POST /api/v2/apps/knowledge/chat`，SSE [流式输出](../concepts/streaming-output.md)，依次返回规划、工具调用、生成三阶段。`stream` 必须为 `true`，平台不保存对话状态，每次需传完整 `messages` 历史。

两个接口均需先在控制台创建并发布对应服务获取 `agent_id`，也可通过 Agent 管理 API 编程完成。

### Agent 管理

Agent 是检索/问答服务的运行主体，生命周期为：`create`（draft/beta）→ `update`（编辑草稿）→ `deploy`（发布，版本号自增）→ `delete`（软删除，幂等）。`agent_config` 仅允许修改 beta 草稿版本；已发布版本只能改描述，需重新 update + deploy 才能更新配置。场景分为 `chat`（问答）和 `search`（检索），配置字段因场景而异。

## 限流规则

| 类别 | 限流方式 |
|------|----------|
| 知识库管理接口 | 按 QPS 限流，检索接口 2000 QPS，其余多为 10 QPS |
| 数据导入接口 | 按 QPS 限流，通常 10 QPS |
| 知识检索/问答 | 按绑定知识库并发能力限流：标准版约 1 QPS（每 10 秒 10 次），旗舰版按 RCU（1 RCU = 50 QPS） |

超限返回 HTTP 429，建议退避重试。完整规则见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

## 错误处理

统一错误结构包含 `error.code`、`error.message`、`request_id`。常见业务错误码：`INVALID_PARAMETER`(400)、`UNAUTHORIZED`(401)、`KB_NOT_FOUND`(404)、`RATE_LIMITED`(429)、`RETRIEVAL_TIMEOUT`(504)。Wiki 相关错误码可能带服务名前缀（如 `Index.WikiConfigInvalid`），且请求字段用 camelCase 而错误消息中用 snake_case。

## 关键注意事项

- 各接口参数命名风格不统一（snake_case 与 camelCase 混用），务必逐接口核对。
- 删除知识库、删除文档、删除切片均为不可逆操作。
- 数据导入的 `deleteFile` 仅删除数据中心的文件，不会删除已导入知识库的文档索引，需另行调用删除文档接口。
- 监控接口的时间戳为**秒级** Unix 时间戳（非毫秒），查询跨度不超过 30 天。
- 知识问答当前仅支持流式响应，`stream=false` 会导致请求失败。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)
- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)
- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)
- [同步任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-sync-jobs)
- [提交导入任务](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-submit-sync-job.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job)
- [查询任务状态](../../raw/application-api-reference/rag-api/rag-api-sync-jobs/rag-api-get-sync-job-status.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-sync-job-status)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)
- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)
- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agents)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-overview)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-create)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-update)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-delete)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-list)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-get)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-copy)



