# rag api knowledge

百炼平台的知识检索与问答 API 属于 DashScope 应用网关体系，通过 HTTP REST 接口提供跨知识库的联合语义检索及基于 SSE [流式输出](../concepts/streaming-output.md)的智能问答能力。开发者需使用业务空间 ID 拼接 Base URL，并通过 API Key 进行 Bearer 鉴权，调用前须在控制台创建并发布相应的服务实例以获取 `agent_id`。

## 核心功能与接口

该模块主要包含两个核心接口，分别适用于不同的业务场景：

1.  **知识检索**：执行纯检索操作，返回按相关性排序的切片列表。支持向量检索和 Wiki 页面检索，适用于需要自行处理召回结果或构建 RAG 流程的场景。
2.  **知识问答**：端到端的智能问答接口，内部自动完成规划、工具调用（如搜索、SQL 查询）和生成三个阶段，通过 SSE 流式返回最终答案及中间过程。

详细接口定义参见 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

## 关键参数说明

### 通用鉴权与基础配置
*   **Base URL**: `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`
*   **Header**: `Authorization: Bearer <API-Key>`
*   **Content-Type**: `application/json`

### 知识检索 (`POST /api/v1/indices/knowledge/search`)
*   **agent_id** (必填): 知识检索服务实例 ID。**注意**：此处传入的是“服务 ID”而非“知识库 ID”，误传会导致 `RagAgentGroupNotExist` 错误。
*   **query/images**: 检索意图。文本检索传 `query`，图片检索传 `images`（URL 数组），两者至少填其一。
*   **kb_search_configs**: 可选，用于指定特定知识库的过滤条件。每个元素包含 `id`（已绑定的知识库 ID）和 `search_filters`。

### 知识问答 (`POST /api/v2/apps/knowledge/chat`)
*   **input.messages**: 对话历史列表。平台不保存状态，每次请求需传入完整上下文（建议限制最近 10 轮）。
*   **parameters.agent_options.agent_id**: 问答服务应用 ID。
*   **stream**: **必须为 `true`**。当前版本仅支持流式响应，非流式请求将失败。
*   **enable_cache_control**: 是否开启显式上下文缓存（KV Cache）。开启后可降低多轮对话的首包延迟并节省 Token 费用，但首次写入有溢价。详见 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) 中的缓存章节。

## 使用方式示例

### 知识检索示例
以下示例展示如何通过标签过滤进行向量检索：

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "aid-xxxxxxxxxxxxxxxx",
    "query": "推荐一件适合秋冬的运动夹克",
    "kb_search_configs": [
      {
        "id": "kb_product_001",
        "search_filters": [
          {"tags": ["秋冬", "运动"]}
        ]
      }
    ]
  }'
```

### 知识问答示例
以下示例展示开启显式缓存的多轮问答请求：

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "messages": [
        {"role": "user", "content": "这几款酒的产区分别是什么？"}
      ]
    },
    "parameters": {
      "agent_options": {
        "agent_id": "aid-xxxxxxxxxxxxxxxx",
        "enable_cache_control": true
      }
    },
    "stream": true
  }'
```

## 限制与注意事项

> **注意**：不同文档对限流的描述存在细微差异，请以最新发布的 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) 和 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) 为准。通常标准版知识库表现为每 10 秒最多 10 次请求（即 1 QPS），旗舰版按 RCU 配置（1 RCU = 50 QPS）。触发限流返回 HTTP 429。

1.  **前置条件**：调用任何接口前，必须在百炼控制台创建并发布对应的“知识检索”或“知识问答”服务，否则报 Agent 未发布错误。
2.  **过滤逻辑**：
    *   `search_filters` 中同一条件的多个标签为 **OR** 关系，多个过滤条件对象之间为 **AND** 关系。
    *   在线传入的 `search_filters` 会追加到离线配置的末尾（AND 生效），不会替换离线配置。
    *   非结构化知识库仅支持 `tags` 和 `meta` 字段过滤。
3.  **Wiki 检索特殊性**：若使用 Wiki 类型的检索服务，不支持 `doc_id` 和 `tags` 过滤，仅支持 `page_type`、`folder_id` 和 `category_path`。且 `text` 字段默认由标题和摘要组成，不保证是完整正文。
4.  **上下文缓存**：
    *   显式缓存（`enable_cache_control: true`）在模型支持的情况下确定性命中，适合长 System Prompt 或多轮连续对话。
    *   隐式缓存由系统自动管理，命中率不确定。部分旧模型（如 qwen3.6-plus）不支持隐式缓存，此时不开启显式缓存则无缓存收益。
5.  **错误排查**：始终校验响应体中的 `success` 字段，而非仅依赖 HTTP 状态码。排查问题时请保留 `request_id`。

## 来源文档

- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)


