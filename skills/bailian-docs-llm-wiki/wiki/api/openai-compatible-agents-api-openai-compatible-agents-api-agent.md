# openai compatible agents api openai compatible agents api agent

Agent 是百炼 OpenAI 兼容 Agents API 中的可复用配置对象，用于保存模型、自定义指令、工具（Function / MCP / Web Search / Automations）与多 Agent 设置。本文汇总 Agent 资源的五个管理接口（创建、获取、列出、更新、删除）、关键参数与约束。Agent 接口只负责保存配置，不启动 Session、模型或 MCP 服务，实际执行由 Session 侧完成。

## 接口总览

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1` 请求头。

| 操作 | 方法与路径 | 成功状态码 | 说明 |
| --- | --- | --- | --- |
| 创建 | `POST /agents` | `201` | 返回完整 Agent 对象；相同请求体重复提交会创建新资源 |
| 获取 | `GET /agents/{agent_id}` | `200` | 无 Query 参数 |
| 列出 | `GET /agents` | `200` | 返回列表信封，`data` 为 Agent 数组 |
| 更新 | `POST /agents/{agent_id}` | `200` | 顶层字段替换语义 |
| 删除 | `DELETE /agents/{agent_id}` | `200` | 软归档，返回 `agent.deleted` |

接口清单见 [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md)。

## 支持的模型

`model` 必须命中当前工作空间可用的模型，否则返回 `404 model_not_found`。[创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) 中列出的模型如下：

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

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `model` | string | 创建必填；更新可省略，显式 `null` 返回 `400` |
| `name` | string / null | 最多 128 字符 |
| `instructions` | string / null | 追加到默认指令，最多 1,048,576 字符 |
| `metadata` | object / null | 全字符串键值对；建议 ≤16 项，key ≤64 字符，value ≤512 字符 |
| `reasoning` | object / null | `effort`：`none`/`minimal`/`low`/`medium`/`high`/`xhigh`/`max`；`summary`：`concise`/`detailed`/`auto`/`null` |
| `text` | object / null | `format.type` 为 `text` 或 `json_schema`（后者需 `schema`）；`verbosity` 为 `low`/`medium`/`high` |
| `tools` | array / null | 每项必须有 `type` |
| `multi_agent` | object / null | `enabled` 必填；`max_concurrent_subagents` 执行侧支持 `1..32`，默认 6 |

`json_schema` 只约束最终输出，Function 调用不受影响。

> **注意**：`verbosity` 在配置层接受 `low`/`medium`/`high`，但 Session 执行侧当前只接受 `medium`；`max_concurrent_subagents` 执行侧默认 6，而响应中"不补默认值"，未显式设置时返回 `null`。配置可保存不等于执行时生效。

> **注意**：[更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) 的请求体说明称 `text` "只支持固定 `text` 输出"，但其响应字段与创建接口仍列出 `json_schema`。以创建接口的能力描述为准，更新结构化输出配置前建议先小流量验证。

### 工具类型

- **function**：`name`（同一 Agent 内不可重复）、`description`（可为 `null`）、`parameters`（JSON Schema，必须声明 `type: object`）。
- **mcp**：`server_label`（同一 Agent 内不可重复）、`transport`（`type` 为 `http` 或 `stdio`）。`http` 需 `server_url`，可选 `headers`（不要放密钥）；`stdio` 需 `command` 与绝对路径 `cwd`（路径段不能为 `.` 或 `..`），可选 `args`。通用可选项：`allowed_tools`（`null` 不过滤）、`required`（是否要求初始化成功）、`connection_origin`（`service` / `environment`，默认 `service`）。
- **web_search** / **automations**：仅需 `type`。

创建与更新只保存工具配置，不代表工具可执行。

### 响应对象

`id`、`object`（固定 `agent`）、`created_at` / `updated_at`（Unix 秒，**不是版本号**）、`name`、`metadata`、`model`、`reasoning`、`text`、`instructions`、`tools`、`multi_agent`。`tools` 每个分支只返回本分支字段；未设置的可选字段可能为 `null`。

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
```

