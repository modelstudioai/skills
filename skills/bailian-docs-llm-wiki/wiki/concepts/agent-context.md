# Agent 上下文

`Agent 上下文`（Agent Context）是百炼平台中统一管理、动态注入外部信息以增强 Agent 推理能力的核心运行时机制。它不修改模型参数，而是在每次推理前，将知识、记忆、数据连接器和结构化解析结果按需组装为上下文片段，注入 [prompt](../guides/prompt.md) 构造流程，从而提升响应准确性、任务完成度与场景适应性。

## 在百炼平台的不同场景中，这个概念如何使用

- **知识增强问答（RAG 场景）**：通过 `context.knowledge` 指定已发布的知识库 ID（`kb_id`），Agent 在生成回复前自动执行语义检索，将相关文档片段作为上下文注入，实现精准知识引用。  
- **多轮对话状态管理**：启用 `context.memory` 后，Agent 可自动关联 `session_id`（会话级短期记忆）或 `user_id` + `enable_long_term_memory: true`（用户级[长期记忆](long-term-memory.md)），在单次请求中融合历史交互与画像信息。  
- **实时数据驱动决策**：通过 `context.connector.ids` 指定已授权的数据源（如 MySQL 销售库、飞书多维表格），Agent 在推理中直接调用 Connector 获取最新数据，并与知识库结果融合排序，确保响应基于“此刻真实数据”。  
- **非结构化内容理解**：使用 `context.parsex.input` 传入 PDF/Excel/HTML 等原始文件 URI 或 base64 内容，ParseX 模块自动完成解析、清洗与语义提取，输出结构化 JSON，供后续逻辑直接消费。  
- **插件与 MCP 协同扩展**：Agent 上下文本身不替代插件（Plugin）或 MCP 服务，但与其正交协同——上下文提供“静态/半静态背景信息”，插件/MCP 提供“动态动作执行能力”，二者共同构成完整的 Agent 能力栈。

## 关键参数和配置

| 参数名 | 类型 | 必填条件 | 说明 |
|--------|------|----------|------|
| `context` | object | 是 | 顶层容器，包含 `knowledge`、`memory`、`connector`、`parsex` 四个可选子对象；所有字段均为运行时注入，不影响模型训练。 |
| `context.knowledge.kb_id` | string | 启用 knowledge 时必填 | 知识库唯一 ID，需已在控制台创建并发布；支持 `document`/`table`/`image`/`multimedia` 多类型知识库。 |
| `context.memory.session_id` | string | 启用 memory 时建议提供 | 用于绑定当前会话的短期记忆；若为空，Agent 降级为无状态调用。 |
| `context.memory.user_id` | string | 启用[长期记忆](long-term-memory.md)时必填（且需 `enable_long_term_memory: true`） | 用户唯一标识，格式需匹配正则 `[a-zA-Z0-9_\-]{1,128}`；旧版 SDK（< v2.3.0）会静默丢弃该字段。 |
| `context.connector.ids` | string[] | 启用 connector 时必填 | 最多 5 个已授权 Connector ID；Connector 调用优先级高于 knowledge 检索。 |
| `context.parsex.input` | string \| object | 启用 parsex 时必填 | 支持 OSS URI（如 `oss://bucket/file.pdf`）、公网 HTTPS URL（需 CORS 或经百炼代理）或 base64 编码内容；`file://` 本地路径不支持。 |

> ⚠️ 注意事项：  
> - 单次请求 `context` 序列化后总大小 ≤ 2 MB，超限部分将被静默截断（仅日志警告）；  
> - 所有 context 模块均不参与模型微调，仅影响本次推理的 [prompt](../guides/prompt.md) 构造；  
> - `knowledge` 与 `connector` 同时启用时，系统默认先执行 connector 获取实时数据，再与 knowledge 检索结果融合重排。

## 面向开发者，简洁实用

- ✅ **快速验证**：在控制台 Agent 测试页 → “高级设置” → 勾选“启用上下文”，填写 `kb_id` 或 `session_id` 即可秒级调试。  
- ✅ **API 调用**：在 `/v1/agents/{agent_id}/chat` 请求体中，将上下文作为 `context` 字段传入（JSON 格式），无需额外 header 或鉴权。  
- ✅ **SDK 调用（Python）**：直接传入字典，例如：  
  ```python
  client.chat(
      agent_id="agt-xxx",
      messages=[{"role": "user", "content": "对比 A/B 两款产品上月销量"}],
      context={
          "knowledge": {"kb_id": "kb-prod-docs"},
          "connector": {"ids": ["conn-mysql-sales"]},
          "memory": {"session_id": "sess-abc123", "user_id": "u-456"}
      }
  )
  ```  
- ✅ **组合推荐**：生产环境建议至少启用 `memory`（保障会话连贯性）+ `knowledge`（保障知识准确性）；高频实时查询场景务必叠加 `connector`；处理用户上传文件时必配 `parsex`。  
- ❌ **避坑提示**：勿在 `context` 中传入敏感 PII 数据（如身份证号）；勿依赖 `file://` 路径；旧 SDK 版本请升级至 ≥ v2.3.0 以支持[长期记忆](long-term-memory.md)字段。

## 关联主题页

- [agent context](../guides/agent-context.md)
- [rag api](../api/rag-api.md)
- [plug in](../guides/plug-in.md)
- [long term memory new](../api/long-term-memory-new.md)
- [agent store](../guides/agent-store.md)


