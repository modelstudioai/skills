# openai compatible agents api openai compatible agents api session

Session 是百炼 OpenAI 兼容 Agents API 中的会话资源，用于把 Agent 配置、运行环境（environment）与多轮执行过程绑定在一起。围绕 Session 提供创建/获取/列出/更新/删除五类管理接口，以及 Events（输入与 SSE）、Turns（执行轮次）、Items（内容历史）、Subagents（子 Agent）、Artifacts（产物）五类子资源。本页汇总各接口的路径、关键参数、状态语义与使用约束，便于开发者快速集成。

## 资源模型与接口总览

Session 对象类型固定为 `agent.session`，核心字段包括 `id`、`status`、`created_at`、`last_active_at`、`agent`（当前生效的 Agent 快照）、`environment`（环境安全摘要）、`required_actions`、`usage`、`metadata`、`prompt_cache_options`。整体资源划分见 [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md)。

| 操作 | 方法与路径 | 成功状态码 |
| --- | --- | --- |
| 创建 Session | `POST /agents/sessions` | `201`（`stream=true` 时为 `201 text/event-stream`） |
| 获取 Session | `GET /agents/sessions/{session_id}` | `200` |
| 列出 Session | `GET /agents/sessions` | `200` |
| 更新 Session | `POST /agents/sessions/{session_id}` | `200` |
| 删除 Session | `DELETE /agents/sessions/{session_id}` | `200` |
| 提交 Event | `POST /agents/sessions/{session_id}/events` | `202`（Body 为空） |
| 订阅 Event SSE | `GET /agents/sessions/{session_id}/events` | `200 text/event-stream` |
| 列出 Item | `GET /agents/sessions/{session_id}/items` | `200` |
| 列出 / 获取 Turn | `GET .../turns`、`GET .../turns/{turn_id}` | `200` |
| 列出 Turn 的 Item | `GET .../turns/{turn_id}/items` | `200` |
| Subagent 系列 | `GET .../subagents[/{subagent_id}[/items|/turns[/{turn_id}[/items]]]]` | `200` |
| Artifact 系列 | `GET .../artifacts`、`GET .../artifacts/{artifact_id}`、`GET .../artifacts/{artifact_id}/content`、`DELETE .../artifacts/{artifact_id}` | `200` |

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，兼容客户端建议同时发送 `OpenAI-Beta: agents=v1`；SSE 订阅还需 `Accept: text/event-stream`。

## 创建 Session 的关键参数

