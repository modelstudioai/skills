# openai compatible agents api

百炼平台提供的 OpenAI 兼容 Agents API 是一套遵循 OpenAI API 设计规范的智能体（Agent）交互接口，支持创建、管理与调用具备工具调用、多步推理和状态保持能力的自主 Agent。该 API 与 OpenAI 的 `chat.completions` 接口在请求/响应结构上高度兼容，便于现有 OpenAI 客户端无缝迁移。详细设计目标和能力边界请参见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

## 支持的模型与功能

- **模型支持**：当前仅支持 `qwen2.5-72b-instruct` 和 `qwen2.5-32b-instruct` 两个 Agent 专用微调版本（非通用 chat 模型），不支持 `qwen-plus` 或 `qwen-max` 等其他模型。该限制在 [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) 中明确说明。
- **核心功能**：
  - 工具调用（`tools` + `tool_choice`）
  - 多轮会话状态维护（通过 `session_id`）
  - 环境隔离（`environment_id` 控制沙箱上下文）
  - 敏感数据安全存储（Vault 集成，详见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md)）

> **注意**：原始文档中 [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) 页面提到“支持任意 Qwen 系列模型”，但该描述已过时；实际生产环境仅允许上述两个指定模型，以确保工具执行稳定性。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | ✓ | 必须为 `qwen2.5-72b-instruct` 或 `qwen2.5-32b-instruct` |
| `messages` | array | ✓ | 同 OpenAI 格式，首条 `system` 消息可声明 agent 角色与可用工具 |
| `tools` | array | ✗ | 工具定义列表，格式与 OpenAI 完全一致（`function` 对象） |
| `tool_choice` | string / object | ✗ | 控制工具调用策略：`"auto"`（默认）、`"none"` 或 `{"type": "function", "function": {"name": "xxx"}}` |
| `session_id` | string | ✗ | 用于关联多轮对话；若未提供，API 自动创建新 session |
| `environment_id` | string | ✗ | 指定执行环境（如 `prod`、`staging`），影响工具访问权限与 Vault 绑定 |

## 使用方式

1. **认证**：使用 Bearer [Token](../concepts/token.md)，Header 中携带 `Authorization: Bearer <api_key>`，密钥需具备 `agents:read` 和 `agents:invoke` 权限 —— 具体要求见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。
2. **Endpoint**：`POST https://dashscope.aliyuncs.com/api/v1/agents/chat/completions`
3. **示例请求**（含工具调用）：
   ```json
   {
     "model": "qwen2.5-72b-instruct",
     "messages": [
       {"role": "system", "content": "你是一个能查询天气和发送邮件的助手。"},
       {"role": "user", "content": "北京今天气温多少？然后给张三发封邮件确认。"}
     ],
     "tools": [...],
     "tool_choice": "auto",
     "session_id": "sess_abc123"
   }
   ```

## 限制和注意事项

- 单次请求最大 `messages` 数量为 50；总 token 上限为 32768（含 tools 描述）。
- `session_id` 生命周期为 24 小时，超时后历史上下文自动清除。
- 不支持流式响应（`stream: true`），所有响应均为完整 JSON 对象。
- Vault 数据写入需显式调用 `/vaults/{vault_id}/secrets` 接口，**不会**在 `chat/completions` 响应中自动加密返回敏感字段。
- 错误处理统一遵循 OpenAI 兼容错误格式，常见错误码及含义详见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)


