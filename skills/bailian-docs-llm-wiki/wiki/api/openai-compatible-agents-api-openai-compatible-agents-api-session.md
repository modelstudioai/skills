# openai compatible agents api openai compatible agents api session

Session 是百炼 OpenAI 兼容 Agents API 中的会话容器，负责绑定 Agent 配置与运行环境，并承载多轮对话的执行状态、消息历史（Item）、执行单元（Turn）、子 Agent 和产物（Artifact）。本文汇总 Session 及其子资源的接口路径、关键参数、状态语义和使用约束，便于开发者快速完成会话创建、事件驱动交互与结果核对。完整的资源目录见 [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md)。

## 资源模型与接口总览

层级关系：`Session → Turn → Item`，另有并列的 `Subagent`（其下同样有 Turn / Item）与 `Artifact`。所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，建议同时带 `OpenAI-Beta: agents=v1`。

| 操作 | 方法与路径 | 成功码 |
| --- | --- | --- |
| 创建 Session | `POST /agents/sessions` | `201`（`stream=true` 时为 `text/event-stream`） |
| 获取 Session | `GET /agents/sessions/{session_id}` | `200` |
| 列出 Session | `GET /agents/sessions` | `200` |
| 更新 Session | `POST /agents/sessions/{session_id}` | `200` |
| 删除 Session | `DELETE /agents/sessions/{session_id}` | `200` |
| 提交 Event | `POST /agents/sessions/{session_id}/events` | `202`（Body 为空） |
| 订阅 Event SSE | `GET /agents/sessions/{session_id}/events` | `200 text/event-stream` |
| 列出 Item | `GET /agents/sessions/{session_id}/items` | `200` |
| 列出 / 获取 Turn | `GET .../turns`、`GET .../turns/{turn_id}` | `200` |
| 列出 Turn 的 Item | `GET .../turns/{turn_id}/items` | `200` |
| Subagent 系列 | `GET .../subagents[/{subagent_id}[/items\|/turns[/{turn_id}[/items]]]]` | `200` |
| Artifact 列表 / 详情 / 下载 / 删除 | `GET .../artifacts`、`GET .../artifacts/{artifact_id}`、`GET .../artifacts/{artifact_id}/content`、`DELETE .../artifacts/{artifact_id}` | `200` |

注意更新使用 `POST` 而非 `PATCH`；查询类接口（Item / Turn / Subagent / Artifact）均不启动模型、不恢复执行、不创建资源。

## 创建 Session

