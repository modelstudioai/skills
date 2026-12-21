---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats
---

# 查询统计信息

查询 Wiki 页面数、类型分布、链接数与孤立页数

<a id="前提"></a>

<a id="h-ragapi-wiki-stats-prereq"></a>

## 前提

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

<a id="接口"></a>

<a id="h-ragapi-wiki-stats-endpoint"></a>

## 接口

**POST** `/api/v1/indices/wiki/stats`

查询知识库的 Wiki 规模统计。孤立页指没有任何页面链入的页面（不含总览页），可据此补充页面间的引用关系。

<a id="请求体"></a>

<a id="h-ragapi-wiki-stats-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。 | `x7k2m9q4zt` |

<a id="请求示例"></a>

<a id="h-ragapi-wiki-stats-eg"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/stats" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt"
}'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-stats-resp"></a>

## 响应示例

请求成功返回 200。

已有生成页面：

<a id="code-block-2"></a>

```json
{
  "request_id": "1c250159-372d-9605-b6b4-7b242dc1a540",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "total_pages": 24,
    "pages_by_type": {
      "SUMMARY": 3,
      "ENTITY": 12,
      "CONCEPT": 8,
      "INDEX": 1
    },
    "total_links": 57,
    "orphan_count": 2
  }
}
```

尚未生成页面：

<a id="code-block-3"></a>

```json
{
  "request_id": "6d4e8f2a-1b3c-4d5e-8f9a-0b1c2d3e4f5a",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "total_pages": 0,
    "pages_by_type": {},
    "total_links": 0,
    "orphan_count": 0
  }
}
```

<a id="响应字段"></a>

<a id="h-ragapi-wiki-stats-dto"></a>

## 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `request_id` | string | 请求唯一标识，排查问题时请提供此 ID。 |
| `code` | string | 响应码，成功时为 `Success`。 |
| `status_code` | integer | 响应体中的业务状态码，不代表传输层 HTTP 状态码。 |
| `success` | boolean | 请求是否成功，判定调用结果以此字段为准。 |
| `message` | string | 响应消息，成功时为 `success`。 |
| `status` | string | 请求状态：成功 `SUCCESS`，失败 `ERROR`。 |
| `data` | object | 子字段见下表。 |

**`data` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `total_pages` | integer | 页面总数，等于 `pages_by_type` 各项之和 |
| `pages_by_type` | object | 各页面类型的页面数。只包含实际存在页面的类型，未出现的类型按 0 处理；尚无页面时为 `{}`。子字段见下表。 |
| `total_links` | integer | 链接总数，等于各页面链出数之和 |
| `orphan_count` | integer | 孤立页数量，即没有任何页面链入的页面数，不含 `INDEX` 类型页面 |

**`data.pages_by_type` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `SUMMARY` | integer | 摘要页数量 |
| `ENTITY` | integer | 实体页数量 |
| `CONCEPT` | integer | 概念页数量 |
| `INDEX` | integer | 总览页数量 |

<a id="错误码"></a>

<a id="h-ragapi-wiki-stats-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，具体接口与原因见 message |
