# Agent 上下文机制

Agent 上下文机制是百炼平台中用于动态构建、注入和管理 Agent 推理所需外部信息的核心框架。它不是静态 prompt 拼接，而是由 Knowledge（知识）、Memory（记忆）、Connector（连接器）和 ParseX（结构化解析）四类可编程组件协同驱动的运行时上下文生成系统，旨在提升 Agent 在多轮对话、复杂任务和实时数据交互中的准确性、连贯性与环境感知能力。

## 在百炼平台的不同场景中，这个概念如何使用

- **Managed Agent 场景**：上下文机制全自动启用。Knowledge 自动对接已绑定的知识库进行 RAG 检索；Memory 默认开启并按 `session_id` 维护用户级会话状态；Connector 依据配置 ID 实时拉取 CRM 或数据库数据；ParseX 在上传 PDF/Excel/邮件等文件时自动触发解析，输出结构化 JSON 片段注入上下文。开发者无需编写逻辑，仅需在控制台完成资源绑定与开关配置。

- **Flow Agent 场景**：上下文机制按节点显式编排。可通过「知识检索」节点独立控制 Knowledge 注入范围与 top_k；通过「记忆读写」节点定制 Memory 的 TTL 和 LRU 策略；Connector 调用需作为独立节点接入流程图，并支持失败重试或跳过策略；ParseX 解析结果可作为变量直接传递给下游节点（如 LLM 或函数节点），实现上下文链式流转。

- **Sandbox 模式场景**：上下文机制完全可控。开发者可通过 SDK（如 `bailian.context.get_knowledge()`、`bailian.context.load_memory()`）在 Python 代码中按需获取各模块内容，并自由组合、过滤或增强后传入模型调用。例如：对 ParseX 输出的表格 JSON 进行 Pandas 清洗，再与 Memory 中的历史偏好拼接为定制化 prompt。

- **Legacy Agent（1.0）对比说明**：旧版 Agent 无统一上下文机制，知识库与记忆均以硬编码方式拼入 prompt，缺乏组件化抽象与运行时策略控制。新版 Agent 上下文机制彻底解耦了“数据来源”与“模型输入”，支持异步加载、按需注入、长度自适应截断及跨组件上下文融合，是区别于 Legacy 架构的关键演进。

## 关键参数和配置

所有配置均通过 API 请求体中的 `input.context` 字段声明，支持细粒度控制：

| 参数路径 | 类型 | 默认值 | 说明 |
|----------|------|--------|------|
| `context.knowledge.enabled` | boolean | `false` | 启用知识库 RAG 检索；设为 `true` 时自动注入匹配片段，支持 `top_k`（默认 5）、`filter`（元数据过滤）等子参数 |
| `context.memory.enabled` | boolean | `true` | 启用会话记忆；设为 `false` 可用于无状态任务（如单次查询）；TTL 配置请使用 `context.memory.config.ttl_seconds`（v2.3.0+） |
| `context.connector.ids` | string[] | `[]` | 指定启用的 Connector ID 列表（如 `["conn-db-prod", "conn-crm-v2"]`）；未列出的 connector 不会调用 |
| `context.parses.max_depth` | number | `3` | ParseX 解析嵌套深度上限；超限字段将被截断，避免 JSON 膨胀导致上下文溢出 |
| `context.connector.fail_fast` | boolean | `false` | Connector 调用失败时是否中断执行（`true`）还是静默跳过（`false`，默认） |

> ✅ **最佳实践提示**：  
> - 单次请求总上下文（原始 prompt + 所有注入内容）不得超过模型 context window 的 90%，超出部分将被静默截断——建议通过 `context.knowledge.top_k` 和 `context.parses.max_depth` 主动控长；  
> - Memory 仅对同一 `session_id` 生效，跨 session 不共享；若需长期用户画像，请结合外部存储 + `context.memory.config.ttl_seconds` 设置较长 TTL；  
> - ParseX 无需显式配置：只要 `input.files` 包含 `.pdf`、`.xlsx`、`.eml` 等支持格式，即自动激活并注入解析结果。

## 面向开发者，简洁实用

- ✅ **一句话集成**：只需在 `/v1/agents/{agent_id}/run` 请求体中添加 `context` 对象，无需修改模型、prompt 或业务逻辑。  
- ✅ **零侵入扩展**：新增知识源、记忆策略或第三方系统，只需在控制台完成资源绑定 + 更新 `context.connector.ids`，无需重发版本。  
- ✅ **调试友好**：启用 `enable_tracing: true` 后，响应中 `trace.context` 字段将明确列出每类上下文的实际注入内容、长度及来源（如 `"knowledge": {"source": "kb-789", "tokens": 1240}`）。  
- ⚠️ **避坑提醒**：  
> - 不要混用 Legacy 的 prompt 变量（如 `${memory}`）与新版上下文机制——二者互不兼容；  
> - `context.memory.ttl_seconds` 已废弃，请务必使用 `context.memory.config.ttl_seconds`；  
> - Connector 调用失败默认不报错，如需强依赖，请显式设置 `context.connector.fail_fast: true`。

## 关联主题页

- [agent context](../guides/agent-context.md)
- [agent development](../guides/agent-development.md)
- [agent governance](../guides/agent-governance.md)
- [application support](../guides/application-support.md)
- [agent legacy](../guides/agent-legacy.md)