详见 [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

### 关键请求字段

- `environment`（object，必填）：运行环境。`type=none` 表示无环境；托管环境为 `openai_hosted`。
- `agent_id`（string/null）与 `agent`（object）：二者条件必填。同时提供时，内联 `agent` 作为**会话级覆盖**，未覆盖字段沿用已保存 Agent 的值。
- `agent.model`：内联创建必填；引用已保存 Agent 时可继承。创建预检上限 256 字符，且必须命中当前工作空间可用模型。
- `agent.instructions`：系统指令，最多 1,048,576 Unicode 字符，执行时合并进系统提示词。
- `agent.reasoning.effort`：`none`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`、`ultra`，未指定返回 `none`。
- `agent.reasoning.summary`：`auto`、`concise`、`detailed` 或 `null`（关闭摘要），未指定返回 `null`，不会回填 `auto`。
- `agent.text.format`：`{"type":"text"}` 或 `{"type":"json_schema","schema":{...}}`；结构化输出只约束最终输出，不影响工具调用。`verbosity` 目前仅接受 `medium`。
- `agent.tools`：缺失为空列表，**显式 `null` 不接受**。`function` 最多 32 个，`mcp` 最多 16 个，另支持 `web_search`、`automations`。
- `agent.multi_agent`：缺失或 `null` 为禁用；`max_concurrent_subagents` 显式取值要求 `enabled=true` 且在 `1..32`，启用时缺省为 6，禁用时返回 `null`。
- `input`：首轮输入，可为字符串简写或数组。

### 工具约束要点

- `function`：`name` 为 1..64 字节，字符集 `A-Za-z0-9_.:-`，同一 Agent 内唯一；`description` 去空白后非空且 ≤1024 字节；`parameters` 必须是 `type: object` 的 JSON Schema。
- `mcp`：`server_label` 1..64 字节且唯一；`transport.type` 为 `http` 或 `stdio`。`connection_origin=service` 时 `server_url` 只接受百炼定位 URL（`/api/v1/mcps/{code}/mcp`）；`connection_origin=environment` 时接受环境可达的普通 HTTP 地址，`authorization` 仅用于该分支。`stdio` 必须有环境，`cwd` 为绝对路径。`required=true` 表示要求 MCP 初始化成功。

> **注意**：`201` 仅表示 Session 与首轮输入已受理，**不代表 Turn 执行完成**。执行结果必须通过 SSE、Turn 终态或 Item 历史确认。

## 读取、更新与删除

### 获取与列出

[获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) 返回完整对象，包含 `status`、`agent` 快照、`environment` 安全摘要、`required_actions`、`usage` 等。`session_id` 格式错误、不存在、已归档或跨工作空间统一返回 `404`。

列出接口的查询参数：

| 参数 | 说明 |
| --- | --- |
| `limit` | 默认 20，范围 `1..100`，越界或空串返回 `400` |
| `order` | `asc` / `desc`，默认 `desc` |
| `after` | 上一页 `last_id`，≤256 字节且非空白，不含游标项 |
| `agent_id` | 按已保存或内联 Agent ID 过滤，重复传入返回 `400` |
| `metadata[key]` | key 1..64 字符、value ≤512 字符，最多 16 个键，按 AND 组合 |

排序键为 `(created_at, 资源 ID)`；`before` 等未知参数被忽略，反向翻页请用 `order` + `after`。列表存在短暂延迟，刚创建的 Session 可能暂时不可见，确认最新状态请改用 GET。

### 更新

[更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) 仅支持四类字段：`metadata`、`prompt_cache_options`、`agent.model`、`agent.reasoning.effort`。

- 三者至少出现一个；空体、JSON `null`、整体 `{}` 均返回 `400`。`agent: {}` 合法但不修改任何设置。
- `metadata` 整体替换，`null` 或 `{}` 清空；最多 16 项，key ≤64 字符，value 为字符串且 ≤512 字符。
- `prompt_cache_options.ttl` 仅支持 `5m` / `1h`，`{}` 按 `5m` 处理，`null` 清除；需配合消息内容块中的 `prompt_cache_breakpoint` 使用。
- `agent.reasoning` 只能传 `effort`，不能传 `summary`；`effort=null` 重置为模型默认值。
- `spend_control` 当前不支持，传入返回 `400 unknown_parameter`。
- 更新**只影响后续 Turn**，不改变正在执行的 Turn，也不回写已保存 Agent。并发冲突返回 `409 conflict_error`，重新读取后重试。

> **注意**：`model` 的长度上限在两个入口不一致——创建预检为 256 字符，更新入口文档标注为 1,048,576 字符。实际可用模型仍受工作空间白名单约束，建议按短 ID 传入。

### 删除

删除会停止执行、关闭输入接纳并清理公开历史。清理未完成时返回 `409`，用同一请求重试即可；删除成功后再次 DELETE 仍返回 `200` 删除信封，再次 GET 返回 `404`。响应形如 `{"id":"sess_xxx","object":"agent.session.deleted","deleted":true}`。

## 事件驱动交互

### 提交 Event

[提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) 的请求体为 `{"events":[...]}`，支持三种类型：

| `type` | 用途 | 关键字段 |
| --- | --- | --- |
| `agent.session.input.message` | 追加 user 消息 | `input[].role=user`，`content[].type` 为 `input_text` / `input_image` |
| `agent.session.input.cancel` | 取消当前 Turn | 只接受 `type`，不接受 `turn_id` |
| `agent.session.input.tool_result` | 回填 Function 结果 | `turn_id`、`call_id`、`success`、`output` 或 `error` |

```bash
curl -X POST "$BASE_URL/agents/sessions/sess_xxx/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "OpenAI-Beta: agents=v1" \
  -d '{"events":[{"type":"agent.session.input.message",
       "input":[{"role":"user","content":[{"type":"input_text","text":"继续补充说明。"}]}]}]}'
```

`message.input` 必须是数组（不同于创建时的字符串简写）；空数组 `[]` 表示空批受理，不产生输入；混入其他分支字段或未知字段会被拒绝。`202` 同样只代表受理。

### 订阅 SSE

推荐**先建立 SSE 连接并确认就绪，再 POST 事件**。请求头需 `Accept: text/event-stream`。连接建立后先收到注释行 `: connected`（非 JSON 事件）。每个事件含 `type`、`event_id`、`session_id`，涉及 Turn 时含 `turn_id`。

常用事件分组：

- Session：`agent.session.created` / `in_progress` / `idle` / `failed` / `requires_action`（携带完整 `session` 快照）。
- 环境：`environment.ready` / `failed` / `reset`。`reset` 表示托管沙箱已被替换，payload 含稳定的 `environment_id` 与递增 `reset_count`，**旧沙箱的文件改动和进程不保留**。
- Turn：`turn.created`（`status` 可为 `queued`）/ `in_progress` / `completed` / `failed` / `cancelled`。
- 文本增量：`agent.session.turn.output_text.delta`，含 `item_id`、`output_index`、`content_index`、`delta`。

```python
with client.beta.agents.sessions.events.stream("sess_xxx") as stream:
    for event in stream:
        print(event.type)
