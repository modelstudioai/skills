# rag api rag api documents

文档管理 API 提供对知识库中文档的查询、删除与 Wiki 生成提交能力，共 5 个接口：查询文档列表、查询文件详情列表、删除文档、按文档状态提交 Wiki 生成、指定文档提交 Wiki 生成。所有接口共享同一套 Endpoint 与鉴权配置（`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，请求头携带 `Authorization: Bearer $BAILIAN_API_KEY`），详见 [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) 中的接口索引。

## 接口一览

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| 查询文档列表 | `GET /api/v1/indices/rag/index/files` | 分页获取文档基本信息、导入状态与 Wiki 状态 |
| 查询文件详情列表 | `POST /api/v1/indices/rag/list/index/file/details` | 获取切片配置、元数据抽取结果等详细信息 |
| 删除文档 | `POST /api/v1/indices/rag/index/delete_file` | 删除文档及其全部关联切片（不可逆） |
| 按文档状态提交 Wiki 生成 | `POST /api/v1/indices/wiki/submit` | 按状态筛选整库文档批量提交 Wiki 生成 |
| 指定文档提交 Wiki 生成 | `POST /api/v1/indices/wiki/documents/submit` | 对指定 `doc_ids` 提交 Wiki 生成，返回条数统计 |

## 关键参数与命名风格

> **注意**：各接口的参数命名风格不统一，混用会导致 `Index.InvalidParameter`：
> - [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md)、[删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) 及两个 Wiki 提交接口使用 snake_case（`index_id`、`page_number`、`doc_ids`）。
> - [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) 使用 camelCase（`indexId`、`pageNumber`、`pageSize`）。
> - 删除接口报错信息中出现的 `IndexId` 是服务端内部字段名，不是请求参数名，仍须传 `index_id`。

### 查询类接口

- `index_id` / `indexId`（必填）：知识库 ID，即创建知识库时返回的 `pipelineId`。
- 分页参数：查询文档列表默认每页 10 条、最大 100；查询文件详情列表默认每页 10 条、**最大也是 10**。

> **注意**：两个查询接口的 `page_size` 上限不同（100 vs 10），且响应中 `status` 字段的枚举定义不一致——文档列表以 `FINISH`、`PARSE_FAILED`、`INSERT_ERROR` 等描述处理状态，文件详情列表则定义为 `INIT`、`PARSING`、`PARSE_SUCCESS`、`FAIL`。建议以实际返回值为准，并优先使用文档列表接口中更细粒度的 `code` 字段判断错误类型。

### 删除文档

- `index_id`（必填）、`doc_ids`（必填，`array<string>`）。
- 操作不可逆，会同时删除文档的所有切片；响应 `data.deleted` 返回已删除的文档 ID 列表。

### Wiki 生成提交

前提：知识库已开启 Wiki（创建时开启，或通过更新知识库接口开启存量库）。

- **按状态提交**：`doc_status` 可选 `PENDING`（仅待提交）、`ALL`（无需处理 + 待提交 + 失败）、`FAILED`（仅重投失败）。生成中与已成功的文档始终不在范围内；重复提交安全，不会重复生成。响应仅含 `data.accepted`（是否受理）。
- **指定文档提交**：`doc_ids` 不能为空数组；重复 ID 按出现次数计入 `requested`，但同一文档只生成一次。响应返回条数统计：`requested = submitted + skipped + failed`。导入未完成、已在生成/已成功/取消中、或查不到的文档计入 `skipped`，不报错。

两种提交的生成都异步进行，进度需调用查询 Wiki 生成进度接口；逐篇失败原因通过查询接口返回的 `wiki_error_message` 查看。

## Wiki 状态字段

查询类接口的每篇文档均恒返回 `wiki_status`：

| 值 | 含义 |
| --- | --- |
| `NONE` | 无需 Wiki 处理（知识库未开启 Wiki 时恒为此值） |
| `PENDING` | 待提交 |
| `PROCESSING` | 生成中 |
| `CANCELLING` | 取消中 |
| `READY` | 生成成功 |
| `FAILED` | 生成失败 |

辅助字段 `wiki_status_updated_at`（毫秒时间戳）与 `wiki_error_message`（失败原因）在无值时不返回。

## 使用示例

```bash
# 查询文档列表（snake_case，GET）
curl -G "$BASE_URL/api/v1/indices/rag/index/files" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "index_id=your_index_id" -d "page_number=1" -d "page_size=20"

# 查询文件详情（camelCase，POST）
curl -X POST "$BASE_URL/api/v1/indices/rag/list/index/file/details" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"indexId": "your_index_id", "pageNumber": 1, "pageSize": 10}'

# 重投生成失败的文档
curl -X POST "$BASE_URL/api/v1/indices/wiki/submit" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt", "doc_status": "FAILED"}'
```

## 限制与注意事项

- **判定调用结果以 `success` 字段为准**。Wiki 提交接口的 `status_code` 是业务状态码，不代表 HTTP 状态码；[指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) 即使整批文档全部提交失败（`failed` 等于 `requested`），请求本身仍返回成功。
- 删除操作不可逆，调用前确认 `doc_ids`；可先通过查询接口的 `canDelete` 字段判断文档是否可删除。
- Wiki 提交接口特有错误码：`Index.IndexNotExist`（知识库不存在或跨业务空间）、`Index.WikiNotEnabled`（未开启 Wiki）、`Index.WikiPreconditionNotMet`（知识库刚创建未就绪，稍后重试）、`Index.WikiCancelInProgress`（409，取消进行中，需等待完成后重试）。
- 通用错误码：400 `Index.InvalidParameter`（参数缺失或非法，按 `message` 定位字段）、401 `InvalidApiKey`（API Key 无效或缺失）。排查问题时请提供响应中的 `request_id`。

## 来源文档

- [文档管理](../../raw/application-api-reference/rag-api/rag-api-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-documents)
- [查询文档列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-documents)
- [查询文件详情列表](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-list-file-details.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file-details)
- [删除文档](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-delete-document.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-document)
- [按文档状态提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit)
- [指定文档提交 Wiki 生成](../../raw/application-api-reference/rag-api/rag-api-documents/rag-api-wiki-submit-documents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-submit-documents)


