---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-revisions
---

# 查询版本列表

分页查询 Wiki 页面的历史版本，按版本号倒序排列

<a id="请求"></a>

<a id="h-ragapi-wiki-list-revisions-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/revisions/list`

<a id="h-ragapi-wiki-list-revisions-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

只返回版本号、标题与产生方式，不含正文。列表不含页面当前版本，当前版本的内容用[查询页面详情](rag-api-wiki-get-page.md)获取，历史版本的正文用[查询版本详情](rag-api-wiki-get-revision.md)按版本号获取。

[请求体](#h-ragapi-wiki-list-revisions-req) · [请求示例](#h-ragapi-wiki-list-revisions-eg) · [返回字段](#h-ragapi-wiki-list-revisions-dto) · [响应示例](#h-ragapi-wiki-list-revisions-resp) · [错误码](#h-ragapi-wiki-list-revisions-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-list-revisions-req"></a>

### 请求体

按字段组查找

-   [`rows[]`](#kb-out-rows)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-slug"></a>

`slug`string必填

示例值 `concept/rag`

页面路径标识，取自[查询页面列表](rag-api-wiki-list-pages.md)。按原样传回，区分大小写。最长 255 字节（UTF-8）。

<a id="kb-in-page_number"></a>

`page_number`integer可选

示例值 `2`

页码，从 1 开始。默认 `1`。取值范围 1-5000。

<a id="kb-in-page_size"></a>

`page_size`integer可选

示例值 `50`

每页条数。默认 `20`。取值范围 1-200。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-list-revisions-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。将 `slug` 换成目标页面路径。

<a id="sec-tabs"></a>

<a id="默认分页"></a>

<a id="默认分页-h4"></a>

#### 默认分页

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/revisions/list" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "slug": "concept/rag"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "slug": "concept/rag"
}
```

<a id="指定页码"></a>

<a id="指定页码-h4"></a>

#### 指定页码

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/revisions/list" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "slug": "concept/rag",
      "page_number": 2,
      "page_size": 50
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "slug": "concept/rag",
  "page_number": 2,
  "page_size": 50
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-list-revisions-dto"></a>

## 返回字段

列表直接返回顶层 `rows`，分页时用 `total_count` 判断匹配记录总数。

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

<a id="kb-out-page_number"></a>

`page_number`integer

当前页码。

<a id="kb-out-page_size"></a>

`page_size`integer

当前每页条数。

<a id="kb-out-total_count"></a>

`total_count`integer

符合条件的历史版本总数。

<a id="kb-out-rows"></a>

`rows`array<object>

历史版本列表，按版本号从大到小排列。不含页面当前版本，无历史版本时为 `[]`。

子字段（4）

<a id="kb-out-rows-array--version"></a>

`version`integer

rows\[\].version

历史版本号。历史版本会被清理，版本号不保证连续。

<a id="kb-out-rows-array--title"></a>

`title`string

rows\[\].title

该版本的页面标题。

<a id="kb-out-rows-array--edit_type"></a>

`edit_type`string

rows\[\].edit\_type

该版本的产生方式：`AUTO` 自动生成、`AGENT` 由 Agent 对话工具修改、`USER` 人工编辑、`REVERT` 回滚产生。

<a id="kb-out-rows-array--edited_at"></a>

`edited_at`integer

rows\[\].edited\_at

该版本的产生时间，毫秒级 Unix 时间戳。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-list-revisions-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-已有历史版本-tab"></a>

已有历史版本

<a id="code-code-group-3-已有历史版本"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "success": true,
  "page_number": 1,
  "page_size": 20,
  "total_count": 2,
  "rows": [
    {
      "version": 2,
      "title": "检索增强生成",
      "edit_type": "USER",
      "edited_at": 1796283147876
    },
    {
      "version": 1,
      "title": "RAG",
      "edit_type": "AUTO",
      "edited_at": 1796280848223
    }
  ]
}
```

<a id="fig-code-group-3-页面尚无历史版本-tab"></a>

页面尚无历史版本

<a id="code-code-group-3-页面尚无历史版本"></a>

```json
{
  "request_id": "6d4e8f2a-1b3c-4d5e-8f9a-0b1c2d3e4f5a",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "success": true,
  "page_number": 1,
  "page_size": 20,
  "total_count": 0,
  "rows": []
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-list-revisions-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPageNotFound` | `slug` 对应的页面不存在 |
