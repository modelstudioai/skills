---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-revision
---

# 查询版本详情

按版本号查询 Wiki 页面某个历史版本的详情

<a id="请求"></a>

<a id="h-ragapi-wiki-get-revision-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/revisions/get`

<a id="h-ragapi-wiki-get-revision-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

版本号从[查询版本列表](rag-api-wiki-list-revisions.md)获取，历史版本会被清理，版本号不保证连续。

只能查询历史版本，传入页面当前版本号会返回 `Index.WikiRevisionNotFound`；当前版本的内容用[查询页面详情](rag-api-wiki-get-page.md)获取。响应只含该版本自身保存的内容，不含来源文档、目录与页面链接。

[请求体](#h-ragapi-wiki-get-revision-req) · [请求示例](#h-ragapi-wiki-get-revision-eg) · [返回字段](#h-ragapi-wiki-get-revision-dto) · [响应示例](#h-ragapi-wiki-get-revision-resp) · [错误码](#h-ragapi-wiki-get-revision-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-get-revision-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-slug"></a>

`slug`string必填

示例值 `concept/rag`

页面路径标识，取自[查询页面列表](rag-api-wiki-list-pages.md)。按原样传回，区分大小写。最长 255 字节（UTF-8）。

<a id="kb-in-version"></a>

`version`integer必填

示例值 `1`

要查询的历史版本号，取自[查询版本列表](rag-api-wiki-list-revisions.md)。最小值 1。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-get-revision-eg"></a>

### 请求示例

从版本列表的 `rows[].version` 选择历史版本。

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。将 `slug` 换成目标页面路径。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/revisions/get" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "slug": "concept/rag",
      "version": 1
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "slug": "concept/rag",
  "version": 1
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-get-revision-dto"></a>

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

子字段（9）

<a id="kb-out-data--slug"></a>

`slug`string

data.slug

页面路径标识。

<a id="kb-out-data--version"></a>

`version`integer

data.version

该历史版本的版本号。

<a id="kb-out-data--title"></a>

`title`string

data.title

该版本的页面标题。

<a id="kb-out-data--page_type"></a>

`page_type`string

data.page\_type

该版本的页面类型：摘要页 `SUMMARY`、实体页 `ENTITY`、概念页 `CONCEPT`、总览页 `INDEX`。

<a id="kb-out-data--summary"></a>

`summary`string

data.summary

该版本的页面摘要，无摘要时为空串。

<a id="kb-out-data--content"></a>

`content`string

data.content

该版本的页面正文，Markdown 格式，无正文时为空串。

<a id="kb-out-data--aliases"></a>

`aliases`array<string>

data.aliases

该版本的页面别名，无别名时为 `[]`。

<a id="kb-out-data--edit_type"></a>

`edit_type`string

data.edit\_type

该版本的产生方式：`AUTO` 自动生成、`AGENT` 由 Agent 对话工具修改、`USER` 人工编辑、`REVERT` 回滚产生。

<a id="kb-out-data--edited_at"></a>

`edited_at`integer

data.edited\_at

该版本的产生时间，毫秒级 Unix 时间戳。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-get-revision-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-自动生成版本-tab"></a>

自动生成版本

<a id="code-code-group-2-自动生成版本"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "slug": "concept/rag",
    "version": 1,
    "title": "RAG",
    "page_type": "CONCEPT",
    "summary": "检索增强生成的基本概念。",
    "edit_type": "AUTO",
    "edited_at": 1796280848223,
    "content": "# RAG\n\n检索增强生成先从知识库取回相关内容，再交给模型生成回答。",
    "aliases": [
      "RAG"
    ]
  }
}
```

<a id="fig-code-group-2-人工编辑版本-tab"></a>

人工编辑版本

<a id="code-code-group-2-人工编辑版本"></a>

```json
{
  "request_id": "7f2c9d41-8a5b-4c6d-9e0f-1a2b3c4d5e6f",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "slug": "concept/rag",
    "version": 2,
    "title": "检索增强生成",
    "page_type": "CONCEPT",
    "summary": "先检索再生成的问答范式。",
    "edit_type": "USER",
    "edited_at": 1796283147876,
    "content": "# 检索增强生成\n\n先从知识库检索相关切片，再交给模型生成回答。",
    "aliases": [
      "RAG"
    ]
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-get-revision-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPageNotFound` | `slug` 对应的页面不存在 |
| 400 | `Index.WikiRevisionNotFound` | `version` 对应的历史版本不存在、已被清理，或为页面当前版本 |
| 400 | `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，具体接口与原因见 message |
