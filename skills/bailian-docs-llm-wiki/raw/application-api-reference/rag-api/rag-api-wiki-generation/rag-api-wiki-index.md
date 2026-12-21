---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-index
---

# 查询 Wiki 总览

查询 Wiki 简介与按页面类型分组的目录条目

<a id="请求"></a>

<a id="h-ragapi-wiki-index-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/index`

<a id="h-ragapi-wiki-index-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

适合渲染知识库的目录首屏。不传 `page_types` 时返回 `SUMMARY`、`ENTITY`、`CONCEPT` 三类分组。

各分组独立统计 `total` 并给出自己的 `next_cursor`；翻页时把目标分组的 `next_cursor` 原样传回 `cursor`，`next_cursor` 为空串表示该分组已无更多数据。条目的 `slug` 可直接用于[查询 Wiki 页面详情](../rag-api-wiki-pages/rag-api-wiki-get-page.md)。

[请求体](#h-ragapi-wiki-index-req) · [请求示例](#h-ragapi-wiki-index-eg) · [返回字段](#h-ragapi-wiki-index-dto) · [响应示例](#h-ragapi-wiki-index-resp) · [错误码](#h-ragapi-wiki-index-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-index-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.groups[]`](#kb-out-data--groups)
-   [`data.groups[].items[]`](#kb-out-data--groups-array--items)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-page_types"></a>

`page_types`array<string>可选

示例值 `["CONCEPT"]`

要返回的页面类型分组，重复取值自动去重。  
不传或传 `[]` 时返回 `SUMMARY`、`ENTITY`、`CONCEPT` 三类分组。  
页面类型取值：  
1\. 摘要页 `SUMMARY`  
2\. 实体页 `ENTITY`  
3\. 概念页 `CONCEPT`  
4\. 总览页 `INDEX`。

<a id="kb-in-limit"></a>

`limit`integer可选

示例值 `1`

每个分组本次最多返回的条数。传 0 或负数按默认值处理。默认 `50`。最大值 200。

<a id="kb-in-cursor"></a>

`cursor`string可选

示例值 `1`

分页游标，首屏不传或传空串。翻页时原样传回上一次响应中目标分组的 `next_cursor`，各分组按同一游标推进。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-index-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="sec-tabs"></a>

<a id="全部分组"></a>

<a id="全部分组-h4"></a>

#### 全部分组

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/index" \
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

<a id="分组翻页"></a>

<a id="分组翻页-h4"></a>

#### 分组翻页

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/index" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "page_types": [
        "CONCEPT"
      ],
      "limit": 1,
      "cursor": "1"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "page_types": [
    "CONCEPT"
  ],
  "limit": 1,
  "cursor": "1"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-index-dto"></a>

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

子字段（3）

<a id="kb-out-data--intro"></a>

`intro`string

data.intro

Wiki 总览的简介文本，尚未生成总览页时为空串。

<a id="kb-out-data--version"></a>

`version`integer

data.version

总览页的当前版本号，不是各目录条目的版本号。尚未生成总览页时为 0。

<a id="kb-out-data--groups"></a>

`groups`array<object>

data.groups

按页面类型分组的目录，无分组时为 `[]`。

子字段（4）

<a id="kb-out-data--groups-array--page_type"></a>

`page_type`string

data.groups\[\].page\_type

该分组对应的页面类型：摘要页 `SUMMARY`、实体页 `ENTITY`、概念页 `CONCEPT`、总览页 `INDEX`。

<a id="kb-out-data--groups-array--total"></a>

`total`integer

data.groups\[\].total

该类型的页面总数，不是本次 `items` 的条数。

<a id="kb-out-data--groups-array--items"></a>

`items`array<object>

data.groups\[\].items

当前分页窗口内的目录条目，无数据时为 `[]`。

子字段（4）

<a id="kb-out-data--groups-array--items-array--slug"></a>

`slug`string

data.groups\[\].items\[\].slug

页面的路径标识，可用于[查询 Wiki 页面详情](../rag-api-wiki-pages/rag-api-wiki-get-page.md)。

<a id="kb-out-data--groups-array--items-array--title"></a>

`title`string

data.groups\[\].items\[\].title

页面标题。

<a id="kb-out-data--groups-array--items-array--summary"></a>

`summary`string

data.groups\[\].items\[\].summary

页面摘要，无摘要时为空串。

<a id="kb-out-data--groups-array--items-array--category_path"></a>

`category_path`array<string>

data.groups\[\].items\[\].category\_path

目录名组成的层级路径，根目录页面为 `[]`。

<a id="kb-out-data--groups-array--next_cursor"></a>

`next_cursor`string

data.groups\[\].next\_cursor

该分组下一页的游标，为空串表示该分组已无更多数据。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-index-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-默认三类分组-tab"></a>

默认三类分组

<a id="code-code-group-3-默认三类分组"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "intro": "本知识库汇总了检索增强生成相关的产品文档与技术概念。",
    "version": 3,
    "groups": [
      {
        "page_type": "SUMMARY",
        "total": 0,
        "items": [],
        "next_cursor": ""
      },
      {
        "page_type": "CONCEPT",
        "total": 2,
        "items": [
          {
            "slug": "concept/rag",
            "title": "检索增强生成",
            "summary": "把检索结果作为上下文交给模型生成回答。",
            "category_path": [
              "技术",
              "检索"
            ]
          },
          {
            "slug": "concept/vector-index",
            "title": "向量索引",
            "summary": "用向量相似度召回相关内容。",
            "category_path": [
              "技术",
              "检索"
            ]
          }
        ],
        "next_cursor": ""
      },
      {
        "page_type": "ENTITY",
        "total": 1,
        "items": [
          {
            "slug": "entity/hangzhou",
            "title": "杭州",
            "summary": "浙江省省会。",
            "category_path": []
          }
        ],
        "next_cursor": ""
      }
    ]
  }
}
```

<a id="fig-code-group-3-指定类型并翻页-tab"></a>

指定类型并翻页

<a id="code-code-group-3-指定类型并翻页"></a>

```json
{
  "request_id": "6d4e8f2a-1b3c-4d5e-8f9a-0b1c2d3e4f5a",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "intro": "本知识库汇总了检索增强生成相关的产品文档与技术概念。",
    "version": 3,
    "groups": [
      {
        "page_type": "CONCEPT",
        "total": 120,
        "items": [
          {
            "slug": "concept/rerank",
            "title": "重排序",
            "summary": "对召回结果重新打分排序。",
            "category_path": [
              "技术",
              "检索"
            ]
          }
        ],
        "next_cursor": "2"
      }
    ]
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-index-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，具体接口与原因见 message |
