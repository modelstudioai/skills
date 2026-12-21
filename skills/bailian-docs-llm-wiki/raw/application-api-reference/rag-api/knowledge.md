---
source_url: https://help.aliyun.com/zh/model-studio/knowledge
---

# 知识检索与问答

按知识库 ID 或服务 ID 选择单库检索、检索服务或问答服务。

[单库检索](knowledge/rag-api-retrieve.md) · [检索服务](knowledge/knowledgesearch.md) · [问答服务](knowledge/knowledgechat.md)

使用百炼 API Key 调用 DashScope 的 HTTP 接口。北京地域的服务地址为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，其中 `{workspaceId}` 是业务空间 ID。使用 AccessKey 签名的应用请参见[OpenAPI Retrieve](../../_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。

<a id="接口列表"></a>

<a id="abff22ac44gg4"></a>

## 接口列表

| 已有标识 | 接口 | 返回与验证 |
| --- | --- | --- |
| 知识库 `index_id` | [单库检索（Retrieve）](knowledge/rag-api-retrieve.md) | 查看切片文本和来源文档 ID。 |
| 检索服务 `agent_id` | [检索服务（Search）](knowledge/knowledgesearch.md) | 核对按服务配置召回的文档和排序。 |
| 问答服务 `agent_id` | [问答服务（Chat）](knowledge/knowledgechat.md) | 读取 SSE 事件，核对回答和引用。 |

需要路由、混排或多库检索时，先[发布检索服务](../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)。要生成回答，请[发布问答服务](../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md)。这两种服务的 ID 不能互换。

<a id="调用已发布的检索服务"></a>

<a id="search-example"></a>

## 调用已发布的检索服务

<a id="code-block"></a>

```bash
curl -X POST 'https://YOUR_WORKSPACE_ID.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search' \
  -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -d '{
    "query": "YOUR_QUERY",
    "agent_id": "YOUR_RETRIEVAL_SERVICE_ID"
  }'
```

检索范围和策略（多库权重、路由、混排等）由 `agent_id` 对应的知识检索服务配置驱动，调用方无需在请求中重复传入检索参数。

**鉴权**：所有请求须在请求头携带 `Authorization: Bearer <API-Key>`与使用业务空间ID拼接的Base URL。API Key 在控制台 [API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key)获取，业务空间在控制台[业务空间管理](https://bailian.console.aliyun.com/cn-beijing?tab=globalset#/efm/business_management)获取。

**限流**：按实例绑定的知识库维度限流；绑定多个知识库时取最低并发。标准版知识库表现为每 10 秒最多 10 次请求，旗舰版按 RCU 配置（1 RCU = 50 QPS）。完整规则见[限流](rag-api-rate-limits.md)。
