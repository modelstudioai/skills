# rag api knowledge

百炼平台的知识检索与问答 API 属于 DashScope 应用网关体系，提供基于 HTTP REST 的联合语义检索及流式智能问答能力。开发者需通过业务空间 ID 构建 Base URL，并使用 API Key 进行鉴权，核心功能包括跨知识库检索、多模态查询支持以及基于 SSE 的流式对话生成。

## 支持的模型与功能

知识检索与问答接口主要服务于 RAG（检索增强生成）场景，具体功能划分如下：

*   **知识检索**：支持跨多个知识库执行联合语义检索，返回按相关性排序的切片。支持文本检索、图片检索及多模态混合检索。此外，若知识库开启 Wiki 功能，可通过同一接口检索 Wiki 页面 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。
*   **知识问答**：基于知识库的智能问答接口，通过 SSE（Server-Sent Events）流式输出。响应过程依次包含规划（Planning）、工具调用（Tool Calling）和生成（Generating）三个阶段。支持多轮上下文管理、临时文件传入及显式/隐式上下文缓存优化 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

> **注意**：知识检索与问答接口属于 DashScope 应用网关体系，与 OpenAPI（如 `CreateIndex`、`Retrieve` 等 RPC 接口）不同，两者在调用方式、鉴权机制及 Base URL 结构上存在差异 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

## 关键参数说明

### 通用鉴权与基础配置
所有请求均需在 Header 中携带 `Authorization: Bearer <API-Key>`，Base URL 格式为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，其中 `{workspaceId}` 为业务空间 ID [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

### 知识检索接口 (`POST /api/v1/indices/knowledge/search`)
*   **agent_id** (必填)：知识检索服务实例 ID。需在控制台创建并发布“知识检索”服务后获取。**注意**：此处传入的是 Agent ID，而非知识库 ID (`pipeline_id`)，误传会导致 `RagAgentGroupNotExist` 错误 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。
*   **query / images** (条件必填)：分别代表文本和图片检索意图。纯图搜时 `query` 可传空串；非纯图搜场景下 `query` 必填。
*   **kb_search_configs** (可选)：用于指定每个知识库的过滤条件。支持按 `doc_id`、`tags` 或自定义 `meta` 字段过滤。在线传入的 `search_filters` 会与离线配置的过滤条件以 AND 关系合并，而非替换 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。

### 知识问答接口 (`POST /api/v2/apps/knowledge/chat`)
*   **stream** (必填)：必须设置为 `true`。当前版本仅支持流式响应，设为 `false` 或不填将导致请求失败 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。
*   **input.messages** (必填)：对话消息列表。平台不保存对话状态，每次请求需传入完整的历史消息数组。建议限制历史长度以避免超出模型上下文窗口。
*   **parameters.agent_options.agent_id** (必填)：知识问答服务的应用 ID。
*   **enable_cache_control** (可选)：是否开启显式上下文缓存。开启后可降低首包延迟并节省 Token 费用，但首次写入会有额外计费溢价 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

## 使用方式

### 1. 前置准备
在调用 API 前，必须在百炼控制台完成以下操作：
*   获取 API Key 和业务空间 ID。
*   创建并发布对应的“知识检索”或“知识问答”服务，获取相应的 `agent_id`。未发布的服务调用时会报错 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。

### 2. 调用示例

**向量检索示例：**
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
        "search_filters": [{"tags": ["秋冬", "运动"]}]
      }
    ]
  }'
```

**知识问答流式调用示例：**
```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "input": {
      "messages": [{"role": "user", "content": "这几款酒的产区分别是什么？"}]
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

### 3. 结果处理
*   **检索结果**：关注 `data.nodes` 数组，其中 `score` 表示相关性分数，`text` 为拼接后的切片内容。建议以 `success` 字段判断请求是否成功，而非仅依赖 HTTP 状态码 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。
*   **问答结果**：解析 SSE 流中的 `output.choices[].message.extra.step` 字段来区分当前阶段（planning, tool_calling, generating）。最终回答位于 `generating` 阶段的 `content` 中 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

## 限制和注意事项

### 限流策略
*   限流按实例绑定的知识库（Pipeline）维度执行。若绑定多个知识库，取其中最低并发能力。
*   **标准版知识库**：1 QPS（表现为每 10 秒最多 10 次请求）。
*   **旗舰版知识库**：按 RCU 配置，1 RCU = 50 QPS。
*   触发限流时返回 HTTP 429，错误码为 `THROTTLING.pipelineQPSLimit` [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。

### 常见错误与排查
*   **InvalidParameter**：通常由参数缺失或格式错误引起。例如，Wiki 检索时 `query` 为空，或 `kb_search_configs` 中的 `id` 不属于该 Agent 绑定的知识库。请仔细检查 `message` 字段中的具体描述 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。
*   **Agent 未发布**：调用前务必确认控制台中的服务状态为“已发布”。
*   **缓存命中问题**：若使用 qwen3.6-plus 模型且未开启 `enable_cache_control`，则不会有任何缓存生效（`cached_tokens` 恒为 0），这是模型侧能力限制而非接口异常 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

### 其他约束
*   **Filter 字节限制**：`kb_search_configs[].search_filters` 总字节数不超过 80,000 bytes。
*   **非结构化数据过滤**：对于文档搜索等非结构化知识库，`search_filters` 仅允许 `tags` 和 `meta` 两种 key，且 `tags` 值必须为数组 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。
*   **临时文件数量**：知识问答接口中，单次请求通过 `session_files` 传入的文件最多为 10 个 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

## 来源文档

- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)
- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)


