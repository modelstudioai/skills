# openai compatible agents api openai compatible agents api session

Session 是 OpenAI 兼容 Agents API 中的会话资源，用于把 Agent 配置与运行环境绑定，并承载多轮 Turn 的执行、工具调用与历史。本文汇总 Session 的创建/获取/列出/更新/删除，以及其下 Events、Items、Turns、Subagents、Artifacts 子资源的端点、关键参数与使用约束。所有接口位于 `/agents/sessions` 路径下，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权，建议携带 `OpenAI-Beta: agents=v1`。

## 资源结构与端点总览

Session 之下按对象分层：Turn（一次执行）、Item（消息/工具调用等历史条目）、Subagent（子 Agent，拥有独立的 Turn 与 Item 路径）、Artifact（Turn 成功后发布的不可变产物版本）。完整目录见 [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md)。

| 操作 | 方法与路径 | 成功状态 |
| --- | --- | --- |
| 创建 Session | `POST /agents/sessions` | `201`（`stream=true` 时为 `201 text/event-stream`） |
| 获取 Session | `GET /agents/sessions/{session_id}` | `200` |
| 列出 Session | `GET /agents/sessions` | `200` 列表信封 |
| 更新 Session | `POST /agents/sessions/{session_id}` | `200` |
| 删除 Session | `DELETE /agents/sessions/{session_id}` | `200` 删除信封 |
| 提交 Event | `POST /agents/sessions/{session_id}/events` | `202`，Body 为空 |
| 订阅 Event SSE | `GET /agents/sessions/{session_id}/events` | `200 text/event-stream` |
| 列出 Item | `GET /agents/sessions/{session_id}/items` | `200` |
| 列出 / 获取 Turn | `GET .../turns`、`GET .../turns/{turn_id}` | `200` |
| 列出 Turn 的 Item | `GET .../turns/{turn_id}/items` | `200` |
| Subagent 系列 | `GET .../subagents[/{subagent_id}][/turns[/{turn_id}][/items]]` | `200` |
| Artifact 系列 | `GET/DELETE .../artifacts[/{artifact_id}[/content]]` | `200` |

所有 GET 查询都不会启动模型、不恢复执行、不创建资源。

## 创建 Session

