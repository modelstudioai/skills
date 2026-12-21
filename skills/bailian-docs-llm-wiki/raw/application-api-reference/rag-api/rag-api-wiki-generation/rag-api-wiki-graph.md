---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph
---

# 查询链接图谱

查询 Wiki 页面之间的链接关系与图谱规模

<a id="请求"></a>

<a id="h-ragapi-wiki-graph-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/graph`

<a id="h-ragapi-wiki-graph-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

返回节点、有向连边与规模统计。`OVERVIEW` 模式返回全库概览，`CENTERED` 模式只返回 `center_slug` 周边指定层数内的页面。

节点数达到 `limit` 时图谱会被截断，`data.meta.truncated` 为 `true`；需要完整子图时调大 `limit` 或改用 `CENTERED` 模式缩小范围。节点的 `slug` 可直接用于[查询 Wiki 页面详情](../rag-api-wiki-pages/rag-api-wiki-get-page.md)。

[请求体](#h-ragapi-wiki-graph-req) · [请求示例](#h-ragapi-wiki-graph-eg) · [返回字段](#h-ragapi-wiki-graph-dto) · [响应示例](#h-ragapi-wiki-graph-resp) · [错误码](#h-ragapi-wiki-graph-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-graph-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.nodes[]`](#kb-out-data--nodes)
-   [`data.edges[]`](#kb-out-data--edges)
-   [`data.meta`](#kb-out-data--meta)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-mode"></a>

`mode`string可选

默认值为 `OVERVIEW`。

示例值 `CENTERED`

图谱模式。`OVERVIEW` 返回全库概览，`CENTERED` 只返回 `center_slug` 周边指定层数内的页面。

<a id="kb-in-center_slug"></a>

`center_slug`string条件必填

示例值 `concept/rag`

中心页面的路径标识，`mode` 为 `CENTERED` 时必填，其他模式忽略该字段。最长 255 字节（UTF-8）。

<a id="kb-in-depth"></a>

`depth`integer可选

示例值 `2`

从中心页面向外扩展的层数，仅 `CENTERED` 模式生效。其他模式下取值同样校验，越界会报错。默认 `1`。取值范围 1-3。

<a id="kb-in-page_types"></a>

`page_types`array<string>可选

只保留这些类型的节点，不传或传 `[]` 表示全部类型，重复取值自动去重。  
页面类型取值：  
1\. 摘要页 `SUMMARY`  
2\. 实体页 `ENTITY`  
3\. 概念页 `CONCEPT`  
4\. 总览页 `INDEX`。

<a id="kb-in-limit"></a>

`limit`integer可选

示例值 `200`

返回节点数上限。达到上限时图谱被截断，`data.meta.truncated` 为 `true`。默认 `500`。取值范围 1-2000。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-graph-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。指定页面时，请将示例路径换成实际的 `slug`。

<a id="sec-tabs"></a>

<a id="全库"></a>

<a id="全库-h4"></a>

#### 全库

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/graph" \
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

<a id="两跳关系"></a>

<a id="两跳关系-h4"></a>

#### 两跳关系

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/graph" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "mode": "CENTERED",
      "center_slug": "concept/rag",
      "depth": 2,
      "limit": 2
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "mode": "CENTERED",
  "center_slug": "concept/rag",
  "depth": 2,
  "limit": 2
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-graph-dto"></a>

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

<a id="kb-out-data--nodes"></a>

`nodes`array<object>

data.nodes

图谱节点，无节点时为 `[]`。

子字段（4）

<a id="kb-out-data--nodes-array--slug"></a>

`slug`string

data.nodes\[\].slug

页面的路径标识，可用于[查询 Wiki 页面详情](../rag-api-wiki-pages/rag-api-wiki-get-page.md)。

<a id="kb-out-data--nodes-array--title"></a>

`title`string

data.nodes\[\].title

页面标题。

<a id="kb-out-data--nodes-array--page_type"></a>

`page_type`string

data.nodes\[\].page\_type

页面类型：摘要页 `SUMMARY`、实体页 `ENTITY`、概念页 `CONCEPT`、总览页 `INDEX`。

<a id="kb-out-data--nodes-array--link_count"></a>

`link_count`integer

data.nodes\[\].link\_count

该页面链入与链出数之和，可能大于本次返回的连边数。

<a id="kb-out-data--edges"></a>

`edges`array<object>

data.edges

图谱连边，方向为 `source` 链向 `target`。只返回两端都在 `nodes` 中的连边，无连边时为 `[]`。

子字段（2）

<a id="kb-out-data--edges-array--source"></a>

`source`string

data.edges\[\].source

链出页面的路径标识。

<a id="kb-out-data--edges-array--target"></a>

`target`string

data.edges\[\].target

被链入页面的路径标识。

<a id="kb-out-data--meta"></a>

`meta`object

data.meta子字段（3）

<a id="kb-out-data--meta--total"></a>

`total`integer

data.meta.total

知识库中符合 `page_types` 筛选的页面总数，不是本次子图的节点数。

<a id="kb-out-data--meta--returned"></a>

`returned`integer

data.meta.returned

本次实际返回的节点数。

<a id="kb-out-data--meta--truncated"></a>

`truncated`boolean

data.meta.truncated

为 `true` 表示本次返回未覆盖完整图谱，可调大 `limit` 或改用 `CENTERED` 模式缩小范围。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-graph-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-全库概览-tab"></a>

全库概览

<a id="code-code-group-3-全库概览"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "nodes": [
      {
        "slug": "concept/rag",
        "title": "检索增强生成",
        "page_type": "CONCEPT",
        "link_count": 5
      },
      {
        "slug": "concept/vector-index",
        "title": "向量索引",
        "page_type": "CONCEPT",
        "link_count": 3
      }
    ],
    "edges": [
      {
        "source": "concept/rag",
        "target": "concept/vector-index"
      }
    ],
    "meta": {
      "total": 2,
      "returned": 2,
      "truncated": false
    }
  }
}
```

<a id="fig-code-group-3-以页面为中心展开两层-tab"></a>

以页面为中心展开两层

<a id="code-code-group-3-以页面为中心展开两层"></a>

```json
{
  "request_id": "6d4e8f2a-1b3c-4d5e-8f9a-0b1c2d3e4f5a",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "nodes": [
      {
        "slug": "concept/rag",
        "title": "检索增强生成",
        "page_type": "CONCEPT",
        "link_count": 5
      },
      {
        "slug": "entity/hangzhou",
        "title": "杭州",
        "page_type": "ENTITY",
        "link_count": 1
      }
    ],
    "edges": [
      {
        "source": "concept/rag",
        "target": "entity/hangzhou"
      }
    ],
    "meta": {
      "total": 24,
      "returned": 2,
      "truncated": true
    }
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-graph-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPageNotFound` | `center_slug` 对应的页面不存在 |
| 400 | `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，具体接口与原因见 message |
