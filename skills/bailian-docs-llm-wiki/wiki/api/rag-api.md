# rag api

Knowledge API（原 RAG API）是百炼平台通过 DashScope 网关提供的 HTTP REST 接口集合，用于以编程方式管理知识库、导入文档、管理切片、执行知识检索与流式知识问答，并管理 Knowledge Agent 实例。所有接口使用 API Key 鉴权，业务空间由 Endpoint 中的 `{workspace_id}` 标识。本页汇总接口分组、关键参数、调用方式、限流与错误处理，细节以各原始接口文档为准。

## 功能与接口分组

接口按路径前缀分为三组（见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)）：

| 接口组 | 路径前缀 | 覆盖能力 |
| --- | --- | --- |
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD 与监控、文档管理、切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、文件上传租约与注册、OSS 批量导入、标签、数据集 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识检索与 SSE 流式问答 |

主要能力清单：

- **知识库**：创建知识库并导入（`create_v2`，一步完成建库+导入）、列表、更新描述、删除（连带删除全部文档与切片）、存储用量与 QPS 监控。
- **文档 / 切片**：文档列表与文件详情（含切片数量、解析状态）、删除文档；切片新增、分页查询、更新、批量删除（单次最多 10 个）。
- **同步任务**：向已有知识库追加导入（提交导入任务）、查询任务状态。
- **数据导入**：申请上传租约 → OSS 上传 → 注册文件的三步上传流程；从已授权 OSS Bucket 批量导入；类目与数据集管理；批量更新标签（覆盖/追加两种模式）。
- **检索与问答**：跨多个知识库的联合语义检索、基于知识库的 SSE 流式问答。
- **Wiki**：旗舰版知识库可开启 Wiki，提供 Wiki 生成与总览、Wiki 页面管理（含版本、回滚、目录）。
- **Agent 管理**：创建（初始 `draft`）、更新草稿、发布（`beta` → 新版本）、软删除（`deleted`）、列表、按版本查询详情、复制。

> **注意**：百炼知识库存在两套 API，鉴权凭证不同。本页描述的 Knowledge API 走 DashScope 网关 + API Key；阿里云 OpenAPI（`bailian 2023-12-29`，如 `CreateIndex`、`ListIndices`、`SubmitIndexJob`）走阿里云 SDK/签名 + AccessKey。二者不可混用凭证。

## 服务地址与协议约定

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
```

`{workspace_id}` 形如 `llm-xxxxxxxxxxxx`，在控制台「业务空间管理」查看或创建。例如检索接口完整地址：

```text
https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve
```

- 仅支持 **HTTPS**，不支持 HTTP。
- 请求体与响应体均为 **JSON / UTF-8**。
- 绝大多数接口（含检索、导入、切片管理）使用 `POST`；少数查询接口使用 `GET` + query string：查询知识库列表、查询文档列表、查询导入任务状态。
- 通用请求头：`Authorization: Bearer <API-Key>`（必填）、`Content-Type: application/json`（POST 必填）。

## 认证与权限

在百炼控制台「API Key」页创建或复制 API Key，每个请求通过 Header 携带（详见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)）：

```bash
curl "$BASE_URL/api/v1/indices/rag/index/list?page_number=1&page_size=10" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

- **主账号**：可直接调用所有接口。
- **RAM 子账号**：需具备 `AliyunBailianDataFullAccess` 权限，并加入目标业务空间。
- API Key 为账号级权限：使用环境变量存储、不入代码仓库、按应用拆分、定期轮转。

## 关键参数

### 分页参数（各接口不统一，务必区分）

| 接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
| --- | --- | --- | --- | --- |
| 查询知识库列表 | GET | `page_number`（从 1 开始） | `page_size` | Query String |
| 查询文档列表 | GET | `page_number`（从 1 开始） | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum` | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber` | `pageSize` | Request Body |

> **注意**：查询知识库列表的分页参数必须放在 query string，且参数名是 `page_number`（不是 `page_num`）；放进请求体会被服务端忽略并按默认值返回，容易造成"分页无效"的误判。

### 检索过滤

检索接口的 `search_filters` 支持通过 `_operator` 与嵌套 `_conditions` 表达同一字段的多个 OR 条件。在 Spring AI Alibaba 中可用 `RestClient`/`WebClient` 直连该地址，或使用 SAA DashScope SDK 的独立 Pipeline Retrieve 路径。

### Wiki 配置

- 仅**旗舰版**知识库、且知识场景为 `basic_document_qa` 时可开启 Wiki。
- 请求字段使用 camelCase（如 `wikiAutoUpdate`、`synthesisModelId`、`extractionGranularity`），必须包含 `extraction` 组，`synthesisModelId` 需在候选清单内。

> **注意**：Wiki 配置校验失败时，`message` 中回显的字段名是 snake_case（如 `wiki_auto_update`、`synthesis_model_id`），与请求体的 camelCase 不一致，排查时需自行映射。

## 使用方式

典型接入顺序：

1. 获取 API Key，确认业务空间 ID，拼出 Base URL。
2. 调用「查询知识库列表」验证连通性与鉴权。
3. 数据入库：
   - 新建库：`创建知识库并导入`（`/rag/index/create_v2`）一步完成；
   - 已有库追加：`提交导入任务`（`/rag/index/job/create`）→ 轮询 `查询任务状态`（`/rag/index/status`，实际端点 `/rag/index_job/status`，QPS 20，注意轮询间隔）；
   - 自建上传：`申请上传租约` → 用返回的 OSS 预签名 URL 上传 → `注册文件`；或 `从 OSS 批量导入`。
4. 检索/问答：调用 `/knowledge/search` 或 `/knowledge/chat`（SSE 流式，需按流式方式消费响应）。
5. 如需 Agent 化：创建 Agent → 更新草稿配置 → 发布版本 → 按版本查询详情。

