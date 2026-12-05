# openai compatible agents api openai compatible agents api session

Session 是百炼 OpenAI 兼容 Agents API 中的会话容器，负责绑定 Agent 配置与运行环境，并承载多轮对话的执行状态、历史记录和产物。开发者通过 Session 管理接口创建会话、提交输入、订阅实时事件流，以及查询 Turn、Item、Subagent 和 Artifact 等子资源。所有接口均需在请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1`。

## 核心概念与资源层级

Session 下包含以下子资源，形成树状结构：

| 资源 | 说明 |
|------|------|
| **Turn** | 一次完整的模型执行轮次，包含状态、时间边界和 Token 用量 |
| **Item** | Turn 内的消息、工具调用、推理摘要等细粒度记录 |
| **Subagent** | 由模型协作产生的子 Agent，拥有独立的 Turn 和 Item 历史 |
| **Artifact** | Turn 完成后生成的不可变文件产物（需托管环境） |
| **Event** | 向 Session 提交输入或订阅 SSE 实时事件流的通道 |

详见 [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) 的完整子资源索引。

## Session CRUD 接口

### 创建 Session

```
POST /agents/sessions
```

创建时绑定 Agent 与运行环境，可提交首轮输入。非流式返回 `201` JSON；`stream=true` 时返回 `201 text/event-stream`。**`201` 仅表示受理，不表示 Turn 已执行完成。**

关键请求体参数：

| 参数 | 类型 | 说明 |
|------|------|------|
| `environment` | object（必填） | 运行环境配置 |
| `agent_id` | string | 已保存 Agent ID，最多 64 字符 |
| `agent` | object | 内联 Agent 配置；与 `agent_id` 同时提供时作为会话级覆盖 |
| `model` | string | 模型 ID，内联创建必填，引用已保存 Agent 时可继承 |
| `instructions` | string | 系统指令，最多 1,048,576 Unicode 字符 |
| `input` | string / array | 首轮输入；字符串为单条 user 文本简写，空字符串被拒绝 |
| `tools` | array | 工具列表：`function` 最多 32 个，`mcp` 最多 16 个，另支持 `web_search` |
| `reasoning.effort` | string | 推理强度：`none`/`minimal`/`low`/`medium`/`high`/`xhigh`/`max`/`ultra` |
| `multi_agent` | object | 多 Agent 配置，`max_concurrent_subagents` 范围 1–32，启用时默认 6 |

完整参数定义见 [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

### 获取 Session

```
GET /agents/sessions/{session_id}
```

返回完整 Session 对象，包含 `status`、Agent 快照、环境摘要和 Token 用量。

> **注意**：`status=idle` 或 HTTP `200` 不能充分证明上一轮 Turn 成功，需结合 Turn 终态（`completed`/`failed`/`cancelled`）判断。`usage` 字段在相关计数不齐时整体为 `null`。

Session 状态枚举：`idle`、`in_progress`、`requires_action`、`failed`。

### 列出 Session

```
GET /agents/sessions
```

分页列出当前工作空间的 Session，支持按 `agent_id` 过滤。

| 查询参数 | 默认值 | 说明 |
|----------|--------|------|
| `limit` | 20 | 范围 1–100 |
| `order` | `desc` | `asc` 或 `desc` |
| `after` | — | 上一页 `last_id`，游标分页 |
| `agent_id` | — | 按 Agent ID 过滤 |

列表可能有短暂延迟，刚创建的 Session 可能暂时不可见；确认最新状态请使用 GET 接口。

### 更新 Session

```
POST /agents/sessions/{session_id}
```

仅支持更新 `metadata`、`agent.model` 和 `agent.reasoning.effort`，**只影响后续 Turn**，不改变正在执行的 Turn，也不回写已保存的 Agent。

- `metadata`：整体替换，最多 16 项，key ≤ 64 字符，value ≤ 512 字符
- `agent.model`：必须属于当前工作空间可用模型
- `agent.reasoning.effort`：`null` 重置为模型默认值；不能传 `summary`

并发冲突返回 `409 conflict_error`，重新读取后重试。

### 删除 Session

```
DELETE /agents/sessions/{session_id}
```

停止执行、关闭输入接纳并清理公开历史。清理未完成时返回 `409`，使用同一请求重试。删除成功后再次 DELETE 仍返回 `200`，再次 GET 返回 `404`。

## Event：输入与实时事件流

### 提交 Event

```
POST /agents/sessions/{session_id}/events
```

返回 `202 Accepted`（Body 为空），表示投递已受理，不表示模型已消费输入。支持三种事件类型：

| type | 用途 |
|------|------|
| `agent.session.input.message` | 提交 user 消息（`input` 为数组，非创建时的字符串简写） |
| `agent.session.input.cancel` | 取消当前正在执行的 Turn，只接受 `type` 字段 |
| `agent.session.input.tool_result` | 回填 Function 调用结果，需提供 `turn_id`、`call_id`、`success`、`output` |

详见 [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)。

### 订阅 Event SSE

```
GET /agents/sessions/{session_id}/events
Accept: text/event-stream
```

返回 `200 text/event-stream`。连接建立后先收到注释行 `: connected`。**推荐先建立 SSE 连接并确认就绪，再 POST 事件。**

常用事件分组：

- **Session 事件**：`agent.session.created`、`agent.session.in_progress`、`agent.session.idle`、`agent.session.failed`、`agent.session.requires_action`
- **Turn 事件**：`agent.session.turn.created`（status 可为 `queued`）、`.in_progress`、`.completed`、`.failed`、`.cancelled`
- **Item 事件**：`agent.session.turn.item.added`、文本增量 `output_text.delta` 等
- **环境事件**：`agent.session.environment.ready` / `failed`

每个事件包含公共字段 `type`、`event_id`、`session_id`，涉及 Turn 时还有 `turn_id`。

## Turn 与 Item 查询

### Turn

| 接口 | 路径 |
|------|------|
| 列出 Turn | `GET /agents/sessions/{session_id}/turns` |
| 获取 Turn | `GET /agents/sessions/{session_id}/turns/{turn_id}` |
| 列出 Turn 的 Item | `GET /agents/sessions/{session_id}/turns/{turn_id}/items` |

Turn 状态：`in_progress`、`waiting`、`completed`、`failed`、`cancelled`。其中 `waiting` **不是**成功终态。SSE 中可能出现 `queued`，但持久 Turn 从 `in_progress` 开始。

Turn 的 `usage` 包含 `input_tokens`、`cached_tokens`、`output_tokens`、`reasoning_tokens`、`total_tokens`，计数不齐时整个 `usage` 为 `null`。

### Item

```
GET /agents/sessions/{session_id}/items
```

返回根 Agent 跨 Turn 的 Item 历史，不混入子 Agent 的记录。不提供单个 Item 的获取或删除接口。

Item 类型包括：`message`、`reasoning`、`function_call`、`function_call_output`、`command_execution`、`mcp_call`、`web_search_call`、`agent_message`、`create_subagent` 等。

> **注意**：持久 Item 采用终结内容。SSE 的 `item.added` 可展示进行中状态，但实时未完成的 Item 不保证可在列表查询到。断线恢复时应以列表查询结果为准。

## Subagent 查询

子 Agent 由模型协作产生，没有独立创建接口，`root` 不是可查询的子 Agent。

| 接口 | 路径 |
|------|------|
| 列出 Subagent | `GET .../subagents` |
| 获取 Subagent | `GET .../subagents/{subagent_id}` |
| 列出 Subagent 的 Item | `GET .../subagents/{subagent_id}/items` |
| 列出 Subagent 的 Turn | `GET .../subagents/{subagent_id}/turns` |
| 获取 Subagent 的 Turn | `GET .../subagents/{subagent_id}/turns/{turn_id}` |
| 列出 Subagent Turn 的 Item | `GET .../subagents/{subagent_id}/turns/{turn_id}/items` |

Subagent 状态为 `active` 或 `closed`。`active` 可以空闲等待，不表示持续运行。子 Agent 的工具执行记录保存在自己的路径下，不混入根 Agent 的 Item。

## Artifact（产物）

产物在 Turn 成功完成后生成，没有公开的创建接口。需要目标工作空间已开通产物能力且使用托管环境。

| 接口 | 路径 | 说明 |
|------|------|------|
| 列出 | `GET .../artifacts` | 支持 `environment_id` 过滤和 `before` 反向分页 |
| 获取元数据 | `GET .../artifacts/{artifact_id}` | 不返回文件正文 |
| 下载 | `GET .../artifacts/{artifact_id}/content` | 返回 `application/octet-stream` 二进制流 |
| 删除 | `DELETE .../artifacts/{artifact_id}` | 只移除指定版本，不影响沙箱原文件 |

> **注意**：`environment.type=none` 的 Session 没有关联环境，产物列表可能返回 `404`。Artifact 列表不支持按 `turn_id` 或 `path` 的服务端过滤，需客户端自行筛选。下载时建议先写入临时文件，确认 HTTP 状态后再重命名，避免将错误 JSON Body 当作产物内容。

## 通用分页约定

所有列表接口共享以下分页模式：

- `limit`：默认 20，范围 1–100
- `order`：`asc` 或 `desc`，默认 `desc`
- `after`：传入上一页的 `last_id`，结果不包含游标项
- `before` 在大多数接口中被忽略（Artifact 列表除外），反向翻页请使用 `order` + `after`
- 响应信封固定包含 `object: "list"`、`data`、`first_id`、`last_id`、`has_more`

## 错误处理

业务错误统一返回 `error` 对象，包含 `type`、`code`、`message`、`param`。常见 HTTP 状态码：

| 状态码 | 含义 | 处理方式 |
|--------|------|----------|
| `400` | 参数校验失败 | 按接口文档修正请求 |
| `401` | 认证失败 | 检查 API Key |
| `404` | 资源不存在或跨工作空间 | 确认 ID 有效且属于当前工作空间 |
| `409` | 并发冲突或清理未完成 | 重新读取后重试，或使用同一请求重试 |
| `502`/`503` | 上游不可用 | 稍后重试；持续失败时提交工单并提供 `x-request-id` |

> **注意**：[更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) 中 `session_id` 格式描述为 `sesn_<ULID>`，而获取、删除等接口示例使用 `sess_xxx`。实际使用时应将 Session ID 视为不透明字符串，不要依赖前缀格式做校验。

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