创建时绑定 Agent 与运行环境，并可提交首轮输入，详见 [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

### Agent 与模型

- `environment`（object，必填）：运行环境。`type=none` 表示无环境；`type=openai_hosted` 为托管环境。
- `agent_id`（string/null，条件必填）：已保存 Agent ID，最多 64 字符。
- `agent`（object，条件必填）：内联 Agent 配置。与 `agent_id` 同时提供时作为**会话级覆盖**，未覆盖字段沿用已保存值。
- `model`（string，条件必填）：内联创建必填，引用已保存 Agent 时可继承；创建预检最多 256 字符，且必须命中当前工作空间可用模型。
- `instructions`（string/null）：系统指令，最多 1,048,576 Unicode 字符，执行时合并进系统提示词。
- `name`（string/null）：仅展示用，不参与执行。

> **注意**：内联配置生成的 `agent.id` 是**会话快照 ID**，不是可复用的已保存 Agent，无法通过 Agent GET 查询（见获取/列出 Session 的字段说明）。

### reasoning 与 text

- `reasoning.effort`：`none`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`、`ultra`；未指定返回 `none`。
- `reasoning.summary`：`auto`、`concise`、`detailed` 或 `null`（关闭摘要）；未指定返回 `null`，不回填 `auto`。
- `text.format`：`type` 为 `text` 或 `json_schema`；`json_schema` 需提供 `schema`，最终输出遵循该 schema，工具调用不受影响；缺失或 `null` 等价于 `{"type":"text"}`。
- `text.verbosity`：**只接受 `medium`**，缺失或 `null` 按 `medium` 处理。

> **注意**：`reasoning.summary` 的旧值 `"none"` 仍可传入，但按 `null` 存储，属兼容旧写法，新代码请直接使用 `null`。

### tools

`tools` 缺失为空列表，**显式 `null` 不接受**；`function` 最多 32 个，MCP 最多 16 个。

| 类型 | 关键约束 |
| --- | --- |
| `function` | `name` 1..64 字节，字符集 `A-Za-z0-9_.:-`，同一 Agent 内唯一；`description` 去空白后非空且 ≤1024 字节；`parameters` 必须是 `type: object` 的 JSON Schema |
| `mcp` | `server_label` 1..64 字节且唯一；`transport.type` 为 `http` 或 `stdio`；`connection_origin` 默认 `service`；`required` 控制是否要求初始化成功 |
| `web_search` | 仅需 `type` |
| `automations` | 仅需 `type` |

MCP 补充说明：
- `connection_origin=service` 时 `server_url` 只接受百炼定位 URL（`/api/v1/mcps/{code}/mcp`）；`environment` 时接受环境可达的普通 HTTP 地址。
- `authorization` 仅用于 `connection_origin=environment` 的 HTTP 分支。
- stdio 分支需 `command`、绝对路径 `cwd`，且必须有环境；`args` 可选。
- `allowed_tools=null` 表示不过滤。

### multi_agent

缺失或 `null` 为禁用；对象存在时 `enabled` 可省略，默认 `false`（显式 `null` 拒绝）。`max_concurrent_subagents` 显式取值要求 `enabled=true` 且范围 `1..32`，启用时缺失默认 6，禁用时返回 `null`。

## 会话状态与执行语义

- Session `status`：`idle`、`in_progress`、`requires_action`、`failed`。
- Turn 终态：`completed`、`failed`、`cancelled`；`queued` 为新建 Turn 开始执行前的持久状态，可通过 Turns 列表、详情和 SSE 读取。
- Subagent `status`：`active` / `closed`；`active` 可能只是空闲等待，不代表持续运行。

关键语义（务必按此实现客户端逻辑）：

1. 创建返回 `201` 只表示 Session 与首轮输入**已受理**，不代表 Turn 执行完成。
2. 提交 Event 返回 `202` 只表示持久接纳与投递已受理，执行结果需通过 SSE、Turn 终态和 Item 历史确认，见 [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)。
3. `status=idle` 或 HTTP `200` **不足以**证明上一轮 Turn 成功，必须结合 Turn 终态判断。
4. `usage` 要求相关计数齐全，否则整个字段为 `null`；`last_active_at` 不是版本号或锁。

> **注意**：Turn 文档的字段枚举写作 `in_progress`、`waiting`、`completed`、`failed`、`cancelled`，而同页补充说明与 SSE 文档给出的枚举为 `queued`、`in_progress`、`completed`、`failed`、`cancelled`。两处不一致，客户端应同时容忍 `queued` 与 `waiting`，并只把 `completed`/`failed`/`cancelled` 当作终态（`waiting` 明确不是成功终态）。

> **注意**：`session_id` 在更新 Session 与 Artifact 文档中标注格式为 `sesn_<ULID>`，而获取/删除/Events 等文档的示例使用 `sess_xxx` 并要求"按不透明字符串使用"。建议直接复用创建响应中的 `id`，不要在客户端做前缀或 ULID 校验。

## 使用方式

### 1. 提交输入、取消与工具结果

`POST /agents/sessions/{session_id}/events`，请求体为 `events` 数组（`[]` 表示空批受理，不产生输入）。三种事件类型互斥，携带其他分支字段或未知字段会被拒绝：

| `type` | 必填字段 | 说明 |
| --- | --- | --- |
| `agent.session.input.message` | `input`（非空数组） | 每项 `role` 固定 `user`，`content` 为非空的 `input_text` / `input_image` 片段数组 |
| `agent.session.input.cancel` | 仅 `type` | 只取消当前正在执行的 Turn，不接受 `turn_id` |
| `agent.session.input.tool_result` | `turn_id`、`call_id`、`success` | `output` 为字符串或 `input_text`/`input_image` 数组；失败时填 `error` |

```bash
curl -X POST "$BASE_URL/agents/sessions/sess_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "OpenAI-Beta: agents=v1" \
  -d '{"events":[{"type":"agent.session.input.message","input":[{"role":"user","content":[{"type":"input_text","text":"继续补充说明。"}]}]}]}'
```

注意：Event 的 `input` 是**数组**，不是创建 Session 时的字符串简写。`turn_id` / `call_id` 来自 Session 的 `required_actions`（`type=function_call`）。

### 2. 订阅 SSE

`GET /agents/sessions/{session_id}/events` 返回 `text/event-stream`，**订阅本身不创建 Turn、不启动模型**。推荐先建立连接并确认就绪，再 POST 事件。连接建立后先收到注释行 `: connected`（非 JSON 事件）。每个事件含公共字段 `type`、`event_id`、`session_id`、`turn_id`（涉及 Turn 时存在）。

常用事件分组（详见 [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md)）：

- Session：`agent.session.created` / `in_progress` / `idle` / `failed` / `requires_action`，携带 `session` 完整快照。
- 环境：`agent.session.environment.ready` / `failed`；`agent.session.environment.reset` 表示托管沙箱被替换，payload 含 `environment_id` 与递增 `reset_count`，**旧沙箱的文件改动与进程不保留**。
- Turn：`turn.created`（`status` 可为 `queued`）/ `in_progress` / `completed` / `failed` / `cancelled`，携带 `turn` 完整公开对象。
- 文本增量：如 `agent.session.turn.output_text.delta`，含 `item_id`、`output_index`、`content_index`、`delta`。

```python
with client.beta.agents.sessions.events.stream("sess_xxx") as stream:
    for event in stream:
        print(event.type)
```

### 3. 更新会话设置

更新仅支持 `metadata`、`prompt_cache_options`、`agent.model`、`agent.reasoning.effort`，且**只影响后续 Turn**，不改变正在执行的 Turn，也不回写已保存 Agent（见 [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md)）。

- `metadata`：整体替换；缺失保持原值，`null` 或 `{}` 清空；最多 16 项，key ≤64 字符且非空，value 为字符串且 ≤512 字符。
- `prompt_cache_options`：只支持 `ttl`（`5m` / `1h`，缺失按 `5m`）；`null` 清除，`{}` 按 `5m`；其他字段返回 `400 unknown_parameter`。需配合消息内容块中的 `prompt_cache_breakpoint` 使用。
- `agent`：`null` 拒绝，`{}` 合法但不修改任何设置，未知字段拒绝；`reasoning` 只能含 `effort`（不能传 `summary`），`effort=null` 重置为模型默认值。
- `metadata`、`prompt_cache_options`、`agent` 至少出现一个；空体、JSON `null`、`{}` 均返回 `400`；`spend_control` 当前不支持，传入返回 `400`。
- 并发更新冲突返回 `409 conflict_error`，重新读取后重试。

> **注意**：`agent.model` 在创建入口的预检上限为 256 字符，而更新入口标注上限为 1,048,576 字符。两处限制不一致，实际应始终传入当前工作空间可用的合法模型 ID，不要依赖更新入口的宽松长度。

### 4. 查询历史与核对结果

- `GET .../items`：根 Agent 跨 Turn 的 Item 历史，不混入子 Agent 历史，用于结果核对与断线恢复。
- `GET .../turns`、`GET .../turns/{turn_id}`、`GET .../turns/{turn_id}/items`：核对状态、时间边界、错误与 Token 用量。
- Subagent 路径下同构提供 list/get、items、turns、turn items；子 Agent 的工具执行记录保存在自己的路径下。
- 所有查询接口**不启动模型、不恢复执行、不创建资源**，路径上下级必须匹配，跨工作空间不返回数据。

Item 均有 `id`、`turn_id`、`type`，业务字段平铺在顶层（见 [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md)）：

| `type` | 主要字段 |
| --- | --- |
| `message` | `status`、`role`（`user`/`assistant`）、`phase`（`commentary`/`final_answer`/`null`）、`content` |
| `reasoning` | `status`、`summary`（`summary_text` 片段数组） |
| `function_call` | `status`、`call_id`、`name`、`arguments` |
| `function_call_output` | `status`、`call_id`、`output`（字符串提交会归一化为数组）、`error` |
| `command_execution` | `status`、`command`、`cwd`、`duration_ms`、`exit_code`、`output` |
| `mcp_call` | `status`、`server_label`、`name`、`arguments`、`output`、`error` |
| `web_search_call` | `status`、`action`（`search`/`open_page`/`find_in_page`/`other`） |
| `agent_message` | `sender_agent_id`、`recipient_agent_id`、`content` |

持久 Item 采用终结内容；SSE 的 `item.added` 可展示进行中状态，**实时未完成 Item 不保证可在列表查询到**。

Turn 的 `usage` 包含 `input_tokens`、`input_tokens_details.cached_tokens`、`output_tokens`、`output_tokens_details.reasoning_tokens`、`total_tokens`；计数不齐时整个 `usage` 为 `null`。Turn 级 `error` 为结构化对象（`code`、`message`），与 Session 级字符串 `error` 不同。

### 5. Artifacts（产物）

Artifact 是 Turn 成功完成后发布的**不可变版本**，对象类型 `agent.session.artifact`，字段含 `id`、`session_id`、`environment_id`、`turn_id`、`path`（沙箱完整路径）、`size_bytes`、`created_at`。列表/详情不返回底层存储标识、签名下载地址或凭据。

- 列表支持 `environment_id`、`limit`、`order`、`after`；**不支持按 `turn_id` 或 `path` 服务端过滤**，需分页后自行筛选。
- 下载 `GET .../artifacts/{artifact_id}/content` 返回 `application/octet-stream`，带 `Content-Length`、`Content-Disposition: attachment`、`Cache-Control: private, no-store`。错误仍返回 JSON，建议先写临时文件、确认 HTTP 状态后再重命名。
- 删除只移除指定版本，删除后详情/下载/重复删除均返回 `404`；**不等于删除沙箱原文件或上传的源文件**。

前提条件（见 [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md)）：目标工作空间需已开通产物能力，否则托管环境完成 Turn 后列表返回空数组；`environment.type=none` 的 Session 查询产物列表可能返回 `404`。本轮无新增产物时列表仍可能含此前 Turn 的产物，用返回项的 `turn_id` 区分。

## 分页约定

所有列表接口共用游标分页信封：`object=list`、`data`、`first_id`、`last_id`、`has_more`（空页时 `first_id`/`last_id` 为 `null`）。

- `limit`：默认 20，范围 `1..100`；Session 列表对空串或越界返回 `400`。
- `order`：`asc` / `desc`，默认 `desc`。
- `after`：传上一页 `last_id`，结果不含游标项；Session 列表要求 ≤256 字节且非空白。
- `before` 及其他未知 Query 参数被忽略，**反向翻页请用 `order` + `after`**。
- Session 列表额外支持 `agent_id` 过滤（显式空值非法、重复传入 `400`）与 `metadata[key]=value`（key 1..64 字符，value ≤512 字符，最多 16 键，AND 组合；重复 key、直接传 `metadata`、无键名均 `400`）。
- Session 列表按 `(created_at, 资源 ID)` 排序，**可能有短暂延迟**，刚创建的 Session 可能暂时不可见；需要最新状态请用获取 Session。列表不提供全局快照或立即可见性保证。

## 删除与错误处理

删除 Session 会停止执行、关闭输入接纳并清理公开历史：清理未完成返回 `409 conflict_error`（用同一请求重试）；删除成功后再次 DELETE 仍返回 `200` 删除信封（`object=agent.session.deleted`、`deleted=true`），再次 GET 返回 `404`；未知 ID 或跨工作空间 DELETE 返回 `404`。

业务错误体为 `{"error":{"type","code","message","param"}}`，网关/路由错误可能使用不同结构。常见错误：

| HTTP | 错误类型 / 错误码 | 处理建议 |
| --- | --- | --- |
| `400` | `invalid_request_error`、`unknown_parameter`、`invalid_value` | 按参数说明修正 `limit`/`order`/`after`、请求体字段 |
| `401` | `authentication_error` / `invalid_api_key` | 检查 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| `404` | `not_found_error` | 确认资源存在、未删除、属同一工作空间且路径层级匹配 |
| `409` | `conflict_error` | 删除：同一请求重试；更新：重新读取后重试 |
| `502` / `503` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试；持续失败提交工单并附 `x-request-id` |

> **注意**：`agents_api_upstream_unavailable` 在删除 Session 文档中标为 `503`，在 Turn/Subagent Item 等文档中标为 `502`。重试逻辑应同时覆盖 502 与 503，不要按单一状态码硬编码。

## 限制与注意事项速查

- `tools` 显式 `null` 不接受；`function` ≤32 个、MCP ≤16 个；函数名与 `server_label` 在同一 Agent 内唯一。
- `text.verbosity` 仅 `medium`；`json_schema` 只约束最终输出，不影响工具调用。
- `multi_agent.max_concurrent_subagents` 显式值需 `enabled=true`，范围 `1..32`，默认 6。
- 更新入口不支持 `spend_control`、`agent.reasoning.summary`，也不回写已保存 Agent。
- `environment` 返回的是**安全摘要**：`type=none` 时只有 `type`；`id`、`status`、`workspace_directory` 等无权威来源时省略；`vault_ids` 只表示创建时记录，不代表挂载完成；托管环境 `plugins` 当前为 `[]`。
- 托管沙箱可能触发 `environment.reset`，沙箱内文件改动与进程不保留，需依赖 Artifact 持久化重要产物。
- 判定"本轮是否成功"的唯一可靠依据是 Turn 终态 + Item 历史，而非 HTTP 状态码或 Session `idle`。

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
- [列出 Subagent Turn 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-turn-item--1fb58c8f3e4f3173.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-item-list)
- [获取 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-get-7a3085b47ff396cd.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-get)
- [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)


