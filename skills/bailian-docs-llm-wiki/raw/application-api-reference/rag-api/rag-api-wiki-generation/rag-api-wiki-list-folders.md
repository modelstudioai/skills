---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders
---

# 查询目录列表

逐层查询 Wiki 目录，返回页面数与下级目录标记

<a id="前提"></a>

<a id="h-ragapi-wiki-list-folders-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/data-connection-overview/rag-wiki.md)。

<a id="接口"></a>

<a id="h-ragapi-wiki-list-folders-endpoint"></a>

## 接口

**POST** `/api/v1/indices/wiki/folders/list`

查询指定上级目录下的直接子目录，返回每个目录的页面总数与是否还有下级目录。不传 `parent_id` 时从根目录开始，把返回的 `folder_id` 作为下一次请求的 `parent_id` 即可逐层展开。

拿到 `folder_id` 后，用[查询 Wiki 页面列表](../rag-api-wiki-pages/rag-api-wiki-list-pages.md)按目录读取页面。

<a id="请求体"></a>

<a id="h-ragapi-wiki-list-folders-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。 | `x7k2m9q4zt` |
| `parent_id` | 否 | string | 上级目录 ID，取自本接口返回的 `folder_id`。不传或传空串表示查询根目录下的子目录。 | `cbb27b51-5a37-4fc9-9959-17276307a8f9` |
| `page_types` | 否 | array<string> | 按这些页面类型统计 `page_count` 并过滤目录，没有匹配页面的非空目录不返回。<br>不传或传 `[]` 表示全部类型，重复取值自动去重。<br>页面类型取值：<br>1\. 摘要页 `SUMMARY`<br>2\. 实体页 `ENTITY`<br>3\. 概念页 `CONCEPT`<br>4\. 总览页 `INDEX` | `["CONCEPT","ENTITY"]` |

<a id="请求示例"></a>

<a id="h-ragapi-wiki-list-folders-eg"></a>

## 请求示例

查询根目录下的子目录：

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/folders/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt"
}'
```

按页面类型统计子目录：

<a id="code-block-2"></a>

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/folders/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "parent_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9",
    "page_types": ["CONCEPT", "ENTITY"]
}'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-list-folders-resp"></a>

## 响应示例

请求成功返回 200。

查询根目录下的子目录：

<a id="code-block-3"></a>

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

按页面类型统计子目录：

<a id="code-block-4"></a>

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

<a id="响应字段"></a>

<a id="h-ragapi-wiki-list-folders-dto"></a>

## 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `request_id` | string | 请求唯一标识，排查问题时请提供此 ID。 |
| `code` | string | 响应码，成功时为 `Success`。 |
| `status_code` | integer | 响应体中的业务状态码，不代表传输层 HTTP 状态码。 |
| `success` | boolean | 请求是否成功，判定调用结果以此字段为准。 |
| `message` | string | 响应消息，成功时为 `success`。 |
| `status` | string | 请求状态：成功 `SUCCESS`，失败 `ERROR`。 |
| `data` | object | 本次查询的子目录列表。 子字段见下表。 |

**`data` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `parent_id` | string | 本次查询的上级目录 ID，查询根目录时为空串 |
| `folders` | array<object> | 直接子目录列表，不含更深层级，无子目录时为 `[]`。 子字段见下表。 |

**`data.folders` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `folder_id` | string | 目录 ID。作为不透明标识使用，按原样回传给查询接口的目录参数 |
| `parent_id` | string | 上级目录 ID，根目录的直接子目录为空串 |
| `name` | string | 目录名 |
| `path` | string | 目录完整路径，各级目录名以 `/` 连接，如 `技术/检索` |
| `depth` | integer | 目录层级，根目录的直接子目录为 1 |
| `page_count` | integer | 该目录及其全部下级目录中、符合 `page_types` 筛选的页面总数 |
| `has_children` | boolean | 当前筛选条件下是否还有可展示的下级目录 |

**`data.folders[]` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `folder_id` | string | 目录 ID。作为不透明标识使用，按原样回传给查询接口的目录参数 |
| `parent_id` | string | 上级目录 ID，根目录的直接子目录为空串 |
| `name` | string | 目录名 |
| `path` | string | 目录完整路径，各级目录名以 `/` 连接，如 `技术/检索` |
| `depth` | integer | 目录层级，根目录的直接子目录为 1 |
| `page_count` | integer | 该目录及其全部下级目录中、符合 `page_types` 筛选的页面总数 |
| `has_children` | boolean | 当前筛选条件下是否还有可展示的下级目录 |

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
