---
source_url: https://help.aliyun.com/zh/model-studio/rag/service
---

# 选择检索或问答服务

检索返回相关的原文片段。问答根据这些片段生成带引用的回答。

只需原文片段时，可以直接检索知识库。应用需要从多个知识库检索，或需要生成带引用的回答时，再发布相应的服务。

| 已有标识 | 接口 | 返回与验证 |
| --- | --- | --- |
| 知识库 `index_id` | [单库检索（Retrieve）](../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md) | 查看切片文本和来源文档 ID。 |
| 检索服务 `agent_id` | [检索服务（Search）](../../../application-api-reference/rag-api/knowledge/knowledgesearch.md) | 核对按服务配置召回的文档和排序。 |
| 问答服务 `agent_id` | [问答服务（Chat）](../../../application-api-reference/rag-api/knowledge/knowledgechat.md) | 读取 SSE 事件，核对回答和引用。 |

<a id="选择验证方式"></a>

<a id="test-options"></a>

## 选择验证方式

| 任务 | 相关文档 |
| --- | --- |
| 在控制台查看原文和引用 | [Playground 调试](service/playground.md) |
| 直接查询一个已有知识库，无需发布服务 | [知识库 API 指南](integration/rag-knowledge-base-api-guide.md) → [单库检索（Retrieve）](../../../application-api-reference/rag-api/knowledge/rag-api-retrieve.md) |
| 使用检索服务的排序、路由或多库配置 | [检索服务](service/rag-knowledge-retrieval.md) → [检索服务（Search）](../../../application-api-reference/rag-api/knowledge/knowledgesearch.md) |
| 通过问答服务获取带引用的流式回答 | [问答服务](service/rag-knowledge-qa.md) → [问答服务（Chat）](../../../application-api-reference/rag-api/knowledge/knowledgechat.md) |
| 在下一轮提问时复用工具历史 | [多轮问答](service/multi-turn-chat.md) |

检索服务和问答服务分别使用各自的 `agent_id`。只有知识库 ID 时，先看[调用方式对比](../../../application-api-reference/rag-api/knowledge.md)。