### 获取与更新

```python
agent = client.beta.agents.retrieve("agent_xxx")
agent = client.beta.agents.update(
    "agent_xxx",
    reasoning={"effort": "medium", "summary": "auto"},
    tools=[{"type": "web_search"}],
)
```

更新语义（务必注意）：

- 省略的顶层字段保持原值；显式传入的对象/数组**整体替换**，不是递归 JSON Merge Patch。`metadata:{"a":"new"}` 会删除未出现的旧 key。
- `null` 清除可空字段，`tools: []` 替换为空列表，`metadata: {}` 替换为空对象。
- `{}` 不修改业务字段，也不保证 `updated_at` 变化。
- 冲突时服务端重读合并最多 3 次，耗尽返回 `500`；不提供公开的 `version` 或 ETag 条件更新。
- 先校验 patch 再查资源：非法 patch 与资源不存在同时发生时可能先返回 `400`。

### 分页列出

查询参数：`limit`（默认 20，建议 `1..100`）、`order`（`asc`/`desc`，默认 `desc`）、`after`（上一页 `last_id`，不含游标项）。响应含 `object: "list"`、`data`、`first_id`、`last_id`、`has_more`；空页时 `data: []`、两个 ID 为 `null`。

```python
page = client.beta.agents.list(limit=20, order="desc")
# 下一页：after=page.last_id，直到 has_more 为 false
```

列表按 Agent ID 字典序排序，**不保证按 `created_at` 稳定排序**，也不提供并发写入下的快照隔离。`after` 必须来自本集合上一页的 `last_id`，否则返回 `404`。详见 [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md)。

### 删除

```python
client.beta.agents.delete("agent_xxx")
# {"id": "agent_xxx", "object": "agent.deleted", "deleted": true}
```

删除为软归档：标记删除并记录时间，之后获取或再次删除返回 `404`。删除不停止已有 Session、不清理环境；已有 Session 使用创建时的 Agent 快照，不受影响（[删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md)）。

## 错误码

业务错误返回 `error` 对象，含 `type`、`code`、`message`、`param`。

| HTTP | 错误类型 / 错误码 | 处理 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error` | 修正字段类型、枚举、长度与工具跨字段约束；更新时省略 `model` 而非传 `null` |
| `400` | `invalid_request_error` / `string_above_max_length` | `instructions` 缩短至 1,048,576 字符内 |
| `401` | `authentication_error` / `invalid_api_key` | 检查 API Key 请求头 |
| `404` | `invalid_request_error` / `model_not_found` | 换用当前工作空间可用模型 |
| `404` | `not_found_error` / `not_found_error` | Agent ID 不存在/已删除/跨工作空间，或 `after` 游标非法 |
| `500` | `server_error` / `server_error` | 重试；持续失败提交工单并附 `x-request-id` |

鉴权、工作空间路由与限流错误可能由网关直接返回，结构与业务错误不同。

## 限制与注意事项

- **未知顶层字段不会报错**，可能被过滤并记录。不能以"请求未报错"判断字段已生效，应回读 Agent 对象确认。
- **无幂等键**：创建接口重复提交相同请求体会产生多个 Agent。
- **无乐观锁**：`updated_at` 不是版本号，并发更新需自行串行化。
- **跨工作空间隔离**：其他工作空间的 Agent ID 一律返回 `404`。
- **配置与执行分离**：工具可执行性、MCP 连通性、`verbosity`、并发上限均在 Session 执行时才校验。

> **注意**：`agent_id` 的格式描述在各文档中不一致——[获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md)、列出与删除接口要求"按不透明字符串使用"，而更新接口写作 `agent_<ULID>`。客户端应统一按不透明字符串处理，不要解析或自行拼接 ID。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


