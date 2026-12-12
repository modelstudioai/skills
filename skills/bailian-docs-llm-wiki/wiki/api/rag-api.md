# rag api

Knowledge API（原 RAG API）是百炼平台通过 DashScope 网关提供的 HTTP REST 接口集合，用于以编程方式管理知识库、导入文档与切片、执行语义检索以及调用流式知识问答。所有接口使用 API Key 鉴权、统一的服务地址与 JSON 协议，与基于 AccessKey 的阿里云 OpenAPI（bailian 2023-12-29）是两套独立的接入方式。本文汇总接口分组、关键参数、调用方式与限流/错误处理要点。

## 功能与接口分组

接口按路径前缀分为三组（详见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)）：

| 接口组 | 路径前缀 | 覆盖能力 |
| --- | --- | --- |
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD、文档管理、切片管理、检索、监控、Wiki 生成与页面管理、Agent 管理 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、上传租约与文件注册、OSS 批量导入、标签、数据集 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识检索 `/knowledge/search`、SSE 流式问答 `/knowledge/chat` |

主要能力清单：

- **知识库**：创建并导入（`create_v2`）、列表、更新描述、删除、监控数据。
- **文档 / 切片**：文档列表与文件详情、删除文档；切片新增、列表、更新、批量删除（单次最多 10 个）。
- **同步任务**：向已有知识库追加导入、查询任务状态。
- **数据导入**：申请上传租约 → OSS 上传 → 注册文件三步流程；或从已授权 OSS Bucket 批量导入。
- **检索与问答**：跨多个知识库联合语义检索；基于知识库的 SSE 流式问答。
- **Wiki**：旗舰版知识库可开启 Wiki 生成、页面管理与版本回滚。
- **Agent**：draft/beta 草稿、发布版本、复制、软删除等全生命周期管理。

完整目录见 [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md)。

## 服务地址与鉴权

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
```

`{workspace_id}` 为业务空间 ID（形如 `llm-xxxxxxxxxxxx`），在控制台「业务空间管理」查看。业务空间由 Endpoint 标识，不通过请求参数传递。

请求头：

| Header | 必填 | 值 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <API-Key>` |
| `Content-Type` | POST 必填 | `application/json` |

权限要求（见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)）：主账号可直接调用；RAM 子账号需具备 `AliyunBailianDataFullAccess` 并加入目标业务空间。API Key 具有账号级权限，建议用环境变量存放、按应用拆分、定期轮转。

## 关键参数

### 协议与方法

- 仅支持 HTTPS，请求/响应均为 UTF-8 JSON。
- 绝大多数接口为 `POST`；**查询知识库列表**、**查询文档列表**、**查询导入任务状态**为 `GET`，参数走 query string。

### 分页参数（命名不统一，易踩坑）

| 接口 | 方法 | 页码 | 每页条数 | 位置 |
| --- | --- | --- | --- | --- |
| 查询知识库列表 | GET | `page_number`（从 1 起） | `page_size` | Query String |
| 查询文档列表 | GET | `page_number` | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum` | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber` | `pageSize` | Request Body |

> **注意**：查询知识库列表的分页参数必须放在 query string，且是 `page_number` 而非 `page_num`；放入请求体会被服务端忽略并按默认值返回。

### 检索过滤

检索接口 `/api/v1/indices/rag/index/retrieve` 的 `search_filters` 支持 `_operator` 与嵌套 `_conditions`，可对同一字段表达多个 OR 条件。

### Wiki 配置字段

Wiki 配置请求体使用 camelCase（`wikiAutoUpdate`、`synthesisModelId`、`extractionGranularity` 等），但校验失败时 `message` 中回显的是 snake_case（`wiki_auto_update`、`synthesis_model_id`），排错时需做名称映射。开启 Wiki 要求知识库为**旗舰版**且知识场景为 `basic_document_qa`。

## 使用方式

最小可用示例（列出知识库）：

