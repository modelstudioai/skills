# openai compatible agents api openai compatible agents api session

Session 是百炼 OpenAI 兼容 Agents API 中的会话容器，负责绑定 Agent 配置与运行环境，并以 Turn（一次执行）为单位承载输入、工具调用和输出。围绕 Session 提供创建/获取/列出/更新/删除五类管理接口，以及 Events、Items、Turns、Subagents、Artifacts 五组子资源，用于提交输入、订阅实时事件流和核对历史结果。本文汇总各接口的路径、关键参数与状态语义，便于快速集成。

## 资源结构总览

[Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) 下的资源层级如下：

| 资源 | 作用 |
| --- | --- |
| Session | 会话本体，保存 Agent 快照、环境摘要、metadata、Token 用量 |
| Events | 提交 user 消息 / 取消 / 工具结果；SSE 订阅实时事件 |
| Items | 根 Agent 跨 Turn 的持久化条目（消息、推理、工具调用等） |
| Turns | 单次执行的状态、时间边界、错误与 Token 用量 |
| Subagents | 子 Agent 及其独立的 Item / Turn 历史 |
| Artifacts | Turn 产出的不可变产物版本，可查询、下载、删除 |

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，建议同时带上 `OpenAI-Beta: agents=v1`。Python SDK 通过 `client.beta.agents.sessions.*` 访问。

## Session 生命周期管理

### 创建

