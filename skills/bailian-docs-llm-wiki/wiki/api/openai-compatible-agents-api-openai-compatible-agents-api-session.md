# openai compatible agents api openai compatible agents api session

Session 是百炼 OpenAI 兼容 Agents API 中的会话容器，负责绑定 Agent 配置与运行环境，并承载多轮对话的执行状态、历史记录和产物。本文汇总 Session 的完整生命周期管理（创建、获取、列出、更新、删除）及其子资源（Events、Items、Turns、Subagents、Artifacts）的接口用法与关键约束，面向需要集成 Agent 会话能力的开发者。

## 资源模型概览

[Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) 下包含以下子资源：

| 子资源 | 作用 | 说明 |
| --- | --- | --- |
| Events | 提交消息 / 取消 / 工具结果，订阅 SSE 实时事件流 | 驱动执行的唯一入口 |
| Items | 根 Agent 跨 Turn 的历史记录 | 只读，无单个获取或删除接口 |
| Turns | 单轮执行的状态、时间边界与 Token 用量 | 只读查询 |
| Subagents | 模型协作产生的子 Agent 及其 Item / Turn | 由模型自动产生，无独立创建接口 |
| Artifacts | Turn 完成后生成的不可变产物版本 | 无公开创建接口 |

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1` 请求头。

## Session 生命周期

### 创建 Session

`POST /agents/sessions`，详见[创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

- 非流式返回 `201` JSON；`stream=true` 时返回 `201 text/event-stream`。**`201` 仅表示 Session 和首轮输入已受理，不表示 Turn 执行完成**。
- 关键请求体字段：
  - `environment`（object，必填）：运行环境。
  - `agent_id`（string，条件必填）：已保存 Agent ID，最多 64 字符；或改用内联 `agent` 对象。两者同时提供时，内联配置作为会话级覆盖，未覆盖字段沿用已保存值。
  - `model`（条件必填）：内联创建必填，引用已保存 Agent 时可继承；预检上限 256 字符，必须命中当前工作空间可用模型。
  - `instructions`：系统指令，最多 1,048,576 Unicode 字符。
  - `reasoning.effort`：`none` / `minimal` / `low` / `medium` / `high` / `xhigh` / `max` / `ultra`，未指定返回 `none`。
  - `reasoning.summary`：`auto` / `concise` / `detailed` / `null`；旧值 `"none"` 仍可传入但按 `null` 存储。
  - `text.format`：`type` 为 `text` 或 `json_schema`（后者需提供 `schema`，最终输出遵循 schema，工具调用不受影响）。
  - `tools`：`function` 最多 32 个，MCP 最多 16 个；另支持 `web_search`、`automations`。显式 `null` 不接受。
  - `multi_agent.max_concurrent_subagents`：启用时默认 6，显式值范围 1–32 且要求 `enabled=true`。
  - `input`：首轮输入，string 或 array。

MCP 工具的 `connection_origin` 默认为 `service`（`server_url` 只接受百炼定位 URL `/api/v1/mcps/{code}/mcp`）；`environment` 分支接受环境可达的普通 HTTP 地址，stdio 传输必须有环境。

### 获取与列出

- `GET /agents/sessions/{session_id}`：返回完整 Session 对象，含 Agent 快照、环境摘要、`required_actions` 和 `usage`。ID 不存在、已归档或跨工作空间返回 `404`。
- `GET /agents/sessions`：分页列出，支持 `limit`（1–100，默认 20）、`order`（`asc`/`desc`，默认 `desc`）、`after` 游标、`agent_id` 过滤和 `metadata[key]=value` 筛选（最多 16 个键，AND 组合）。翻页用上一页的 `last_id` 作为 `after`；`before` 等未知参数被忽略。

> **注意**：列表可能有短暂延迟，刚创建的 Session 可能暂时不可见；确认最新状态请使用 [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md)，不要依赖列表的即时可见性。另外，`status=idle` 或 HTTP `200` 不能证明上一轮 Turn 成功，需结合 Turn 终态判断。

Session 状态枚举：`idle`、`in_progress`、`requires_action`、`failed`。内联配置生成的 `agent.id` 是会话快照 ID，不能通过 Agent GET 查询。

### 更新 Session

`POST /agents/sessions/{session_id}`，仅支持更新 `metadata`、`prompt_cache_options`、`agent.model` 和 `agent.reasoning.effort`：

- 更新只影响后续 Turn，不改变正在执行的 Turn，也不回写已保存 Agent。
- `metadata` 整体替换，最多 16 项，key ≤64 字符，value ≤512 字符；`null` 或 `{}` 清空。
- `prompt_cache_options.ttl` 仅支持 `5m` 或 `1h`，需配合消息内容块中的 `prompt_cache_breakpoint` 使用。
- `agent.reasoning` 只能传 `effort`，不能传 `summary`；`effort=null` 重置为模型默认值。
- 并发冲突返回 `409 conflict_error`，重新读取后重试；空请求体或 `{}` 返回 `400`；`spend_control` 当前不支持。

> **注意**：[更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) 中 `agent.model` 的更新入口上限为 1,048,576 字符，而创建时的模型预检上限为 256 字符，两处限制不一致；实际取值仍必须命中当前工作空间可用模型，建议按短模型 ID 传入。此外该文档声明 Session ID 格式为 `sesn_<ULID>`，但各接口示例均使用 `sess_xxx`，获取/删除接口明确要求"按不透明字符串使用"——请勿对 ID 前缀做格式校验，直接透传服务端返回值。

### 删除 Session

`DELETE /agents/sessions/{session_id}`：停止执行、关闭输入接纳并清理公开历史。

- 清理未完成时返回 `409`，用同一请求重试。
- 删除成功后重复 DELETE 仍返回 `200` 删除信封（幂等），再次 GET 返回 `404`。
- 响应对象类型固定为 `agent.session.deleted`，`deleted=true`。

## 驱动执行：Events

Events 是与 Session 交互的核心通道，分为提交和订阅两个接口。

### 提交 Event

`POST /agents/sessions/{session_id}/events`，返回 `202 Accepted`（Body 为空）。**`202` 仅表示投递已受理，执行结果需通过 SSE、Turn 终态和 Item 历史确认**。请求体为 `events` 数组，支持三种事件类型：

| type | 用途 | 关键字段 |
| --- | --- | --- |
| `agent.session.input.message` | 提交 user 消息 | `input` 数组，`role=user`，`content` 为 `input_text` / `input_image` 片段 |
| `agent.session.input.cancel` | 取消当前 Turn | 只接受 `type`，不接受 `turn_id` |
| `agent.session.input.tool_result` | 回填 Function 结果 | `turn_id`、`call_id`、`success`、`output` / `error` |

```bash
curl -X POST "$BASE_URL/agents/sessions/sess_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "OpenAI-Beta: agents=v1" \
  -d '{"events":[{"type":"agent.session.input.message","input":[{"role":"user","content":[{"type":"input_text","text":"继续补充说明。"}]}]}]}'
