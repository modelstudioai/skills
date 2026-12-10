# openai compatible agents api openai compatible agents api agent

Agent 是百炼 OpenAI 兼容 Agents API 中的可复用配置对象，用于保存模型、自定义指令、工具（Function / MCP / Web Search / Automations）与多 Agent 设置。本文汇总 Agent 资源的五个管理接口（创建、获取、列出、更新、删除）、关键参数与执行侧限制。Agent 本身只保存配置，实际执行由 Session 负责，接口总览见 [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md)。

## 接口总览

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1`。

| 操作 | 方法与路径 | 成功状态码 | SDK 方法 |
| --- | --- | --- | --- |
| 创建 | `POST /agents` | `201` | `client.beta.agents.create(...)` |
| 获取 | `GET /agents/{agent_id}` | `200` | `client.beta.agents.retrieve(id)` |
| 列出 | `GET /agents` | `200` | `client.beta.agents.list(...)` |
| 更新 | `POST /agents/{agent_id}` | `200` | `client.beta.agents.update(id, ...)` |
| 删除 | `DELETE /agents/{agent_id}` | `200` | `client.beta.agents.delete(id)` |

注意更新使用 `POST`（非 PATCH/PUT），删除返回 `{"id": ..., "object": "agent.deleted", "deleted": true}`。

## 支持的模型

`model` 必须命中当前工作空间可用模型，否则返回 `404 model_not_found`。完整列表见 [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md)。

| 品牌 | 模型 ID | 能力 |
| --- | --- | --- |
| 千问 | qwen4-max / qwen3.8-max | 推理、视觉理解、文本生成 |
| 千问 | qwen3.7-max | 推理、文本生成 |
| 千问 | qwen3.7-plus / qwen3.6-plus | 推理、视觉理解、文本生成 |
| DeepSeek | deepseek-v4-pro | 推理、文本生成 |
| 智谱 AI | glm-5.3 / glm-5.2 | 推理、文本生成 |
| 月之暗面 | kimi-k3 | 推理、视觉理解、文本生成 |

只有具备视觉理解能力的模型才能处理创建会话时传入的图片。模型列表持续更新，以控制台下拉列表为准。

## 关键参数

### 顶层字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string | 创建必填；更新可省略，显式 `null` 返回 `400` |
| `name` | string / null | 展示名称，≤128 字符 |
| `instructions` | string / null | 追加到默认指令的自定义指令，≤1,048,576 字符 |
| `metadata` | object / null | 字符串键值对；建议 ≤16 项，key ≤64 字符，value ≤512 字符，值必须为字符串 |
| `reasoning` | object / null | `effort`：`none`/`minimal`/`low`/`medium`/`high`/`xhigh`/`max`；`summary`：`concise`/`detailed`/`auto`/`null`（`null` 关闭摘要） |
| `text` | object / null | `format.type`：`text` 或 `json_schema`（后者需 `schema`）；`verbosity`：`low`/`medium`/`high` |
| `tools` | array / null | 每项必须有 `type`，支持 `function`、`mcp`、`web_search`、`automations` |
| `multi_agent` | object / null | `enabled`（父对象存在时必填）、`max_concurrent_subagents` |

`text.format.schema` 只约束最终输出，不影响 Function 调用。

### 工具配置要点

- **function**：`name`、`description`（可为 `null`）、`parameters` 均必填，`parameters` 必须声明 `type: object`；更新时同一 Agent 内 `name` 不可重复。
- **mcp**：`server_label` 必填且同一 Agent 内不可重复；`transport.type` 为 `http`（需 `server_url`，可选 `headers`）或 `stdio`（需 `command`、`cwd`，可选 `args`）。`cwd` 必须为绝对路径且路径段不含 `.` / `..`。可选 `allowed_tools`（`null` 不过滤）、`required`（是否要求初始化成功）、`connection_origin`（`service` / `environment`，默认 `service`）。**不要在 `headers` 中放密钥。**
- **web_search / automations**：只需 `type` 固定值。

### 响应字段

Agent 对象固定 `object: "agent"`，包含 `id`、`created_at`、`updated_at`（Unix 秒，非版本号）以及上述配置字段。未设置的可选字段返回 `null`；`tools` 每个分支只返回本分支字段；`multi_agent.max_concurrent_subagents` 不补默认值。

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

创建只保存配置，不启动 Session、模型或 MCP 服务；**相同请求体重复提交会创建新资源**（无幂等去重）。

### 分页列出

查询参数：`limit`（默认 20，建议 `1..100`）、`order`（`asc`/`desc`，默认 `desc`）、`after`（上一页 `last_id`，不含游标项）。响应信封为 `object: "list"`，含 `data`、`first_id`、`last_id`、`has_more`。

```python
page = client.beta.agents.list(limit=20, order="desc")
for agent in page.data:
    print(agent.id, agent.name)
