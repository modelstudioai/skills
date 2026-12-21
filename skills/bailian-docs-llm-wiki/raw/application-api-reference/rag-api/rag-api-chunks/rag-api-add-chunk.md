---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-add-chunk
---

# 新增切片

向指定知识库添加切片内容。

<a id="请求"></a>

<a id="h-ragapi-add-chunk-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunk/create`

<a id="h-ragapi-add-chunk-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。

> **说明**
>
> 支持文档搜索类（document）、数据查询类（table）、图片问答类（image）知识库；不支持音视频搜索类（multimedia）。数据查询和图片问答类知识库仅支持表格数据集（Excel）数据源。本接口具有幂等性，频繁调用会被限流，频率请勿超过 10 次/秒。

> **说明**
>
> 目标文档须已完成导入（[查询文档列表](../rag-api-documents/rag-api-list-documents.md)中状态为 `FINISH`）后才能添加切片。文档尚在导入时调用本接口会返回 `Required parameter(dataId) missing or invalid`，该错误信息不代表 `dataId` 参数本身有误。

[请求体](#h-ragapi-add-chunk-req) · [请求示例](#h-ragapi-add-chunk-eg) · [返回字段](#h-ragapi-add-chunk-dto) · [响应示例](#h-ragapi-add-chunk-resp) · [错误码](#h-ragapi-add-chunk-errors)

<a id="请求体"></a>

<a id="h-ragapi-add-chunk-req"></a>

### 请求体

按字段组查找

-   [`field`](#kb-in-field)

点按完整路径选中后即可复制。

<a id="kb-in-pipelineId"></a>

`pipelineId`string必填

示例值 `exg5ghdkag`

知识库 ID，即 [createIndex](../rag-api-knowledge-base/rag-api-create-index.md) 接口返回的 `data.pipelineId`。

<a id="kb-in-dataId"></a>

`dataId`string条件必填

文档搜索类知识库必填。

示例值 `file_2aaa9c62d6b243b5be26636fc65c279f_12326038`

文件 ID，即 [addFile](../rag-api-data-import/rag-api-add-file.md) 接口返回的 `data.fileId`。文档搜索类知识库用于指定切片所属文档。

<a id="kb-in-field"></a>

`field`object必填

切片内容信息，以键值对形式传入，结构因知识库类型而异。  
文档搜索类（document）使用固定 key，  
数据查询类（table）、图片问答类（image）key 不固定，由知识库的数据源表格决定，key 为 Excel 列标题，value 为对应列的值，参与检索或回复的表头为必填；  
各类型取值要求：String 类型最大长度 6000；  
时间类型为 13 位时间戳（毫秒）；  
Long 类型为整数，最大 2147483647；  
Double 类型支持小数；  
image\_url 类型最多 5 张，多张用英文逗号拼接为一个字符串。

子字段（3）

<a id="kb-in-field--content"></a>

`content`string条件必填

field.content

示例值 `阿里云百炼 Knowledge Studio 支持多种文档格式的解析，包括 PDF、Word、PPT 等。`

文档搜索类知识库必填。切片正文内容，最大长度 6000。

<a id="kb-in-field--title"></a>

`title`string可选

field.title

示例值 `文档解析与切片`

选填，切片标题，最大长度 50。

<a id="kb-in-field--image_urls"></a>

`image_urls`array<string>可选

field.image\_urls

选填，切片包含的图片链接，最多 10 张。

<a id="请求示例"></a>

<a id="h-ragapi-add-chunk-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。替换文档 ID 和示例图片地址。没有图片时可省略 `image_urls`。

<a id="sec-tabs"></a>

<a id="文档搜索"></a>

<a id="文档搜索-h4"></a>

#### 文档搜索

文档搜索类（document）知识库，使用固定 key：

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunk/create" \
    --data '{
      "pipelineId": "YOUR_INDEX_ID",
      "dataId": "YOUR_FILE_ID",
      "field": {
        "content": "阿里云百炼 Knowledge Studio 支持多种文档格式的解析，包括 PDF、Word、PPT 等。",
        "title": "文档解析与切片",
        "image_urls": [
          "https://example.com/images/chunk-flow.png"
        ]
      }
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "pipelineId": "YOUR_INDEX_ID",
  "dataId": "YOUR_FILE_ID",
  "field": {
    "content": "阿里云百炼 Knowledge Studio 支持多种文档格式的解析，包括 PDF、Word、PPT 等。",
    "title": "文档解析与切片",
    "image_urls": [
      "https://example.com/images/chunk-flow.png"
    ]
  }
}
```

<a id="表格数据"></a>

<a id="表格数据-h4"></a>

#### 表格数据

数据查询类（table）知识库（Excel 数据源），key 由 Excel 列标题决定，参与检索或回复的表头为必填：

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/chunk/create" \
    --data '{
      "pipelineId": "YOUR_INDEX_ID",
      "dataId": "YOUR_FILE_ID",
      "field": {
        "Product Name": "Wireless Bluetooth Headphones",
        "Publish Time": 1752624000000,
        "Stock Quantity": 1580,
        "Unit Price": 299.99,
        "image_url": "https://example.com/images/headphones-front.jpg,https://example.com/images/headphones-side.jpg"
      }
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "pipelineId": "YOUR_INDEX_ID",
  "dataId": "YOUR_FILE_ID",
  "field": {
    "Product Name": "Wireless Bluetooth Headphones",
    "Publish Time": 1752624000000,
    "Stock Quantity": 1580,
    "Unit Price": 299.99,
    "image_url": "https://example.com/images/headphones-front.jpg,https://example.com/images/headphones-side.jpg"
  }
}
```

<a id="返回字段"></a>

<a id="h-ragapi-add-chunk-dto"></a>

## 返回字段

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-success"></a>

`success`boolean

接口调用是否成功。

<a id="kb-out-message"></a>

`message`string

响应消息，成功时为 `success`。

<a id="kb-out-status"></a>

`status`string

接口返回的状态，成功时为 `SUCCESS`。

<a id="响应示例"></a>

<a id="h-ragapi-add-chunk-resp"></a>

### 响应示例

新增成功返回 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "message": "success",
  "request_id": "56b54481-d259-9ff9-93c1-712897e5d8eb",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-add-chunk-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `400` | 向文档搜索类知识库新增切片时缺少 `dataId`。填入已导入的文件 ID。 |  |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效 |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | 鉴权失败，API Key 无效或缺失 |
