---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-list-indices
---

# 查询知识库列表

分页查询当前业务空间下的所有知识库，返回知识库基本信息、嵌入模型和重排序模型配置。

按完整名称或分页查询知识库。`knowledgeType` 或 `knowledgeScene` 为空时，请[核对建库参数](../../../_short/sdk-manage-8237ccc05031a4cb.md#check-type)。

<a id="请求"></a>

<a id="h-ragapi-list-indices-endpoint"></a>

## 请求

GET`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/list`

<a id="h-ragapi-list-indices-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。

[查询参数](#h-ragapi-list-indices-req) · [请求示例](#h-ragapi-list-indices-eg) · [返回字段](#h-ragapi-list-indices-dto) · [响应示例](#h-ragapi-list-indices-resp) · [错误码](#h-ragapi-list-indices-err)

<a id="查询参数"></a>

<a id="h-ragapi-list-indices-req"></a>

### 查询参数

按响应字段组查找

-   [`data`](#kb-out-data)
-   [`data.rows[]`](#kb-out-data--rows)
-   [`data.rows[].columns[]`](#kb-out-data--rows-array--columns)

点按完整路径选中后即可复制。

<a id="kb-in-page_number"></a>

`page_number`integer可选

示例值 `1`

页码，从 1 开始，默认 1。

<a id="kb-in-page_size"></a>

`page_size`integer可选

示例值 `20`

每页返回的知识库数量，取值范围 1–100，默认 10。

<a id="kb-in-pipeline_name"></a>

`pipeline_name`string可选

按完整的知识库名称筛选，例如 `my-knowledge-base`。建议沿用原名称的大小写。只输入前缀 `my-knowledge` 或片段 `knowledge` 可能查不到该知识库。

省略此参数或传入空字符串时，不按名称筛选。

<a id="请求示例"></a>

<a id="h-ragapi-list-indices-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。

<a id="sec-tabs"></a>

<a id="按名称查询"></a>

<a id="按名称查询-h4"></a>

#### 按名称查询

将 `my-knowledge-base` 换成完整的知识库名称。

<a id="code-block"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- --get \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/list" \
    --data-urlencode "pipeline_name=my-knowledge-base" \
    -d "page_number=1" \
    -d "page_size=20"
```

<a id="分页查询"></a>

<a id="分页查询-h4"></a>

#### 分页查询

<a id="code-block-2"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- --get \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/list" \
    -d "page_number=1" \
    -d "page_size=20"
```

<a id="返回字段"></a>

<a id="h-ragapi-list-indices-dto"></a>

## 返回字段

在 `data.rows` 中找到目标知识库。将 `id` 传给[单库检索](../knowledge/rag-api-retrieve.md)的 `index_id`，或传给[追加文档](../rag-api-sync-jobs/rag-api-submit-sync-job.md)的 `indexId`。

要核对 [ADB-PG 外部存储](rag-api-create-index.md#adb-pg)，先按 `id` 匹配建库时返回的 `data.pipelineId`。找到目标库后，确认 `sinkType` 为 `ADB`，再比对 `sinkInstanceId`、`sinkRegion` 和 `embeddingModelName` 与创建请求中的值。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-data"></a>

`data`object

当前页的知识库和分页信息。

子字段（4）

<a id="kb-out-data--page_number"></a>

`page_number`integer

data.page\_number

当前页码。

<a id="kb-out-data--total_count"></a>

`total_count`integer

data.total\_count

知识库总数。

<a id="kb-out-data--rows"></a>

<a id="h-ragapi-list-indices-rows"></a>

`rows`array<object>

data.rows

知识库列表。

子字段（45）

<a id="kb-out-data--rows-array--id"></a>

`id`string

data.rows\[\].id

知识库唯一标识。

<a id="kb-out-data--rows-array--name"></a>

`name`string

data.rows\[\].name

知识库名称。

<a id="kb-out-data--rows-array--description"></a>

`description`string

data.rows\[\].description

知识库描述信息。

<a id="kb-out-data--rows-array--dataType"></a>

`dataType`string

data.rows\[\].dataType

数据类型，如 `unstructured`。

<a id="kb-out-data--rows-array--structureType"></a>

`structureType`string

data.rows\[\].structureType

结构类型：`unstructured`（非结构化）或 `structured`（结构化）。

<a id="kb-out-data--rows-array--knowledgeType"></a>

`knowledgeType`string

data.rows\[\].knowledgeType

知识库类型，可能为 `null`。

<a id="kb-out-data--rows-array--embeddingModelName"></a>

`embeddingModelName`string

data.rows\[\].embeddingModelName

向量嵌入模型，如 `text-embedding-v4`。

<a id="kb-out-data--rows-array--embeddingDimension"></a>

`embeddingDimension`integer

data.rows\[\].embeddingDimension

向量维度。

<a id="kb-out-data--rows-array--multimodalEmbeddingModelName"></a>

`multimodalEmbeddingModelName`string

data.rows\[\].multimodalEmbeddingModelName

多模态嵌入模型名称（图片/音视频知识库）。

<a id="kb-out-data--rows-array--rerankModelName"></a>

`rerankModelName`string

data.rows\[\].rerankModelName

重排序模型，如 `qwen3.7-text-rerank` 或 `qwen3-rerank`。为空表示未启用重排序。

<a id="kb-out-data--rows-array--rerankMinScore"></a>

`rerankMinScore`number

data.rows\[\].rerankMinScore

重排序最低分数阈值，取值范围为 0–1。

<a id="kb-out-data--rows-array--rerankTopN"></a>

`rerankTopN`integer

data.rows\[\].rerankTopN

重排序返回数量，已配置时取值范围为 1–200。

<a id="kb-out-data--rows-array--rerankMode"></a>

`rerankMode`string

data.rows\[\].rerankMode

重排序模式。

<a id="kb-out-data--rows-array--rerankInstruct"></a>

`rerankInstruct`string

data.rows\[\].rerankInstruct

自定义重排序指令。

<a id="kb-out-data--rows-array--chunkSize"></a>

`chunkSize`integer

data.rows\[\].chunkSize

切片大小（字符数）。

<a id="kb-out-data--rows-array--overlapSize"></a>

`overlapSize`integer

data.rows\[\].overlapSize

切片重叠大小（字符数）。

<a id="kb-out-data--rows-array--separator"></a>

`separator`string

data.rows\[\].separator

切片分隔符。

<a id="kb-out-data--rows-array--chunkMode"></a>

`chunkMode`string

data.rows\[\].chunkMode

切片模式。

<a id="kb-out-data--rows-array--sourceType"></a>

`sourceType`string

data.rows\[\].sourceType

数据源类型，如 `DATA_CENTER_CATEGORY`。

<a id="kb-out-data--rows-array--docIds"></a>

`docIds`array<string>

data.rows\[\].docIds

关联的类目/文档 ID 列表。

<a id="kb-out-data--rows-array--columns"></a>

`columns`array<object>

data.rows\[\].columns

列信息，结构化知识库时返回。

子字段（1）

<a id="kb-out-data--rows-array--columns-array--IsSearch"></a>

`IsSearch`boolean

data.rows\[\].columns\[\].IsSearch

是否参与知识库检索。为 `true` 时表示允许知识库在此列数据中进行搜索。

<a id="kb-out-data--rows-array--enableRewrite"></a>

`enableRewrite`boolean

data.rows\[\].enableRewrite

是否启用查询改写。

<a id="kb-out-data--rows-array--connectorId"></a>

`connectorId`string

data.rows\[\].connectorId

关联的数据集 ID。

<a id="kb-out-data--rows-array--sparseSimilarityTopK"></a>

`sparseSimilarityTopK`integer

data.rows\[\].sparseSimilarityTopK

稀疏检索 TopK，已配置时取值范围为 0–200。

<a id="kb-out-data--rows-array--denseSimilarityTopK"></a>

`denseSimilarityTopK`integer

data.rows\[\].denseSimilarityTopK

稠密检索 TopK，已配置时取值范围为 0–200。

<a id="kb-out-data--rows-array--structuredIndexConfig"></a>

`structuredIndexConfig`object

data.rows\[\].structuredIndexConfig

数据查询或图片问答类知识库的索引配置信息。

<a id="kb-out-data--rows-array--knowledgeScene"></a>

`knowledgeScene`string

data.rows\[\].knowledgeScene

知识库场景，可能为 `null`。

<a id="kb-out-data--rows-array--workspaceId"></a>

`workspaceId`string

data.rows\[\].workspaceId

所属业务空间 ID。

<a id="kb-out-data--rows-array--enableHeaders"></a>

`enableHeaders`boolean

data.rows\[\].enableHeaders

切片是否保留标题层级信息。

<a id="kb-out-data--rows-array--enableVisualText"></a>

`enableVisualText`boolean

data.rows\[\].enableVisualText

是否开启视觉文本解析。

<a id="kb-out-data--rows-array--chunkOverlap"></a>

`chunkOverlap`integer

data.rows\[\].chunkOverlap

切片重叠长度。

<a id="kb-out-data--rows-array--categoryIds"></a>

`categoryIds`array

data.rows\[\].categoryIds

关联的类目 ID 列表。

<a id="kb-out-data--rows-array--tableIds"></a>

`tableIds`array

data.rows\[\].tableIds

结构化知识库关联的表 ID 列表。

<a id="kb-out-data--rows-array--dataSource"></a>

`dataSource`object

data.rows\[\].dataSource

数据源配置。

<a id="kb-out-data--rows-array--sinkType"></a>

`sinkType`string

data.rows\[\].sinkType

向量存储类型，默认 `DEFAULT`。

<a id="kb-out-data--rows-array--sinkInstanceId"></a>

`sinkInstanceId`string

data.rows\[\].sinkInstanceId

自建向量存储实例 ID，使用默认存储时为空。

<a id="kb-out-data--rows-array--sinkRegion"></a>

`sinkRegion`string

data.rows\[\].sinkRegion

向量存储所在地域。

<a id="kb-out-data--rows-array--metaExtractColumns"></a>

`metaExtractColumns`array

data.rows\[\].metaExtractColumns

元数据抽取列配置。

<a id="kb-out-data--rows-array--pipelineTag"></a>

`pipelineTag`string

data.rows\[\].pipelineTag

知识库标签。

<a id="kb-out-data--rows-array--createIndexType"></a>

`createIndexType`string

data.rows\[\].createIndexType

知识库创建方式。

<a id="kb-out-data--rows-array--dataSync"></a>

`dataSync`boolean

data.rows\[\].dataSync

是否开启数据同步。

<a id="kb-out-data--rows-array--datasourceCode"></a>

`datasourceCode`string

data.rows\[\].datasourceCode

数据源编码，结构化知识库使用。

<a id="kb-out-data--rows-array--table"></a>

`table`string

data.rows\[\].table

关联的数据表名，结构化知识库使用。

<a id="kb-out-data--rows-array--database"></a>

`database`string

data.rows\[\].database

关联的数据库名，结构化知识库使用。

<a id="kb-out-data--rows-array--channelType"></a>

`channelType`string

data.rows\[\].channelType

渠道类型。

<a id="kb-out-data--page_size"></a>

`page_size`integer

data.page\_size

当前每页条数，与请求一致。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。

<a id="kb-out-message"></a>

`message`string

提示信息，成功时为 `success`。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-status"></a>

`status`string

请求状态：`SUCCESS` 或 `FAILED`。

<a id="响应示例"></a>

<a id="h-ragapi-list-indices-resp"></a>

### 响应示例

查询成功时返回 HTTP 200。

<a id="code-block-3"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "page_number": 1,
    "total_count": 1,
    "rows": [
      {
        "id": "your-kb-id",
        "name": "my-knowledge-base",
        "description": "示例知识库",
        "dataType": "unstructured",
        "structureType": "unstructured",
        "knowledgeType": null,
        "embeddingModelName": "text-embedding-v4",
        "embeddingDimension": null,
        "multimodalEmbeddingModelName": null,
        "rerankModelName": "qwen3.7-text-rerank",
        "rerankMinScore": 0.2,
        "rerankTopN": null,
        "rerankMode": null,
        "rerankInstruct": null,
        "chunkSize": 600,
        "overlapSize": 100,
        "separator": null,
        "chunkMode": null,
        "sourceType": "DATA_CENTER_CATEGORY",
        "docIds": [
          "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
          "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx"
        ],
        "columns": null,
        "enableRewrite": true,
        "connectorId": null,
        "sparseSimilarityTopK": null,
        "denseSimilarityTopK": null
      }
    ],
    "page_size": 20
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-list-indices-err"></a>

## 错误码

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数无效：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |
