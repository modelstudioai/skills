# openai compatible agents api openai compatible agents api session

OpenAI Compatible Agents API 的 Session（会话）是 Agent 执行的核心上下文容器，负责绑定 Agent 配置与运行环境，并管理多轮对话的状态、历史及资源。开发者通过创建 Session 启动任务，利用 Events 接口提交输入或回填工具结果，并通过 SSE 实时订阅执行状态与输出流。Session 支持动态更新模型参数、推理强度及元数据，同时提供对子 Agent（Subagents）、产物（Artifacts）及详细执行记录（Items/Turns）的全生命周期查询与管理能力。

## 核心功能与对象结构

Session 对象包含当前生效的 Agent 快照、环境摘要、Token 用量统计以及待处理的操作列表。其状态流转主要包括 `idle`（空闲）、`in_progress`（执行中）、`requires_action`（需客户端介入，如等待 Function Call 结果）和 `failed`（失败）。

在创建 Session 时，必须指定 `environment`（运行环境），并根据需求选择引用已保存的 `agent_id` 或使用内联 `agent` 配置。若使用内联配置，则必须明确指定 `model` ID。Session 创建成功后返回 `201`，但这仅表示请求被受理，不代表首轮 Turn 已执行完成。详细的创建参数定义可参考 [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

### 关键配置参数

*   **Agent 配置**：
    *   `model`: 模型 ID，内联创建时必填，引用已保存 Agent 时可继承。
    *   `instructions`: 系统指令，最大支持 1,048,576 Unicode 字符。
    *   `reasoning`: 控制推理行为，包括 `effort`（强度，如 `low`, `medium`, `high` 等）和 `summary`（摘要类型）。
    *   `tools`: 支持 `function`（自定义函数）、`mcp`（Model Context Protocol 服务）、`web_search` 和 `automations`。其中 MCP 工具支持 HTTP 或 stdio 传输，并可配置连接来源为百炼服务或用户环境。
*   **环境与安全**：
    *   `environment.type`: 支持 `none`（无沙箱）或 `openai_hosted`（托管沙箱）。
    *   托管环境下可配置网络策略、预装包（npm/python/system）及工作目录。
*   **提示词缓存**：
    *   支持设置 `prompt_cache_options.ttl`（`5m` 或 `1h`），需配合消息内容块中的 `prompt_cache_breakpoint` 使用以优化成本。

## 交互流程与事件机制

Session 的交互遵循“提交事件 -> 订阅流 -> 处理动作”的模式。

1.  **提交输入 (Events)**：
    通过 `POST /agents/sessions/{session_id}/events` 向 Session 发送消息。支持三种主要事件类型：
    *   `agent.session.input.message`: 提交用户文本或图片输入。注意 `input` 字段必须是数组格式，而非字符串简写。
    *   `agent.session.input.cancel`: 取消当前正在执行的 Turn。
    *   `agent.session.input.tool_result`: 当 Session 处于 `requires_action` 状态时，回填 Function Call 的执行结果。
    成功提交后返回 `202 Accepted`，表示输入已持久化并投递至执行队列。具体事件结构详见 [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)。

2.  **实时订阅 (SSE)**：
    建议先建立 SSE 连接再提交事件，以确保不丢失初始状态变更。通过 `GET /agents/sessions/{session_id}/events` 订阅 `text/event-stream`。
    *   **常用事件**：包括 `agent.session.turn.created`（Turn 创建）、`agent.session.turn.output_text.delta`（文本增量输出）、`agent.session.requires_action`（需要工具调用结果）等。
    *   **环境事件**：如 `agent.session.environment.ready` 指示沙箱就绪，`agent.session.environment.reset` 指示沙箱被重置（文件改动不保留）。

3.  **状态查询与恢复**：
    *   **获取 Session**: `GET /agents/sessions/{session_id}` 返回完整状态，包括 `required_actions` 列表，用于断线重连后恢复未完成的工具调用。
    *   **列出 Items/Turns**: 可通过 `/items` 和 `/turns` 端点分页查询历史执行记录，用于结果核对和审计。Item 类型涵盖 `message`、`reasoning`、`function_call`、`command_execution` 等。

## 管理与维护

### 更新 Session
Session 支持部分更新，主要用于调整后续 Turn 的行为。
*   **可更新字段**：`metadata`、`prompt_cache_options`、`agent.model` 和 `agent.reasoning.effort`。
*   **限制**：更新只影响后续 Turn，不会改变正在执行的 Turn，也不会回写已保存的 Agent 模板。并发更新冲突时返回 `409`。
*   **不支持项**：`spend_control` 当前不支持配置，传入将报错。
更多细节请参考 [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md)。

### 删除 Session
执行 `DELETE /agents/sessions/{session_id}` 将停止该 Session 的所有执行，关闭输入接纳并清理公开历史。
*   **异步清理**：如果清理尚未完成，接口可能返回 `409 conflict_error`，建议使用同一请求重试。
*   **幂等性**：删除成功后再次 DELETE 仍返回 `200`，但再次 GET 将返回 `404`。

### 子 Agent (Subagents)
对于启用了多 Agent 协作的 Session，可以通过专用端点查询子 Agent 的生命周期和独立执行历史。
*   **隔离性**：子 Agent 的工具执行记录和 Item 历史保存在独立路径下（如 `/subagents/{id}/items`），不与根 Agent 混淆。
*   **状态**：子 Agent 状态分为 `active`（活跃，可能空闲等待）和 `closed`（已关闭）。

## 限制与注意事项

> **注意**：
> 1. **状态判断陷阱**：HTTP `200` 或 Session `status=idle` 并不充分证明上一轮 Turn 已成功执行完毕。必须结合 Turn 的终态（`completed`, `failed`, `cancelled`）或 SSE 中的 `turn.completed` 事件来确认最终结果。
> 2. **列表延迟**：列出 Session 或 Items 时可能存在短暂的数据一致性延迟，刚创建的 Session 可能暂时无法在列表中看到。如需确认最新状态，请直接调用“获取 Session”接口。
> 3. **MCP 连接源**：配置 MCP 工具时，`connection_origin` 默认为 `service`（百炼托管），此时 `server_url` 必须为百炼定位 URL；若设为 `environment`，则接受普通 HTTP 地址，但需确保沙箱环境可达。
> 4. **Artifact 依赖**：只有当工作空间开通产物能力且 Turn 成功完成后，才会生成 Artifact。使用 `environment.type=none` 的 Session 通常没有关联环境，查询 Artifact 可能返回空或错误。

## 来源文档

- [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-create)
- [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-get)
- [列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list)
- [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update)
- [删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-delete)
- [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session)
- [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-post)
- [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream)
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
- [Events](../../raw/_short/openai-compatible-agents-api-event-e5798de5ec27ab06.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event)
- [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [Items](../../raw/_short/openai-compatible-agents-api-items-452e85c148d6a0f0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-items)


