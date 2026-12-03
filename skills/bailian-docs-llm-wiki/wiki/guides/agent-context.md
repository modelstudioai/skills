# agent context

`agent context` 是百炼平台中用于定义 Agent 行为边界与知识来源的核心机制，它决定了 Agent 在执行任务时可访问的外部信息、历史记忆及数据连接能力。通过组合 Knowledge、Memory 和 Connector 等模块，开发者可灵活构建具备上下文感知能力的智能体。该机制不依赖模型自身参数调整，而是通过运行时注入结构化上下文实现行为定制。

## 支持的模型/功能

`agent context` 本身是平台层能力，**不绑定特定大模型**，所有支持 `agent_mode: true` 的百炼托管模型（如 Qwen-Max、Qwen-Plus、Qwen-Turbo）均可启用。其功能由三类上下文组件构成：
- **Knowledge（原RAG）**：支持向量检索增强，可接入知识库 [Knowledge（原RAG）](../../raw/application-user-guide/agent-context.md)；
- **Memory**：提供短期对话记忆与长期记忆库管理，详见 [Memory](../../raw/application-user-guide/agent-context.md)；
- **Connector**：用于对接外部系统（如数据库、API、飞书、钉钉），具体能力见 [Connector](../../raw/application-user-guide/agent-context.md)。

> **注意**：部分旧版文档将 ParseX 列为独立上下文类型，但根据最新架构设计，ParseX 已整合为 Connector 的子能力（用于非结构化文档解析），不应再作为并列上下文项使用；请以 [ParseX](../../raw/application-user-guide/agent-context.md) 的当前说明为准。

## 关键参数

在调用 `/v1/chat/completions` 创建 Agent 会话时，需在 `extra_parameters` 中声明上下文配置：

```json
{
  "extra_parameters": {
    "agent_context": {
      "knowledge": { "kb_id": "kb-xxx" },
      "memory": { "session_id": "sess-123", "type": "short_term" },
      "connector": { "connector_id": "conn-yyy", "params": { "table": "orders" } }
    }
  }
}
```

- `knowledge.kb_id`：必填，知识库唯一标识（需已发布）；
- `memory.session_id`：必填（若启用 memory），用于关联记忆生命周期；
- `connector.connector_id`：选填，仅当需调用外部系统时指定。

## 使用方式

1. 在控制台创建并发布 Knowledge 库 / Memory 配置 / Connector 实例；
2. 调用 API 时，在 `extra_parameters.agent_context` 中按需组合各组件对象；
3. 同一请求中可同时启用 knowledge + memory，或 knowledge + connector，但 memory 与 connector **不可共存于单次调用**（因二者均涉及状态维护，平台暂不支持混合状态上下文）。

## 限制和注意事项

- 单次请求中 `agent_context` 总大小（含所有嵌套 JSON）不得超过 2MB；
- Knowledge 检索结果默认截断为 top-3 片段，不可配置；
- Memory 的 `short_term` 类型仅保留最近 10 轮对话，`long_term` 需显式开启持久化开关；
- Connector 调用受配额与超时限制（默认 8s），超时后返回空响应而非错误，需在业务侧做降级处理。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