```

注意：Event 的 `input` 是数组，不是创建 Session 时的字符串简写；不同事件分支携带其他分支字段或未知字段会被拒绝；空数组 `[]` 表示空批受理，不产生输入。

### 订阅 Event SSE

`GET /agents/sessions/{session_id}/events`，请求头 `Accept: text/event-stream`，返回 `200 text/event-stream`。**推荐先建立 SSE 连接并确认就绪（收到注释行 `: connected`），再 POST 事件**。订阅本身不创建 Turn、不启动模型。

常用事件分组：

- **Session 事件**：`agent.session.created` / `in_progress` / `idle` / `failed` / `requires_action`，携带完整 `session` 快照。
- **环境事件**：`environment.ready` / `failed` / `reset`。`reset` 表示托管沙箱已被替换，旧沙箱中的文件改动和进程不会保留。
- **Turn 事件**：`turn.created` / `in_progress` / `completed` / `failed` / `cancelled`，携带完整 `turn` 对象。
- **文本增量**：如 `agent.session.turn.output_text.delta`，含 `item_id`、`output_index`、`content_index`、`delta`。

每个事件都带公共字段 `type`、`event_id`、`session_id`，涉及 Turn 时带 `turn_id`。

## 历史查询：Items 与 Turns

### Items

`GET /agents/sessions/{session_id}/items` 返回根 Agent 跨 Turn 的 Item，不混入子 Agent 历史。Item 类型包括：

| type | 主要字段 |
| --- | --- |
| `message` | `role`、`phase`（`commentary`/`final_answer`/`null`）、`content` |
| `reasoning` | `summary`（`summary_text` 片段数组） |
| `function_call` / `function_call_output` | `call_id`、`name`、`arguments` / `output`、`error` |
| `command_execution` | `command`、`cwd`、`duration_ms`、`exit_code`、`output` |
| `mcp_call` | `server_label`、`name`、`arguments`、`output`、`error` |
| `web_search_call` | `action`（`search`/`open_page`/`find_in_page`/`other`） |
| `agent_message` | `sender_agent_id`、`recipient_agent_id`、`content` |

以字符串提交的工具结果，读取时会归一化为内容数组。持久 Item 采用终结内容；SSE 中进行中的 Item 不保证可在列表查到。

### Turns

- `GET /agents/sessions/{session_id}/turns`：列出根 Agent 的 Turn。
- `GET /agents/sessions/{session_id}/turns/{turn_id}`：获取单个 Turn。
- `GET /agents/sessions/{session_id}/turns/{turn_id}/items`：列出该 Turn 的 Item。

Turn 携带 `created_at` / `started_at` / `completed_at` 时间边界、结构化 `error`（`code` + `message`）和 `usage`（`input_tokens`、`cached_tokens`、`output_tokens`、`reasoning_tokens`、`total_tokens`）。相关计数不齐时整个 `usage` 为 `null`。

> **注意**：[获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) 的字段枚举写作 `in_progress`、`waiting`、`completed`、`failed`、`cancelled`，但同文档末尾又说明状态包含 `queued`（新建 Turn 开始执行前的持久状态）。集成时应同时处理 `queued` 和 `waiting`，且只有 `completed` / `failed` / `cancelled` 是终态，`waiting` 不是成功终态。

## Subagents

子 Agent 由模型多 Agent 协作产生（需在创建时启用 `multi_agent`），没有独立创建接口，`root` 不是可查询的子 Agent。查询路径均为只读：

- `GET .../subagents`、`GET .../subagents/{subagent_id}`
- `GET .../subagents/{subagent_id}/items`
- `GET .../subagents/{subagent_id}/turns[/{turn_id}[/items]]`

Subagent 状态为 `active` 或 `closed`；`active` 可以空闲等待，不表示持续运行。子 Agent 的工具执行记录保存在自己的路径下，不混入根 Agent 的 Item。所有路径上下级必须匹配，否则返回 `404`。

## Artifacts

Artifact 是 Turn 成功完成后发布的不可变产物版本，无公开创建接口：

- `GET .../artifacts`：列出，支持 `environment_id` 过滤；不支持按 `turn_id` 或 `path` 服务端过滤，需客户端自行筛选。
- `GET .../artifacts/{artifact_id}`：元数据（`path`、`size_bytes`、`turn_id` 等），不含文件正文和签名下载地址。
- `GET .../artifacts/{artifact_id}/content`：下载二进制流，`Content-Type: application/octet-stream`，带 `Content-Disposition` 附件文件名。
- `DELETE .../artifacts/{artifact_id}`：删除单个版本，不影响其他版本和沙箱原文件；删除后详情、下载和重复删除均返回 `404`（与 Session 删除的幂等行为不同）。

前提条件与注意事项：

- 目标工作空间需已开通产物能力，否则托管环境完成 Turn 后列表返回空数组。
- `environment.type=none` 的 Session 无关联环境，产物列表可能返回 `404`。
- 本轮无新增产物时列表仍可能包含此前 Turn 的产物，用返回项的 `turn_id` 区分。
- 下载错误仍返回 JSON，建议先写入临时文件、确认 HTTP 状态后再重命名，避免把错误 Body 当作产物内容。

## 通用约定与限制

- **分页**：所有列表统一使用 `limit`（1–100，默认 20）、`order`（默认 `desc`）、`after` 游标（传上一页 `last_id`，不含游标项）；`before` 被忽略，反向翻页用 `order` + `after`。响应信封含 `first_id`、`last_id`、`has_more`。
- **异步语义**：创建返回 `201`、提交 Event 返回 `202` 都只代表受理；执行结果以 SSE 事件、Turn 终态和 Item 历史为准。
- **工作空间隔离**：跨工作空间、路径层级不匹配的请求一律 `404`。
- **错误结构**：业务错误返回 `{"error":{"type","code","message","param"}}`；常见码为 `400 invalid_request_error`、`401 invalid_api_key`、`404 not_found_error`、`409 conflict_error`（重试）、`502/503 agents_api_upstream_unavailable`（稍后重试，持续失败提交工单并附 `x-request-id`）。网关错误可能使用不同结构。
- **SDK**：Python 可通过 `client.beta.agents.sessions.*` 访问全部接口（`retrieve` / `list` / `update` / `delete` / `events.create` / `events.stream` / `items.list` / `turns.*` / `subagents.*` / `artifacts.*`）。

## 来源文档

- [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session)
- [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-create)
- [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-get)
- [列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list)
- [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update)
- [删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-delete)
- [Events](../../raw/_short/openai-compatible-agents-api-event-e5798de5ec27ab06.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event)
- [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-post)
- [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream)
- [Items](../../raw/_short/openai-compatible-agents-api-items-452e85c148d6a0f0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-items)
- [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-item-list)
- [Turns](../../raw/_short/openai-compatible-agents-api-turns-0aaad77002ed96fb.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turns)
- [列出 Turn](../../raw/_short/openai-compatible-agents-api-turn-list-dc0b621b98536a27.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-list)
- [获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-get)
- [列出 Turn 的 Item](../../raw/_short/openai-compatible-agents-api-turn-item-list-f27f034171f9a2c9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-item-list)
- [Subagents](../../raw/_short/openai-compatible-agents-api-subagents-25d072bdcd7f5686.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagents)
- [列出 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-list-9276f4afd512a8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-list)
- [获取 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-get-4c95133f4bda819b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-get)
- [列出 Subagent 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-item-list-1076d81e881bd5d7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-item-list)
- [列出 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-list-23004aa98744fbe7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-list)
- [获取 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-get-7a3085b47ff396cd.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-get)
- [列出 Subagent Turn 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-turn-item--1fb58c8f3e4f3173.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-item-list)
- [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)


