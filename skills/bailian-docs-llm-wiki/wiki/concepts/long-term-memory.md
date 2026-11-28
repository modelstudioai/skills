# 长期记忆

长期记忆（Long Term Memory, LTM）是百炼平台提供的结构化、跨会话用户状态持久化能力，用于安全、高效地存储和检索用户画像、业务实体、对话上下文等关键信息，支撑 Agent 的个性化、连续性与状态感知能力。

## 在百炼平台的不同场景中，这个概念如何使用

长期记忆在百炼平台中并非单一模块，而是以**统一数据底座 + 多入口注入**方式深度集成于三大核心场景：

- **Agent 对话增强（推荐首选）**：  
  在 `POST /v1/agents/{agent_id}/chat` 请求的 `context.memory` 字段中启用，自动关联 `user_id` 或 `session_id`，平台将根据语义查询（如“用户最近购买的电子产品”）匹配并注入相关记忆片段或用户画像字段。此方式无需手动调用 LTM API，由 Agent 运行时自动完成检索与 [prompt](../guides/prompt.md) 注入。

- **直接 API 管理（精细控制）**：  
  通过独立的 `LongTermMemoryClient`（Python SDK）或 RESTful 接口（`/v1/memory/fragments`, `/v1/memory/profiles`）进行显式读写：  
  - `upsert_fragment()` 存储带标签、TTL 的结构化片段（如订单反馈、偏好设置）；  
  - `search_fragments()` 按语义+标签+时间范围检索，结果可手动拼入 `memory_context` 字段；  
  - `upsert_profile()` 和 `get_profile()` 管理用户维度聚合属性（如 `preferred_language: "zh"`），支持字段级更新。

- **Managed Agent 实例绑定（生产级隔离）**：  
  创建 Agent 时通过 `memory_store_id` 参数指定专属 Memory Store，实现租户/业务线级数据隔离；该 Store 自动为所有会话提供长期记忆支持，无需每次请求重复配置。

> ✅ 关键区别：`context.memory` 是声明式、自动注入的轻量用法；`LongTermMemoryClient` 是命令式、全功能的底层控制；`memory_store_id` 是面向多实例部署的资源级绑定。

## 关键参数和配置

| 参数名 | 类型 | 必填 | 说明 | 场景 |
|--------|------|------|------|------|
| `user_id` / `profile_key` | string | 是（Profiles） | 用户唯一标识，需符合 `[a-zA-Z0-9_\-]{1,128}`，作为 Profile 主键 | 所有 Profile 操作、`context.memory` 启用 LTM 时必需 |
| `tags` | string[] | 否 | 标签数组（≤10个，单个≤64字符），用于精准过滤检索 | `upsert_fragment()`, `search_fragments()` |
| `ttl_seconds` | integer | 否 | 过期时间（秒），默认 `31536000`（1年），设 `0` 表示永不过期 | `upsert_fragment()`, `upsert_profile()` |
| `limit` | integer | 否 | 检索最大返回条数，默认 `5`（旧版 `max_retrieval_count` 已废弃） | `search_fragments()`, `search_profiles()` |
| `enable_long_term_memory` | boolean | 否（但强烈建议显式设为 `true`） | 在 `context.memory` 中启用长期记忆（非仅短期 session 记忆） | `context.memory` 配置项，v2.3.0+ SDK 必须显式开启 |

> ⚠️ 注意：  
> - **模型限制**：仅 `qwen-max`、`qwen-plus`、`qwen-turbo` 支持长期记忆功能，其他模型调用将返回 `400 UnsupportedModel`；  
> - **配额限制**：免费版上限为 10,000 条片段 + 1,000 个用户画像，超限返回 `429 TooManyRequests`；  
> - **一致性模型**：写入为最终一致（延迟 < 500ms），不保证强实时可见；高并发更新同一 `profile_key` 时可能触发乐观锁重试。

## 面向开发者，简洁实用

- **快速起步**：优先使用 `context.memory` 方式——只需在 Agent 调用中传入 `{"user_id": "u123", "enable_long_term_memory": true}`，平台自动处理检索与注入。  
- **调试必开**：初始化 `LongTermMemoryClient` 或 Agent SDK 时启用 `debug=True`，通过响应头 `x-bailian-ltm-trace-id` 追踪记忆路由与命中详情。  
- **安全红线**：禁止存储明文 PII（身份证、银行卡、密码），平台不提供字段级加密，请在写入前完成脱敏。  
- **性能提示**：标签（`tags`）是高效过滤的核心，建议按业务域预设（如 `"order"`, `"support"`, `"preference"`），避免全量扫描。  
- **版本校验**：确保 SDK ≥ v2.3.0，旧版本存在 `user_id` 静默丢弃、`enable_long_term_memory` 不生效等问题。

## 关联主题页

- [long term memory new](../api/long-term-memory-new.md)
- [agent context](../guides/agent-context.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [managed agents api](../api/managed-agents-api.md)


