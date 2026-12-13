# openai compatible agents api openai compatible agents api session

Session 是百炼 OpenAI 兼容 Agents API 中的会话资源，用于把 Agent 配置、运行环境、模型参数绑定到一个可持续对话的上下文中。围绕 Session 提供创建/获取/列出/更新/删除五类管理接口，以及 Events（输入与实时流）、Turns、Items、Subagents、Artifacts 五类子资源接口。本文汇总各接口的路径、关键参数、状态语义与使用约束，便于开发者快速集成。

## 资源模型与接口总览

一次对话的层级关系为：`Session → Turn → Item`；启用多 Agent 时额外产生 `Subagent → Turn → Item`；托管环境执行成功后可发布 `Artifact`。完整子资源清单见 [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md)。

| 操作 | 方法与路径 | 成功状态码 |
| --- | --- | --- |
| 创建 Session | `POST /agents/sessions` | `201`（`stream=true` 时为 `201 text/event-stream`） |
| 获取 Session | `GET /agents/sessions/{session_id}` | `200` |
| 列出 Session | `GET /agents/sessions` | `200` |
| 更新 Session | `POST /agents/sessions/{session_id}` | `200` |
| 删除 Session | `DELETE /agents/sessions/{session_id}` | `200` |
| 提交 Event | `POST /agents/sessions/{session_id}/events` | `202`（Body 为空） |
| 订阅 Event 流 | `GET /agents/sessions/{session_id}/events` | `200 text/event-stream` |
| 列出 Item | `GET /agents/sessions/{session_id}/items` | `200` |
| 列出 / 获取 Turn | `GET .../turns`、`GET .../turns/{turn_id}` | `200` |
| 列出 Turn 的 Item | `GET .../turns/{turn_id}/items` | `200` |
| Subagent 系列 | `GET .../subagents[/{subagent_id}[/items\|/turns[/{turn_id}[/items]]]]` | `200` |
| Artifact 系列 | `GET .../artifacts`、`GET/DELETE .../artifacts/{artifact_id}`、`GET .../artifacts/{artifact_id}/content` | `200` |

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，兼容客户端建议附带 `OpenAI-Beta: agents=v1`。

## 创建 Session

