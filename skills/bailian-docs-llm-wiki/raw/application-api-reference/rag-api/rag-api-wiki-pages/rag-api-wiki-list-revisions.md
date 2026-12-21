---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-revisions
---

# 查询版本列表

分页查询 Wiki 页面的历史版本，按版本号倒序排列

<a id="前提"></a>

<a id="h-ragapi-wiki-list-revisions-prereq"></a>

## 前提

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

<a id="接口"></a>

<a id="h-ragapi-wiki-list-revisions-endpoint"></a>

## 接口

**POST** `/api/v1/indices/wiki/revisions/list`

只返回版本号、标题与产生方式，不含正文。列表不含页面当前版本，当前版本的内容用[查询页面详情](rag-api-wiki-get-page.md)获取，历史版本的正文用[查询版本详情](rag-api-wiki-get-revision.md)按版本号获取。

<a id="请求体"></a>

<a id="h-ragapi-wiki-list-revisions-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。 | `x7k2m9q4zt` |
| `slug` | 是 | string | 页面路径标识，取自[查询页面列表](rag-api-wiki-list-pages.md)。按原样传回，区分大小写。最长 255 字节（UTF-8）。 | `concept/rag` |
| `page_number` | 否 | integer | 页码，从 1 开始。默认 `1`。取值范围 1-5000。 | `2` |
| `page_size` | 否 | integer | 每页条数。默认 `20`。取值范围 1-200。 | `50` |

<a id="请求示例"></a>

<a id="h-ragapi-wiki-list-revisions-eg"></a>

## 请求示例

默认分页：

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/revisions/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "slug": "concept/rag"
}'
```

指定页码与页大小：

<a id="code-block-2"></a>

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/revisions/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "slug": "concept/rag",
    "page_number": 2,
    "page_size": 50
}'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-list-revisions-resp"></a>

## 响应示例

请求成功返回 200。

已有历史版本：

<a id="code-block-3"></a>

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

页面尚无历史版本：

<a id="code-block-4"></a>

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

<a id="响应字段"></a>

<a id="h-ragapi-wiki-list-revisions-dto"></a>

## 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `request_id` | string | 请求唯一标识，排查问题时请提供此 ID。 |
| `code` | string | 响应码，成功时为 `Success`。 |
| `status_code` | integer | 响应体中的业务状态码，不代表传输层 HTTP 状态码。 |
| `success` | boolean | 请求是否成功，判定调用结果以此字段为准。 |
| `message` | string | 响应消息，成功时为 `success`。 |
| `page_number` | integer | 当前页码。 |
| `page_size` | integer | 当前每页条数。 |
| `total_count` | integer | 符合条件的历史版本总数。 |
| `rows` | array<object> | 历史版本列表，按版本号从大到小排列。不含页面当前版本，无历史版本时为 `[]`。元素字段见下表。 |

**`rows` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `version` | integer | 历史版本号。历史版本会被清理，版本号不保证连续 |
| `title` | string | 该版本的页面标题 |
| `edit_type` | string | 该版本的产生方式：`AUTO` 自动生成、`AGENT` 由 Agent 对话工具修改、`USER` 人工编辑、`REVERT` 回滚产生 |
| `edited_at` | integer | 该版本的产生时间，毫秒级 Unix 时间戳 |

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