`POST /agents/sessions`，非流式返回 `201` JSON，`stream=true` 时返回 `201 text/event-stream`。详见[创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

关键请求体字段：

- `environment`（object，必填）：运行环境。`type=none` 表示无环境，托管环境为 `openai_hosted`。
- `agent_id`（string/null）与 `agent`（object）：二选一或组合使用。同时提供时，内联 `agent` 作为**会话级覆盖**，未覆盖字段沿用已保存 Agent 的值。
- `agent.model`：内联创建必填；引用已保存 Agent 时可继承。预检上限 256 字符，且必须命中当前工作空间可用模型。
- `agent.instructions`：系统指令，最多 1,048,576 Unicode 字符。
- `agent.reasoning.effort`：`none`/`minimal`/`low`/`medium`/`high`/`xhigh`/`max`/`ultra`，未指定返回 `none`。
- `agent.reasoning.summary`：`auto`/`concise`/`detailed`/`null`，未指定返回 `null`（不回填 `auto`）。
- `agent.text.format`：`{"type":"text"}` 或 `{"type":"json_schema","schema":{...}}`；结构化输出只约束最终输出，不影响工具调用。`verbosity` 目前仅接受 `medium`。
- `agent.tools`：缺失为空列表，**显式 `null` 不接受**。支持 `function`（≤32）、`mcp`（≤16）、`web_search`、`automations`。
- `agent.multi_agent`：缺失或 `null` 为禁用；`enabled` 默认 `false`；`max_concurrent_subagents` 取值 `1..32`，启用时缺省为 6。
- `input`：首轮输入，可为字符串简写或数组。

> **注意**：`201` 仅表示 Session 与首轮输入已受理，**不代表 Turn 执行完成**。执行结果需通过 SSE、Turn 终态或 Item 历史确认。

MCP 工具的 `transport.type` 为 `http` 或 `stdio`：`connection_origin=service` 时 `server_url` 只接受百炼定位 URL（`/api/v1/mcps/{code}/mcp`）；`environment` 分支接受环境可达的普通 HTTP 地址，并可传 `authorization`。stdio 需要 `command` 与绝对路径 `cwd`，且必须有环境。

### 获取与列出

- `GET /agents/sessions/{session_id}`：返回完整 Session 对象，含 `status`、`agent` 快照、`environment` 安全摘要、`required_actions`、`usage`。参见[获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md)。
- `GET /agents/sessions`：分页列出，支持 `limit`（1–100，默认 20）、`order`（`asc`/`desc`，默认 `desc`）、`after`（上一页 `last_id`）、`agent_id` 过滤，以及 `metadata[key]=value` 筛选（最多 16 个键，AND 组合）。参见[列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md)。

Session `status` 取值：`idle`、`in_progress`、`requires_action`、`failed`。

> **注意**：`status=idle` 或 HTTP `200` **不足以证明上一轮 Turn 成功**，必须结合 Turn 终态判断。列表存在短暂延迟，刚创建的 Session 可能暂时不可见，确认最新状态请用 GET。

### 更新

`POST /agents/sessions/{session_id}`，返回 `200` 与更新后的完整 Session。**仅支持** `metadata`、`prompt_cache_options`、`agent.model`、`agent.reasoning.effort` 四类字段，三者至少出现一个。详见[更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md)。

```bash
curl -sS -X POST "$BASE_URL/agents/sessions/sess_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": {"source": "updated"},
    "agent": {"model": "qwen3.8-max", "reasoning": {"effort": "medium"}}
  }'
```

约束要点：

- `metadata` 整体替换，`null` 或 `{}` 清空；最多 16 项，key ≤64 字符，value 为字符串且 ≤512 字符。
- `prompt_cache_options` 只支持 `ttl`（`5m` 或 `1h`，缺省 `5m`），需配合消息内容块中的 `prompt_cache_breakpoint` 使用。
- `agent.reasoning` 只能含 `effort`，不能传 `summary`；`effort=null` 重置为模型默认值。
- `spend_control` 当前不支持，传入返回 `400 unknown_parameter`。
- 更新**只影响后续 Turn**，不改变正在执行的 Turn，也不回写已保存 Agent。并发冲突返回 `409 conflict_error`，重新读取后重试。

> **注意**：更新入口的 `agent.model` 长度上限为 1,048,576 字符，而创建入口的模型预检上限为 256 字符，两处校验口径不同；实际仍要求模型属于当前工作空间可用模型。

### 删除

`DELETE /agents/sessions/{session_id}`，无请求体和 Query 参数。删除会停止执行、关闭输入接纳并清理公开历史，返回 `{"id","object":"agent.session.deleted","deleted":true}`。清理未完成时返回 `409`，用同一请求重试；删除成功后再次 DELETE 仍返回 `200`，再次 GET 返回 `404`。参见[删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md)。

## Events：提交输入与订阅事件流

### 提交 Event

`POST /agents/sessions/{session_id}/events`，成功返回 `202 Accepted`，Body 为空。请求体为 `events` 数组，空数组表示空批受理。三种事件类型互斥，携带其他分支字段或未知字段会被拒绝（见[提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)）：

| `type` | 关键字段 |
| --- | --- |
| `agent.session.input.message` | `input`：user 消息数组，`content` 片段为 `input_text` / `input_image` |
| `agent.session.input.cancel` | 只接受 `type`，取消当前正在执行的 Turn |
| `agent.session.input.tool_result` | `turn_id`、`call_id`、`success`、`output`（字符串或内容数组）、`error` |

```json
{
  "type": "agent.session.input.tool_result",
  "turn_id": "turn_xxx",
  "call_id": "call_xxx",
  "success": true,
  "output": "已发货"
}
```

> **注意**：Event 中 `message` 的 `input` 必须是数组，不能使用创建 Session 时的字符串简写。`202` 同样只表示投递已受理。

### 订阅 SSE

`GET /agents/sessions/{session_id}/events`，请求头 `Accept: text/event-stream`，返回 `200 text/event-stream`。订阅本身不创建 Turn、不启动模型。**推荐先建立 SSE 连接并确认就绪，再 POST 事件**（见[订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md)）。

连接建立后先收到注释行 `: connected`（非 JSON 事件）。每个事件含 `type`、`event_id`、`session_id`，涉及 Turn 时带 `turn_id`。常用事件分组：

- Session：`created`、`in_progress`、`idle`、`failed`、`requires_action`（携带 `session` 完整快照）
- 环境：`environment.ready` / `failed` / `reset`（reset 携带 `environment_id` 与递增 `reset_count`）
- Turn：`turn.created` / `in_progress` / `completed` / `failed` / `cancelled`
- 文本增量：`agent.session.turn.output_text.delta`

> **注意**：收到 `agent.session.environment.reset` 表示托管沙箱已被替换，旧沙箱中的文件改动和进程不会保留，依赖本地文件的流程需重新准备。

## Items 与 Turns：结果核对与断线恢复

三组查询接口均为只读，不启动模型、不恢复执行、不创建资源，分页参数统一为 `limit`（1–100，默认 20）、`order`、`after`；`before` 会被忽略，反向翻页请用 `order` + `after`。

| 接口 | 路径 |
| --- | --- |
| 列出 Item | `GET /agents/sessions/{sid}/items` |
| 列出 Turn | `GET /agents/sessions/{sid}/turns` |
| 获取 Turn | `GET /agents/sessions/{sid}/turns/{tid}` |
| 列出 Turn 的 Item | `GET /agents/sessions/{sid}/turns/{tid}/items` |

Item 类型（业务字段平铺在顶层，均含 `id`、`turn_id`、`type`）：`message`、`reasoning`、`function_call`、`function_call_output`、`command_execution`、`mcp_call`、`web_search_call`、`agent_message` 等。以字符串提交的工具结果，读取时会归一化为内容数组。详见[列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md)。

Turn 的 `usage` 包含 `input_tokens`、`input_tokens_details.cached_tokens`、`output_tokens`、`output_tokens_details.reasoning_tokens`、`total_tokens`；**相关计数不齐时整个 `usage` 为 `null`**。

> **注意**：Turn 状态在不同文档中表述不一致——[获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) 的字段表列出 `in_progress`、`waiting`、`completed`、`failed`、`cancelled`，正文又补充了 `queued`。以正文为准：新建 Turn 执行前为 `queued`（持久状态，可通过列表/详情/SSE 读取）；`waiting` 不是成功终态，只有 `completed`、`failed`、`cancelled` 是终态。

> **注意**：列表中的 Item 采用终结内容，SSE 的 `item.added` 可展示进行中状态，但实时未完成的 Item 不保证能在列表查询到。

## Subagents

启用 `multi_agent` 后，子 Agent 拥有独立的历史路径，其工具执行记录**不混入根 Agent 的 Item**；根 Agent 也不会作为子 Agent 返回。

- `GET .../subagents`、`GET .../subagents/{subagent_id}`
- `GET .../subagents/{subagent_id}/items`
- `GET .../subagents/{subagent_id}/turns`、`.../turns/{turn_id}`、`.../turns/{turn_id}/items`

Subagent 字段包括 `parent_agent_id`、`name`、`instructions`、`status`（`active` / `closed`）、`opened_at`、`closed_at`。`active` 可以是空闲等待，不代表持续运行；历史查询不会自行启动或恢复子 Agent。参见[列出 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-list-9276f4afd512a8dc.md)。

## Artifacts

Artifact 是 Turn 产出的**不可变产物版本**，`id` 是版本 ID，不是 `file_id` 或快照 ID。

| 操作 | 方法与路径 | 返回 |
| --- | --- | --- |
| 列出 | `GET .../artifacts` | 列表信封，可按 `environment_id` 过滤 |
| 获取 | `GET .../artifacts/{artifact_id}` | 元数据，不含文件正文 |
| 下载 | `GET .../artifacts/{artifact_id}/content` | `application/octet-stream` 二进制流 |
| 删除 | `DELETE .../artifacts/{artifact_id}` | `agent.session.artifact.deleted` |

元数据字段：`session_id`、`environment_id`、`turn_id`、`path`（沙箱完整路径）、`size_bytes`、`created_at`。列表与详情均不返回底层存储标识、签名下载地址或凭据。

使用限制（见[列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md)）：

- 需目标工作空间已开通产物能力，且 Turn 成功完成后才会产生；未开通时列表返回空数组。
- `environment.type=none` 的 Session 无关联环境，产物列表可能返回 `404`。
- 服务端不支持按 `turn_id` 或 `path` 过滤，需分页后由调用方按 `turn_id` 自行筛选本轮结果。
- 删除只移除指定版本，不影响其他版本、沙箱原文件和上传的源文件；删除后详情/下载/重复删除均返回 `404`。

下载建议先写入临时文件，确认 HTTP 状态后再重命名——错误仍返回 JSON，不要把错误 Body 当作产物内容（见[下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md)）。

## 通用约定与错误处理

**分页**：所有列表返回 `object=list`、`data`、`first_id`、`last_id`、`has_more`。首次不传 `after`，后续传上一页 `last_id`，结果不含游标项；空页时 `first_id`/`last_id` 为 `null`。

**ID 格式**：

> **注意**：Session ID 前缀在文档间不一致——[更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) 与列出 Artifact 描述为 `sesn_<ULID>`，而多数示例使用 `sess_xxx`。建议将 `session_id` 视为**不透明字符串**原样透传，不要在客户端做前缀校验或自行拼接。

**常见错误码**：

| HTTP | type / code | 处理方式 |
| --- | --- | --- |
| `400` | `invalid_request_error` | 修正参数取值、路径 ID 格式或非法字段组合 |
| `400` | `unknown_parameter` | 移除不支持的字段（如 `spend_control`、缓存的非 `ttl` 字段） |
| `401` | `authentication_error` / `invalid_api_key` | 检查 `Authorization` 头 |
| `404` | `not_found_error` | 确认资源存在、未归档、属于当前工作空间且路径层级匹配 |
| `409` | `conflict_error` | 更新冲突需重读后重试；删除清理未完成用同一请求重试 |
| `502` / `503` | `server_error` /

## 来源文档

- [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session)
- [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-create)
- [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update)
- [删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-delete)
- [Events](../../raw/_short/openai-compatible-agents-api-event-e5798de5ec27ab06.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event)
- [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-post)
- [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream)
- [Items](../../raw/_short/openai-compatible-agents-api-items-452e85c148d6a0f0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-items)
- [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-item-list)
- [Turns](../../raw/_short/openai-compatible-agents-api-turns-0aaad77002ed96fb.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turns)
- [列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list)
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
- [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-get)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)


