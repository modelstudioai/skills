# rag api

Knowledge API（原 RAG API）是百炼平台通过 DashScope 网关提供的 HTTP REST 接口集合，用于以编程方式管理知识库、导入与切片文档、执行语义检索、调用知识问答以及管理 Knowledge Agent。所有接口使用 API Key 鉴权，业务空间由 Endpoint 中的 `{workspace_id}` 标识，与使用 AccessKey 签名的阿里云 OpenAPI（bailian 2023-12-29）是两套独立体系。接口目录见 [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md)。

## 功能与接口分组

| 接口组 | 路径前缀 | 覆盖能力 |
| --- | --- | --- |
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD 与监控、文档管理、切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、上传租约与文件注册、标签、数据集、OSS 批量导入 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识检索（`/knowledge/search`）、SSE 流式知识问答（`/knowledge/chat`） |

主要能力点：

- **知识库**：创建知识库并导入（`create_v2`）、列表、更新描述、删除、存储用量与 QPS 监控。
- **文档 / 切片**：文档列表与详情（含切片数量、解析状态）、删除文档；切片新增、分页查询、更新、批量删除（单次最多 10 个）。
- **同步任务**：向已有知识库追加导入（`job/create`）、查询任务状态（`index_job/status`）。
- **数据导入**：申请上传租约 → OSS 上传 → 注册文件的三步流程；或从已授权 OSS Bucket 批量导入。
- **检索与问答**：跨多个知识库联合语义检索；基于知识库的流式问答。
- **Wiki**：旗舰版知识库可开启 Wiki 生成、Wiki 页面管理与版本回滚，涉及生成模型（`synthesisModelId`）、抽取粒度（`extractionGranularity`）等配置。
- **Agent 管理**：Knowledge Agent 的创建（draft）、更新、发布、复制、查询、软删除全生命周期。

完整接口清单与协议约定见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

## 服务地址与协议

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
```

- `{workspace_id}` 形如 `llm-xxxxxxxxxxxx`，在控制台「业务空间管理」查看或创建。
- 仅支持 **HTTPS**；请求体与响应体为 **JSON / UTF-8**。
- 绝大多数接口为 `POST`；查询知识库列表、查询文档列表、查询导入任务状态为 `GET`，参数走 query string。
- 通用请求头：`Authorization: Bearer <API-Key>`、`Content-Type: application/json`。

检索接口完整地址示例：

```text
https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve
```

## 认证与权限

在百炼控制台「API Key」页面创建或复制 API Key，每个请求通过 Header 携带：

```bash
curl "$BASE_URL/api/v1/indices/rag/index/list?page_number=1&page_size=10" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

- 主账号可直接调用全部接口；RAM 子账号需具备 `AliyunBailianDataFullAccess` 并加入目标业务空间。
- API Key 为账号级凭证：使用环境变量存储、按应用拆分、定期轮转，禁止提交到代码仓库。

详见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

## 关键参数

### 分页参数（各接口不统一，务必区分）

| 接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
| --- | --- | --- | --- | --- |
| 查询知识库列表 | GET | `page_number`（从 1 起） | `page_size` | Query String |
| 查询文档列表 | GET | `page_number`（从 1 起） | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum`（从 1 起） | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber`（从 1 起） | `pageSize` | Request Body |

> **注意**：知识库列表的分页参数必须放在 query string，且是 `page_number` 而非 `page_num`；放入请求体会被服务端忽略并按默认值返回。切片/文件详情列表则相反，使用 camelCase 且放在 Body 中。

### 检索与 Wiki 相关参数

- `search_filters`：支持 `_operator` 与嵌套 `_conditions`，可对同一字段表达多个 OR 条件。
- `top_k`：检索返回条数；出现 `RETRIEVAL_TIMEOUT`（504）时建议降低 `top_k` 或改用更小的重排模型。
- Wiki 配置请求字段为 camelCase（`wikiAutoUpdate`、`synthesisModelId`、`extractionGranularity`），且必须包含 `extraction` 组。
- Wiki 页面写入使用乐观锁：`version` / `current_version` 必须与页面当前版本一致，`slug` 与 `wiki_page_id` 需匹配。

> **注意**：Wiki 配置校验失败时，`message` 中返回的字段名是 snake_case（如 `wiki_auto_update`、`synthesis_model_id`），与请求体的 camelCase 不一致，排错时需自行映射。

## 使用方式

典型接入顺序：

1. 获取 API Key，确认 `workspace_id`，拼出 Base URL。
2. 数据准备：`applyFileUploadLease` → 用返回的 OSS 预签名 URL 上传 → `addFile` 注册；或 `addFilesFromAuthorizedOss` 批量导入。
3. 建库导入：`create_v2` 一步创建知识库并导入；后续追加用 `job/create`，通过 `index_job/status` 轮询任务状态。
4. 检索/问答：调用 `/api/v1/indices/rag/index/retrieve` 做检索，或 `/api/v2/apps/knowledge/knowledge/chat` 做 SSE 流式问答。
5. 可选：切片增删改精修内容；旗舰版开启 Wiki 生成与页面管理；通过 Agent 接口封装为服务实例。

