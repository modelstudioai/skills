# openai compatible agents api openai compatible agents api agent

Agent 是百炼 OpenAI 兼容 Agents API 中的可复用配置对象，用于保存模型、自定义指令、工具（Function / MCP / Web Search）与多 Agent 设置。本组接口提供 Agent 的创建、获取、列出、更新和删除五个操作，全部为配置管理，不会启动 Session、模型或 MCP 服务。所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1` 两个请求头。

## 接口总览

| 操作 | 方法与路径 | 成功状态码 | SDK 方法 |
| --- | --- | --- | --- |
| 创建 | `POST /agents` | `201` | `client.beta.agents.create(...)` |
| 获取 | `GET /agents/{agent_id}` | `200` | `client.beta.agents.retrieve(id)` |
| 列出 | `GET /agents` | `200` | `client.beta.agents.list(...)` |
| 更新 | `POST /agents/{agent_id}` | `200` | `client.beta.agents.update(id, ...)` |
| 删除 | `DELETE /agents/{agent_id}` | `200` | `client.beta.agents.delete(id)` |

各操作的完整字段定义见 [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) 下的子文档。

> **注意**：更新使用 `POST /agents/{agent_id}`，不是 `PATCH`/`PUT`；且语义为顶层字段整体替换，而非递归 JSON Merge Patch。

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

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string | 创建必填；更新可省略，显式 `null` 返回 `400` |
| `name` | string / null | 展示名称，最多 128 字符 |
| `instructions` | string / null | 追加到默认指令的自定义指令，最多 1,048,576 字符 |
| `metadata` | object / null | 字符串键值对；建议 ≤16 项，key ≤64 字符，value ≤512 字符，值必须全为字符串 |

### reasoning

- `effort`：`none`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`
- `summary`：`concise`、`detailed`、`auto`

### text

- `format.type`：固定 `text`
- `verbosity`：`low`、`medium`、`high`

> **注意**：`verbosity` 在配置侧接受三个枚举值，但 Session 执行侧当前只接受 `medium`。保存成功不代表执行时生效。

### tools

数组，每项必须提供 `type`，当前支持三种：

- **function**：`name`（同一 Agent 内不可重复）、`description`（可为 `null`，但字段必填）、`parameters`（JSON Schema，必须声明 `type: object`）。
- **mcp**：`server_label`（同一 Agent 内不可重复）、`transport`（`type` 为 `http` 时需 `server_url`，可选 `headers`；`type` 为 `stdio` 时需 `command` 与绝对路径 `cwd`，路径段不能为 `.` 或 `..`，可选 `args`）、`allowed_tools`（`null` 表示不过滤）、`required`、`connection_origin`（`service` / `environment`，默认 `service`）。
- **web_search**：仅需 `type: "web_search"`。

MCP 的 `headers` 不要放密钥。创建/更新只保存配置，不代表工具可执行。

### multi_agent

- `enabled`：boolean，父对象存在时必填
- `max_concurrent_subagents`：integer / null，执行侧支持 `1..32`，默认 6；响应中不补默认值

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

相同请求体重复提交会创建新资源，接口不做幂等去重。

### 更新（部分字段）

```python
agent = client.beta.agents.update(
    "agent_xxx",
    name="example-agent",
    metadata={"purpose": "qa"},
    reasoning={"effort": "medium", "summary": "auto"},
    tools=[{"type": "web_search"}],
)
```

省略的顶层字段保持原值；显式传入的对象/数组整体替换；`null` 清除可空字段。例如 `metadata:{"a":"new"}` 会删除未出现在新对象中的旧 key。`{}` 不修改业务字段，也不保证 `updated_at` 变化。详见 [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md)。

### 分页列出

查询参数：`limit`（默认 20，建议 `1..100`）、`order`（`asc` / `desc`，默认 `desc`）、`after`（上一页 `last_id`）、`before`（上一页 `first_id`，反向翻页）。`after` 与 `before` 不能同时传，否则 `400`。

响应信封：`object: "list"`、`data`、`first_id`、`last_id`、`has_more`。空页时 `data` 为 `[]`，两个游标为 `null`。

> **注意**：列表按 Agent ID 字典序排序，**不保证按 `created_at` 稳定排序**，也不提供并发写入下的快照隔离。`has_more` 仅表示当前扫描方向还有结果。参见 [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md)。

### 删除

```bash
curl -sS -X DELETE "$BASE_URL/agents/agent_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

返回 `{"id": "...", "object": "agent.deleted", "deleted": true}`。删除为软归档，之后获取或再次删除均返回 `404`。已有 Session 使用创建时的 Agent 快照，不受删除影响，也不会被停止或清理环境。

## 响应对象

除列表信封和删除信封外，各接口返回完整 Agent 对象：`id`、`object: "agent"`、`created_at`、`updated_at`（Unix 秒时间戳，**不是版本号**）、`name`、`metadata`、`model`、`reasoning`、`text`、`instructions`、`tools`、`multi_agent`。未设置的可选字段可能返回 `null`；`tools` 中每个分支只返回本分支字段。

## 限制与注意事项

- **未知顶层字段静默过滤**：不会报错，可能被过滤并记录。不能以「请求未报错」判断字段已生效。
- **无乐观锁**：不提供公开的 `version` 或 ETag 条件更新字段。更新冲突时服务端重新读取并合并，最多尝试 3 次，耗尽返回 `500`。
- **校验顺序**：更新先校验 patch 再查询资源，非法 patch 与资源不存在同时发生时可能先返回 `400`。
- **ID 视为不透明字符串**：多数接口要求按不透明字符串使用 `agent_id`。

> **注意**：[更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) 将 `agent_id` 描述为 `agent_<ULID>` 格式，而创建/获取/列出/删除均要求按不透明字符串处理。建议不要依赖该格式做解析或校验。

### 常见错误码

| HTTP | type / code | 处理 |
| --- | --- | --- |
| `400` | `invalid_request_error` | 修正字段类型、枚举、长度与跨字段约束；更新时省略 `model` 而非传 `null` |
| `400` | `string_above_max_length` | `instructions` 缩短至 1,048,576 字符内 |
| `401` | `authentication_error` / `invalid_api_key` | 检查 `Authorization` 头 |
| `404` | `model_not_found` | 换用当前工作空间可用的模型 ID |
| `404` | `not_found_error` | Agent 不存在、已删除或属于其他工作空间；列表场景改用上一页返回的 `last_id` |
| `500` | `server_error` | 稍后重试；持续失败提交工单并附 `x-request-id` |

鉴权、工作空间路由和限流错误可能由网关直接返回，结构可能与业务 `error` 对象（`type`、`code`、`message`、`param`）不同。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


