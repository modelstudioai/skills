---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-list-chunks
---

# 查询切片列表

分页查询知识库中的切片。

读取知识库中的切片原文和来源信息。

切片列表是管理视图，不按访问者身份执行 ACL 过滤。受限内容的业务查询应按[身份规则](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)调用 [Search](../knowledge/knowledgesearch.md) 或 [Chat](../knowledge/knowledgechat.md)。

<a id="请求"></a>

<a id="h-ragapi-list-chunks-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunklist`

<a id="h-ragapi-list-chunks-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。

[请求体](#h-ragapi-list-chunks-req) · [请求示例](#h-ragapi-list-chunks-eg) · [返回字段](#h-ragapi-list-chunks-dto) · [响应示例](#h-ragapi-list-chunks-resp) · [错误码](#h-ragapi-list-chunks-err)

<a id="请求体"></a>

<a id="h-ragapi-list-chunks-req"></a>

### 请求体

按响应字段组查找

-   [`data`](#kb-out-data)
-   [`data.nodes[]`](#kb-out-data--nodes)
-   [`data.nodes[].metadata`](#kb-out-data--nodes-array--metadata)

点按完整路径选中后即可复制。

<a id="kb-in-indexId"></a>

`indexId`string必填

示例值 `your_index_id`

知识库 ID，即 [createIndex](../rag-api-knowledge-base/rag-api-create-index.md) 接口返回的 `data.pipelineId`。

<a id="kb-in-pageNum"></a>

`pageNum`integer可选

示例值 `1`

页码，从 1 开始，默认为 1。

<a id="kb-in-pageSize"></a>

`pageSize`integer可选

示例值 `10`

每页返回的切片数量，默认为 20，最大 100。

<a id="kb-in-docId"></a>

`docId`string条件必填

从[文档列表](../rag-api-documents/rag-api-list-documents.md)获取文档 ID。对于文档搜索类和音视频搜索类知识库，接口将此字段列为必填。数据查询类和图片问答类无需传入。

查询单个文档时，请同时核对返回的 `data.nodes[].metadata.doc_id`。文档搜索类知识库在省略 `docId` 时可能返回多个文档的切片。

<a id="请求示例"></a>

<a id="h-ragapi-list-chunks-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_INDEX_ID` 换成[知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)。

<a id="sec-tabs"></a>

<a id="文档或音视频搜索"></a>

<a id="文档或音视频搜索-h4"></a>

#### 文档或音视频搜索

将 `YOUR_DOC_ID` 换成[文档列表](../rag-api-documents/rag-api-list-documents.md)中的 `data.rows[].doc_id`。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunklist" \
    --data '{
      "indexId": "YOUR_INDEX_ID",
      "pageNum": 1,
      "pageSize": 10,
      "docId": "YOUR_DOC_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "indexId": "YOUR_INDEX_ID",
  "pageNum": 1,
  "pageSize": 10,
  "docId": "YOUR_DOC_ID"
}
```

<a id="数据查询或图片问答"></a>

<a id="数据查询或图片问答-h4"></a>

#### 数据查询或图片问答

无需传 `docId`。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunklist" \
    --data '{
      "indexId": "YOUR_INDEX_ID",
      "pageNum": 1,
      "pageSize": 10
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "indexId": "YOUR_INDEX_ID",
  "pageNum": 1,
  "pageSize": 10
}
```

<a id="返回字段"></a>

<a id="h-ragapi-list-chunks-dto"></a>

## 返回字段

`data.total` 表示切片总数。遍历 `data.nodes`，读取 `text`，并用 `metadata.doc_id` 核对来源文档。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-data"></a>

`data`object

业务数据。

子字段（3）

<a id="kb-out-data--total"></a>

`total`integer

data.total

切片总数。

<a id="kb-out-data--nodes"></a>

`nodes`array<object>

data.nodes

切片节点列表。

子字段（3）

<a id="kb-out-data--nodes-array--score"></a>

`score`number

data.nodes\[\].score

相关性分数，列表查询时通常为 0。

<a id="kb-out-data--nodes-array--text"></a>

`text`string

data.nodes\[\].text

切片文本内容。

<a id="kb-out-data--nodes-array--metadata"></a>

`metadata`object

data.nodes\[\].metadata

切片元数据。

子字段（18）

<a id="kb-out-data--nodes-array--metadata--_id"></a>

`_id`string

data.nodes\[\].metadata.\_id

切片全局唯一标识。

<a id="kb-out-data--nodes-array--metadata--doc_id"></a>

`doc_id`string

data.nodes\[\].metadata.doc\_id

所属文档 ID。

<a id="kb-out-data--nodes-array--metadata--doc_name"></a>

`doc_name`string

data.nodes\[\].metadata.doc\_name

所属文档名称。

<a id="kb-out-data--nodes-array--metadata--title"></a>

`title`string

data.nodes\[\].metadata.title

切片标题。

<a id="kb-out-data--nodes-array--metadata--content"></a>

`content`string

data.nodes\[\].metadata.content

切片内容。

<a id="kb-out-data--nodes-array--metadata--hier_title"></a>

`hier_title`string

data.nodes\[\].metadata.hier\_title

层级标题。各级标题以 `|` 分隔。

<a id="kb-out-data--nodes-array--metadata--doc_url"></a>

`doc_url`string

data.nodes\[\].metadata.doc\_url

文档原始访问地址。

<a id="kb-out-data--nodes-array--metadata--file_path"></a>

`file_path`string

data.nodes\[\].metadata.file\_path

切片解析产物的 OSS 路径。

<a id="kb-out-data--nodes-array--metadata--image_url"></a>

`image_url`array<string>

data.nodes\[\].metadata.image\_url

切片关联的图片地址。

<a id="kb-out-data--nodes-array--metadata--_chunk_id"></a>

`_chunk_id`integer

data.nodes\[\].metadata.\_chunk\_id

文档内切片序号。

<a id="kb-out-data--nodes-array--metadata--_block_id"></a>

`_block_id`integer

data.nodes\[\].metadata.\_block\_id

块序号。

<a id="kb-out-data--nodes-array--metadata--pipeline_id"></a>

`pipeline_id`string

data.nodes\[\].metadata.pipeline\_id

所属知识库 ID。

<a id="kb-out-data--nodes-array--metadata--workspace_id"></a>

`workspace_id`string

data.nodes\[\].metadata.workspace\_id

所属业务空间 ID。

<a id="kb-out-data--nodes-array--metadata--_chunk_status"></a>

`_chunk_status`integer

data.nodes\[\].metadata.\_chunk\_status

切片处理状态码，0 表示成功。

<a id="kb-out-data--nodes-array--metadata--_chunk_status_message"></a>

`_chunk_status_message`string

data.nodes\[\].metadata.\_chunk\_status\_message

切片处理状态描述。

<a id="kb-out-data--nodes-array--metadata--is_displayed_chunk_content"></a>

`is_displayed_chunk_content`boolean

data.nodes\[\].metadata.is\_displayed\_chunk\_content

切片的检索标记。要只返回标记为 `true` 的切片，请在[单库检索](../knowledge/rag-api-retrieve.md#filters)时显式过滤。

<a id="kb-out-data--nodes-array--metadata--nid"></a>

`nid`string

data.nodes\[\].metadata.nid

切片在知识库中的唯一编号。

<a id="kb-out-data--nodes-array--metadata--source"></a>

`source`integer

data.nodes\[\].metadata.source

切片来源类型。

<a id="kb-out-data--isDowngrade"></a>

`isDowngrade`boolean

data.isDowngrade

是否发生检索降级。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。

<a id="kb-out-message"></a>

`message`string

响应消息。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-status"></a>

`status`string

请求状态，成功时为 `SUCCESS`。

<a id="响应示例"></a>

<a id="h-ragapi-list-chunks-resp"></a>

### 响应示例

查询成功时返回 HTTP 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "total": 106,
    "nodes": [
      {
        "score": 0.0,
        "text": "这是切片的文本内容示例...",
        "metadata": {
          "_id": "llm-xxxxxxxxxxxx_your_kb_id_file_xxxxxxxx_0_0",
          "doc_id": "file_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
          "doc_name": "sample_document",
          "title": "产品概述",
          "content": "这是切片的文本内容示例...",
          "hier_title": "产品概述|功能介绍",
          "doc_url": "https://oss-example.aliyuncs.com/...",
          "file_path": "https://oss-example.aliyuncs.com/.../docJson/sample.json",
          "image_url": [],
          "_chunk_id": 0,
          "_block_id": 0,
          "pipeline_id": "your_kb_id",
          "workspace_id": "llm-xxxxxxxxxxxx",
          "_chunk_status": 0,
          "_chunk_status_message": "成功",
          "is_displayed_chunk_content": true
        }
      }
    ],
    "isDowngrade": false
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-list-chunks-err"></a>

## 错误码

| HTTP | 错误码 | 处理建议 |
| --- | --- | --- |
| 400 | `Index.IndexNotExist` | 检查请求体是否包含 `indexId`，并确认该 ID 对应的知识库位于当前业务空间。 |
| 400 | `Index.InvalidParameter` | 检查请求参数。文档搜索和音视频搜索需传 `docId`。分页参数使用 `pageNum` 和 `pageSize`。 |
| 401 | `InvalidApiKey` | 检查是否提供了有效的 [API Key](../rag-api-authentication.md)，并确认它与知识库属于同一业务空间。 |
