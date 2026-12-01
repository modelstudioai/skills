# agent context

`agent context` 是百炼平台中用于增强 Agent 推理能力的核心上下文机制，通过动态注入外部知识、历史记忆与系统连接器配置，使 Agent 能在运行时感知环境并做出更准确决策。它并非静态提示词的一部分，而是由平台在调用前自动组装、结构化注入的运行时上下文。该机制深度集成于百炼 Agent 框架，对模型输入格式有明确约束。

## 支持的模型与功能

当前仅支持 `qwen-max`、`qwen-plus` 和 `qwen-turbo` 三款 Qwen 系列大模型（v202408 及以上版本），其他模型（如 `qwen-1.5-7b-chat`）暂不支持 `agent context` 的自动解析与上下文拼接逻辑。所有支持模型均默认启用 Knowledge、Memory 和 Connector 三大子模块，具体能力详见 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。ParseX 作为可选扩展组件，需显式启用后才参与上下文构建，其结构化提取结果将注入 `parsex` 字段 —— 该行为在 [ParseX 入门概览](../../raw/agent-context/getting-started-overview.md) 中有完整字段定义说明。

## 关键参数

`agent context` 本身不暴露独立 API 参数，其内容由以下三个配置项协同控制：

- `knowledge_base_ids`: 字符串数组，指定生效的知识库 ID 列表（空数组表示禁用 Knowledge）；
- `memory_config.enabled`: 布尔值，控制是否注入最近 5 轮对话记忆（含用户 query 与 Agent response）；
- `connector_config`: 对象，包含 `type`（如 `"http"`、`"database"`）及对应认证/连接参数，决定哪些 Connector 配置被注入。

> **注意**：文档 [Knowledge（原RAG）](../../raw/agent-context/knowledge-base.md) 中提及的 `top_k` 参数已废弃，实际检索 Top-K 由知识库服务端策略统一控制，客户端传入无效。

## 使用方式

在创建或更新 Agent 时，通过 `context_config` 字段声明上下文配置（非 `parameters` 或 `prompt`）：

```json
{
  "context_config": {
    "knowledge_base_ids": ["kb-xxx123"],
    "memory_config": { "enabled": true },
    "connector_config": { "type": "http", "auth": { "type": "api_key", "key": "xxx" } }
  }
}
```

上下文将在每次 `invoke` 请求中自动注入至模型输入的 `context` 字段（非 `messages` 内容），模型需按百炼标准协议解析该结构。详细字段格式与注入时机请参考 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。

## 限制和注意事项

- 单次请求中 `knowledge_base_ids` 最多支持 3 个知识库，总 token 开销（含元数据）不得超过 4096 tokens；
- Memory 仅保留最近 5 轮对话，且不包含 system message 或 tool call 的原始 JSON 结构，仅保留语义摘要；
- Connector 配置中的敏感字段（如 `password`、`secret_key`）在日志与调试面板中自动脱敏，但需确保调用方已配置对应权限策略；
- 若同时启用 ParseX 与 Knowledge，ParseX 提取结果优先级高于知识库片段，此行为已在 [ParseX 入门概览](../../raw/agent-context/getting-started-overview.md) 中明确定义。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


