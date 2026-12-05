# openai compatible agents api openai compatible agents api session

Session 是百炼 OpenAI 兼容 Agents API 中的会话资源，用于绑定 Agent 配置与运行环境，并承载多轮对话的执行状态、历史记录和产物。本文汇总 Session 的完整生命周期管理（创建、获取、列出、更新、删除）及其子资源（Events、Items、Turns、Subagents、Artifacts）的接口用法与关键约束，面向需要集成 Agents API 的开发者。

## 资源模型概览

一个 Session 下挂载以下子资源，完整的资源目录见 [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md)：

| 子资源 | 说明 | 主要操作 |
| --- | --- | --- |
| Events | 提交输入 / 取消 / 工具结果，订阅 SSE 实时事件流 | POST、GET (SSE) |
| Items | 根 Agent 跨 Turn 的历史记录 | 仅列表查询 |
| Turns | 单轮执行的状态、时间边界与 Token 用量 | 列出、获取、列出 Turn 的 Item |
| Subagents | 模型协作产生的子 Agent 及其历史 | 列出、获取及各自的 Turn/Item 查询 |
| Artifacts | Turn 完成后生成的不可变产物版本 | 列出、获取、下载、删除 |

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，建议同时携带 `OpenAI-Beta: agents=v1`。Python SDK 通过 `client.beta.agents.sessions.*` 访问。

## Session 生命周期

### 创建 Session