## 限流

知识库管理与数据导入接口按 QPS 限流，检索与问答按实例绑定知识库的并发能力限流，超限返回 HTTP `429`（见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)）。

高频关注值：

| 接口 | 端点 | QPS 上限 |
| --- | --- | --- |
| 检索 | `/rag/index/retrieve` | 2,000 |
| 查询任务状态 | `/rag/index_job/status` | 20 |
| 查询文档列表 | `/rag/index/files` | 15 |
| 创建知识库并导入 / 提交导入任务 / 知识库列表 / 更新 / 删除 / 切片更新与删除 | 各自端点 | 10 |
| 获取监控数据 | `/rag/index/monitor` | 1 |
| 类目、文件列表、数据集查询、批量更新标签、OSS 批量导入 | 各自端点 | 5 |
| 新增数据集 | `/addConnector` | 2 |

检索与问答（`/knowledge/search`、`/knowledge/chat`）按**实例绑定的知识库中最低并发能力**限流：

- 标准版知识库：固定 1 QPS，表现为每 10 秒最多 10 次请求。
- 旗舰版知识库：1 RCU = 50 QPS，按配置的 RCU 计算。
- 混合绑定（标准版 + 旗舰版）时按标准版限流；绑定 1 RCU 与 2 RCU 旗舰版时按 1 RCU（50 QPS）限流。
- 该场景错误码为 `THROTTLING.pipelineQPSLimit`，报错信息会指向触发限流的知识库 ID。

应对建议：429 后指数退避（1s → 2s → 4s）；批量操作控制并发避免突发；监控等低 QPS 接口在客户端缓存结果；配额不足通过工单申请提升。

## 错误处理与重试

HTTP 状态码语义：400 参数错误、401 鉴权失败、403 无权限、404 资源不存在、409 冲突（多为名称重复）、413 请求体过大、429 限流、500/503 服务端问题。

常见业务错误码：`INVALID_PARAMETER`、`UNAUTHORIZED`、`FORBIDDEN`、`KB_NOT_FOUND`、`DOCUMENT_NOT_FOUND`、`KB_NAME_CONFLICT`、`QUOTA_EXCEEDED`、`RATE_LIMITED`、`EMBEDDING_FAILED`、`RETRIEVAL_TIMEOUT`（504，建议降低 `top_k` 或改用更小的重排模型）、`SYNC_SOURCE_UNREACHABLE`（502）。

Wiki 相关错误码（`code` 常带 `Index.` 前缀）需重点关注：

- 前置条件类：`WikiNotEnabled`、`WikiPreconditionNotMet`（库刚创建未就绪，稍后重试）、`WikiEditionNotSupported`（非旗舰版）、`WikiSceneNotSupported`、`WikiConfigInvalid`。
- 并发/冲突类（409）：`WikiOperationConflict`、`WikiGenerationInProgress`（生成中不可编辑/删除/回滚）、`WikiCancelInProgress`、`WikiPageVersionConflict`（重新读取最新版本后再提交）、`WikiPageSourceEvidenceConflict`。
- 结果未确认类（408/502）：`WikiOperationTimeout`、`WikiPageWriteTimeout`、`WikiPageSyncUnconfirmed` —— **先刷新页面状态再决定是否重试**；`WikiPageSyncFailed` 表示已回滚，可直接重试。

重试策略：

| 错误类型 | 是否重试 | 间隔 |
| --- | --- | --- |
| 4xx（限流除外） | 否 | — |
| 429 | 是 | 遵循 `Retry-After`，或 1s/2s/4s 指数退避 |
| 5xx | 是 | 1s/2s/4s，最多 3 次 |
| 504 | 是 | 直接重试，最多 2 次 |

每个响应都带 `request_id`，联系技术支持时务必附上。完整清单见 [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md)。

> **注意**：错误响应结构在原始文档中不一致。[Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) 给出的是扁平结构（`code` / `status_code` / `message` / `request_id`，如 `Index.InvalidParameter`），而错误码文档给出的是嵌套结构（`error.code` / `error.message` / `error.param`，如 `INVALID_PARAMETER`）。限流文档中的实际返回又是 `code: "Throttling"`。建议客户端同时兼容扁平与嵌套两种解析路径，并以 HTTP 状态码作为重试判定的主依据。

## 限制和注意事项

- **命名变更**：RAG API 已更名为 Knowledge API，路径与端点保持兼容；文档标题与部分错误码描述仍沿用 RAG 字样。
- **地域固定**：Base URL 为 `cn-beijing.maas.aliyuncs.com`，业务空间隔离通过子域名前缀实现，跨业务空间访问会返回 `Index.IndexNotExist` 类错误。
- **删除不可逆**：删除知识库会永久删除其所有文档与切片；删除文档会连带删除关联切片；删除文件为永久删除。Agent 删除为软删除（状态 `deleted`）。
- **批量上限**：删除切片单次最多 10 个。
- **Wiki 门槛**：仅旗舰版 + `basic_document_qa` 场景支持；降配为标准版的同时要求开启 Wiki 会报 `WikiEditionNotSupported`。
- **检索/问答瓶颈在知识库规格**，而非网关 QPS：即使检索端点上限 2,000 QPS，`/knowledge/search` 与 `/knowledge/chat` 仍受绑定知识库最低并发能力约束，扩容需提升 RCU 或避免混合绑定标准版知识库。
- **参数命名不统一**：分页参数（`page_number` / `pageNum` / `pageNumber`）、传参位置（query vs body）、Wiki 字段大小写风格均存在差异，接入时逐接口核对，不要复用同一套参数序列化逻辑。
- 接口总目录见 [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md)。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)


