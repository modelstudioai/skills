---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-pages
---

# 查询页面列表

分页查询知识库的 Wiki 页面，支持类型、目录与关键词过滤

<a id="请求"></a>

<a id="h-ragapi-wiki-list-pages-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/list`

<a id="h-ragapi-wiki-list-pages-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

分页查询指定知识库的 Wiki 页面，支持按页面类型、目录与关键词过滤，并按更新时间、创建时间、标题或页面类型排序。列表不返回正文，正文用[查询页面详情](rag-api-wiki-get-page.md)按 `slug` 获取。

[请求体](#h-ragapi-wiki-list-pages-req) · [请求示例](#h-ragapi-wiki-list-pages-eg) · [返回字段](#h-ragapi-wiki-list-pages-dto) · [响应示例](#h-ragapi-wiki-list-pages-resp) · [错误码](#h-ragapi-wiki-list-pages-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-list-pages-req"></a>

### 请求体

按字段组查找

-   [`rows[]`](#kb-out-rows)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-page_types"></a>

`page_types`array<string>可选

示例值 `["CONCEPT"]`

按页面类型过滤，不传或传空数组表示全部类型。  
四类页面取值：  
1\. 摘要页 `SUMMARY`  
2\. 实体页 `ENTITY`  
3\. 概念页 `CONCEPT`  
4\. 总览页 `INDEX`  
取值大小写敏感，重复取值会被去重。

<a id="kb-in-folder_id"></a>

`folder_id`string可选

示例值 \`\`

按目录过滤，只返回该目录的直属页面，不含子目录。  
不传表示全部目录，空串表示只查根目录，两者语义不同。  
目录 ID 从[查询 Wiki 目录列表](../rag-api-wiki-generation/rag-api-wiki-list-folders.md)获取。

<a id="kb-in-query"></a>

`query`string可选

示例值 `检索`

关键词，对页面标题、正文与别名做不区分大小写的包含匹配，不匹配摘要。  
与其他过滤条件为 AND 关系。  
不传或传空白表示不过滤。  
最长 1024 字节（UTF-8）。

<a id="kb-in-sort_by"></a>

`sort_by`string可选

默认值为 `UPDATED_AT`。

排序字段取值：  
1\. `UPDATED_AT` 按最后更新时间  
2\. `CREATED_AT` 按创建时间  
3\. `TITLE` 按标题  
4\. `PAGE_TYPE` 按页面类型  
取值大小写敏感。

<a id="kb-in-sort_order"></a>

`sort_order`string可选

默认值为 `DESC`。

排序方向取值：  
1\. `DESC` 降序  
2\. `ASC` 升序  
取值大小写敏感。

<a id="kb-in-page_number"></a>

`page_number`integer可选

示例值 `1`

页码。大于总页数时返回空 `rows`，不报错。默认 `1`。取值范围 1-5000。

<a id="kb-in-page_size"></a>

`page_size`integer可选

示例值 `10`

每页 1–200 条，默认 20。超出范围会报错。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-list-pages-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="sec-tabs"></a>

<a id="关键词与类型"></a>

<a id="关键词与类型-h4"></a>

#### 关键词与类型

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/list" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "query": "检索",
      "page_types": [
        "CONCEPT"
      ],
      "page_number": 1,
      "page_size": 10
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "检索",
  "page_types": [
    "CONCEPT"
  ],
  "page_number": 1,
  "page_size": 10
}
```

<a id="根目录"></a>

<a id="根目录-h4"></a>

#### 根目录

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/pages/list" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "folder_id": ""
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "folder_id": ""
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-list-pages-dto"></a>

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

符合过滤条件的页面总数，用于计算总页数。

<a id="kb-out-rows"></a>

`rows`array<object>

当前页数据，无数据时为 `[]`。列表不返回正文，正文用[查询页面详情](rag-api-wiki-get-page.md)获取。

子字段（11）

<a id="kb-out-rows-array--wiki_page_id"></a>

`wiki_page_id`string

rows\[\].wiki\_page\_id

页面 ID，页面的稳定标识。更新、删除与回滚页面时与 `slug` 一起回传，两者必须对应同一页面，不匹配时返回 `Index.WikiPageVersionConflict`。

<a id="kb-out-rows-array--slug"></a>

`slug`string

rows\[\].slug

页面路径标识，知识库内唯一，按原样传回即可。

<a id="kb-out-rows-array--title"></a>

`title`string

rows\[\].title

页面标题。

<a id="kb-out-rows-array--page_type"></a>

`page_type`string

rows\[\].page\_type

页面类型：摘要页 `SUMMARY`、实体页 `ENTITY`、概念页 `CONCEPT`、总览页 `INDEX`。

<a id="kb-out-rows-array--summary"></a>

`summary`string

rows\[\].summary

页面摘要。

<a id="kb-out-rows-array--aliases"></a>

`aliases`array<string>

rows\[\].aliases

页面别名，无别名时为 `[]`。

<a id="kb-out-rows-array--folder_id"></a>

`folder_id`string

rows\[\].folder\_id

所在目录 ID。根目录页面不返回该字段。

<a id="kb-out-rows-array--category_path"></a>

`category_path`array<string>

rows\[\].category\_path

目录名组成的层级路径，如 `["技术", "检索"]`。根目录页面为 `[]`。

<a id="kb-out-rows-array--version"></a>

`version`integer

rows\[\].version

当前版本号，从 1 起。历史版本会被保留策略清理，版本号不保证连续。

<a id="kb-out-rows-array--created_at"></a>

`created_at`integer

rows\[\].created\_at

创建时间，毫秒级 Unix 时间戳。

<a id="kb-out-rows-array--updated_at"></a>

`updated_at`integer

rows\[\].updated\_at

最后更新时间，毫秒级 Unix 时间戳。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-list-pages-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-关键词与类型过滤-tab"></a>

关键词与类型过滤

<a id="code-code-group-3-关键词与类型过滤"></a>

```json
{
  "request_id": "30dd7ee2-0157-9ee1-9024-2d26f703ffa2",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "success": true,
  "page_number": 1,
  "page_size": 10,
  "total_count": 2,
  "rows": [
    {
      "wiki_page_id": "bdc0a783-68e6-4de5-ab82-65e5c46a6706",
      "slug": "concept/rag",
      "title": "检索增强生成",
      "page_type": "CONCEPT",
      "summary": "把检索结果作为上下文交给模型生成回答。",
      "aliases": [
        "RAG"
      ],
      "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
      "category_path": [
        "技术",
        "检索"
      ],
      "version": 2,
      "created_at": 1796280848223,
      "updated_at": 1796283147876
    },
    {
      "wiki_page_id": "7c1f0a52-93d4-4c6e-8b21-0f5a2d9e4c17",
      "slug": "concept/vector-index",
      "title": "向量索引",
      "page_type": "CONCEPT",
      "summary": "以向量相似度组织文档的索引结构。",
      "aliases": [],
      "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
      "category_path": [
        "技术",
        "检索"
      ],
      "version": 1,
      "created_at": 1796280901455,
      "updated_at": 1796280901455
    }
  ]
}
```

<a id="fig-code-group-3-只查根目录-tab"></a>

只查根目录

<a id="code-code-group-3-只查根目录"></a>

```json
{
  "request_id": "8f2c1d34-6b7a-4e5f-9c8d-1a2b3c4d5e6f",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "success": true,
  "page_number": 1,
  "page_size": 20,
  "total_count": 1,
  "rows": [
    {
      "wiki_page_id": "531537a2-f468-4429-ae85-9602967b86ad",
      "slug": "entity/hangzhou",
      "title": "杭州",
      "page_type": "ENTITY",
      "summary": "浙江省省会。",
      "aliases": [],
      "category_path": [],
      "version": 1,
      "created_at": 1796284723678,
      "updated_at": 1796284723678
    }
  ]
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-list-pages-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiFolderNotFound` | `folder_id` 指定的目录不存在 |
| 400 | `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，具体接口与原因见 message |
