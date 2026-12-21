---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-retrieve
---

# 单库检索（Retrieve）

使用 Knowledge API 和知识库 ID 查询文本切片、过滤文档并追溯来源。

只需要一个已有文档搜索类知识库中的文本切片时，直接传知识库 ID。无需创建检索服务。

本文使用北京地域的 Knowledge API。[配置同一业务空间的 API Key 和业务空间 ID](../rag-api-authentication.md)。使用 AccessKey 签名的 SDK 请参见[OpenAPI Retrieve](../../../_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。

需要按员工身份隔离文档时，请参见[企业版知识检索服务的 ACL 配置](knowledgesearch.md#h-ragapi-knowledge-search-acl)。下文的单库检索示例没有传入员工身份，不能用来验证文档访问权限。

<a id="请求"></a>

<a id="request"></a>

## 请求

`POST /api/v1/indices/rag/index/retrieve`

将 `WORKSPACE_ID`、`DASHSCOPE_API_KEY` 设为环境变量，把 `YOUR_INDEX_ID` 换成[知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)，将示例问题换成资料中能回答的问题。

<a id="code-block"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{"index_id":"YOUR_INDEX_ID","query":"星野A17手机的价格是多少？","top_k":5}'
```

| 文本检索字段 | 类型 | 用法 |
| --- | --- | --- |
| `index_id` | string | 指定要检索的知识库。 |
| `query` | string | 用自然语言描述问题。 |
| `top_k` | integer | 指定希望返回的切片数量。示例请求 5 条，实际命中可能更少。 |
| `search_filters` | array | 按需限定文档或标签范围，见下例。 |

<a id="验证标签与文档过滤"></a>

<a id="filters"></a>

## 验证标签与文档过滤

将以下字段加入请求 JSON。若多份文档共享该标签，它们都可能命中。只需要某个文件时，可以改用 `"search_filters": [{"doc_id": "YOUR_DOC_ID"}]`，文档 ID 见[查询文档列表](../rag-api-documents/rag-api-list-documents.md)。

<a id="code-block-2"></a>

```json
{
  "search_filters": [{"tags": ["manual_v2"]}]
}
```

<a id="检查结果"></a>

<a id="result"></a>

## 检查结果

检查 HTTP 状态和[业务错误](../rag-api-errors.md#parse-error)，再遍历 `data.nodes`。对每条命中结果，读取 `text` 并用 `metadata.doc_id` 核对来源。若结果为空，先去掉过滤条件复测，再检查[文档状态](../../../application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md)和[切片内容](../rag-api-chunks/rag-api-list-chunks.md)。

通过检索服务配置多库路由或重排序时，请[发布检索服务](../../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)并调用 [Search](knowledgesearch.md)。已有 AccessKey 签名客户端时，也可以在 [OpenAPI Retrieve](../../../_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md#api-detail-36) 中设置 `EnableReranking` 开启单库重排序。这个字段属于签名接口。

需要生成回答时使用 [Chat](knowledgechat.md)。完整代码见[Python、cURL 和 Node.js 示例](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)。
