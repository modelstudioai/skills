# agent context

`agent context` 是百炼平台中用于增强 Agent 推理能力的核心上下文机制，它通过动态注入外部知识、历史记忆和结构化数据源，使 Agent 能够基于更丰富的上下文生成准确、连贯的响应。该机制并非静态提示词拼接，而是支持运行时按需检索、过滤与融合的上下文管理框架。其设计目标是解耦 Agent 逻辑与上下文供给，提升可维护性与复用性。

## 支持的模型与功能

- **模型支持**：当前仅 `qwen-max`、`qwen-plus` 和 `qwen-turbo`（v202409 及之后版本）原生支持 `agent context` 的完整上下文注入能力；其他模型（如 `qwen2.5-*` 系列）暂不支持 `context` 字段解析，调用将被静默忽略。  
- **核心功能**：  
  - 动态知识检索（对接 [Knowledge（原RAG）](../../raw/application-user-guide/knowledge-base.md)）  
  - 长期对话记忆读写（依赖 [Memory](../../raw/agent-context/memory-library-overview.md)）  
  - 外部系统数据实时接入（通过 [Connector](../../raw/agent-context/overview.md)）  
  - 非结构化文档智能解析与上下文化（基于 [ParseX](../../raw/agent-context/getting-started-overview.md)）

> **注意**：原始文档 `raw/application-user-guide/agent-context.md` 中列出的模块链接未说明兼容性约束，但实测表明 `qwen2.5-72b` 在 v202408 版本中传入 `context` 字段无任何效果，该行为与文档隐含假设矛盾，建议以模型 release note 为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `context` | object | 否 | 顶层上下文容器，结构为 `{ knowledge: [...], memory: [...], connector: [...], parsex: [...] }` |
| `context.knowledge[].id` | string | 是（若启用） | 已配置的知识库 ID，需提前在控制台发布 |
| `context.memory.session_id` | string | 是（若启用 memory） | 会话唯一标识，用于检索历史记忆 |
| `context.connector[].id` | string | 是（若启用） | 已授权并启用的 Connector ID |
| `context.parsex[].file_key` | string | 是（若启用） | 由 `/v1/parse/upload` 返回的临时文件 key |

## 使用方式

1. **构造请求体**：在 `/v1/chat/completions` 请求的 `messages` 同级添加 `context` 字段，例如：
   ```json
   {
     "model": "qwen-plus",
     "messages": [{"role": "user", "content": "上月销售额是多少？"}],
     "context": {
       "knowledge": [{"id": "kb-xxx"}],
       "memory": {"session_id": "sess-123"},
       "connector": [{"id": "conn-sales-api"}]
     }
   }
   ```
2. **确保前置配置完成**：知识库需已发布、Memory 需已初始化、Connector 需已授权且在线，否则对应上下文项将被跳过。  
3. **调试建议**：开启 `debug: true` 可在响应中查看实际注入的上下文片段（见 [ParseX](../../raw/agent-context/getting-started-overview.md) 文档的调试章节）。

## 限制与注意事项

- 单次请求中 `context` 总 token 数（含嵌入后文本）不得超过 32,768；超限部分将被截断，**不报错**。  
- `knowledge` 与 `parsex` 上下文默认启用语义重排序（rerank），但 `memory` 和 `connector` 返回内容**不经过 rerank**，需业务侧自行保证相关性。  
- 同一 `context` 中不可混用不同租户的资源（如跨租户 knowledge ID），否则返回 `403 Forbidden`。  
- `context.memory` 仅支持 session 级别读取，**不支持写入**；写入需调用独立的 `/v1/memory/write` 接口（参见 [Memory](../../raw/agent-context/memory-library-overview.md)）。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