`POST /agents/sessions`，详见[创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

- 非流式返回 `201` JSON；`stream=true` 时返回 `201 text/event-stream`。**`201` 只表示 Session 和首轮输入已受理，不表示 Turn 执行完成**。
- 关键请求体字段：
  - `environment`（object，必填）：运行环境。
  - `agent_id`（string，条件必填）：已保存 Agent ID，最多 64 字符。
  - `agent`（object，条件必填）：内联 Agent 配置；与 `agent_id` 同时提供时作为会话级覆盖，未覆盖字段沿用已保存值。
  - `model`：内联创建必填，预检上限 256 字符，必须命中当前工作空间可用模型。
  - `instructions`：系统指令，最多 1,048,576 Unicode 字符。
  - `reasoning.effort`：`none` / `minimal` / `low` / `medium` / `high` / `xhigh` / `max` / `ultra`，未指定返回 `none`；`reasoning.summary`：`auto` / `concise` / `detailed` / `none`，未指定返回 `auto`（字符串 `none` 与 JSON `null` 语义不同）。
  - `text.format` 只接受 `{"type":"text"}`；`text.verbosity` 只接受 `medium`。
  - `tools`：`function` 最多 32 个，MCP 最多 16 个，另支持 `web_search`。显式 `null` 不接受。
  - `multi_agent`：启用后 `max_concurrent_subagents` 范围 1–32，启用时缺失默认 6。
  - `input`：首轮输入，字符串是单条 user 文本消息的简写，空字符串会被拒绝；数组形式支持 `input_text` / `input_image`。

MCP 工具要点：`server_label` 同一 Agent 内唯一；`connection_origin` 为 `service` 时 `server_url` 只接受百炼定位 URL（`/api/v1/mcps/{code}/mcp`），为 `environment` 时接受环境可达的普通 HTTP 地址；stdio 传输必须有环境且 `cwd` 为绝对路径。

### 获取 Session

`GET /agents/sessions/{session_id}`，返回 `200` 和完整 Session 对象，包含 Agent 快照、环境安全摘要、`required_actions`（待处理的 Function 调用）和 `usage`。详见[获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md)。

- `status` 取值：`idle`、`in_progress`、`requires_action`、`failed`。
- **`status=idle` 或 HTTP `200` 不能证明上一轮 Turn 成功**，需结合 Turn 终态判断。
- `usage` 要求相关计数齐全，否则整个字段为 `null`。
- 内联配置生成的 `agent.id` 是会话快照 ID，不能通过 Agent GET 查询。
- Session 不存在、已归档或跨工作空间时返回 `404`。

### 列出 Session

`GET /agents/sessions`，分页参数：`limit`（默认 20，范围 1–100）、`order`（`asc`/`desc`，默认 `desc`）、`after`（游标，传上一页 `last_id`）、`agent_id`（过滤条件，重复传入返回 `400`）。

> **注意**：列表可能有短暂延迟，刚创建的 Session 可能暂时不可见；确认最新状态请使用获取 Session 接口。`before` 等未知 Query 参数会被忽略，反向翻页用 `order` + `after` 组合。

### 更新 Session

`POST /agents/sessions/{session_id}`，详见[更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md)。

- 仅支持更新 `metadata`、`agent.model`、`agent.reasoning.effort`（不能传 `summary`），未知字段拒绝。
- 更新只影响后续 Turn，不改变正在执行的 Turn，也不回写已保存的 Agent。
- `metadata` 整体替换：最多 16 项，key ≤ 64 字符，value 为字符串且 ≤ 512 字符；`null` 或 `{}` 清空。
- `metadata` 和 `agent` 至少出现一个；空请求体或整体 `{}` 返回 `400`；`agent: {}` 合法但不修改任何设置。
- 并发冲突返回 `409 conflict_error`，重新读取后重试。

> **注意**：创建接口的 `model` 预检上限为 256 字符，而更新入口的 `model` 上限为 1,048,576 字符，两处限制不一致；实际模型变更均须属于当前工作空间可用模型，建议按有效模型 ID 传入。另外，更新与 Artifact 文档中描述 Session ID 格式为 `sesn_<ULID>`，而各接口示例统一使用 `sess_xxx`，请将 Session ID 视为不透明字符串，不要依赖前缀做校验。

### 删除 Session

`DELETE /agents/sessions/{session_id}`。删除会停止执行、关闭输入接纳并清理公开历史：

- 清理未完成时返回 `409 conflict_error`，用同一请求重试。
- 删除成功后重复 DELETE 仍返回 `200` 删除信封（幂等）；再次 GET 返回 `404`。
- 响应对象类型固定为 `agent.session.deleted`，`deleted=true`。

## Events：驱动执行

### 提交 Event

`POST /agents/sessions/{session_id}/events`，返回 `202 Accepted`（Body 为空）。**`202` 只表示投递已受理**，执行结果需通过 SSE、Turn 终态和 Item 历史确认。详见[提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)。

请求体为 `events` 数组，支持三种事件类型：

| type | 用途 | 关键字段 |
| --- | --- | --- |
| `agent.session.input.message` | 提交 user 消息 | `input` 为消息数组（不是创建时的字符串简写），content 支持 `input_text` / `input_image` |
| `agent.session.input.cancel` | 取消当前正在执行的 Turn | 只接受 `type`，不接受 `turn_id` 等其他字段 |
| `agent.session.input.tool_result` | 回填 Function 调用结果 | `turn_id`、`call_id`（来自 `required_actions`）、`success`、`output` / `error` |

空数组 `[]` 表示空批受理，不产生输入；不同分支携带其他分支字段或未知字段会被拒绝。

### 订阅 Event SSE

`GET /agents/sessions/{session_id}/events`，返回 `200 text/event-stream`。**订阅不创建 Turn，也不启动模型**；推荐先建立 SSE 连接并确认就绪（收到注释行 `: connected`），再 POST 事件。

常用事件分组：

- Session：`agent.session.created` / `in_progress` / `idle` / `failed` / `requires_action`（携带完整快照）
- 环境：`agent.session.environment.ready` / `failed`
- Turn：`agent.session.turn.created` / `in_progress` / `completed` / `failed` / `cancelled`
- Item：`agent.session.turn.item.added` 及文本增量 `agent.session.turn.output_text.delta` 等

每个事件含公共字段 `type`、`event_id`、`session_id`，涉及 Turn 时带 `turn_id`。

## Turns 与 Items：核对执行结果

- 列出 Turn：`GET /agents/sessions/{session_id}/turns`
- 获取 Turn：`GET /agents/sessions/{session_id}/turns/{turn_id}`
- 列出 Turn 的 Item：`GET /agents/sessions/{session_id}/turns/{turn_id}/items`
- 列出 Session 全部 Item：`GET /agents/sessions/{session_id}/items`

关键语义（见[获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md)）：

- Turn 状态：`in_progress`、`waiting`、`completed`、`failed`、`cancelled`。**`waiting` 不是成功终态**，只有 `completed` / `failed` / `cancelled` 是终态。SSE 的 `turn.created` 中可能出现 `queued`，持久 Turn 从 `in_progress` 开始。
- `usage` 含 `input_tokens`（及 `cached_tokens` 明细）、`output_tokens`（及 `reasoning_tokens` 明细）、`total_tokens`；计数不齐时整个 `usage` 为 `null`。
- 所有查询接口均为只读：不启动模型、不恢复执行、不创建资源。
- 路径上下级必须匹配，Turn 不属于该 Session 时不返回数据。

Item 类型包括 `message`、`reasoning`、`function_call`、`function_call_output`、`command_execution`、`mcp_call`、`web_search_call`、`agent_message` 等，业务字段平铺在对象顶层。注意：

- Item 不提供单个获取或删除接口，只能通过列表查询。
- 持久 Item 采用终结内容；SSE 中进行中的 Item 不保证可在列表查到。
- 以字符串提交的工具结果，读取时会归一化为内容数组。

## Subagents：多 Agent 协作历史

子 Agent 由模型协作产生，**没有独立创建接口**，根 Agent（`root`）不作为子 Agent 返回。查询路径：

```
GET /agents/sessions/{sid}/subagents
GET /agents/sessions/{sid}/subagents/{subid}
GET /agents/sessions/{sid}/subagents/{subid}/items
GET /agents/sessions/{sid}/subagents/{subid}/turns
GET /agents/sessions/{sid}/subagents/{subid}/turns/{tid}
GET /agents/sessions/{sid}/subagents/{subid}/turns/{tid}/items
```

- Subagent 状态只有 `active` / `closed`；`active` 可以空闲等待，不表示持续运行。
- 子 Agent 的工具执行记录保存在自己的路径下，不混入根 Agent 的 Item 历史。
- 启用多 Agent 需在创建 Session 时配置 `multi_agent`，并发上限见创建接口。

## Artifacts：产物管理

Artifact 是 Turn 成功完成后生成的不可变产物版本，**没有公开创建接口**。操作：

| 操作 | 接口 | 说明 |
| --- | --- | --- |
| 列出 | `GET .../artifacts` | 支持 `environment_id` 过滤；不支持按 `turn_id` / `path` 服务端过滤，需客户端筛选 |
| 获取 | `GET .../artifacts/{artifact_id}` | 仅元数据（`path`、`size_bytes`、`turn_id` 等），不含下载地址或凭据 |
| 下载 | `GET .../artifacts/{artifact_id}/content` | 返回 `application/octet-stream` 二进制流 |
| 删除 | `DELETE .../artifacts/{artifact_id}` | 只删指定版本，不影响沙箱原文件和其他版本 |

注意事项（见[列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md)）：

- 需要工作空间已开通产物能力；未开通时托管环境完成 Turn 后列表返回空数组。
- `environment.type=none` 的 Session 无关联环境，产物列表可能返回 `404`。
- 本轮无新增产物时列表仍可能包含此前 Turn 的产物，用返回项的 `turn_id` 筛选本轮结果。
- `artifact_id` 是版本 ID，不是 `file_id` 或快照 ID。
- 下载时错误仍返回 JSON，建议先写入临时文件、确认 HTTP 状态后再重命名，避免把错误 Body 当作产物内容。
- Artifact 列表接口的 `before` 游标可用（与 `after` 互斥），这与 Session/Turn/Item 列表忽略 `before` 的行为不同。

## 通用约定与错误处理

- **分页**：统一使用 `limit`（1–100，默认 20）、`order`（默认 `desc`）、`after`（上一页 `last_id`，不含游标项）；除 Artifact 外 `before` 被忽略。列表信封含 `first_id` / `last_id` / `has_more`，空页时两个 ID 为 `null`。
- **隔离**：所有资源按工作空间隔离，跨工作空间访问一律 `404`。
- **常见错误码**：`400 invalid_request_error`（参数非法）、`401 authentication_error / invalid_api_key`、`404 not_found_error`、`409 conflict_error`（并发更新或删除清理中，重试）、`502/503 server_error / agents_api_upstream_unavailable`（稍后重试，持续失败时提交工单并附 `x-request-id`）。
- **异步语义**：创建返回 `201`、提交事件返回 `202` 都只代表受理；判断执行结果必须依据 Turn 终态（`completed` / `failed` / `cancelled`）与 Item 历史，不能依赖 HTTP 状态码或 Session `status=idle`。

## 来源文档

- [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-create)
- [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session)
- [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-get)
- [删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-delete)
- [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update)
- [列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list)
- [Events](../../raw/_short/openai-compatible-agents-api-event-e5798de5ec27ab06.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event)
- [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream)
- [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-post)
- [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-item-list)
- [Turns](../../raw/_short/openai-compatible-agents-api-turns-0aaad77002ed96fb.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turns)
- [Items](../../raw/_short/openai-compatible-agents-api-items-452e85c148d6a0f0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-items)
- [列出 Turn](../../raw/_short/openai-compatible-agents-api-turn-list-dc0b621b98536a27.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-list)
- [列出 Turn 的 Item](../../raw/_short/openai-compatible-agents-api-turn-item-list-f27f034171f9a2c9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-item-list)
- [获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-get)
- [Subagents](../../raw/_short/openai-compatible-agents-api-subagents-25d072bdcd7f5686.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagents)
- [获取 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-get-4c95133f4bda819b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-get)
- [列出 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-list-9276f4afd512a8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-list)
- [列出 Subagent 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-item-list-1076d81e881bd5d7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-item-list)
- [列出 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-list-23004aa98744fbe7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-list)
- [获取 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-get-7a3085b47ff396cd.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-get)
- [列出 Subagent Turn 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-turn-item--1fb58c8f3e4f3173.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-item-list)
- [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)