`POST /agents/sessions` 绑定 Agent 与运行环境，可同时提交首轮输入。详细字段见 [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

关键请求体字段：

- `environment`（object，必填）：运行环境。`type=none` 表示无环境；托管环境为 `openai_hosted`。
- `agent_id`（string/null）与 `agent`（object）：条件必填。引用已保存 Agent 用 `agent_id`（≤64 字符）；内联配置用 `agent`。两者同时提供时，`agent` 作为**会话级覆盖**，未覆盖字段沿用已保存值。
- `agent.model`：内联创建必填；引用已保存 Agent 可继承。创建预检上限 256 字符，且必须命中当前工作空间可用模型。
- `agent.instructions`：系统指令，最多 1,048,576 Unicode 字符，执行时合并进系统提示词。
- `agent.reasoning.effort`：`none`/`minimal`/`low`/`medium`/`high`/`xhigh`/`max`/`ultra`，未指定返回 `none`。
- `agent.reasoning.summary`：`auto`/`concise`/`detailed`/`null`，`null` 关闭摘要，未指定返回 `null`（不回填 `auto`）。
- `agent.text.format`：`{"type":"text"}` 或 `{"type":"json_schema","schema":{...}}`；结构化输出只约束最终输出，不影响工具调用。`text.verbosity` 目前只接受 `medium`。
- `agent.tools`：缺失为空列表，**不接受显式 `null`**。支持 `function`（≤32 个）、`mcp`（≤16 个）、`web_search`、`automations`。
  - `function`：`name` 1..64 字节、字符集 `A-Za-z0-9_.:-` 且同 Agent 内唯一；`description` ≤1024 字节；`parameters` 必须是 `type: object` 的 JSON Schema。
  - `mcp`：`server_label` 唯一；`transport.type` 为 `http` 或 `stdio`；`connection_origin` 默认 `service`（只接受百炼定位 URL `/api/v1/mcps/{code}/mcp`），`environment` 可用环境可达的普通 HTTP 地址；`stdio` 必须有环境且 `cwd` 为绝对路径；`required` 控制是否要求初始化成功。
- `agent.multi_agent`：缺失或 `null` 为禁用；`max_concurrent_subagents` 显式值要求 `enabled=true` 且范围 `1..32`，启用时缺省为 6。
- `input`：首轮输入，string 或 array，条件必填。

> **注意**：`201` 只代表 Session 与首轮输入已受理，**不代表 Turn 已执行完成**；执行结果需通过 SSE、Turn 终态和 Item 历史确认。

## 更新 Session

`POST /agents/sessions/{session_id}` 只支持四类字段：`metadata`、`prompt_cache_options`、`agent.model`、`agent.reasoning.effort`，详见 [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md)。

- 三者至少出现一个；空请求体、JSON `null` 或整体 `{}` 返回 `400`。`agent: {}` 合法但不修改任何设置。
- `metadata` 整体替换，`null` 或 `{}` 清空；最多 16 项，key ≤64 字符，value 为字符串且 ≤512 字符。
- `prompt_cache_options.ttl` 只支持 `5m` / `1h`，`{}` 按 `5m` 处理，`null` 清除；需配合消息内容块中的 `prompt_cache_breakpoint` 使用。
- `agent.reasoning` 只能含 `effort`，不能传 `summary`；`effort: null` 重置为模型默认值。
- `spend_control` 当前不支持，传入返回 `400 unknown_parameter`。
- 更新**只影响后续 Turn**，不改变正在执行的 Turn，也不回写已保存 Agent；并发冲突返回 `409 conflict_error`，重新读取后重试。

```bash
curl -sS -X POST "$BASE_URL/agents/sessions/sess_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"metadata":{"source":"updated"},
       "agent":{"model":"qwen3.8-max","reasoning":{"effort":"medium"}}}'
```

> **注意**：`model` 长度上限在两个入口不一致——创建预检为 256 字符，更新入口为 1,048,576 字符；实际仍受"必须属于当前工作空间可用模型"约束。另外，更新与 Artifact 文档声明 ID 格式为 `sesn_<ULID>`，而获取/删除/示例统一使用 `sess_xxx` 并要求"按不透明字符串使用"。建议不要对前缀做校验，直接透传服务端返回的 ID。

## 查询、分页与状态判断

### Session 对象关键字段

`id`、`object=agent.session`、`created_at`、`last_active_at`（Unix 秒，**不是版本号或锁**）、`status`（`idle`/`in_progress`/`requires_action`/`failed`）、`agent`（当前生效快照）、`environment`（安全摘要）、`metadata`、`vault_ids`、`required_actions`、`error`、`usage`。

- `agent.id`：内联配置生成的是**会话快照 ID**，不是可复用的已保存 Agent，无法通过 Agent GET 查询。
- `required_actions`：待客户端处理的 Function 调用，含 `turn_id`、`call_id`、`name`、`arguments`，空时为 `[]`。
- `usage`：相关计数不齐时**整个字段为 `null`**，不要按 0 处理。
- `vault_ids` 只表示创建时记录的 Vault ID，不代表挂载完成。

### 分页约定

所有列表接口共用信封：`object=list`、`data`、`first_id`、`last_id`、`has_more`。查询参数 `limit`（默认 20，范围 1..100）、`order`（`asc`/`desc`，默认 `desc`）、`after`（上一页 `last_id`，不含游标项）。`before` 等未知参数被忽略，反向翻页请用 `order` + `after`。

Session 列表额外支持 `agent_id` 过滤和 `metadata[key]=value` 筛选（最多 16 键，AND 组合，重复 key 或直接传 `metadata` 返回 `400`），按 `(created_at, 资源 ID)` 排序。列表存在短暂延迟，刚创建的 Session 可能暂时不可见，确认最新状态请用 [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md)。

### Turn 与 Item

Turn 对象含 `status`、`created_at`/`started_at`/`completed_at`、结构化 `error{code,message}`、`usage`（含 `input_tokens_details.cached_tokens`、`output_tokens_details.reasoning_tokens`）。`subagent_id` 在根 Turn 为 `null`。终态只有 `completed`、`failed`、`cancelled`。

> **注意**：[获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) 的字段枚举写作 `in_progress`/`waiting`/`completed`/`failed`/`cancelled`，但同页补充说明与 SSE 文档使用 `queued` 表示"已创建未开始执行"。请以 `queued` 为排队态理解，`waiting` 属旧枚举；两者都不是成功终态。判断执行结果不要依赖 `session.status=idle` 或 HTTP `200`，必须结合 Turn 终态。

Item 类型（业务字段平铺在顶层，均含 `id`、`turn_id`、`type`）：`message`（`role`、`phase` 为 `commentary`/`final_answer`/`null`、`content`）、`reasoning`、`function_call`、`function_call_output`、`command_execution`、`mcp_call`、`web_search_call`、`agent_message` 等，见 [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md)。根 Agent 的 Item 列表不混入子 Agent 历史；持久 Item 采用终结内容，SSE 中进行中的 Item 不保证能在列表查到。以字符串提交的工具结果，读取时会归一化为内容数组。

## 事件与执行流程

推荐顺序：**先建立 SSE 连接并确认就绪，再 POST 事件**（订阅本身不创建 Turn、不启动模型）。

```bash
# 1) 订阅
curl -N "$BASE_URL/agents/sessions/sess_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" -H "Accept: text/event-stream"

# 2) 提交输入
curl -X POST "$BASE_URL/agents/sessions/sess_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" -H "Content-Type: application/json" \
  -d '{"events":[{"type":"agent.session.input.message",
       "input":[{"role":"user","content":[{"type":"input_text","text":"继续补充说明。"}]}]}]}'
```

提交 Event 的三种类型（见 [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)）：

| type | 说明 |
| --- | --- |
| `agent.session.input.message` | `input` 为 user 消息**数组**（不是创建时的字符串简写），`content` 片段为 `input_text` / `input_image` |
| `agent.session.input.cancel` | 只接受 `type`，取消当前正在执行的 Turn，不接受 `turn_id` |
| `agent.session.input.tool_result` | 需 `turn_id`、`call_id`、`success`，以及 `output`（字符串或内容数组）或 `error` |

`events: []` 为空批受理，不产生输入；跨分支携带其他字段或未知字段会被拒绝。`202` 仅表示持久接纳与投递已受理。

SSE 连接建立后先收到注释行 `: connected`（非 JSON 事件）。每个事件含 `type`、`event_id`、`session_id`、`turn_id`（可为 null）。常用分组：

- Session：`agent.session.created` / `in_progress` / `idle` / `failed` / `requires_action`（携带完整 `session` 快照）。
- 环境：`environment.ready` / `failed`；`environment.reset` 表示托管沙箱被替换，含 `environment_id` 与递增 `reset_count`，**旧沙箱的文件改动与进程不保留**。
- Turn：`turn.created`（可为 `queued`）/ `in_progress` / `completed` / `failed` / `cancelled`。
- 文本增量：`agent.session.turn.output_text.delta`（含 `item_id`、`output_index`、`content_index`、`delta`）。

Python SDK 对应 `client.beta.agents.sessions.*`，例如 `sessions.events.stream(...)`、`sessions.turns.list(...)`、`sessions.subagents.turns.retrieve(turn_id, session_id=..., subagent_id=...)`。

## Subagents

启用 `multi_agent` 后，子 Agent 拥有独立路径：`/subagents`、`/subagents/{id}`、`/subagents/{id}/items`、`/subagents/{id}/turns[/{turn_id}[/items]]`。Subagent 对象含 `parent_agent_id`、`name`、`instructions`、`status`（`active`/`closed`）、`opened_at`、`closed_at`。根 Agent 不作为子 Agent 返回；`active` 可能只是空闲等待，不代表持续运行；历史查询不会启动或恢复子 Agent。路径上下级必须匹配，否则不返回数据（`404`）。

## Artifacts

Artifact 是 Turn 成功完成后发布的不可变产物版本，支持列出、获取元数据、下载二进制、删除，见 [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md)。

- 字段：`id`（版本 ID，**不是 `file_id`**）、`session_id`、`environment_id`、`turn_id`、`path`（沙箱完整路径）、`size_bytes`、`created_at`。列表与详情均不返回底层存储标识、签名下载地址或凭据。
- 列表仅支持 `environment_id` 过滤，**不支持按 `turn_id` / `path` 服务端过滤**，需分页后自行筛选；本轮无新增产物时列表仍可能含此前 Turn 的产物。
- 下载：`GET .../artifacts/{artifact_id}/content`，成功返回 `application/octet-stream` + `Content-Disposition: attachment`、`Cache-Control: private, no-store`。错误仍返回 JSON，建议先写临时文件、确认 HTTP 状态后再重命名。
- 删除只移除指定版本，不影响其他版本、沙箱原文件与上传源文件；删除后详情/下载/重复删除均返回 `404`。

## 限制与注意事项

- **产物能力依赖工作空间开通**：未开通时托管环境完成 Turn 后列表返回空数组；`environment.type=none` 的 Session 无关联环境，产物列表可能返回 `404`。
- **删除 Session**：会停止执行、关闭输入接纳并清理公开历史；清理未完成返回 `409 conflict_error`，用同一请求重试。删除成功后重复 DELETE 仍返回 `200` 删除信封，再次 GET 返回 `404`。
- **跨工作空间/已归档资源**统一返回 `404`，不区分"不存在"与"无权限"。
- **工具数量上限**：`function` ≤32、`mcp` ≤16；`tools` 不接受显式 `null`。
- **列表无全局快照或立即可见性保证**，断线恢复请以 Item/Turn 历史为准，而非依赖 SSE 重放。
- 错误正文形如 `{"error":{"type","code","message","param"}}`，网关错误可能结构不同；排查时保留 HTTP 状态、响应头与 `x-request-id`。

常见错误码：

| HTTP | 类型 / 错误码 | 处理 |
| --- | --- | --- |
| `400` | `invalid_request_error`、`unknown_parameter`、`invalid_value` | 按参数说明修正请求体或 Query |
| `401` | `authentication_error` / `invalid_api_key` | 检查 `Authorization` 头 |
| `404` | `not_found_error` | 确认资源存在、未归档、同工作空间且路径层级匹配 |
| `409` | `conflict_error` | 更新冲突需重读后重试；删除清理中用同一请求重试 |
| `502` / `503` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试，持续失败提交工单并附 `x-request-id` |

> **注意**：上游不可用错误在不同文档中分别记为 `503`（删除 Session）与 `502`（Turn/Subagent/Item 类查询），客户端应同时容忍这两种状态码并按可重试错误处理。

## 来源文档

- [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-create)
- [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session)
- [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-get)
- [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update)
- [列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list)
- [Events](../../raw/_short/openai-compatible-agents-api-event-e5798de5ec27ab06.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event)
- [删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-delete)
- [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-post)
- [Items](../../raw/_short/openai-compatible-agents-api-items-452e85c148d6a0f0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-items)
- [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream)
- [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-item-list)
- [Turns](../../raw/_short/openai-compatible-agents-api-turns-0aaad77002ed96fb.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turns)
- [列出 Turn](../../raw/_short/openai-compatible-agents-api-turn-list-dc0b621b98536a27.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-list)
- [列出 Turn 的 Item](../../raw/_short/openai-compatible-agents-api-turn-item-list-f27f034171f9a2c9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-item-list)
- [Subagents](../../raw/_short/openai-compatible-agents-api-subagents-25d072bdcd7f5686.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagents)
- [获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-get)
- [列出 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-list-9276f4afd512a8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-list)
- [获取 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-get-4c95133f4bda819b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-get)
- [列出 Subagent 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-item-list-1076d81e881bd5d7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-item-list)
- [列出 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-list-23004aa98744fbe7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-list)
- [列出 Subagent Turn 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-turn-item--1fb58c8f3e4f3173.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-item-list)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)
- [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact)
- [获取 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-get-7a3085b47ff396cd.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-get)