`POST /agents/sessions` 绑定 Agent 与运行环境，并可提交首轮输入。详见 [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

### 关键参数

| 参数 | 说明 |
| --- | --- |
| `environment` | object，**必填**，运行环境；`type` 为 `none` 或 `openai_hosted` |
| `agent_id` | 已保存 Agent ID，最多 64 字符，与 `agent` 条件二选一 |
| `agent` | 内联 Agent 配置；与 `agent_id` 同时提供时作为**会话级覆盖**，未覆盖字段沿用已保存值 |
| `model` | 内联创建必填；创建预检最多 256 字符，必须命中当前工作空间可用模型 |
| `instructions` | 系统指令，最多 1,048,576 Unicode 字符，执行时合并进系统提示词 |
| `name` | 展示名称，不参与执行配置 |
| `reasoning.effort` | `none`/`minimal`/`low`/`medium`/`high`/`xhigh`/`max`/`ultra`，未指定返回 `none` |
| `reasoning.summary` | `auto`/`concise`/`detailed`/`null`，未指定返回 `null`（不回填 `auto`） |
| `text.format` | `{"type":"text"}` 或 `{"type":"json_schema","schema":{...}}`；仅约束最终输出，不影响工具调用 |
| `text.verbosity` | 目前只接受 `medium` |
| `tools` | 缺失为空列表，**不接受显式 `null`**；`function` ≤ 32 个，MCP ≤ 16 个 |
| `multi_agent` | 缺失或 `null` 为禁用；`enabled` 省略默认 `false`；`max_concurrent_subagents` 显式值要求 `enabled=true` 且范围 `1..32`，启用时默认 6 |
| `input` | string 或 array，首轮输入 |

工具约束要点：

- `function`：`name` 1..64 字节，字符集 `A-Za-z0-9_.:-`，同一 Agent 内唯一；`description` 去空白后非空且 ≤ 1024 字节；`parameters` 必须是 `type: object` 的 JSON Schema。
- `mcp`：`server_label` 1..64 字节且唯一；`transport.type` 为 `http` 或 `stdio`；`connection_origin` 默认 `service`，此时 `server_url` 只接受百炼定位 URL（`/api/v1/mcps/{code}/mcp`），`environment` 分支接受环境可达的普通 HTTP 地址并可使用 `authorization`；stdio 需要 `command` 与绝对路径 `cwd`，且必须有环境；`required=true` 要求 MCP 初始化成功。
- 其他类型：`web_search`、`automations`。

> **注意**：`201` 仅表示 Session 与首轮输入**已受理**，不代表 Turn 执行完成。判断执行结果必须结合 SSE、Turn 终态与 Item 历史。

### 请求示例

```bash
curl -sS "$BASE_URL/agents/sessions/sess_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

```python
session = client.beta.agents.sessions.retrieve("sess_xxx")
print(session.id, session.status)
```

## 获取与列出 Session

获取接口返回完整 Session 对象，包含 `status`、`agent` 快照、`environment` 安全摘要、`required_actions`、`usage` 等。核心字段语义（见 [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md)）：

- `status`：`idle`、`in_progress`、`requires_action`、`failed`。
- `agent.id`：内联配置生成的是**会话快照 ID**，不可复用，也不能通过 Agent GET 查询。
- `environment`：`type=none` 时只有 `type`；其余字段（`id`、`status`、`workspace_directory`、`network`、`packages` 等）无权威来源时省略。
- `vault_ids`：仅记录创建时声明的 Vault ID，**不代表挂载已完成**。
- `required_actions`：待客户端处理的 `function_call`，含 `turn_id`、`call_id`、`name`、`arguments`。
- `usage`：相关计数不齐时整个字段为 `null`。
- `last_active_at`：只是时间戳，不是版本号或乐观锁。

列出接口查询参数：`limit`（默认 20，`1..100`）、`order`（`asc`/`desc`，默认 `desc`）、`after`（资源 ID 游标，≤256 字节，不含游标项）、`agent_id`（不可重复传入）、`metadata[key]=value`（key 1..64 字符，value ≤512 字符，最多 16 个键，按 AND 组合）。排序键为 `(created_at, 资源 ID)`。

> **注意**：`status=idle` 或 HTTP `200` **不足以证明上一轮 Turn 成功**，必须读取 Turn 终态。列表存在短暂延迟，刚创建的 Session 可能暂时不可见，确认最新状态请用获取接口。

## 更新 Session

`POST /agents/sessions/{session_id}` **只支持** `metadata`、`prompt_cache_options`、`agent.model`、`agent.reasoning.effort` 四项，详见 [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md)。

- 三者至少出现一个；空请求体、JSON `null` 或 `{}` 返回 `400`。
- `metadata`：整体替换，`null` 或 `{}` 清空；最多 16 项，key ≤64 字符，value 为字符串且 ≤512 字符。
- `prompt_cache_options`：只支持 `ttl`（`5m` / `1h`，缺失按 `5m`），其他字段返回 `400 unknown_parameter`；需配合消息内容块中的 `prompt_cache_breakpoint` 使用。
- `agent`：`null` 拒绝，`{}` 合法但不修改任何设置；未知字段拒绝；`reasoning` 只能含 `effort`，不能传 `summary`，`effort=null` 重置为模型默认值。
- 更新**只影响后续 Turn**，不改变正在执行的 Turn，也不回写已保存的 Agent。
- 并发冲突返回 `409 conflict_error`，重新读取后重试。
- `spend_control` 当前不支持，传入返回 `400 unknown_parameter`。

> **注意**：文档标题描述提到"服务档位"，但正文明确 `spend_control` 暂不可配置，以正文为准。另外，更新入口的 `model` 长度上限为 1,048,576 字符，而创建预检为 256 字符，两处校验口径不同；无论哪个入口，模型都必须属于当前工作空间可用模型。

## Events：提交输入与订阅实时流

### 提交 Event

`POST /agents/sessions/{session_id}/events`，请求体为 `events` 数组（`[]` 表示空批受理，不产生输入）。三种事件类型互斥，携带其他分支字段或未知字段会被拒绝（见 [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)）：

| `type` | 用途 | 关键字段 |
| --- | --- | --- |
| `agent.session.input.message` | 追加 user 消息 | `input[].role=user`，`content[].type` 为 `input_text`/`input_image` |
| `agent.session.input.cancel` | 取消当前执行的 Turn | 只接受 `type`，不接受 `turn_id` |
| `agent.session.input.tool_result` | 回填 Function 结果 | `turn_id`、`call_id`、`success`、`output`、`error` |

```json
{
  "type": "agent.session.input.tool_result",
  "turn_id": "turn_xxx",
  "call_id": "call_xxx",
  "success": true,
  "output": "已发货"
}
```

`202 Accepted` 表示持久接纳与投递已受理，**不表示模型已消费输入或 Turn 已完成**。注意 `message.input` 是数组，与创建 Session 时的字符串简写不同。

### 订阅 SSE

`GET /agents/sessions/{session_id}/events`，请求头 `Accept: text/event-stream`。订阅本身不创建 Turn、不启动模型；**推荐先建立 SSE 连接并确认就绪，再 POST 事件**。连接建立后先收到注释行 `: connected`（非 JSON 事件）。每个事件含 `type`、`event_id`、`session_id`、`turn_id`（可为 null）。

常用事件分组：

- Session：`created`、`in_progress`、`idle`、`failed`、`requires_action`（携带 `session` 完整快照）。
- 环境：`environment.ready` / `failed`；`environment.reset` 表示托管沙箱被替换，payload 含 `environment_id` 与递增 `reset_count`，**旧沙箱的文件改动与进程不保留**。
- Turn：`turn.created`（`status` 可为 `queued`）、`in_progress`、`completed`、`failed`、`cancelled`。
- 文本增量：`agent.session.turn.output_text.delta`，含 `item_id`、`output_index`、`content_index`、`delta`。

```bash
curl -N "$BASE_URL/agents/sessions/sess_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Accept: text/event-stream"
```

## 查询历史：Turn、Item、Subagent

所有历史查询接口都是**只读**的：不启动模型、不恢复执行、不创建资源。

### Turn

Turn 对象含 `id`、`session_id`、`agent_id`、`subagent_id`（根 Turn 为 `null`）、`status`、`created_at`/`started_at`/`completed_at`、`error{code,message}`、`usage`。`usage` 包含 `input_tokens`、`input_tokens_details.cached_tokens`、`output_tokens`、`output_tokens_details.reasoning_tokens`、`total_tokens`；计数不齐时整体为 `null`。终态判定见 [获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md)。

> **注意**：Turn 状态枚举在不同文档中不一致——字段表列出 `in_progress`、`waiting`、`completed`、`failed`、`cancelled`，而正文补充说明为 `queued`、`in_progress`、`completed`、`failed`、`cancelled`（新建 Turn 执行前为 `queued`）。集成时建议同时兼容 `queued` 与 `waiting`，并只把 `completed`、`failed`、`cancelled` 视为终态；`waiting`/`queued` 均非成功终态。

### Item

Item 通用字段为 `id`、`turn_id`、`type`，业务字段平铺在顶层。类型见 [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md)：

| `type` | 主要字段 |
| --- | --- |
| `message` | `status`、`role`（user/assistant）、`phase`（`commentary`/`final_answer`/null）、`content` |
| `reasoning` | `status`、`summary`（`summary_text` 片段数组） |
| `function_call` | `status`、`call_id`、`name`、`arguments` |
| `function_call_output` | `status`、`call_id`、`output`（字符串提交会被归一化为数组）、`error` |
| `command_execution` | `status`、`command`、`cwd`、`duration_ms`、`exit_code`、`output` |
| `mcp_call` | `status`、`server_label`、`name`、`arguments`、`output`、`error` |
| `web_search_call` | `status`、`action`（`search`/`open_page`/`find_in_page`/`other`） |
| `agent_message` | `sender_agent_id`、`recipient_agent_id`、`content` |

`GET /agents/sessions/{id}/items` 只返回**根 Agent** 跨 Turn 的历史，不混入子 Agent 记录。持久 Item 采用终结内容，SSE 中进行中的 Item 不保证能在列表查到。

### Subagent

子 Agent 对象含 `id`、`parent_agent_id`、`name`、`instructions`、`status`（`active`/`closed`）、`opened_at`、`closed_at`。根 Agent 不作为子 Agent 返回；`active` 可能只是空闲等待，不代表持续运行。子 Agent 的工具执行记录保存在自己的路径下，需通过 `/subagents/{subagent_id}/items` 或 `/subagents/{subagent_id}/turns/...` 查询。

## Artifacts

Artifact 是 Turn 成功完成后发布的**不可变产物版本**，支持列出、获取元数据、下载二进制、删除，详见 [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md)。

- 元数据字段：`id`（版本 ID，**不是 `file_id`**）、`session_id`、`environment_id`、`turn_id`、`path`（沙箱完整路径）、`size_bytes`、`created_at`。列表与详情均不返回底层存储标识、签名下载地址或凭据。
- 列表支持 `environment_id`、`limit`、`order`、`after`；**不支持按 `turn_id` 或 `path` 服务端过滤**，需分页后自行筛选。
- 下载返回 `application/octet-stream`，带 `Content-Length`、`Content-Disposition: attachment`、`Cache-Control: private, no-store`。错误仍返回 JSON，建议先写临时文件、确认 HTTP 状态后再重命名。
- 删除只移除指定版本，不影响其他版本、沙箱原文件和上传源文件；删除后详情/下载/重复删除均返回 `404`。

> **注意**：Artifact 需要目标工作空间已开通产物能力。未开通时托管环境完成 Turn 后列表返回空数组；`environment.type=none` 的 Session 无关联环境，产物列表可能返回 `404`。此外列表可能包含此前 Turn 的产物，判断"本轮新增"需按返回项的 `turn_id` 筛选。

## 通用约定与限制

**分页**：所有列表接口统一使用 `limit`（默认 20，`1..100`）、`order`（默认 `desc`）、`after`（上一页 `last_id`，不含游标项）。`before` 及其他未知 Query 参数被忽略，反向翻页请用 `order` + `after`。响应信封固定为 `object=list`、`data`、`first_id`、`last_id`、`has_more`；空页时 `first_id`/`last_id` 为 `null`。

**路径层级**：Turn、Item、Subagent、Artifact 的路径上下级必须匹配，跨工作空间或父资源不存在的请求返回 `404`，不泄露数据。

**删除语义**：删除 Session 会停止执行、关闭输入接纳并清理公开历史；清理未完成返回 `409 conflict_error`，用同一请求重试。删除成功后重复 DELETE 仍返回 `200` 删除信封（`object=agent.session.deleted`、`deleted=true`），再次 GET 返回 `404`。

**常见错误码**：

| HTTP | 类型 / 错误码 | 处理建议 |
| --- | --- | --- |
| `400` | `invalid_request_error` | 按参数约束修正 `limit`、`order`、`after`、请求体字段 |
| `401` | `authentication_error` / `invalid_api_key` | 检查 `Authorization` 头 |
| `404` | `not_found_error` | 确认资源存在、未归档且属于当前工作空间，路径层级匹配 |
| `409` | `conflict_error` | 更新冲突时重读后重试；删除清理中用同一请求重试 |
| `502` / `503` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试；持续失败提交工单并附 `x-request-id` |

> **注意**：Session ID 格式在文档间不一致——更新 Session 与 Artifact 相关文档写作 `sesn_<ULID>`，而多数接口示例使用 `sess_xxx` 并要求"按不透明字符串使用"。请以创建接口实际返回的 ID 为准，不要在客户端硬编码前缀或做格式校验。同样，上游不可用错误在删除接口文档中为 `503`，在 Turn/Subagent 查询文档中为 `502`，重试逻辑应同时覆盖两者。

**其他易错点**：

- `reasoning.summary` 的旧值 `"none"` 仍可传入，但按 `null` 存储；新代码请直接用 `null`。
- `tools` 显式 `null` 不被接受，清空请传 `[]`（缺失即空列表）。
- 更新接口先校验设置再读取资源，非法设置与资源不存在同时发生时可能先返回 `400` 而非 `404`。
- `environment.reset` 后沙箱内文件与进程不保留，依赖工作目录状态的流程需重新初始化。

## 来源文档

- [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session)
- [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-create)
- [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-get)
- [列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list)
- [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update)
- [删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-delete)
- [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-post)
- [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream)
- [Items](../../raw/_short/openai-compatible-agents-api-items-452e85c148d6a0f0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-items)
- [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-item-list)
- [列出 Turn](../../raw/_short/openai-compatible-agents-api-turn-list-dc0b621b98536a27.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-list)
- [获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-get)
- [列出 Turn 的 Item](../../raw/_short/openai-compatible-agents-api-turn-item-list-f27f034171f9a2c9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-item-list)
- [Turns](../../raw/_short/openai-compatible-agents-api-turns-0aaad77002ed96fb.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turns)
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
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)
- [Events](../../raw/_short/openai-compatible-agents-api-event-e5798de5ec27ab06.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event)


