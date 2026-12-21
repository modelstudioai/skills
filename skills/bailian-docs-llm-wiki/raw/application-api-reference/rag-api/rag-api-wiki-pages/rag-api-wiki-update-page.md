---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-update-page
---

# 更新页面

更新 Wiki 页面的标题、摘要或正文

<a id="请求"></a>

<a id="h-ragapi-wiki-update-page-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/update`

<a id="h-ragapi-wiki-update-page-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

成功返回更新后的完整页面。三项可选字段各自独立：不传保持原值，摘要与正文传空串表示清空。页面类型、别名与所在目录不可修改；`slug` 与 `wiki_page_id` 一起定位页面，两者必须对应同一页面，`slug` 不能用于改名。

`version` 用于并发校验：传入的必须是编辑前读到的当前版本号，页面在此期间被改过则本次更新被拒绝，需重新读取最新版本再提交。传入内容与页面当前内容完全一致时不产生新版本。

[请求体](#h-ragapi-wiki-update-page-req) · [请求示例](#h-ragapi-wiki-update-page-eg) · [返回字段](#h-ragapi-wiki-update-page-dto) · [响应示例](#h-ragapi-wiki-update-page-resp) · [错误码](#h-ragapi-wiki-update-page-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-update-page-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-wiki_page_id"></a>

`wiki_page_id`string必填

示例值 `bdc0a783-68e6-4de5-ab82-65e5c46a6706`

页面 ID，取自[查询页面列表](rag-api-wiki-list-pages.md)或[查询页面详情](rag-api-wiki-get-page.md)。  
与 `slug` 必须对应同一页面，不匹配时返回 `Index.WikiPageVersionConflict`。

<a id="kb-in-slug"></a>

`slug`string必填

示例值 `concept/rag`

页面路径标识，与 `wiki_page_id` 一起定位页面，两者必须对应同一页面，不能用于改名。最长 255 字节（UTF-8）。

<a id="kb-in-version"></a>

`version`integer必填

示例值 `2`

编辑前从[查询页面详情](rag-api-wiki-get-page.md)读到的当前版本号，用于并发校验。与页面实际版本不一致时拒绝本次更新。最小值 1。

<a id="kb-in-title"></a>

`title`string可选

页面标题。不传保持原值，传了就不能是空白。最长 512 字节（UTF-8）。

<a id="kb-in-summary"></a>

`summary`string可选

示例值 \`\`

页面摘要。不传保持原值，传空串表示清空。最长 2000 字符。

<a id="kb-in-content"></a>

`content`string可选

页面正文，Markdown 格式。  
不传保持原值，传空串表示清空。  
传了就会按新正文中的 `[[slug]]` 或 `[[slug|显示文字]]` 重算页面链接关系。  
最长 50000 字符。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-update-page-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。请用同一次[查询页面详情](rag-api-wiki-get-page.md)返回的页面 ID、`slug` 和当前版本号替换示例值。

<a id="sec-tabs"></a>

<a id="修改正文"></a>

<a id="修改正文-h4"></a>

#### 修改正文

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/update" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "wiki_page_id": "YOUR_WIKI_PAGE_ID",
      "slug": "concept/rag",
      "version": 2,
      "content": "# 检索增强生成\n\n先从知识库检索相关内容，再交给模型生成回答。检索结果可用 [[concept/rerank|重排序]] 进一步筛选。"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "wiki_page_id": "YOUR_WIKI_PAGE_ID",
  "slug": "concept/rag",
  "version": 2,
  "content": "# 检索增强生成\n\n先从知识库检索相关内容，再交给模型生成回答。检索结果可用 [[concept/rerank|重排序]] 进一步筛选。"
}
```

<a id="清空摘要"></a>

<a id="清空摘要-h4"></a>

#### 清空摘要

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/update" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "wiki_page_id": "YOUR_WIKI_PAGE_ID",
      "slug": "concept/rag",
      "version": 2,
      "summary": ""
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "wiki_page_id": "YOUR_WIKI_PAGE_ID",
  "slug": "concept/rag",
  "version": 2,
  "summary": ""
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-update-page-dto"></a>

## 返回字段

若收到 HTTP 409 和 `Index.WikiPageVersionConflict`，请[重新读取页面](rag-api-wiki-get-page.md)，对比最新正文，合并修改后用最新版本号重试。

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

子字段（14）

<a id="kb-out-data--wiki_page_id"></a>

`wiki_page_id`string

data.wiki\_page\_id

页面 ID，页面的稳定标识。更新、删除与回滚页面时与 `slug` 一起回传，两者必须对应同一页面，不匹配时返回 `Index.WikiPageVersionConflict`。

<a id="kb-out-data--slug"></a>

`slug`string

data.slug

页面路径标识，知识库内唯一，按原样传回即可。

<a id="kb-out-data--parent_slug"></a>

`parent_slug`string

data.parent\_slug

父页面的 `slug`，没有父页面时为空串。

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

<a id="kb-out-data--aliases"></a>

`aliases`array<string>

data.aliases

页面别名，无别名时为 `[]`。

<a id="kb-out-data--content"></a>

`content`string

data.content

页面正文，Markdown 格式，无正文时为空串。

<a id="kb-out-data--folder_id"></a>

`folder_id`string

data.folder\_id

所在目录 ID，根目录页面为空串。

<a id="kb-out-data--category_path"></a>

`category_path`array<string>

data.category\_path

目录名组成的层级路径，如 `["技术", "检索"]`。根目录页面为 `[]`。

<a id="kb-out-data--out_links"></a>

`out_links`array<string>

data.out\_links

本页链出的页面 `slug`，无链出时为 `[]`。

<a id="kb-out-data--in_links"></a>

`in_links`array<string>

data.in\_links

链入本页的页面 `slug`，无链入时为 `[]`。

<a id="kb-out-data--version"></a>

`version`integer

data.version

页面当前版本号。新建时为 1，修改内容或回滚后递增。更新页面时，如果只提交必填标识和当前版本号，版本号保持不变。回滚返回新生成的版本号。

<a id="kb-out-data--updated_at"></a>

`updated_at`integer

data.updated\_at

最后更新时间，毫秒级 Unix 时间戳。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-update-page-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-修改正文-tab"></a>

修改正文

<a id="code-code-group-3-修改正文"></a>

```json
{
  "request_id": "7a3e05c9-46b8-91d2-8c70-5f1a9b3e2864",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "wiki_page_id": "bdc0a783-68e6-4de5-ab82-65e5c46a6706",
    "slug": "concept/rag",
    "parent_slug": "",
    "title": "检索增强生成",
    "page_type": "CONCEPT",
    "summary": "把检索结果作为上下文交给模型生成回答。",
    "aliases": [
      "RAG"
    ],
    "content": "# 检索增强生成\n\n先从知识库检索相关内容，再交给模型生成回答。检索结果可用 [[concept/rerank|重排序]] 进一步筛选。",
    "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
    "category_path": [
      "技术",
      "检索"
    ],
    "out_links": [
      "concept/rerank"
    ],
    "in_links": [
      "summary/product-doc"
    ],
    "version": 3,
    "updated_at": 1796285901233
  }
}
```

<a id="fig-code-group-3-清空摘要-tab"></a>

清空摘要

<a id="code-code-group-3-清空摘要"></a>

```json
{
  "request_id": "1b8d62f4-09a7-93c5-b6e1-4d2c8a0f5739",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "wiki_page_id": "bdc0a783-68e6-4de5-ab82-65e5c46a6706",
    "slug": "concept/rag",
    "parent_slug": "",
    "title": "检索增强生成",
    "page_type": "CONCEPT",
    "summary": "",
    "aliases": [
      "RAG"
    ],
    "content": "# 检索增强生成\n\n先从知识库检索相关内容，再交给模型生成回答。",
    "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
    "category_path": [
      "技术",
      "检索"
    ],
    "out_links": [],
    "in_links": [
      "summary/product-doc"
    ],
    "version": 3,
    "updated_at": 1796285901233
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-update-page-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、`title` 传了空白或长度越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPageNotFound` | `wiki_page_id` 对应的页面不存在 |
| 409 | `Index.WikiGenerationInProgress` | 知识库正在生成 Wiki，生成完成后再编辑页面 |
| 409 | `Index.WikiPageVersionConflict` | `version` 与页面当前版本不一致，或 `slug` 与 `wiki_page_id` 不匹配。重新[读取页面详情](rag-api-wiki-get-page.md)，核对目标页面。用同一次响应中的 `data.wiki_page_id`、`data.slug` 和 `data.version` 分别填写 `wiki_page_id`、`slug` 和 `version`，确认变更后再提交 |
| 409 | `Index.WikiPageSourceEvidenceConflict` | 页面的来源文档不在生成完成状态，等该文档生成完成后再编辑 |
| 409 | `Index.WikiPageConflictUnknown` | 其他写入冲突，`message` 给出具体原因 |
| 408 | `Index.WikiOperationTimeout` | 操作超时、结果未确认，先刷新页面状态再决定是否重试 |
| 408 | `Index.WikiPageWriteTimeout` | 等待写入结果超时、结果未确认，先刷新页面状态再决定是否重试 |
| 502 | `Index.WikiPageSyncFailed` | 变更已回滚、未保存，可直接重试 |
| 502 | `Index.WikiPageSyncUnconfirmed` | 变更是否生效未确认，先刷新页面状态再决定是否重试 |