```

首次不传 `after`，后续传上一页 `last_id`；`after` 不属于本集合时返回 `404`。

### 更新（顶层替换语义）

详见 [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md)。

- 省略的顶层字段保持原值；显式传入的对象/数组**整体替换**；`null` 清除可空字段。
- 不是递归 JSON Merge Patch：`metadata: {"a": "new"}` 会删除未出现的旧 key；`{}` 替换为空对象，`tools: []` 替换为空列表。
- `{}` 不修改业务字段，也不保证 `updated_at` 变化。
- 写冲突时服务端重读合并最多 3 次，耗尽返回 `500`；不提供 `version` / ETag 条件更新。
- 先校验 patch 再查资源：非法 patch 与资源不存在同时发生时可能先返回 `400`。

```python
agent = client.beta.agents.update(
    "agent_xxx",
    reasoning={"effort": "medium", "summary": "auto"},
    tools=[{"type": "web_search"}],
)
```

### 删除

删除为**软归档**：标记删除并记录时间，之后获取或再次删除均返回 `404`。删除不停止已有 Session、不清理环境；已有 Session 使用创建时的 Agent 快照，不受后续更新或删除影响（见 [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md)）。

## 限制与注意事项

> **注意**：`text` 字段在创建接口中支持 `format.type = json_schema`，但更新接口文档写明"只支持固定 `text` 输出"。若需要结构化输出，建议在创建时设置，更新前先小范围验证。

> **注意**：`text.verbosity` 枚举为 `low`/`medium`/`high`，但 Session 执行侧当前只接受 `medium`；`multi_agent.max_concurrent_subagents` 执行侧支持 `1..32`、默认 6，而 Agent 读取接口不补默认值（可能返回 `null`）。配置保存成功不等于执行侧生效。

> **注意**：`agent_id` 在获取/列出/删除文档中要求"按不透明字符串使用"，仅更新文档给出 `agent_<ULID>` 格式。请勿依赖 ID 结构做解析或排序逻辑。

其他要点：

- **未知顶层字段不会报错**，可能被过滤并记录，不能以"请求未报错"判断字段已生效。
- 列表按 Agent ID 字典序排序，不保证按 `created_at` 稳定排序，也不提供并发写入下的快照隔离。
- 工具配置保存成功不代表工具可执行（MCP 连通性、Function 实现需自行保障）。
- 资源隔离于工作空间：跨工作空间、已删除或格式错误的 ID 统一返回 `404`。

### 常见错误码

业务错误返回 `error` 对象，含 `type`、`code`、`message`、`param`。

| HTTP | 错误码 | 处理 |
| --- | --- | --- |
| `400` | `invalid_request_error` | 补齐 `model`、修正类型/枚举/长度与工具跨字段约束；更新时省略 `model` 而非传 `null` |
| `400` | `string_above_max_length` | `instructions` 缩短到 1,048,576 字符内 |
| `401` | `invalid_api_key` | 检查 `Authorization` 头 |
| `404` | `model_not_found` | 换用当前工作空间可用模型 |
| `404` | `not_found_error` | 使用存在且未删除的 Agent ID；列表翻页使用本集合的 `last_id` |
| `500` | `server_error` | 重试；持续失败提交工单并附 `x-request-id` |

鉴权、工作空间路由与限流错误可能由网关直接返回，结构与业务错误不同，客户端需兼容解析。

## 来源文档

- [Agents](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent)
- [创建 Agent](../../raw/_short/openai-compatible-agents-api-agent-create-49e111e036159fc7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-create)
- [获取 Agent](../../raw/_short/openai-compatible-agents-api-agent-get-bbb6d8d376949d00.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-get)
- [列出 Agent](../../raw/_short/openai-compatible-agents-api-agent-list-acb0f64a308a130e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-list)
- [更新 Agent](../../raw/_short/openai-compatible-agents-api-agent-update-d58f45a61b382db0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-update)
- [删除 Agent](../../raw/_short/openai-compatible-agents-api-agent-delete-dc1ac5e5dd03a58d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-agent-delete)


