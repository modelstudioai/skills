# agent context

`agent context` 是百炼平台中用于增强 Agent 推理能力的核心上下文机制，通过动态注入外部知识、历史记忆和实时数据源，提升 Agent 在复杂任务中的准确性与连贯性。它并非固定 prompt 模板，而是由 Knowledge、Memory、Connector 和 ParseX 四类组件协同构成的可编程上下文框架。开发者可通过配置参数控制其注入方式、范围与更新策略。

## 支持的模型与功能

- **支持模型**：所有支持 `agent_mode: true` 的百炼原生 Agent 模型（如 `qwen-plus-agent`、`qwen-max-agent`），不兼容纯文本生成模型（如 `qwen-turbo`）。
- **核心功能模块**：
  - **Knowledge**：对接知识库实现 RAG 检索，支持向量检索与关键词混合召回；详见 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。
  - **Memory**：维护对话级与用户级长期记忆，支持 LRU 自动淘汰与显式 TTL 设置；参考 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中的 Memory 链接。
  - **Connector**：连接第三方系统（如 CRM、数据库、API），实现运行时数据拉取；其配置规范在 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的 overview 部分定义。
  - **ParseX**：结构化解析非文本输入（如 PDF 表格、邮件 HTML），输出为标准化 JSON 上下文片段。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `context.knowledge.enabled` | boolean | 否 | 默认 `false`；启用后自动注入知识库检索结果 |
| `context.memory.enabled` | boolean | 否 | 默认 `true`；设为 `false` 可禁用会话记忆（适用于无状态任务） |
| `context.connector.ids` | string[] | 否 | 指定启用的 Connector ID 列表，如 `["conn-crm-01", "conn-db-prod"]` |
| `context.parses.max_depth` | number | 否 | ParseX 解析嵌套深度上限，默认 `3`，超限截断 |

> **注意**：`context.memory.ttl_seconds` 在 v2.3.0+ 版本中已弃用，应改用 `context.memory.config.ttl_seconds`；该变更未在 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中同步更新，请以 SDK 文档为准。

## 使用方式

1. 在调用 `/v1/agents/<agent_id>/run` 时，于请求体 `input.context` 字段内声明配置：
   ```json
   {
     "context": {
       "knowledge": { "enabled": true, "top_k": 5 },
       "memory": { "enabled": true },
       "connector": { "ids": ["conn-db-prod"] }
     }
   }
   ```
2. 确保对应 Knowledge 库、Memory 实例、Connector 已在控制台完成绑定与授权。
3. ParseX 自动触发：当 `input.files` 包含支持格式（`.pdf`, `.xlsx`, `.eml`）时，无需额外配置即可激活。

## 限制和注意事项

- 单次请求总上下文长度（含原始 prompt + 所有注入内容）不得超过模型最大 context window 的 90%；超出部分将被静默截断。
- Knowledge 检索结果默认按相关性排序，但不支持自定义重排序器（如 cross-encoder）——该能力计划在 Q4 上线，当前文档未体现。
- Memory 仅对同一 `session_id` 内的连续调用生效；跨 session 不共享，且不支持跨 Agent 实例复用。
- Connector 调用失败时，Agent 默认跳过该 connector 并继续执行，不会中断流程；需通过 `context.connector.fail_fast: true` 显式开启快速失败模式。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


