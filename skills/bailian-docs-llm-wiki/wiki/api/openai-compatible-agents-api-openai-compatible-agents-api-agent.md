# openai compatible agents api openai compatible agents api agent

Agent 是百炼 OpenAI 兼容 Agents API 中的可复用配置资源，用于保存模型、自定义指令、工具（Function / MCP / Web Search / Automations）以及多 Agent 设置。本文汇总 Agent 的五个管理接口（创建、获取、列出、更新、删除）、关键参数与语义约束，供开发者快速对接。Agent 本身只保存配置，不启动 Session、模型或 MCP 服务，实际执行由 Session 侧完成。

## 接口总览

参见 [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md)。

| 操作 | 方法与路径 | 成功状态码 | 返回 |
| --- | --- | --- | --- |
| 创建 | `POST /agents` | `201` | 完整 Agent 对象 |
| 获取 | `GET /agents/{agent_id}` | `200` | 完整 Agent 对象 |
| 列出 | `GET /agents` | `200` | 列表信封（`object: list`） |
| 更新 | `POST /agents/{agent_id}` | `200` | 更新后的完整 Agent 对象 |
| 删除 | `DELETE /agents/{agent_id}` | `200` | 删除信封（`object: agent.deleted`） |

所有请求需携带：

```
Authorization: Bearer $DASHSCOPE_API_KEY
OpenAI-Beta: agents=v1
Content-Type: application/json   # 有请求体时
```

## 支持的模型

`model` 必须命中当前工作空间可用的模型，否则返回 `404 model_not_found`。[创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) 中列出的可选模型：

| 品牌 | 模型 ID | 能力 |
| --- | --- | --- |
| 千问 | qwen4-max | 推理、视觉理解、文本生成 |
| 千问 | qwen3.8-max | 推理、视觉理解、文本生成 |
| 千问 | qwen3.7-max | 推理、文本生成 |
| 千问 | qwen3.7-plus | 推理、视觉理解、文本生成 |
| 千问 | qwen3.6-plus | 推理、视觉理解、文本生成 |
| DeepSeek | deepseek-v4-pro | 推理、文本生成 |
| 智谱 AI | glm-5.3 / glm-5.2 | 推理、文本生成 |
| 月之暗面 | kimi-k3 | 推理、视觉理解、文本生成 |

具备视觉理解能力的模型才能处理创建会话时传入的图片。模型列表持续更新，以控制台创建 Agent 时的下拉列表为准。

## 关键参数

### 基础字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string | 创建必填；更新时可省略（保持原值），显式 `null` 返回 `400` |
| `name` | string / null | 展示名称，≤ 128 字符 |
| `instructions` | string / null | 追加到默认指令的自定义指令，≤ 1,048,576 字符 |
| `metadata` | object / null | 字符串键值对；建议 ≤ 16 项，key ≤ 64 字符，value ≤ 512 字符，值必须为字符串 |

### reasoning

- `effort`：`none`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`
- `summary`：`concise`、`detailed`、`auto` 或 `null`（`null` 关闭摘要）

### text

- `format.type`：`text` 或 `json_schema`；为 `json_schema` 时必须提供 `format.schema`（JSON Schema 对象），最终输出遵循该 schema，Function 调用不受影响。
- `verbosity`：`low`、`medium`、`high`。

> **注意**：[创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) 允许保存 `json_schema` 与三档 `verbosity`，但执行侧当前只接受 `verbosity=medium`；[更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) 的请求体说明又写明"只支持固定 `text` 输出"，而其响应字段仍列出 `json_schema`。结构化输出与 `verbosity` 的实际生效范围以 Session 执行侧为准，不要仅凭保存成功判断已生效。

### tools

数组，每项必须提供 `type`，当前支持 `function`、`mcp`、`web_search`、`automations`。保存成功不代表工具可执行。

- **function**：`name`（必填，同一 Agent 内不可重复）、`description`（必填，可为 `null`）、`parameters`（必填，JSON Schema 且必须声明 `type: object`）。
- **mcp**：`server_label`（必填，同一 Agent 内不可重复）、`transport`（必填）
  - `transport.type=http`：`server_url` 条件必填，`headers` 可选（不要放密钥）
  - `transport.type=stdio`：`command`、`cwd` 条件必填；`cwd` 必须为绝对路径且路径段不含 `.` / `..`；`args` 可选
  - 通用：`allowed_tools`（`null` 表示不过滤）、`required`（是否要求 MCP 初始化成功）、`connection_origin`（`service` / `environment`，默认 `service`）
- **web_search**：`type` 固定为 `web_search`。
- **automations**：`type` 固定为 `automations`。

### multi_agent

- `enabled`：boolean，父对象存在时必填。
- `max_concurrent_subagents`：integer / null，执行侧当前支持 `1..32`，默认 6；响应中不补默认值。

## 使用方式

### 创建

```bash
curl -sS -X POST "$BASE_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3.8-max",
    "name": "support-agent",
    "instructions": "回答简洁，必要时给出操作步骤。",
    "metadata": {"team": "support"}
  }'