```bash
BASE_URL="https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com"

curl "$BASE_URL/api/v1/indices/rag/index/list?page_number=1&page_size=10" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

典型接入流程：

1. 获取 API Key，确认业务空间 ID 与子账号权限。
2. 数据准备：申请上传租约 → 上传到 OSS 预签名 URL → 注册文件（或 OSS 批量导入）。
3. 创建知识库并导入（`create_v2`），或对已有知识库提交导入任务；轮询任务状态直至完成。
4. 调用检索或流式问答接口；必要时通过切片增删改精调内容。

Java 侧可用 Spring AI Alibaba 的 `RestClient`/`WebClient` 直接调用上述地址，或使用 SAA DashScope SDK 的独立 Pipeline Retrieve 路径。若需通过阿里云 SDK 接入既有系统，则应改用 OpenAPI（`CreateIndex`、`ListIndices`、`SubmitIndexJob`），鉴权凭证为 AccessKey，不可与本文接口混用。

## 响应与错误处理

概览文档给出的统一响应结构为：

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {},
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

> **注意**：[Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) 中的错误示例使用嵌套结构 `{"error": {"code", "message", "param"}, "request_id"}`，与概览的扁平 `code`/`status_code`/`message` 结构不一致；同时错误码命名也存在两套风格（`INVALID_PARAMETER`、`KB_NOT_FOUND` 与带前缀的 `Index.InvalidParameter`、`Index.WikiNotEnabled`）。客户端解析建议同时兼容两种结构，并以实际接口返回为准。

常见 HTTP 状态码：400 参数错误、401 鉴权失败、403 无权限、404 资源不存在、409 冲突（名称重复、版本冲突、操作进行中）、413 请求体过大、429 限流、5xx 服务端异常。

Wiki 相关高频错误：

- `Index.WikiGenerationInProgress`（409）：生成中不可编辑/删除/回滚页面。
- `Index.WikiPageVersionConflict`（409）：`version`/`current_version` 与当前版本不符，需重新读取最新版本再提交。
- `Index.WikiOperationTimeout` / `WikiPageWriteTimeout`（408）、`WikiPageSyncUnconfirmed`（502）：结果未确认，**先刷新状态再决定是否重试**，避免重复写入。
- `WikiPageSyncFailed`（502）：变更已回滚，可直接重试。

重试策略：

| 错误类型 | 重试 | 间隔 |
| --- | --- | --- |
| 4xx（限流除外） | 否 | — |
| 429 | 是 | 遵循 `Retry-After`，或 1s/2s/4s 指数退避 |
| 5xx | 是 | 1s/2s/4s，最多 3 次 |
| 504 检索超时 | 是 | 最多 2 次；也可降低 `top_k` 或改用更小的重排模型 |

排错时务必携带响应中的 `request_id` 联系支持。

## 限制与注意事项

### 限流

知识库管理与数据导入接口按 QPS 限流，超限返回 HTTP 429。关键上限（完整表见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)）：

| 接口 | 端点 | QPS |
| --- | --- | --- |
| 检索 | `/rag/index/retrieve` | 2,000 |
| 查询任务状态 | `/rag/index_job/status` | 20 |
| 查询文档列表 | `/rag/index/files` | 15 |
| 创建知识库并导入 / 提交导入任务 / 知识库增删改 / 切片更新删除 | 各端点 | 10 |
| 获取监控数据 | `/rag/index/monitor` | 1 |
| 类目、文件列表、数据集查询、批量标签、OSS 导入 | 各端点 | 5 |
| 新增数据集 | `/addConnector` | 2 |

知识检索 `/knowledge/search` 与知识问答 `/knowledge/chat` 按**实例绑定知识库（pipeline）维度**限流，绑定多个知识库时取其中**最低**并发能力：

- 标准版：1 QPS 固定值，实际表现为每 10 秒最多 10 次请求。
- 旗舰版：1 RCU = 50 QPS，按配置 RCU 计算。
- 混合绑定标准版 + 旗舰版时，按标准版限流；绑定 1 RCU 与 2 RCU 时按 1 RCU（50 QPS）限流。

> **注意**：限流错误码在不同文档中不一致——限流文档示例为 `Throttling`，而检索/问答章节说明为 `THROTTLING.pipelineQPSLimit`（报错信息指向触发限流的知识库 ID）；错误码文档则列出 `RATE_LIMITED`、`QUOTA_EXCEEDED`。判断限流请以 HTTP 429 为主，不要硬编码单一 code 字符串。

### 其他约束

- 删除知识库为永久操作，会连带删除其所有文档与切片；删除 Agent 为软删除（状态置 `deleted`）。
- 批量删除切片单次最多 10 个。
- 开启 Wiki 需旗舰版 + `basic_document_qa` 场景；标准版降配同时要求开启会报 `WikiEditionNotSupported`。
- 低 QPS 接口（如监控数据 1 QPS）建议客户端缓存结果；批量操作需控制并发，避免瞬时突发。
- 现有配额不足时通过工单申请提升。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)


