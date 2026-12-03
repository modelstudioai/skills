# agent context

`agent context` 是百炼平台中用于增强 Agent 推理能力的核心上下文机制，通过动态注入外部知识、历史记忆与系统连接器配置，使 Agent 能在运行时感知环境并做出更准确决策。它并非静态提示词的一部分，而是由平台在调用前自动组装、结构化注入的运行时上下文。该机制深度集成于百炼 Agent 框架，对模型输入格式有明确约束。

## 支持的模型与功能

当前仅支持 `qwen-max`、`qwen-plus` 和 `qwen-turbo` 三款 Qwen 系列大模型（v202408 及以上版本），其他模型（如 `qwen-1.5-7b-chat`）暂不支持 `agent context` 的自动解析与上下文拼接逻辑。所有支持模型均默认启用 Knowledge、Memory 和 Connector 三大子模块，具体能力详见 [Agent 上下文](../../raw/application-user-guide/agent-context.md)。ParseX 作为可选扩展组件，需显式启用后才参与上下文构建，其结构化提取结果将注入 `parsex` 字段 —— 此行为在 [ParseX 入门概览](../../raw/agent-context/getting-started-overview.md) 中有详细说明。

## 关键参数

`agent context` 通过以下参数控制行为（均位于 `agent_config` 对象内）：

- `knowledge.enabled`: 布尔值，默认 `true`；设为 `false` 时跳过知识库检索注入  
- `memory.enabled`: 布尔值，默认 `true`；禁用后不加载对话历史摘要与长期记忆  
- `connector.enabled`: 布尔值，默认 `true`；影响是否注入已配置的第三方服务元信息（如飞书群 ID、数据库连接名）  
- `parsex.enabled`: 布尔值，默认 `false`；启用后触发 ParseX 预处理，结果以 JSON 形式注入 `context.parsex`  

> **注意**：原始文档 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中提及 `connector` 参数路径为 `connector.config`，但实际 API 接受的是 `connector.enabled`；后者为当前生效字段，前者已废弃，请以 SDK v3.2+ 文档为准。

## 使用方式

开发者无需手动拼接上下文字符串。只需在创建 Agent 实例时传入完整 `agent_config`，平台将在每次 `run()` 调用前自动构造 `context` 对象并注入模型输入的 `system` 或 `user` 消息中（取决于模型协议）。例如：

```python
agent = Agent(
    model="qwen-plus",
    agent_config={
        "knowledge": {"enabled": True, "top_k": 3},
        "memory": {"enabled": True, "max_turns": 5},
        "connector": {"enabled": False},
        "parsex": {"enabled": True}
    }
)
```

上下文最终以标准 JSON Schema 格式注入，结构定义见 [Knowledge（原RAG）](../../raw/agent-context/knowledge-base.md) 所述的 `context` 字段规范。

## 限制和注意事项

- 单次请求总上下文长度（含原始 prompt + 自动生成的 context）不得超过模型最大上下文窗口的 90%，超出部分将被静默截断  
- Memory 模块仅支持百炼内置记忆库，不兼容自建 Redis 或向量库直连；若需定制，须通过 [Memory 概览](../../raw/agent-context/memory-library-overview.md) 提供的 `custom_memory_adapter` 扩展点实现  
- 启用 `parsex.enabled` 会增加约 300–800ms 预处理延迟，且仅对 `text/plain` 和 `application/pdf` 类型输入生效，其他 MIME 类型将忽略该模块  
- 所有上下文字段均为只读，Agent 运行时无法修改 `context` 内容；如需动态更新知识或记忆，必须通过 SDK 的 `update_knowledge()` 或 `append_memory()` 方法显式调用

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md)