```

```python
agent = client.beta.agents.create(model="qwen3.8-max", name="support-agent")
print(agent.id)
```

创建不做幂等：相同请求体重复提交会创建新资源。

### 获取与列出

```python
agent = client.beta.agents.retrieve("agent_xxx")
page = client.beta.agents.list(limit=20, order="desc")
```

列出接口查询参数：`limit`（默认 20，建议 `1..100`）、`order`（`asc` / `desc`，默认 `desc`）、`after`（上一页的 `last_id`，不含游标项）。响应含 `data`、`first_id`、`last_id`、`has_more`；空页时 `data=[]`、两个 ID 为 `null`。翻页规则与排序语义见 [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md)。

### 更新

```bash
curl -sS -X POST "$BASE_URL/agents/agent_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "reasoning": {"effort": "medium", "summary": "auto"},
    "tools": [{"type": "web_search"}]
  }'
```

更新为**顶层字段替换**语义，不是递归 JSON Merge Patch：

- 省略的顶层字段保持原值；
- 显式传入的对象/数组整体替换（`metadata:{"a":"new"}` 会删除未出现的旧 key）；
- `null` 清除可空字段，`{}` / `[]` 替换为空对象/空列表；
- `{}` 不修改业务字段，也不保证 `updated_at` 变化。

### 删除

```python
client.beta.agents.delete("agent_xxx")
```

返回 `{"id": "...", "object": "agent.deleted", "deleted": true}`。删除为软归档，之后获取或再次删除均返回 `404`。详见 [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md)。

## 响应对象要点

- `id`：Agent ID，按不透明字符串使用。
- `object`：固定 `agent`。
- `created_at` / `updated_at`：Unix 秒时间戳，`updated_at` **不是版本号**。
- `tools`：每个分支只返回本分支字段（如 `mcp` 返回 `server_label`、`transport`、`allowed_tools`、`required`、`connection_origin`）。
- 未设置的可选字段可能返回 `null`。

> **注意**：[更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) 声明 `agent_id` 格式为 `agent_<ULID>`，而获取、列出、删除接口均要求"按不透明字符串使用"。请勿在客户端解析或校验 ID 结构，直接原样透传。

## 限制与注意事项

- **配置 ≠ 执行**：创建/更新只保存配置，不启动 Session、模型或 MCP 服务，也不校验工具是否可执行。
- **未知字段静默过滤**：未知顶层字段不会报错，可能被过滤并记录；不能以"请求未报错"判断字段已生效。
- **无乐观并发控制**：不提供公开的 `version` 或 ETag 条件更新。更新冲突时服务端重新读取并合并，最多 3 次，耗尽返回 `500`。
- **列表非快照**：按 Agent ID 字典序排序，不保证按 `created_at` 稳定排序，也不提供并发写入下的快照隔离；`after` 必须使用本集合上一页返回的 `last_id`，否则 `404`。
- **删除不影响存量 Session**：已有 Session 使用创建时的 Agent 快照；删除不停止 Session，也不清理环境。
- **校验顺序**：更新先校验 patch 再查询资源，非法 patch 与资源不存在同时发生时可能先返回 `400`。
- **跨工作空间隔离**：ID 不存在、已删除或属于其他工作空间统一返回 `404`。

### 常见错误码

业务错误返回 `error` 对象，含 `type`、`code`、`message`、`param`。

| HTTP | type / code | 处理建议 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error` | 补齐 `model`、修正类型与枚举、满足工具跨字段约束；更新时省略 `model` 而非传 `null` |
| `400` | `invalid_request_error` / `string_above_max_length` | `instructions` 缩短到 1,048,576 字符以内 |
| `401` | `authentication_error` / `invalid_api_key` | 携带有效的 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| `404` | `invalid_request_error` / `model_not_found` | 改为当前工作空间可用的模型 ID |
| `404` | `not_found_error` / `not_found_error` | 使用存在且未删除的 Agent ID；列表场景检查 `after` 游标 |
| `500` | `server_error` / `server_error` | 稍后重试；持续失败提交工单并提供 `x-request-id` |

鉴权、工作空间路由和限流错误可能由网关直接返回，结构与业务错误不同，客户端需兼容两种错误格式。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


