---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-errors
---

# Knowledge（原 RAG） API 错误码

RAG API 的错误响应结构、HTTP 状态码、业务错误码与重试策略。

[判断成功](#parse-error) · [HTTP 状态](#h-ragapi-errors-http) · [业务错误](#h-ragapi-errors-codes) · [Wiki 冲突](#h-ragapi-errors-wiki-pages) · [重试](#h-ragapi-errors-retry)

遇到 `Index.WikiPageVersionConflict` 时，先[查询最新正文](rag-api-wiki-pages/rag-api-wiki-get-page.md)，合并修改后再提交。

<a id="判断请求是否成功"></a>

<a id="parse-error"></a>

## 判断请求是否成功

1.  先检查 HTTP 状态和响应类型。[单库检索](knowledge/rag-api-retrieve.md)等接口失败时可直接从 JSON 顶层读取 `code` 和 `message`。
2.  即使 HTTP 状态为 200，也要检查 `code` 和接口返回的 `success` 或 `status`。例如[文件详情](rag-api-data-import/rag-api-describe-file.md)返回 `status: 400` 时，记录 `code` 和 `requestId`。
3.  [流式问答](knowledge/knowledgechat.md#section-error-codes-title)返回 `text/event-stream` 时，从 `event: error` 帧的 `data:` 中读取 `code`。网关提前拦截时可能返回 `application/json`。保留请求标识（`request_id` 或 `requestId`）供排查。

单库检索的错误响应示例

<a id="code-block"></a>

```json
{
  "code": "Index.IndexNotExist",
  "status_code": 400,
  "message": "Index does not exist.",
  "request_id": "req_xxx"
}
```

如果响应包含嵌套的 `error` 对象，则读取 `error.code`、`error.message` 和可选的 `error.param`。例如

<a id="code-block-2"></a>

```json
{
  "error": {
    "code": "INVALID_PARAMETER",
    "message": "字段 knowledge_base_id 不能为空",
    "param": "knowledge_base_id"
  },
  "request_id": "req_xxx"
}
```

<a id="http-状态码"></a>

<a id="h-ragapi-errors-http"></a>

## HTTP 状态码

| 状态码 | 含义 | 处理建议 |
| --- | --- | --- |
| 400 | 请求参数错误 | 校对参数 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限 | 申请对应权限范围 |
| 404 | 资源不存在 | 校对 ID |
| 409 | 资源冲突 | 检查是否重名或 Wiki 页面版本已变化 |
| 413 | 请求体过大 | 拆分请求 |
| 429 | 限流 | 退避重试 |
| 500 | 服务内部错误 | 重试，持续失败联系支持 |
| 503 | 服务不可用 | 退避重试 |

<a id="业务错误码"></a>

<a id="h-ragapi-errors-codes"></a>

## 业务错误码

| code | HTTP | 说明 |
| --- | --- | --- |
| `Index.InvalidParameter` | 400 | [单库检索](knowledge/rag-api-retrieve.md#candidate-limits)的候选数超限时，`message` 会给出该路允许的范围。若两路均未超限，请检查候选数之和是否小于 `rerank_top_n`。 |
| INVALID\_PARAMETER | 400 | 参数缺失或格式错误 |
| `AclNotEnabled` | 400 | 对非企业版知识库传入了身份标签。详见[企业版知识库 ACL](../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)。 |
| UNAUTHORIZED | 401 | API Key 缺失或无效 |
| FORBIDDEN | 403 | 无操作权限 |
| KB\_NOT\_FOUND | 404 | 知识库不存在 |
| DOCUMENT\_NOT\_FOUND | 404 | 文档不存在 |
| DATA\_SOURCE\_NOT\_FOUND | 404 | 数据源不存在 |
| KB\_NAME\_CONFLICT | 409 | 知识库名称已存在 |
| QUOTA\_EXCEEDED | 429 | 超出租户配额 |
| RATE\_LIMITED | 429 | 接口限流 |
| EMBEDDING\_FAILED | 500 | 嵌入服务异常 |
| `Index.GetAbdInstanceError` | 500 | [创建知识库](rag-api-knowledge-base/rag-api-create-index.md#adb-pg)时获取或初始化 ADB-PG 实例失败。请检查实例 ID、地域、访问权限和实例状态。仅凭该错误码无法判断具体原因。 |
| RETRIEVAL\_TIMEOUT | 504 | 检索超时。单库检索可尝试调小 `rerank_top_n`，或检查重排模型的响应时间。 |
| SYNC\_SOURCE\_UNREACHABLE | 502 | 数据源连接失败 |
| `PreCheckError.RateLimitExceeded` | 429 | 同一业务空间内的调用用户过多，超出按用户维度的请求频率限制。请稍后重试。 |
| `BadRequest.IdentityTags` | 400 | 知识检索请求中的 `identity_tags` 与知识库索引声明的身份标签字段不匹配。请核对字段名。 |

<a id="在线参数干预错误码"></a>

<a id="h-ragapi-errors-runtime-overrides"></a>

## 在线参数干预错误码

| code | HTTP | 典型场景 | `message` 示例 |
| --- | --- | --- | --- |
| `InvalidParameter` | 400 | 知识检索 `query_history` 非数组或元素结构非法 | `query_history must be an array` / `... Each element in query_history must be a JSON object.` |
| `InvalidParameter` | 400 | 知识检索 `query_history` 超条数上限 | `Parameter(query_history.size) exceeds the limit of (60)` |
| `InvalidParameter` | 400 | 知识检索在线 `enable_kb_router` 非布尔值 | `enable_kb_router must be a boolean` |
| `InvalidParameter` | 400 | 知识检索在线 `kb_router_model` 为空或使用了不支持的路由模型 | `kb_router_model must be a non-blank string` / `kb_router_model is not supported: <model>` |
| `InvalidParameter` | 400 | 知识检索在线 `hybrid_rerank` 非 JSON 对象 | `hybrid_rerank must be an object` |
| `InvalidParameter` | 400 | 知识检索在线顶层 `rerank_top_n` 非整数或越界 | `rerank_top_n must be an integer` / `rerank_top_n must in [1, 200]` |
| `ParamField.Error` | 400 | 知识问答在线参数类型不匹配、越界或向非空字段传 `null` | `temperature must be in [0.0, 2.0]` / `max_completion_tokens must be > 0` / `session_file_max_parse_length must be > 0` |
| `ParamValue.Error` | 400 | 知识问答在线参数业务校验失败（使用了不支持的模型、知识库未绑定/重复、单库调优非法或过滤条件超 20 条） | `Requested agent_model '<model>' is not supported` / `kb not bound to agent: kb_xxx` / `duplicate kb id in kb_search_configs: kb_xxx` |

<a id="wiki-相关错误码"></a>

<a id="h-ragapi-errors-wiki"></a>

## Wiki 相关错误码

[创建知识库](rag-api-knowledge-base/rag-api-create-index.md#h-ragapi-create-index-err)（`create_v2`）时，Wiki 配置错误码带 `Index.` 前缀，如 `Index.WikiConfigInvalid`。请求字段用 camelCase（`wikiAutoUpdate`、`synthesisModelId`），校验失败时 `message` 中的字段名用 snake\_case（`wiki_auto_update`、`synthesis_model_id`）。

修改已有知识库的 Wiki 配置时，请参见[更新知识库的错误码](rag-api-knowledge-base/rag-api-update-index.md#h-ragapi-update-index-err)。[Wiki 检索](knowledge/knowledgesearch.md#section-wiki-retrieval)使用独立的错误码，如 `WikiNotEnabled`。

| code | HTTP | 说明 |
| --- | --- | --- |
| `WikiNotEnabled` | 400 | Wiki 检索时服务绑定的知识库未全部开启 Wiki |
| `WikiPreconditionNotMet` | 400 | 知识库不存在、不属于当前账号、已被删除，或知识库服务尚未就绪 |
| `Index.WikiEditionNotSupported` | 400 | 开启 Wiki 需要旗舰版或企业版。降配至标准版时不能同时开启 Wiki。 |
| `Index.WikiSceneNotSupported` | 400 | 开启 Wiki 时知识场景不是 `basic_document_qa` |
| `WikiOperationConflict` | 409 | 开启中要求关闭、关闭中要求开启，或有其他 Wiki 操作进行中 |
| `Index.WikiConfigInvalid` | 400 | Wiki 配置键非法，如缺少 `extraction` 组、`synthesisModelId` 缺失或不在候选清单、`extractionGranularity` 取值非法、指令超长，按 `message` 里的字段名定位 |
| `Index.WikiAutoUpdateInvalid` | 400 | 调用 `create_v2` 开启 Wiki 时，`wikiAutoUpdate` 缺失或未设为 `true`。 |

<a id="wiki-生成与页面管理错误码"></a>

<a id="h-ragapi-errors-wiki-pages"></a>

### Wiki 生成与页面管理错误码

[Wiki 生成与总览](rag-api-wiki-generation.md)与 [Wiki 页面管理](rag-api-wiki-pages.md)各接口返回的错误码如下，`code` 带 `Index.` 前缀。

| code | HTTP | 说明 |
| --- | --- | --- |
| `Index.InvalidParameter` | 400 | 参数缺失、非法或越界，按 `message` 定位字段 |
| `Index.IndexNotExist` | 400 | 知识库不存在或不在当前业务空间 |
| `Index.IndexFrozen` | 400 | 知识库已冻结或正在解冻 |
| `Index.WikiNotEnabled` | 400 | 知识库未开启 Wiki |
| `Index.WikiPreconditionNotMet` | 400 | 知识库刚创建、尚未就绪，稍后重试 |
| `Index.WikiCancelInProgress` | 409 | 撤销扫描尚未完成。退避重试，重新提交前[确认生成和取消均已结束](rag-api-wiki-generation/rag-api-wiki-progress.md#kb-out-data--cancelling)。 |
| `Index.WikiGenerationInProgress` | 409 | 知识库正在生成 Wiki，生成完成后再编辑、删除或回滚页面 |
| `Index.WikiFolderNotFound` | 400 | `folder_id` 或 `parent_id` 指定的目录不存在 |
| `Index.WikiPageNotFound` | 400 | `slug`、`wiki_page_id` 或 `center_slug` 对应的页面不存在 |
| `Index.WikiPageAlreadyExist` | 400 | `slug` 已被占用，换一个 `slug` 或改为更新已有页面 |
| `Index.WikiRevisionNotFound` | 400 | `version` 或 `target_version` 对应的历史版本不存在、已被清理，或为页面当前版本 |
| `Index.WikiResourceNotFound` | 400 | 查询的 Wiki 内容不存在，具体接口与原因见 `message` |
| `Index.WikiPageVersionConflict` | 409 | `version` 或 `current_version` 与页面当前版本不一致，或 `slug` 与 `wiki_page_id` 不匹配；重新读取最新版本后再提交 |
| `Index.WikiPageSourceEvidenceConflict` | 409 | 页面的来源文档不在生成完成状态，等该文档生成完成后再操作 |
| `Index.WikiPageConflictUnknown` | 409 | 其他写入冲突，`message` 给出具体原因 |
| `Index.WikiOperationTimeout` | 408 | 操作超时、结果未确认，先刷新页面状态再决定是否重试 |
| `Index.WikiPageWriteTimeout` | 408 | 等待写入结果超时、结果未确认，先刷新页面状态再决定是否重试 |
| `Index.WikiPageSyncFailed` | 502 | 变更已回滚、未生效，可直接重试 |
| `Index.WikiPageSyncUnconfirmed` | 502 | 变更是否生效未确认，先刷新页面状态再决定是否重试 |

<a id="重试策略"></a>

<a id="h-ragapi-errors-retry"></a>

## 重试策略

| 错误类型 | 是否重试 | 处理方式 |
| --- | --- | --- |
| 409 `Index.WikiCancelInProgress` | 是 | 先退避，再[查询进度](rag-api-wiki-generation/rag-api-wiki-progress.md)。等 `processing` 和 `cancelling` 均为 0 后，只重新提交 `pending` 或 `failed` 的文档。 |
| 其他 4xx（限流除外） | 不自动重试原请求 | 根据错误码修正参数或等待资源就绪。遇到版本冲突时，重新读取当前版本再提交。 |
| 429 限流 | 是 | 按 `Retry-After` 响应头等待，或采用 1s/2s/4s 指数退避 |
| 其他 5xx | 是 | 1s/2s/4s 指数退避，最多 3 次 |
| 504 超时 | 是 | 直接重试，最多 2 次 |

对于写入请求，重试前先检查任务状态，避免重复导入。

<a id="排错"></a>

<a id="h-ragapi-errors-troubleshoot"></a>

## 排错

模型调用成功，但检索失败时，先确认出错的请求。单库检索需要知识库 ID，知识检索需要已发布的检索服务 ID。可以[查询知识库列表](rag-api-knowledge-base/rag-api-list-indices.md)核对知识库 ID。核对服务与 API Key 是否属于同一地域和业务空间。

记录 HTTP 状态码、响应中的 `code`、`message`、`request_id` 和请求时间。仅凭一串数字无法判断错误来自客户端、网关还是检索服务。提交工单前请移除 API Key 和文档内容。
