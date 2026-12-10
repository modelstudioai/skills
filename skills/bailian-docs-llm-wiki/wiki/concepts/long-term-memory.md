# 长期记忆与上下文管理

长期记忆与上下文管理是百炼平台为智能体应用提供的跨会话信息持久化能力，使模型能够在多轮对话乃至多次独立会话之间保留、检索和利用用户偏好、事实性信息与执行经验。它解决的核心问题是：大模型的上下文窗口有限且会话结束后状态丢失，而真实业务场景需要"记住用户是谁、做过什么、偏好什么"。

---

## 概念分层

百炼平台的上下文管理分为三个层次，各自解决不同时间尺度的问题：

| 层次 | 生命周期 | 典型机制 | 适用场景 |
|------|----------|----------|----------|
| **会话内上下文** | 单次会话 | `session_id` 自动携带历史；工作流节点缓存（1–50 轮） | 多轮对话连贯性 |
| **跨会话长期记忆** | 持久化，可设过期 | 记忆库 API（Memory Library）自动抽取 + 语义检索 | 用户画像、偏好、事实积累 |
| **结构化记忆文件** | 持久化，版本追溯 | Memory Store API 文件树读写 | 项目知识沉淀、决策记录、技能复用 |

三者互补而非替代：会话内上下文保证当前对话流畅，长期记忆实现个性化召回，结构化文件支撑复杂任务的中间产物持久化。

---

## 在百炼各场景中的使用方式

### 1. 智能体应用（Agent 2.0 / Flow Agent）

- **会话历史**：调用时传入 `session_id`，平台自动维护云端对话历史（连续 1 小时无请求后失效）。Responses API 目前不支持服务端上下文串联，需客户端每次传递完整消息数组。
- **记忆库挂载**：在 Agent 上下文的 Memory 模块中绑定记忆库实例 ID，对话产生的关键信息由平台按规则自动抽取并写入；后续对话时按语义检索相关记忆注入 prompt。
- **工作流节点记忆**：大模型节点可开启「本节点缓存」（默认 3 轮，上限 50 轮）或「自定义缓存」引用全局变量 `historyList`。注意批量处理模式不支持记忆。

### 2. Managed Agents（托管智能体）

- **Session 级状态持久化**：服务端维护完整事件历史，支持中断续接，无需客户端重放。
- **Memory Store 挂载**：创建 Session 时通过 `resources` 挂载记忆库（`memstore_xxx`），智能体在沙箱内通过 `read`/`write`/`edit` 工具直接操作记忆文件，内容跨会话保留。
- **文件组织**：记忆以路径标识（如 `/notes/project.md`），支持目录前缀过滤、递归列举，单文件上限约 100 KB。每次修改自动生成不可变版本快照，支持乐观锁更新。

### 3. 多模态交互套件

- WebSocket / AOQ 链路中可通过长期记忆管理接口写入和检索用户记忆，实现语音助手的跨会话个性化（如记住用户称呼、日程偏好）。
- 具体接口复用记忆库 REST API，鉴权方式一致。

### 4. 独立 API 集成（任意应用）

记忆库提供开放 REST API，不依赖百炼应用框架，任何后端服务均可直接调用，也允许多个应用共享同一记忆库实例。Python SDK 包名为 `agentscope-runtime`。

---

## 记忆类型

| 类型 | 标识 | 内容来源 | 典型用途 |
|------|------|----------|----------|
| 事实记忆 | `observation` | 从对话自动提取的事件、偏好、日程 | "用户每天 9 点喝水"、"对花生过敏" |
| 用户画像 | profile schema | 基于自定义模板结构化提取 | 年龄、职业、消费等级 |
| 技能记忆 | `skill` | 从工具调用链归纳的可复用流程 | "查询天气→推荐穿搭"的执行模板 |

写入时由记忆规则（`project_id` 关联）决定抽取哪类记忆；传入 `profile_schema` 时额外触发画像提取。

---

## 关键参数速查

### 记忆库 API（写入）

| 参数 | 必填 | 说明 |
|------|------|------|
| `user_id` | 是 | 记忆隔离维度，标识终端用户 |
| `messages` | 二选一 | 对话消息列表（`user`/`assistant`/`tool`） |
| `custom_content` | 二选一 | 自定义文本，跳过抽取直接保存 |
| `memory_library_id` | 否 | 指定记忆库，不传用默认库 |
| `project_id` | 否 | 二级隔离，关联抽取规则 |
| `profile_schema` | 否 | 画像模板 ID，触发画像提取 |
| `extract_mode` | 否 | `profile_only` 仅抽画像 |

> 推荐使用异步接口 `/add-async`，同步接口在 `intelligent` 模式下可能超时。

### 记忆库 API（检索）

| 参数 | 说明 | 建议值 |
|------|------|--------|
| `user_id` | 必填，隔离维度 | — |
| `top_k` | 最大召回数，1–100 | 按 token 预算设定 |
| `min_score` | 相似度阈值 0.0–1.0（仅 Pro 生效） | 0.5–0.7 |
| `plan_version` | `pro`（含 Rerank）/ `lite` | 成本敏感选 lite |

### 记忆规则（控制台配置）

- 每库上限：50 条事实规则 + 50 条画像规则
- 过期策略：7 / 30 / 180 天 / 永不过期
- 策略版本：Pro（¥0.03/次）vs Lite（¥0.018/次），影响抽取质量与检索精度
- 可选增强：意图判别召回、查询改写、排序

### Memory Store API（Managed Agents）

| 参数 | 说明 |
|------|------|
| `path` | 以 `/` 开头的文件路径，如 `/decisions/arch.md` |
| `content` | UTF-8 文本，≤ 102400 bytes |
| `content_sha256` | 响

## 关联主题页

- [long term memory new](../api/long-term-memory-new.md)
- [agent context memory library overview](../guides/agent-context-memory-library-overview.md)
- [managed agents api memory store api](../api/managed-agents-api-memory-store-api.md)
- [agent context](../guides/agent-context.md)
- [agent development llm application](../guides/agent-development-llm-application.md)
- [flow agent api](../api/flow-agent-api.md)
- [agent development multimodal api references](../guides/agent-development-multimodal-api-references.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)


