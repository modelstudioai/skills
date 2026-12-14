# openai compatible agents api openai compatible agents api agent

百炼平台提供 OpenAI 兼容的 Agents API，允许开发者通过 RESTful 接口创建、管理和复用 Agent 配置。该功能支持保存模型选择、自定义指令、工具集成（如 Function、MCP、Web Search）及多 Agent 协作设置，实现配置与执行会话的解耦。

## 核心功能与生命周期管理

Agents API 遵循标准的 CRUD 操作模式，所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1` 头部。

### 创建 Agent
通过 `POST /agents` 创建可复用的 Agent 配置。创建过程仅保存配置信息，不会启动 Session 或连接 MCP 服务。相同请求体重复提交会生成新的资源 ID。成功响应返回 HTTP `201` 及完整的 Agent 对象 [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md)。

### 获取与列出 Agent
- **获取**：使用 `GET /agents/{agent_id}` 根据 ID 检索完整配置。若 ID 不存在、已删除或属于其他工作空间，将返回 `404` [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md)。
- **列出**：使用 `GET /agents` 分页列出当前工作空间的 Agent。支持 `limit`（默认 20，建议 1-100）、`order`（asc/desc）和 `after`（游标分页）参数。注意列表按 Agent ID 字典序排序，不保证按创建时间稳定排序 [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md)。

### 更新 Agent
使用 `POST /agents/{agent_id}` 更新配置。采用**顶层字段替换语义**：省略的字段保持原值，显式传入的对象或数组整体替换，`null` 清除可空字段。例如，更新 `metadata` 时，新对象中的 key 会覆盖旧值，未出现在新对象中的旧 key 会被删除。不支持递归 JSON Merge Patch [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md)。

> **注意**：更新操作不提供公开的 `version` 或 ETag 条件更新字段。若发生并发冲突，服务端会自动重试合并最多 3 次，耗尽后返回 `500`。

### 删除 Agent
使用 `DELETE /agents/{agent_id}` 执行软归档。Agent 被标记为已删除并记录时间，后续获取或再次删除均返回 `404`。**重要特性**：删除操作不影响已创建的 Session，因为 Session 使用的是创建时的 Agent 快照 [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md)。

## 关键配置参数

在创建或更新 Agent 时，以下参数决定了 Agent 的行为能力：

| 参数 | 类型 | 说明 |
| :--- | :--- | :--- |
| `model` | string (必填) | 模型 ID，必须属于当前工作空间可用模型。可选模型包括 qwen4-max, qwen3.8-max, deepseek-v4-pro, glm-5.3, kimi-k3 等。具备视觉能力的模型可处理图片输入。 |
| `instructions` | string/null | 追加到默认指令后的自定义提示词，最大长度 1,048,576 字符。 |
| `name` | string/null | 展示名称，最大 128 字符。 |
| `metadata` | object/null | 字符串键值对元数据。建议 key ≤ 64 字符，value ≤ 512 字符，总数 ≤ 16 项。 |
| `reasoning` | object/null | 推理配置。<br>- `effort`: none/minimal/low/medium/high/xhigh/max<br>- `summary`: concise/detailed/auto/null |
| `text` | object/null | 文本输出配置。<br>- `format.type`: text/json_schema<br>- `verbosity`: low/medium/high (Session 执行侧当前仅接受 medium) |
| `tools` | array/null | 工具列表，每个工具需指定 `type`。支持：<br>1. `function`: 自定义函数调用<br>2. `mcp`: Model Context Protocol 服务 (http/stdio)<br>3. `web_search`: 联网搜索<br>4. `automations`: 自动化任务 |
| `multi_agent` | object/null | 子 Agent 配置。<br>- `enabled`: 是否启用<br>- `max_concurrent_subagents`: 并发上限 (1-32, 默认 6) |

> **注意**：未知顶层字段不会报错，但可能被过滤且不生效。请勿依赖“请求成功”来判断非标准字段是否被系统识别。

## 使用示例

### Python SDK 示例

```python
# 创建 Agent
agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="support-agent",
    instructions="回答简洁，必要时给出操作步骤。",
    metadata={"team": "support"},
    tools=[{"type": "web_search"}]
)
print(f"Created Agent ID: {agent.id}")

# 更新 Agent
client.beta.agents.update(
    agent.id,
    reasoning={"effort": "medium", "summary": "auto"}
)

# 删除 Agent
client.beta.agents.delete(agent.id)
```

### cURL 示例

```bash
# 创建
curl -sS -X POST "$BASE_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3.8-max",
    "name": "quickstart-agent",
    "instructions": "You are a helpful assistant."
  }'

# 列出
curl -sS "$BASE_URL/agents?limit=10&order=desc" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

## 限制与注意事项

1.  **模型可用性**：`model` 字段必须命中当前工作空间可用的模型列表，否则返回 `404 model_not_found`。模型列表持续更新，请以控制台为准。
2.  **工具执行性**：在 Agent 配置中定义 `tools` 仅代表保存了配置，不代表工具在运行时一定可执行。实际执行依赖于 Session 创建时的环境上下文。
3.  **MCP 配置细节**：
    *   `transport.type` 支持 `http` 或 `stdio`。
    *   `stdio` 模式下，`cwd` 必须是绝对路径，且路径段不能包含 `.` 或 `..`。
    *   `headers` 中不要放置密钥敏感信息。
4.  **错误处理**：
    *   `400 invalid_request_error`：检查字段类型、枚举值、长度限制及跨字段约束。
    *   `401 authentication_error`：确认 API Key 有效且格式正确。
    *   `404 not_found_error`：确认 Agent ID 存在且属于当前工作空间。
    *   `500 server_error`：稍后重试，若持续失败请提供 `x-request-id` 提交工单。
5.  **分页逻辑**：列表接口使用游标分页 (`after`)，首次请求不传 `after`，后续请求传入上一页响应的 `last_id`。`has_more` 字段指示是否还有下一页。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


