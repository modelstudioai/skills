# openai compatible agents api openai compatible agents api agent

Agent 是百炼 OpenAI 兼容 Agents API 中的可复用配置对象，用于保存模型、自定义指令、工具与多 Agent 设置。通过 `/agents` 系列接口可以创建、获取、列出、更新和删除 Agent；这些接口只管理配置本身，不会启动 Session、模型或 MCP 服务。实际执行由会话（Session）侧完成，Agent 相当于会话的模板。

## 接口总览

| 操作 | 方法与路径 | 成功状态码 | 说明 |
| --- | --- | --- | --- |
| 创建 | `POST /agents` | `201` | 返回完整 Agent 对象；相同请求体重复提交会创建新资源 |
| 获取 | `GET /agents/{agent_id}` | `200` | 无 Query 参数 |
| 列出 | `GET /agents` | `200` | 返回列表信封，`data` 为 Agent 数组 |
| 更新 | `POST /agents/{agent_id}` | `200` | 顶层字段替换语义 |
| 删除 | `DELETE /agents/{agent_id}` | `200` | 软归档，返回 `agent.deleted` 信封 |

完整的子接口清单见 [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md)。

所有请求需携带：

```
Authorization: Bearer $DASHSCOPE_API_KEY
OpenAI-Beta: agents=v1
Content-Type: application/json   # 有请求体时
```

Python SDK 对应 `client.beta.agents.create / retrieve / list / update / delete`。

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

具备视觉理解能力的模型可处理创建会话时传入的图片。模型列表持续更新，以控制台创建 Agent 时的下拉列表为准。

## 关键参数

### 基础字段

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `model` | string | 创建必填；更新可省略，显式 `null` 返回 `400` |
| `name` | string / null | 最多 128 字符 |
| `instructions` | string / null | 追加到默认指令，最多 1,048,576 字符 |
| `metadata` | object / null | 值必须全为字符串；建议 ≤16 项，key ≤64 字符，value ≤512 字符 |

### reasoning

- `effort`：`none`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`
- `summary`：`concise`、`detailed`、`auto`，`null` 关闭摘要

### text

- `format.type`：`text` 或 `json_schema`；为 `json_schema` 时必须提供 `schema`，最终输出遵循该 schema，Function 调用不受影响
- `verbosity`：`low`、`medium`、`high`

> **注意**：创建接口声明 `verbosity` 支持三档，但 Session 执行侧当前只接受 `medium`；同时 [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) 的请求体说明写的是"只支持固定 `text` 输出"，而其响应字段仍包含 `json_schema`。跨接口描述不一致，落地前建议以实际执行侧行为验证，优先使用 `text` + `medium`。

### tools

每个工具必须提供 `type`，当前支持 `function`、`mcp`、`web_search`、`automations`。**保存配置不代表工具可执行。**

- **function**：`name`（同一 Agent 内不可重复）、`description`（可为 `null`）、`parameters`（JSON Schema，必须声明 `type: object`）
- **mcp**：`server_label`（同一 Agent 内不可重复）、`transport`
  - `transport.type = http`：需 `server_url`，可选 `headers`（不要放密钥）
  - `transport.type = stdio`：需 `command`、`cwd`（绝对路径，路径段不能是 `.` 或 `..`），可选 `args`
  - 通用可选项：`allowed_tools`（`null` 不过滤）、`required`（是否要求初始化成功）、`connection_origin`（`service` / `environment`，默认 `service`）
- **web_search** / **automations**：仅需 `type`

### multi_agent

- `enabled`：boolean，父对象存在时必填
- `max_concurrent_subagents`：执行侧支持 `1..32`，默认 6；响应中不补默认值

## 使用方式

创建：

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

更新（整体替换 `tools` 与 `metadata`）：

```python
agent = client.beta.agents.update(
    "agent_xxx",
    name="example-agent",
    metadata={"purpose": "qa"},
    reasoning={"effort": "medium", "summary": "auto"},
    tools=[{"type": "web_search"}],
)
```

分页列出：首次不传 `after`，后续传上一页的 `last_id`，用 `has_more` 判断是否继续。`limit` 默认 20（建议 `1..100`），`order` 默认 `desc`。

```bash
curl -sS "$BASE_URL/agents?limit=20&order=desc" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

删除返回 `{"id": "...", "object": "agent.deleted", "deleted": true}`。

## 限制和注意事项

**更新语义**：不是递归 JSON Merge Patch。省略的顶层字段保持原值，显式传入的对象/数组整体替换，`null` 清空可空字段。例如 `metadata:{"a":"new"}` 会删除未出现在新对象中的旧 key。`{}` 不修改业务字段，也不保证 `updated_at` 变化。冲突时服务端重读合并最多 3 次，耗尽返回 `500`；不提供公开的 `version` 或 ETag 条件更新。校验顺序为先校验 patch 再查资源，非法 patch 与资源不存在同时发生时可能先返回 `400`。

**未知字段静默过滤**：未知顶层字段不会报错，可能被过滤并记录。不能以"请求没报错"判断字段已生效，写入后应回读确认。

**ID 与时间戳**：`id` 按不透明字符串使用（更新文档给出格式 `agent_<ULID>`，其余接口只说不透明字符串，不要依赖格式解析）。`updated_at` 是 Unix 秒时间戳，不是版本号，不能用于乐观锁。

**分页一致性**：列表按 Agent ID 字典序排序，不保证按 `created_at` 稳定排序，也不提供并发写入下的快照隔离。翻页期间有写入时可能漏项或重复。

**删除是软归档**：Agent 标记删除后再获取或再次删除返回 `404`；不停止已有 Session，也不清理环境。已有 Session 使用创建时的 Agent 快照，不受后续更新或删除影响——改配置不会影响在跑的会话。

**错误结构**：业务错误返回 `error` 对象（`type`、`code`、`message`、`param`）。鉴权、工作空间路由和限流错误可能由网关直接返回，结构与业务错误不同，客户端需兼容两种形态。常见码：`400 invalid_request_error` / `string_above_max_length`、`401 invalid_api_key`、`404 model_not_found` / `not_found_error`、`500 server_error`（重试并提供 `x-request-id` 提工单）。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


