---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-create-page
---

# 新建页面

在知识库中新建一个 Wiki 页面

<a id="请求"></a>

<a id="h-ragapi-wiki-create-page-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/create`

<a id="h-ragapi-wiki-create-page-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

成功返回新建后的完整页面，版本号为 1。可手动新建的只有概念页与实体页，摘要页与总览页由生成产出。

页面创建后立即参与 Wiki 检索。修改已有页面用[更新页面](rag-api-wiki-update-page.md)。

[请求体](#h-ragapi-wiki-create-page-req) · [请求示例](#h-ragapi-wiki-create-page-eg) · [返回字段](#h-ragapi-wiki-create-page-dto) · [响应示例](#h-ragapi-wiki-create-page-resp) · [错误码](#h-ragapi-wiki-create-page-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-create-page-req"></a>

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

示例值 `concept/rerank`

页面路径标识，知识库内唯一，创建后不可修改。  
只允许字母、数字与连字符，可用单个 `/` 分段，`/` 不能出现在首尾、也不能连续。  
区分大小写，建议全小写：正文链接中的目标会归一为小写。  
最长 255 字节（UTF-8）。

<a id="kb-in-title"></a>

`title`string必填

示例值 `重排序`

页面标题，不能为空白。最长 512 字节（UTF-8）。

<a id="kb-in-page_type"></a>

`page_type`string必填

示例值 `CONCEPT`

页面类型取值：  
1\. 概念页 `CONCEPT`  
2\. 实体页 `ENTITY`，取值大小写敏感  
摘要页与总览页由生成产出，不接受手动新建。

<a id="kb-in-content"></a>

`content`string可选

页面正文，Markdown 格式，不传即无正文。  
用 `[[slug]]` 或 `[[slug|显示文字]]` 指向其他页面，这些链接构成页面链接关系。  
最长 50000 字符。

<a id="kb-in-summary"></a>

`summary`string可选

示例值 `对召回结果按相关性重新排序。`

页面摘要，不传即无摘要。最长 2000 字符。

<a id="kb-in-folder_id"></a>

`folder_id`string可选

示例值 `cbb27b51-5a37-4fc9-9959-17276307a8f9`

所属目录 ID，取自[查询 Wiki 目录列表](../rag-api-wiki-generation/rag-api-wiki-list-folders.md)。不传或传空串落在根目录。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-create-page-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="sec-tabs"></a>

<a id="概念页"></a>

<a id="概念页-h4"></a>

#### 概念页

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/create" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "slug": "concept/rerank",
      "title": "重排序",
      "page_type": "CONCEPT",
      "summary": "对召回结果按相关性重新排序。",
      "content": "# 重排序\n\n先召回候选，再用重排序模型对候选打分排序，取分数最高的若干条交给 [[concept/rag|检索增强生成]]。",
      "folder_id": "YOUR_FOLDER_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "slug": "concept/rerank",
  "title": "重排序",
  "page_type": "CONCEPT",
  "summary": "对召回结果按相关性重新排序。",
  "content": "# 重排序\n\n先召回候选，再用重排序模型对候选打分排序，取分数最高的若干条交给 [[concept/rag|检索增强生成]]。",
  "folder_id": "YOUR_FOLDER_ID"
}
```

<a id="实体页"></a>

<a id="实体页-h4"></a>

#### 实体页

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/create" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "slug": "entity/hangzhou",
      "title": "杭州",
      "page_type": "ENTITY",
      "content": "杭州是浙江省省会。"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "slug": "entity/hangzhou",
  "title": "杭州",
  "page_type": "ENTITY",
  "content": "杭州是浙江省省会。"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-create-page-dto"></a>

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

新建页面的版本号为 1。更新页面时，传入编辑前读取的当前版本号。

<a id="kb-out-data--updated_at"></a>

`updated_at`integer

data.updated\_at

最后更新时间，毫秒级 Unix 时间戳。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-create-page-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-新建概念页-tab"></a>

新建概念页

<a id="code-code-group-3-新建概念页"></a>

```json
{
  "request_id": "5b0d81f3-27a9-94c6-8e13-0f7b4a2d6951",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "wiki_page_id": "9a4c1e70-52b8-4d3f-9e61-7c05a2b8d413",
    "slug": "concept/rerank",
    "parent_slug": "",
    "title": "重排序",
    "page_type": "CONCEPT",
    "summary": "对召回结果按相关性重新排序。",
    "aliases": [],
    "content": "# 重排序\n\n先召回候选，再用重排序模型对候选打分排序，取分数最高的若干条交给 [[concept/rag|检索增强生成]]。",
    "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
    "category_path": [
      "技术",
      "检索"
    ],
    "out_links": [
      "concept/rag"
    ],
    "in_links": [],
    "version": 1,
    "updated_at": 1796283147876
  }
}
```

<a id="fig-code-group-3-在根目录新建实体页-tab"></a>

在根目录新建实体页

<a id="code-code-group-3-在根目录新建实体页"></a>

```json
{
  "request_id": "2c6f90b4-83d1-95a7-b0e4-1d8c5f3a7602",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "wiki_page_id": "4e8b03d7-91c5-4a62-8f70-3b9d16e0c582",
    "slug": "entity/hangzhou",
    "parent_slug": "",
    "title": "杭州",
    "page_type": "ENTITY",
    "summary": "",
    "aliases": [],
    "content": "杭州是浙江省省会。",
    "folder_id": "",
    "category_path": [],
    "out_links": [],
    "in_links": [],
    "version": 1,
    "updated_at": 1796284723678
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-create-page-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、`slug` 格式非法、`page_type` 不在可新建取值内或长度越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPageAlreadyExist` | `slug` 已被占用，换一个 `slug` 或改为更新已有页面 |
| 400 | `Index.WikiFolderNotFound` | `folder_id` 对应的目录不存在 |
| 409 | `Index.WikiGenerationInProgress` | 知识库正在生成 Wiki，生成完成后再编辑页面 |
| 409 | `Index.WikiPageConflictUnknown` | 其他写入冲突，`message` 给出具体原因 |
| 408 | `Index.WikiOperationTimeout` | 操作超时、结果未确认，先刷新页面状态再决定是否重试 |
| 408 | `Index.WikiPageWriteTimeout` | 等待写入结果超时、结果未确认，先刷新页面状态再决定是否重试 |
| 502 | `Index.WikiPageSyncFailed` | 变更已回滚、未保存，可直接重试 |
| 502 | `Index.WikiPageSyncUnconfirmed` | 变更是否生效未确认，先刷新页面状态再决定是否重试 |
