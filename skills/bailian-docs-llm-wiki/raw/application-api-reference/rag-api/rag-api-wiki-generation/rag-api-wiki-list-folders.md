---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders
---

# 查询目录列表

逐层查询 Wiki 目录，返回页面数与下级目录标记

<a id="请求"></a>

<a id="h-ragapi-wiki-list-folders-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/folders/list`

<a id="h-ragapi-wiki-list-folders-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

查询指定上级目录下的直接子目录，返回每个目录的页面总数与是否还有下级目录。不传 `parent_id` 时从根目录开始，把返回的 `folder_id` 作为下一次请求的 `parent_id` 即可逐层展开。

拿到 `folder_id` 后，用[查询 Wiki 页面列表](../rag-api-wiki-pages/rag-api-wiki-list-pages.md)按目录读取页面。

[请求体](#h-ragapi-wiki-list-folders-req) · [请求示例](#h-ragapi-wiki-list-folders-eg) · [返回字段](#h-ragapi-wiki-list-folders-dto) · [响应示例](#h-ragapi-wiki-list-folders-resp) · [错误码](#h-ragapi-wiki-list-folders-errors)

<a id="请求体"></a>

<a id="h-ragapi-wiki-list-folders-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.folders[]`](#kb-out-data--folders)

点按完整路径选中后即可复制。

<a id="kb-in-index_id"></a>

`index_id`string必填

示例值 `x7k2m9q4zt`

知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。

<a id="kb-in-parent_id"></a>

`parent_id`string可选

示例值 `cbb27b51-5a37-4fc9-9959-17276307a8f9`

上级目录 ID，取自本接口返回的 `folder_id`。不传或传空串表示查询根目录下的子目录。

<a id="kb-in-page_types"></a>

`page_types`array<string>可选

示例值 `["CONCEPT","ENTITY"]`

按这些页面类型统计 `page_count` 并过滤目录，没有匹配页面的非空目录不返回。  
不传或传 `[]` 表示全部类型，重复取值自动去重。  
页面类型取值：  
1\. 摘要页 `SUMMARY`  
2\. 实体页 `ENTITY`  
3\. 概念页 `CONCEPT`  
4\. 总览页 `INDEX`。

<a id="请求示例"></a>

<a id="h-ragapi-wiki-list-folders-eg"></a>

### 请求示例

查询子目录时，将上次响应中的 `data.folders[].folder_id` 填入 `parent_id`。

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="sec-tabs"></a>

<a id="根目录"></a>

<a id="根目录-h4"></a>

#### 根目录

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/folders/list" \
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

<a id="按类型"></a>

<a id="按类型-h4"></a>

#### 按类型

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/folders/list" \
    --data '{
      "index_id": "YOUR_INDEX_ID",
      "parent_id": "YOUR_FOLDER_ID",
      "page_types": [
        "CONCEPT",
        "ENTITY"
      ]
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "parent_id": "YOUR_FOLDER_ID",
  "page_types": [
    "CONCEPT",
    "ENTITY"
  ]
}
```

<a id="返回字段"></a>

<a id="h-ragapi-wiki-list-folders-dto"></a>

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

子字段（2）

<a id="kb-out-data--parent_id"></a>

`parent_id`string

data.parent\_id

本次查询的上级目录 ID，查询根目录时为空串。

<a id="kb-out-data--folders"></a>

`folders`array<object>

data.folders

直接子目录列表，不含更深层级，无子目录时为 `[]`。

子字段（7）

<a id="kb-out-data--folders-array--folder_id"></a>

`folder_id`string

data.folders\[\].folder\_id

目录 ID。作为不透明标识使用，按原样回传给查询接口的目录参数。

<a id="kb-out-data--folders-array--parent_id"></a>

`parent_id`string

data.folders\[\].parent\_id

上级目录 ID，根目录的直接子目录为空串。

<a id="kb-out-data--folders-array--name"></a>

`name`string

data.folders\[\].name

目录名。

<a id="kb-out-data--folders-array--path"></a>

`path`string

data.folders\[\].path

目录完整路径，各级目录名以 `/` 连接，如 `技术/检索`。

<a id="kb-out-data--folders-array--depth"></a>

`depth`integer

data.folders\[\].depth

目录层级，根目录的直接子目录为 1。

<a id="kb-out-data--folders-array--page_count"></a>

`page_count`integer

data.folders\[\].page\_count

该目录及其全部下级目录中、符合 `page_types` 筛选的页面总数。

<a id="kb-out-data--folders-array--has_children"></a>

`has_children`boolean

data.folders\[\].has\_children

当前筛选条件下是否还有可展示的下级目录。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-list-folders-resp"></a>

### 响应示例

请求成功返回 200。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-查询根目录下的子目录-tab"></a>

查询根目录下的子目录

<a id="code-code-group-3-查询根目录下的子目录"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "parent_id": "",
    "folders": [
      {
        "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
        "parent_id": "",
        "name": "技术",
        "path": "技术",
        "depth": 1,
        "page_count": 12,
        "has_children": true
      },
      {
        "folder_id": "7f21a9c4-8d5e-4b6a-9c3f-1e2d3a4b5c6d",
        "parent_id": "",
        "name": "产品",
        "path": "产品",
        "depth": 1,
        "page_count": 5,
        "has_children": false
      }
    ]
  }
}
```

<a id="fig-code-group-3-按页面类型统计子目录-tab"></a>

按页面类型统计子目录

<a id="code-code-group-3-按页面类型统计子目录"></a>

```json
{
  "request_id": "6d4e8f2a-1b3c-4d5e-8f9a-0b1c2d3e4f5a",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "parent_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
    "folders": [
      {
        "folder_id": "3a5b7c9d-1e2f-4a3b-8c9d-0e1f2a3b4c5d",
        "parent_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
        "name": "检索",
        "path": "技术/检索",
        "depth": 2,
        "page_count": 4,
        "has_children": false
      }
    ]
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-wiki-list-folders-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiFolderNotFound` | `parent_id` 指定的目录不存在 |
| 400 | `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，具体接口与原因见 message |
