---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-page
---

# 查询页面详情

按 slug 查询 Wiki 页面的正文、摘要与来源文档

<a id="请求"></a>

<a id="h-ragapi-wiki-get-page-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/get`

<a id="h-ragapi-wiki-get-page-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

`slug` 从[查询页面列表](rag-api-wiki-list-pages.md)获取。

[请求体](#h-ragapi-wiki-get-page-req) · [请求示例](#h-ragapi-wiki-get-page-eg) · [返回字段](#h-ragapi-wiki-get-page-dto) · [响应示例](#h-ragapi-wiki-get-page-resp) · [错误码](#h-ragapi-wiki-get-page-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-get-page-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.source_docs[]`](#kb-out-data--source_docs)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-slug"></a>

`slug`string必填

示例值 `concept/rag`

页面路径标识，取自[查询页面列表](rag-api-wiki-list-pages.md)。按原样传回，区分大小写。最长 255 字节（UTF-8）。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-get-page-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。将 `slug` 换成目标页面路径。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/get" \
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

<a id="返回字段"></a>

<a id="h-ragapi-wiki-get-page-dto"></a>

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

子字段（16）

<a id="kb-out-data--wiki_page_id"></a>

`wiki_page_id`string

data.wiki\_page\_id

页面 ID，页面的稳定标识。更新、删除与回滚页面时与 `slug` 一起回传，两者必须对应同一页面，不匹配时返回 `Index.WikiPageVersionConflict`。

<a id="kb-out-data--slug"></a>

`slug`string

data.slug

页面路径标识，知识库内唯一。

<a id="kb-out-data--title"></a>

`title`string

data.title

页面标题。

<a id="kb-out-data--page_type"></a>

`page_type`string

data.page\_type

页面类型：摘要页 `SUMMARY`、实体页 `ENTITY`、概念页 `CONCEPT`、总览页 `INDEX`。

<a id="kb-out-data--summary"></a>

`summary`string

data.summary

页面摘要，无摘要时为空串。

<a id="kb-out-data--content"></a>

`content`string

data.content

页面正文，Markdown 格式，无正文时为空串。

<a id="kb-out-data--aliases"></a>

`aliases`array<string>

data.aliases

页面别名，无别名时为 `[]`。

<a id="kb-out-data--folder_id"></a>

`folder_id`string

data.folder\_id

所在目录 ID。根目录页面不返回该字段。

<a id="kb-out-data--category_path"></a>

`category_path`array<string>

data.category\_path

目录名组成的层级路径，如 `["技术", "检索"]`。根目录页面为 `[]`。

<a id="kb-out-data--out_links"></a>

`out_links`array<string>

data.out\_links

本页链出的页面 slug，无链出时为 `[]`。

<a id="kb-out-data--in_links"></a>

`in_links`array<string>

data.in\_links

链入本页的页面 slug，无链入时为 `[]`。

<a id="kb-out-data--source_docs"></a>

`source_docs`array<object>

data.source\_docs

生成该页面的来源文档，已去重，不含文档原文。无来源时为 `[]`。

子字段（2）

<a id="kb-out-data--source_docs-array--doc_id"></a>

`doc_id`string

data.source\_docs\[\].doc\_id

来源文档 ID。

<a id="kb-out-data--source_docs-array--doc_name"></a>

`doc_name`string

data.source\_docs\[\].doc\_name

来源文档名称，文档无名时不返回该字段。

<a id="kb-out-data--version"></a>

`version`integer

data.version

当前版本号，从 1 起。更新、删除与回滚页面时需回传该值做并发校验。

<a id="kb-out-data--edit_type"></a>

`edit_type`string

data.edit\_type

当前版本的产生方式：`AUTO` 自动生成、`AGENT` 由 Agent 对话工具修改、`USER` 人工编辑、`REVERT` 回滚产生。

<a id="kb-out-data--created_at"></a>

`created_at`integer

data.created\_at

创建时间，毫秒级 Unix 时间戳。

<a id="kb-out-data--updated_at"></a>

`updated_at`integer

data.updated\_at

最后更新时间，毫秒级 Unix 时间戳。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-get-page-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-子目录页面-tab"></a>

子目录页面

<a id="code-code-group-2-子目录页面"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "wiki_page_id": "bdc0a783-68e6-4de5-ab82-65e5c46a6706",
    "slug": "concept/rag",
    "title": "检索增强生成",
    "page_type": "CONCEPT",
    "summary": "把检索结果作为上下文交给模型生成回答。",
    "content": "# 检索增强生成\n\n先从知识库检索相关内容，再交给模型生成回答。",
    "aliases": [
      "RAG"
    ],
    "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
    "category_path": [
      "技术",
      "检索"
    ],
    "out_links": [
      "concept/vector-index"
    ],
    "in_links": [
      "summary/product-doc"
    ],
    "source_docs": [
      {
        "doc_id": "file_abc_123",
        "doc_name": "产品文档.pdf"
      }
    ],
    "version": 2,
    "edit_type": "USER",
    "created_at": 1796280848223,
    "updated_at": 1796283147876
  }
}
```

<a id="fig-code-group-2-根目录页面-tab"></a>

根目录页面

<a id="code-code-group-2-根目录页面"></a>

```json
{
  "request_id": "6d4e8f2a-1b3c-4d5e-8f9a-0b1c2d3e4f5a",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "wiki_page_id": "531537a2-f468-4429-ae85-9602967b86ad",
    "slug": "entity/hangzhou",
    "title": "杭州",
    "page_type": "ENTITY",
    "summary": "浙江省省会。",
    "content": "杭州是浙江省省会。",
    "aliases": [],
    "category_path": [],
    "out_links": [],
    "in_links": [],
    "source_docs": [],
    "version": 1,
    "edit_type": "AUTO",
    "created_at": 1796284723678,
    "updated_at": 1796284723678
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-get-page-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPageNotFound` | `slug` 对应的页面不存在 |
