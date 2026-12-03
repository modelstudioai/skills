# Agent 上下文机制

`Agent 上下文机制` 是百炼平台为增强 Agent 运行时推理能力而设计的核心运行时注入机制。它在每次 `run()` 调用前，由平台自动组装并结构化注入模型输入（如 `system` 消息），包含动态获取的知识、记忆与连接器元信息，而非静态提示词的一部分。

## 在百炼平台的不同场景中，这个概念如何使用

- **Managed Agent**：上下文机制默认启用，自动注入知识库检索结果（RAG）、对话历史摘要与长期记忆、已绑定的 MCP 服务元信息（如飞书群 ID、数据库别名）；开发者无需手动拼接，仅需在 `agent_config` 中开关子模块。
- **Flow Agent**：上下文作为标准输入字段参与节点流转；LLM 节点可显式引用 `context.knowledge` 或 `context.memory` 字段进行条件判断或内容增强，支持在 YAML 流程中做结构化上下文路由。
- **Harness Agent**：上下文以只读字典形式注入 `inputs["context"]`，可在自定义 Python 代码中直接读取（如 `inputs["context"]["knowledge"][0]["content"]`），但不可修改；若需更新知识或记忆，必须调用 SDK 提供的 `update_knowledge()` 或 `append_memory()` 方法。
- **Agent 1.0（Legacy）**：不支持 `agent context` 机制；其 RAG 和插件能力通过独立 Prompt 插值和插件调用链实现，无统一上下文对象，也无 `parsex`、`connector.config` 等现代上下文字段。
- **治理与可观测性（Governance）**：上下文内容（如 `context.knowledge` 的 top_k 条目、`context.memory` 的摘要长度）会完整记录在 OpenTelemetry Trace 中，可用于分析知识覆盖度、记忆衰减、上下文截断等根因问题。

## 关键参数和配置

所有配置均位于 `agent_config` 对象内，适用于支持该机制的 Qwen 系列模型（`qwen-max`/`qwen-plus`/`qwen-turbo`，v202408+）：

| 参数路径 | 类型 | 默认值 | 说明 |
|----------|------|--------|------|
| `knowledge.enabled` | bool | `true` | 是否启用知识库检索并注入 `context.knowledge`；设为 `false` 可关闭 RAG |
| `memory.enabled` | bool | `true` | 是否加载对话历史摘要与长期记忆至 `context.memory` |
| `connector.enabled` | bool | `true` | 是否注入已配置的第三方服务元信息（如 MCP 服务 ID、数据库连接名）到 `context.connector` |
| `parsex.enabled` | bool | `false` | 是否启用 ParseX 预处理；启用后结构化提取结果注入 `context.parsex`（仅对 `text/plain`/`application/pdf` 生效） |
| `knowledge.top_k` | int | `3` | 知识库检索返回的最大条目数（影响上下文长度与精度） |
| `memory.max_turns` | int | `5` | 记忆模块加载的历史对话轮数上限 |

> ⚠️ 注意：`connector.config` 已废弃，实际生效字段为 `connector.enabled`；`parsex.enabled` 启用将增加 300–800ms 预处理延迟。

## 面向开发者，简洁实用

- ✅ **你不需要**：手动拼接 context 字符串、解析 JSON Schema、管理 token 截断逻辑。
- ✅ **你需要做**：
  - 使用支持模型（`qwen-plus` 等）；
  - 在 `Agent(..., agent_config={...})` 中声明所需子模块开关与参数；
  - 通过 `inputs["context"]`（Harness）或 LLM 节点变量（Flow）安全读取上下文；
  - 如需动态更新知识/记忆，调用 `agent.update_knowledge(...)` 或 `agent.append_memory(...)`；
  - 监控 Trace 中的 `context` 字段，验证注入内容是否符合预期。
- ⚠️ **注意限制**：
  - 总上下文（prompt + 自动生成 context）不得超过模型最大窗口的 90%，超长部分静默截断；
  - `context` 所有字段均为只读，运行时修改无效；
  - Memory 仅兼容百炼内置记忆库，自建 Redis/向量库需通过 `custom_memory_adapter` 扩展。

## 关联主题页

- [agent context](../guides/agent-context.md)
- [agent development](../guides/agent-development.md)
- [agent governance](../guides/agent-governance.md)
- [agent store](../guides/agent-store.md)
- [agent legacy](../guides/agent-legacy.md)


