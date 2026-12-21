---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-submit-sync-job
---

# 向已有知识库追加文档

向已创建的知识库追加导入文档，返回导入任务 ID（ingestionId），可通过查询任务状态接口跟踪执行进度。

仅向已有库追加文档。记录任务 ID 并[逐文档核对结果](rag-api-get-sync-job-status.md)。替换旧版本时，先验证新内容，再[移除旧文档](../rag-api-documents/rag-api-delete-document.md)。见[完整示例](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

<a id="前提"></a>

<a id="h-ragapi-submit-sync-job-prereq"></a>

## 前提

已获取 API Key 和业务空间 ID，并完成鉴权配置，详见[API 总览](../rag-api-overview.md)与[鉴权说明](../rag-api-authentication.md)。

<a id="接口"></a>

<a id="h-ragapi-submit-sync-job-endpoint"></a>

## 接口

**POST** `/api/v1/indices/rag/index/job/create`

<a id="请求体"></a>

<a id="h-ragapi-submit-sync-job-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID | `your-kb-id` |
| `sourceType` | 否 | string | 数据来源类型。<br>`DATA_CENTER_CATEGORY` 表示按类目导入（需指定 categoryIds），`DATA_CENTER_FILE` 表示按文件导入（需指定 docIds）。<br>不传此参数时，默认导入整个数据中心的全部文件，请谨慎使用 | `DATA_CENTER_CATEGORY` |
| `categoryIds` | 否 | `array<string>` | 类目 ID 列表。当 sourceType 为 `DATA_CENTER_CATEGORY` 时必填 | `["your-category-id"]` |
| `docIds` | 否 | `array<string>` | 文件 ID 列表。<br>当 sourceType 为 `DATA_CENTER_FILE` 时必填。<br>注意参数名取值：<br>1\. `docIds`，不是 `documentIds`<br>2\. `fileIds`<br>传错名称时服务端会忽略该参数并返回 `Index.InvalidParameter`（Required parameter(dataSource.fileIds) missing） | — |
| `chunkMode` | 否 | string | 切片模式，用于对本次导入的文件单独设定分段策略（与知识库创建时的全局配置独立）。<br>`h1`~`h5` 按对应层级的标题切分（`h1` 为一级标题，依此类推，最深支持到 `h5` 五级标题），`length` 按固定长度切分，`page` 按页切分，`regex` 按自定义正则切分 | — |
| `chunkSize` | 否 | integer | 切片大小（字符数），取值范围 1~6000。<br>chunkMode 为 `length` 时必填；<br>chunkMode 为 `h1`~`h5` 时若指定则一并考虑（未传入时使用默认值 500） | — |
| `overlapSize` | 否 | integer | 切片重叠大小（字符数），取值范围 0~1024。仅 chunkMode 为 `length` 时生效，按标题切分（`h1`~`h5`）时不生效 | — |
| `separator` | 否 | string | 切片分隔符，仅 chunkMode 为 `regex` 时生效；<br>当 chunkMode 为 `regex` 时必填，否则返回 `Index.InvalidParameter`（Separator can't be null） | — |
| `enableHeaders` | 否 | boolean | 是否启用标题提取，默认 false | — |

<a id="请求示例"></a>

<a id="h-ragapi-submit-sync-job-eg"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/job/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "indexId": "your-kb-id",
    "sourceType": "DATA_CENTER_CATEGORY",
    "categoryIds": ["your-category-id"]
  }'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

> **说明**
>
> 按类目追加导入只导入类目中当前存在的文件，不会删除知识库中已从类目移除的文档。同名文件重新上传可能生成新的文件 ID，也不会自动替换知识库中的旧文档。需要删除时，请先通过 [deleteFile](../rag-api-data-import/rag-api-delete-file.md) 删除数据集文件，再通过[删除文档](../rag-api-documents/rag-api-delete-document.md)删除知识库中的对应文档；如果只删知识库而保留数据集文件，下次按类目追加导入会将其重新导入。

<a id="响应示例"></a>

<a id="h-ragapi-submit-sync-job-resp"></a>

## 响应示例

提交成功返回 200。

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "updated_at": 1782191904527,
    "created_at": 1782191904527,
    "ingestionId": "your-ingestion-id",
    "pipelineId": "your-kb-id",
    "status": "PENDING"
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="响应字段"></a>

<a id="h-ragapi-submit-sync-job-dto"></a>

### 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | string | 响应码，成功时为 `Success` |
| `status_code` | integer | HTTP 状态码 |
| `request_id` | string | 请求唯一标识，排查问题时请提供此 ID |
| `success` | boolean | 请求是否成功 |
| `message` | string | 提示信息，成功时为 `success` |
| `status` | string | 请求状态：`SUCCESS` 或 `FAILED` |
| `data` | object | 子字段见下表。 |

**`data` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `pipelineId` | string | 知识库 ID |
| `ingestionId` | string | 导入任务 ID |
| `status` | string | 任务状态，提交后为 `PENDING` |

<a id="错误码"></a>

<a id="h-ragapi-submit-sync-job-err"></a>

## 错误码

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |
