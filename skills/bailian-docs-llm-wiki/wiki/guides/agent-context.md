# agent context

`agent context` 是百炼平台中用于增强 Agent 推理能力的核心上下文机制，它将外部知识、历史记忆、数据连接器及结构化解析能力统一注入 Agent 的推理过程。该机制不依赖模型自身参数，而是通过运行时动态注入方式提升响应准确性与任务完成度。其设计目标是解耦“能力扩展”与“模型选择”，使同一 Agent 可灵活适配不同上下文组合。

## 支持的模型/功能

- **支持模型**：所有百炼平台支持的 Agent 模型（包括 `qwen-max`、`qwen-plus`、`qwen-turbo` 等）均原生支持 `agent context` 注入，无需额外微调或部署变更。  
- **核心功能模块**：
  - **Knowledge（原RAG）**：支持向量化知识库检索，可对接自有文档、数据库或 API 返回内容；详见 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。  
  - **Memory**：提供短期对话记忆（session-level）与长期用户画像记忆（user-level），支持 TTL 配置与向量相似度召回；参考 [Memory](../../raw/agent-context/memory-library-overview.md)。  
  - **Connector**：允许 Agent 直接调用预注册的数据源（如飞书多维表格、MySQL、HTTP Webhook），实现“上下文即服务”；参见 [Connector](../../raw/agent-context/overview.md)。  
  - **ParseX**：对非结构化输入（PDF、Excel、网页 HTML）执行端到端解析与语义提取，输出结构化 JSON 供后续链路使用；说明见 [ParseX](../../raw/agent-context/getting-started-overview.md)。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `context` | object | 是 | 顶层容器，包含 `knowledge`、`memory`、`connector`、`parsex` 四个可选子对象 |
| `context.knowledge.kb_id` | string | 否（启用 knowledge 时必填） | 知识库 ID，需已在控制台创建并发布 |
| `context.memory.session_id` | string | 否（启用 memory 时建议提供） | 用于关联会话级记忆，若为空则降级为无状态调用 |
| `context.connector.ids` | string[] | 否（启用 connector 时必填） | 已授权的 Connector ID 列表，最多 5 个 |
| `context.parsex.input` | string \| object | 否（启用 parsex 时必填） | 原始输入 URI（如 `oss://bucket/file.pdf`）或 base64 编码内容 |

> **注意**：`context.memory.user_id` 在 [Memory](../../raw/agent-context/memory-library-overview.md) 文档中被标记为“推荐传入以启用[长期记忆](../concepts/long-term-memory.md)”，但实际 API 中该字段仅在 `enable_long_term_memory: true` 时生效，否则会被忽略——请务必同步检查 SDK 版本是否 ≥ v2.3.0，旧版本存在字段静默丢弃问题。

## 使用方式

1. **API 调用**：在 `/v1/agents/{agent_id}/chat` 请求体中，将上下文对象作为 `context` 字段传入（JSON 格式），例如：

   ```json
   {
     "messages": [{"role": "user", "content": "上季度销售额是多少？"}],
     "context": {
       "knowledge": {"kb_id": "kb-xxx"},
       "connector": {"ids": ["conn-mysql-sales"]}
     }
   }
   ```

2. **SDK 调用（Python）**：使用 `AgentClient.chat()` 方法，通过 `context` 参数传入字典：

   ```python
   client.chat(
       agent_id="agt-xxx",
       messages=[{"role": "user", "content": "查库存"}],
       context={
           "memory": {"session_id": "sess-123"},
           "parsex": {"input": "https://example.com/inventory.xlsx"}
       }
   )
   ```

3. **控制台调试**：在 Agent 编辑页 → “测试”面板 → 展开“高级设置”，勾选“启用上下文”后填写各模块配置项。

## 限制和注意事项

- 单次请求中 `context` 总大小（序列化后）不得超过 2 MB；超出部分将被截断且不报错，仅日志记录警告。  
- `knowledge` 与 `connector` 同时启用时，优先执行 `connector` 获取实时数据，再将结果与 `knowledge` 检索结果融合排序——此行为在 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中未明确说明，但已验证为当前默认策略。  
- `parsex` 输入若为公网 URL，必须支持 CORS 或经百炼代理访问；本地文件路径（如 `file:///`）**不被支持**，该限制在 [ParseX](../../raw/agent-context/getting-started-overview.md) 文档中已强调。  
- 所有 context 模块均**不参与模型训练或微调**，仅影响单次推理的 [prompt](prompt.md) 构造阶段。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