Java 场景可用 Spring AI Alibaba 的 `RestClient` / `WebClient` 直连该地址，或使用 SAA DashScope SDK 的独立 Pipeline Retrieve 路径。

## 限流

知识库管理与数据导入接口按 QPS 限流，检索与问答按实例绑定知识库的并发能力限流，超限统一返回 HTTP `429`。

| 接口 | 端点 | QPS 上限 |
| --- | --- | --- |
| 检索 | `/rag/index/retrieve` | 2,000 |
| 查询任务状态 | `/rag/index_job/status` | 20 |
| 查询文档列表 | `/rag/index/files` | 15 |
| 创建知识库并导入 / 提交导入任务 / 知识库 CRUD / 切片更新删除 | 各端点 | 10 |
| 获取监控数据 | `/rag/index/monitor` | 1 |
| 数据导入（文件类） | `/describeFile`、`/addFile` 等 | 10 |
| 数据导入（类目、文件列表、标签、数据集查询） | `/listCategory` 等 | 5 |
| 新增数据集 | `/addConnector` | 2 |

知识检索与问答（`/knowledge/search`、`/knowledge/chat`）按实例绑定知识库中**最低**并发能力限流：

| 知识库规格 | 并发能力 |
| --- | --- |
| 标准版 | 1 QPS（表现为每 10 秒最多 10 次请求） |
| 旗舰版 | 1 RCU = 50 QPS，按配置 RCU 计算 |

例如同时绑定标准版与旗舰版时，按标准版限流；绑定 1 RCU 与 2 RCU 旗舰版时按 50 QPS 限流。完整表格见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

> **注意**：`/rag/index/retrieve` 的 2,000 QPS 是网关侧接口限流，而 `/knowledge/search`、`/knowledge/chat` 受实例绑定知识库的并发能力约束，两者不可混用估算容量。混合绑定标准版知识库会把整体并发拉低到 1 QPS 级别。

## 错误处理与重试

HTTP 状态码语义：400 参数错误、401 鉴权失败、403 无权限、404 资源不存在、409 冲突（多为重名或版本冲突）、413 请求体过大、429 限流、5xx 服务端异常。

重试策略：

| 错误类型 | 是否重试 | 间隔 |
| --- | --- | --- |
| 4xx（限流除外） | 否 | — |
| 429 | 是 | 遵循 `Retry-After`，或 1s/2s/4s 指数退避 |
| 5xx | 是 | 1s/2s/4s，最多 3 次 |
| 504 超时 | 是 | 直接重试，最多 2 次 |

常见业务错误码：`INVALID_PARAMETER`、`UNAUTHORIZED`、`KB_NOT_FOUND`、`KB_NAME_CONFLICT`、`RATE_LIMITED`、`EMBEDDING_FAILED`、`RETRIEVAL_TIMEOUT`。Wiki 相关错误码带 `Index.` 前缀，重点关注：

- `Index.WikiEditionNotSupported`：开启 Wiki 要求知识库为旗舰版。
- `Index.WikiSceneNotSupported`：知识场景必须为 `basic_document_qa`。
- `Index.WikiGenerationInProgress`（409）：生成中禁止编辑、删除、回滚页面。
- `Index.WikiPageVersionConflict`（409）：重新读取最新版本后再提交。
- `Index.WikiOperationTimeout` / `WikiPageWriteTimeout`（408）、`WikiPageSyncUnconfirmed`（502）：结果未确认，**先刷新状态再决定是否重试**，避免重复写入；`WikiPageSyncFailed`（502）已回滚，可直接重试。

> **注意**：错误响应结构在不同文档中不一致。[Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) 给出的是扁平结构（`code`、`status_code`、`message`、`request_id`），而 [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) 给出的是嵌套 `error` 对象（`error.code`、`error.param`）。错误码命名也混用 `INVALID_PARAMETER`、`Index.InvalidParameter`、`Throttling`、`THROTTLING.pipelineQPSLimit` 多种风格。客户端解析时应同时兼容两种结构与多种命名，不要硬编码单一字段路径。

## 限制与注意事项

- 删除知识库为永久操作，会连带删除其所有文档与切片；删除文档会连带删除关联切片。
- 批量删除切片单次最多 10 个。
- Wiki 能力仅旗舰版知识库支持，且知识场景需为 `basic_document_qa`；标准版降配同时开启 Wiki 会报错。
- 监控接口仅 1 QPS，建议客户端缓存结果；批量操作需控制并发，避免瞬时突发触发 429。
- 每个响应都带 `request_id`，联系技术支持时务必附上。
- 现有业务系统若已使用阿里云 SDK/AccessKey 体系，应走 OpenAPI（`CreateIndex`、`ListIndices`、`SubmitIndexJob`），不要与本文的 DashScope API Key 鉴权混淆。
- 限额不足可通过工单申请提升配额。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)


