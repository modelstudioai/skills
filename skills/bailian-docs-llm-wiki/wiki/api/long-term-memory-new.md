# long term memory new

[长期记忆](../concepts/long-term-memory.md)（Long Term Memory, LTM）是百炼平台提供的结构化用户状态持久化能力，用于跨会话保存和检索用户画像、对话片段、业务实体等关键上下文。它通过统一的 API 接口与大模型应用解耦，支持开发者按需读写、条件查询与生命周期管理。该能力已在多个生产级 Agent 应用中验证稳定性与低延迟表现。

## 支持的模型/功能

- **模型兼容性**：当前仅支持 `qwen-max`、`qwen-plus` 及 `qwen-turbo` 三类 Qwen 系列模型；其他模型调用 LTM 接口将返回 `400 UnsupportedModel` 错误。  
- **核心功能模块**：  
  - 记忆片段（Fragments）：以键值对形式存储短文本、JSON 结构化数据，支持 TTL 和标签过滤；  
  - 用户画像（Profiles）：维护用户维度的聚合属性（如偏好、身份、历史行为），支持字段级更新与批量同步；  
  - 全局上下文注入：可在 `chat/completions` 请求中通过 `memory_context` 字段自动注入匹配的记忆内容（详见 [长期记忆 API 参考](../../raw/long-term-memory-new/long-term-memory-api-reference.md)）。  

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `memory_id` | string | 否 | 记忆唯一标识，未提供时由服务端生成 UUIDv4 |
| `ttl_seconds` | integer | 否 | 过期时间（秒），默认 `31536000`（1 年），设为 `0` 表示永不过期 |
| `tags` | string[] | 否 | 标签数组，用于后续按标签检索（最多 10 个，单个 ≤ 64 字符） |
| `profile_key` | string | 是（仅 Profiles） | 用户唯一标识（如 `user_id` 或 `open_id`），必须符合 `[a-zA-Z0-9_\-]{1,128}` 正则 |

> **注意**：原始文档 [通用](../../raw/long-term-memory-new/api-overview.md) 中提及 `max_retrieval_count` 默认为 `5`，但实测 v2.3.0+ SDK 已移除此参数，实际返回条数由 `limit` 控制，旧参数已被忽略。

## 使用方式

1. **初始化客户端**（Python 示例）：
   ```python
   from baiLian import LongTermMemoryClient
   ltm = LongTermMemoryClient(api_key="sk-xxx", endpoint="https://dashscope.aliyuncs.com/api/v1")
   ```

2. **写入记忆片段**：
   ```python
   ltm.upsert_fragment(
       content={"product_id": "P123", "rating": 4.8},
       tags=["feedback", "electronics"],
       ttl_seconds=86400
   )
   ```

3. **检索并注入到对话**：
   ```python
   context = ltm.search_fragments(
       query="用户最近购买的电子产品",
       tags=["feedback"],
       limit=3
   )
   # 将 context 填入 chat 请求的 memory_context 字段
   ```

完整调用链与错误码定义请参阅 [记忆管理](../../raw/long-term-memory-new/fragments-overview.md)。

## 限制和注意事项

- **配额限制**：免费版账户默认上限为 10,000 条记忆片段 + 1,000 个用户画像；超出后写入失败并返回 `429 TooManyRequests`。  
- **数据一致性**：写入操作为最终一致（通常 < 500ms），不保证强实时可见；高并发写同一 `profile_key` 时可能触发乐观锁重试（见 [用户画像](../../raw/long-term-memory-new/profiles-overview.md)）。  
- **敏感信息**：禁止存储明文密码、身份证号、银行卡号等 PII 数据；平台不提供字段级加密，建议前置脱敏。  
- **调试建议**：首次集成时务必启用 `debug=True` 参数，检查 `x-bailian-ltm-trace-id` 日志追踪记忆路由路径。

## 来源文档

- [长期记忆](../../raw/application-api-reference/long-term-memory-new.md)


