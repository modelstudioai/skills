# openai compatible agents api openai compatible agents api agent

Agent 是百炼 OpenAI 兼容 Agents API 中的可复用配置资源，用于保存模型、自定义指令、工具（function / mcp / web_search）与多 Agent 设置。通过 `/agents` 端点可以创建、获取、列出、更新和删除 Agent 配置；所有操作只管理配置本身，不会启动 Session、模型或 MCP 服务。本文汇总五个子接口的调用方式、关键参数与限制，便于开发者快速接入。

## 接口总览

| 操作 | 方法与路径 | 成功状态码 | Python SDK |
| --- | --- | --- | --- |
| 创建 | `POST /agents` | `201` | `client.beta.agents.create(...)` |
| 获取 | `GET /agents/{agent_id}` | `200` | `client.beta.agents.retrieve(id)` |
| 列出 | `GET /agents` | `200` | `client.beta.agents.list(...)` |
| 更新 | `POST /agents/{agent_id}` | `200` | `client.beta.agents.update(id, ...)` |
| 删除 | `DELETE /agents/{agent_id}` | `200` | `client.beta.agents.delete(id)` |

完整入口见 [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md)。

**通用请求头**（所有接口一致）：

```
Authorization: Bearer $DASHSCOPE_API_KEY
OpenAI-Beta: agents=v1
Content-Type: application/json   # 仅带请求体时
```

## 支持的模型

`model` 必须命中当前工作空间可用的模型，否则返回 `404 model_not_found`。据 [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) 的可选模型列表：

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

### 顶层字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string | 创建必填；更新可省略但显式 `null` 返回 `400` |
| `name` | string / null | 展示名称，最多 128 字符 |
| `instructions` | string / null | 追加到默认指令的自定义指令，最多 1,048,576 字符 |
| `metadata` | object / null | 字符串键值对；建议 ≤16 项，key ≤64 字符，value ≤512 字符 |
| `reasoning` | object / null | `effort`：`none/minimal/low/medium/high/xhigh/max`；`summary`：`concise/detailed/auto` |
| `text` | object / null | `format.type` 固定 `text`；`verbosity`：`low/medium/high` |
| `tools` | array / null | 每项必须有 `type`，支持 `function`、`mcp`、`web_search` |
| `multi_agent` | object / null | `enabled`（父对象存在时必填）、`max_concurrent_subagents`（执行侧支持 1..32，默认 6） |

> **注意**：`text.format.verbosity` 在配置层接受 `low/medium/high`，但 Session 执行侧当前只接受 `medium`；`multi_agent.max_concurrent_subagents` 的默认值 6 只在执行侧生效，Agent 响应中不补默认值。保存成功不代表配置在执行时全部可用。

### 工具配置

- **function**：`name`（必填，同一 Agent 内不能重复）、`description`（必填，可为 `null`）、`parameters`（JSON Schema，必须声明 `type: object`）。
- **mcp**：`server_label`（必填，同一 Agent 内不能重复）、`transport`（`type` 为 `http` 时需 `server_url`，可选 `headers`；`type` 为 `stdio` 时需 `command` 和绝对路径 `cwd`，路径段不能是 `.` 或 `..`，可选 `args`）、`allowed_tools`（`null` 表示不过滤）、`required`、`connection_origin`（`service`/`environment`，默认 `service`）。`headers` 中不要放密钥。
- **web_search**：仅需 `{"type": "web_search"}`。

### 响应对象

所有读接口返回完整 Agent 对象：`id`（不透明字符串）、`object`（固定 `agent`）、`created_at` / `updated_at`（Unix 秒时间戳，**不是版本号**）、以及上述配置字段。未设置的可选字段可能返回 `null`；`tools` 每个分支只返回本分支字段。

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

相同请求体重复提交会创建新资源（无幂等去重），详见 [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md)。

### 获取与列出

```python
agent = client.beta.agents.retrieve("agent_xxx")

page = client.beta.agents.list(limit=20, order="desc")
for a in page.data:
    print(a.id, a.name)
```

[列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) 的分页规则：

- `limit` 默认 20，建议 `1..100`；`order` 为 `asc`/`desc`，默认 `desc`。
- 正向翻页传上一页 `last_id` 作为 `after`；反向翻页传 `first_id` 作为 `before`；两者同时传返回 `400`。
- 列表按 Agent ID 字典序排序，**不保证按 `created_at` 稳定排序**，也不提供并发写入下的快照隔离；`has_more` 表示当前扫描方向还有结果。

### 更新

```python
agent = client.beta.agents.update(
    "agent_xxx",
    name="example-agent",
    metadata={"purpose": "qa"},
    reasoning={"effort": "medium", "summary": "auto"},
    tools=[{"type": "web_search"}],
)
```

[更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) 采用**顶层字段替换语义**，不是递归 JSON Merge Patch：

- 省略的顶层字段保持原值；显式传入的对象/数组整体替换；`null` 清除可空字段。
- `metadata: {"a": "new"}` 会删除未出现在新对象中的旧 key；`{}` 替换为空对象，`tools: []` 替换为空列表。
- `{}` 请求体不修改业务字段，也不保证 `updated_at` 变化。
- 更新冲突时服务端自动重读合并，最多尝试 3 次，耗尽返回 `500`；不提供公开的 `version` 或 ETag 条件更新。
- 先校验 patch 再查询资源：非法 patch 与资源不存在同时发生时，可能先返回 `400`。

### 删除

```python
client.beta.agents.delete("agent_xxx")
# 返回 {"id": "agent_xxx", "object": "agent.deleted", "deleted": true}
```

[删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) 为软归档：标记删除并记录时间，之后获取或再次删除返回 `404`。删除不停止已有 Session、不清理环境；已有 Session 使用创建时的 Agent 快照，不受后续更新或删除影响。

## 错误码

业务错误统一返回 `error` 对象（含 `type`、`code`、`message`、`param`）：

| HTTP | 错误码 | 处理方式 |
| --- | --- | --- |
| `400` | `invalid_request_error` | 修正字段类型、枚举、长度与跨字段约束；更新时省略 `model` 而非传 `null` |
| `400` | `string_above_max_length` | `instructions` 缩短到 1,048,576 字符以内 |
| `401` | `invalid_api_key` | 携带有效的 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| `404` | `model_not_found` | 改为当前工作空间可用的模型 ID |
| `404` | `not_found_error` | 使用当前工作空间中存在且未删除的 Agent ID；分页游标须来自本集合上一页 |
| `500` | `server_error` | 稍后重试；持续失败时提交工单并提供 `x-request-id` |

鉴权、工作空间路由和限流错误可能由网关直接返回，结构可能与业务错误不同。

## 限制和注意事项

- **ID 使用方式**：`agent_id` 应按不透明字符串处理。更新接口文档标注格式为 `agent_<ULID>`，其余接口均要求按不透明字符串使用——不要依赖 ID 内部结构做解析或排序逻辑。
- **未知字段静默过滤**：创建和更新时，未知顶层字段不会报错，可能被过滤并记录。**不能以请求未报错判断字段已生效**，应回读 Agent 对象确认。
- **配置 ≠ 可执行**：创建/更新只保存工具配置，不代表工具可执行；MCP 服务、模型均在 Session 执行时才真正连接。
- **跨工作空间隔离**：`agent_id` 不存在、已删除或属于其他工作空间时统一返回 `404`。
- **无乐观锁**：`updated_at` 不是版本号，接口不提供条件更新；并发写场景需自行控制。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