```

## 状态语义与结果核对

- Session `status`：`idle`、`in_progress`、`requires_action`、`failed`。
- Turn `status`：`queued`、`in_progress`、`waiting`、`completed`、`failed`、`cancelled`。**终态只有 `completed` / `failed` / `cancelled`**，`waiting` 不是成功终态。
- `usage` 需 `input_tokens`、`input_tokens_details.cached_tokens`、`output_tokens`、`output_tokens_details.reasoning_tokens`、`total_tokens` 全部齐全，否则整个字段为 `null`。
- `last_active_at` 只是时间戳，不是版本号或乐观锁。
- 内联配置生成的 `agent.id` 是会话快照 ID，**不能通过 Agent GET 查询**。
- `environment.vault_ids` 仅记录创建时的 Vault ID，不代表挂载已完成；`plugins` 在托管环境当前为 `[]`。

> **注意**：`status=idle` 或 HTTP `200` 都不能证明上一轮 Turn 成功，必须结合 Turn 终态判断。另外，[获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) 的字段枚举写作 `in_progress/waiting/completed/failed/cancelled`，而同页补充说明与 SSE 文档给出的枚举为 `queued/in_progress/completed/failed/cancelled`。客户端应同时容忍 `queued` 与 `waiting`，不要按封闭枚举硬解析。

### Item 类型

Item 均有 `id`、`turn_id`、`type`，业务字段平铺在顶层：

| `type` | 主要字段 |
| --- | --- |
| `message` | `status`、`role`、`phase`（`commentary` / `final_answer` / `null`）、`content` |
| `reasoning` | `status`、`summary`（`summary_text` 片段数组） |
| `function_call` / `function_call_output` | `call_id`、`name`、`arguments` / `output`、`error` |
| `command_execution` | `command`、`cwd`、`duration_ms`、`exit_code`、`output` |
| `mcp_call` | `server_label`、`name`、`arguments`、`output`、`error` |
| `web_search_call` | `action`（`search` / `open_page` / `find_in_page` / `other`） |
| `agent_message` | `sender_agent_id`、`recipient_agent_id`、`content` |

以字符串提交的工具结果，读取时会归一化为内容数组。持久 Item 采用终结内容，SSE 中进行中的 Item 不保证能在列表查到。根 Agent 的 Item 列表不混入子 Agent 历史，子 Agent 记录需走 `/subagents/{subagent_id}/...` 路径。

## Subagent 与 Artifact

Subagent 对象类型为 `agent.session.subagent`，`status` 为 `active` / `closed`；`active` 可以只是空闲等待，不代表持续运行，`closed_at` 未关闭时为 `null`。根 Agent 不会出现在 Subagent 列表中。所有子资源路径上下级必须匹配，否则不返回数据。

Artifact 是 Turn 成功完成后发布的**不可变产物版本**，字段含 `id`、`session_id`、`environment_id`、`turn_id`、`path`、`size_bytes`、`created_at`；列表与详情都不返回底层存储标识、签名地址或凭据。下载走 `/content`，返回 `application/octet-stream` 与 `Content-Disposition` 附件名，建议先写临时文件、确认 HTTP 状态后再重命名，避免把 JSON 错误体当作产物内容。删除只移除该版本，不影响沙箱原文件或其他版本，删除后详情/下载/重复删除均返回 `404`。

> **注意**：Artifact 需要工作空间已开通产物能力，否则托管环境完成 Turn 后列表仍返回空数组；`environment.type=none` 的 Session 查询产物可能直接 `404`。服务端不支持按 `turn_id` 或 `path` 过滤，需分页后自行筛选。

## 限制与注意事项速查

- 分页统一：`limit` 1..100（默认 20）、`order` 默认 `desc`、`after` 传上一页 `last_id`；`before` 被忽略。
- 路径层级校验严格：Turn 不属于该 Session、Subagent 不属于该 Session 时返回 `404`，不会泄露跨工作空间数据。
- 常见错误码：`400 invalid_request_error`（参数非法）、`401 invalid_api_key`、`404 not_found_error`、`409 conflict_error`（更新并发或删除清理中，重试）、`502/503 agents_api_upstream_unavailable`（稍后重试，持续失败时携 `x-request-id` 提工单）。
- 错误体统一为 `{"error":{"type","code","message","param"}}`，网关或路由错误可能使用不同结构，解析时需容错。
- 断线恢复流程：重连 SSE → 列出 Turn 确认终态 → 列出 Item 补齐历史；不要依赖列表的即时可见性。

> **注意**：Session ID 的前缀在文档中不统一——更新与 Artifact 接口标注格式为 `sesn_<ULID>`，而多数示例使用 `sess_xxx`。请按**不透明字符串**原样透传创建接口返回的 ID，不要自行拼接或校验前缀。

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
- [获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-get)
- [列出 Turn 的 Item](../../raw/_short/openai-compatible-agents-api-turn-item-list-f27f034171f9a2c9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-item-list)
- [列出 Turn](../../raw/_short/openai-compatible-agents-api-turn-list-dc0b621b98536a27.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-list)
- [Subagents](../../raw/_short/openai-compatible-agents-api-subagents-25d072bdcd7f5686.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagents)
- [获取 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-get-4c95133f4bda819b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-get)
- [列出 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-list-9276f4afd512a8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-list)
- [列出 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-list-23004aa98744fbe7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-list)
- [列出 Subagent 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-item-list-1076d81e881bd5d7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-item-list)
- [列出 Subagent Turn 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-turn-item--1fb58c8f3e4f3173.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-item-list)
- [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)
- [获取 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-get-7a3085b47ff396cd.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-get)


