---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats
---

# 查询统计信息

查询 Wiki 页面数、类型分布、链接数与孤立页数

<a id="请求"></a>

<a id="h-ragapi-wiki-stats-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/stats`

<a id="h-ragapi-wiki-stats-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

查询知识库的 Wiki 规模统计。孤立页指没有任何页面链入的页面（不含总览页），可据此补充页面间的引用关系。

[请求体](#h-ragapi-wiki-stats-req) · [请求示例](#h-ragapi-wiki-stats-eg) · [返回字段](#h-ragapi-wiki-stats-dto) · [响应示例](#h-ragapi-wiki-stats-resp) · [错误码](#h-ragapi-wiki-stats-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-stats-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.pages_by_type`](#kb-out-data--pages_by_type)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-stats-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/stats" \
    --data '{
      "index_id": "YOUR_INDEX_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-stats-dto"></a>

## 返回字段

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

响应体中的业务状态码，不代表传输层 HTTP 状态码。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。若错误响应中无此字段，请检查 HTTP 状态码和 `code`。

<a id="kb-out-message"></a>

`message`string

响应消息，成功时为 `success`。

<a id="kb-out-status"></a>

`status`string

请求状态：成功 `SUCCESS`，失败 `ERROR`。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（4）

<a id="kb-out-data--total_pages"></a>

`total_pages`integer

data.total\_pages

页面总数，等于 `pages_by_type` 各项之和。

<a id="kb-out-data--pages_by_type"></a>

`pages_by_type`object

data.pages\_by\_type

各页面类型的页面数。只包含实际存在页面的类型，未出现的类型按 0 处理；尚无页面时为 `{}`。

子字段（4）

<a id="kb-out-data--pages_by_type--SUMMARY"></a>

`SUMMARY`integer

data.pages\_by\_type.SUMMARY

摘要页数量。

<a id="kb-out-data--pages_by_type--ENTITY"></a>

`ENTITY`integer

data.pages\_by\_type.ENTITY

实体页数量。

<a id="kb-out-data--pages_by_type--CONCEPT"></a>

`CONCEPT`integer

data.pages\_by\_type.CONCEPT

概念页数量。

<a id="kb-out-data--pages_by_type--INDEX"></a>

`INDEX`integer

data.pages\_by\_type.INDEX

总览页数量。

<a id="kb-out-data--total_links"></a>

`total_links`integer

data.total\_links

链接总数，等于各页面链出数之和。

<a id="kb-out-data--orphan_count"></a>

`orphan_count`integer

data.orphan\_count

孤立页数量，即没有任何页面链入的页面数，不含 `INDEX` 类型页面。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-stats-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-已有生成页面-tab"></a>

已有生成页面

<a id="code-code-group-2-已有生成页面"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "total_pages": 24,
    "pages_by_type": {
      "SUMMARY": 3,
      "ENTITY": 12,
      "CONCEPT": 8,
      "INDEX": 1
    },
    "total_links": 57,
    "orphan_count": 2
  }
}
```

<a id="fig-code-group-2-尚未生成页面-tab"></a>

尚未生成页面

<a id="code-code-group-2-尚未生成页面"></a>

```json
{
  "request_id": "6d4e8f2a-1b3c-4d5e-8f9a-0b1c2d3e4f5a",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "total_pages": 0,
    "pages_by_type": {},
    "total_links": 0,
    "orphan_count": 0
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-stats-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，具体接口与原因见 message |
