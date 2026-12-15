# openai compatible agents api openai compatible agents api session

OpenAI Compatible Agents API 的 Session（会话）模块提供了创建、管理和查询 Agent 运行上下文的能力。开发者可以通过 Session 绑定 Agent 配置与运行环境，提交用户输入或工具结果，并实时订阅执行事件以获取模型输出和状态变更。该接口兼容 OpenAI Beta Agents SDK，支持流式与非流式交互，适用于构建具备多轮对话、工具调用及子 Agent 协作能力的智能应用。

## 核心功能与资源结构

Session 是 Agent 执行的顶层容器，其生命周期内包含多个 Turn（轮次）、Item（消息/工具调用记录）、Subagent（子 Agent）以及 Artifact（产物）。

*   **Session 管理**：支持创建、获取、列出、更新和删除会话。创建时可指定 `agent_id` 引用已保存 Agent，或通过 `agent` 对象内联配置。
*   **事件交互**：通过 Events 接口提交用户消息、取消当前 Turn 或回填 Function 调用结果；通过 SSE（Server-Sent Events）订阅实时事件流。
*   **历史查询**：提供 Items、Turns、Subagents 和 Artifacts 的分页列表与详情查询接口，用于断线恢复、结果核对及产物下载。

详细接口定义请参考 [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md)。

## 关键参数说明

### 1. 创建 Session (`POST /agents/sessions`)

创建会话时需明确运行环境与 Agent 配置。若同时提供 `agent_id` 和内联 `agent` 对象，内联配置将作为会话级覆盖生效。

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `environment` | object | 是 | 运行环境配置，如 `type: none` 或 `openai_hosted`。 |
| `agent_id` | string | 条件 | 已保存的 Agent ID。若使用内联配置则可不填。 |
| `agent` | object | 条件 | 内联 Agent 配置，包含 `model`, `instructions`, `tools` 等。 |
| `model` | string | 条件 | 模型 ID。内联创建时必填；引用已保存 Agent 时可继承。 |
| `reasoning.effort` | string | 否 | 推理强度，可选值包括 `none`, `low`, `medium`, `high`, `max` 等。 |
| `tools` | array | 否 | 工具列表，支持 `function`, `mcp`, `web_search` 等类型。Function 最多 32 个，MCP 最多 16 个。 |

> **注意**：创建返回 `201` 仅表示 Session 和首轮输入已受理，不代表 Turn 执行完成。需通过后续 GET 请求或 SSE 事件确认最终状态。详见 [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md)。

### 2. 更新 Session (`POST /agents/sessions/{session_id}`)

更新操作仅影响后续 Turn，不会改变正在执行的 Turn，也不会回写已保存的 Agent 配置。

*   **可更新字段**：`metadata`、`prompt_cache_options`、`agent.model`、`agent.reasoning.effort`。
*   **限制**：不支持更新 `spend_control`。并发更新冲突时返回 `409 conflict_error`，建议重新读取后重试。

### 3. 提交 Event (`POST /agents/sessions/{session_id}/events`)

向 Session 提交输入以触发新的 Turn 或响应工具调用。

*   **用户消息**：`type: agent.session.input.message`，`input` 为数组，包含 `role: user` 及内容片段（`input_text` 或 `input_image`）。
*   **取消执行**：`type: agent.session.input.cancel`，仅接受 `type` 字段，用于取消当前正在执行的 Turn。
*   **工具结果**：`type: agent.session.input.tool_result`，需携带 `turn_id`、`call_id`、`success` 及 `output`。

> **注意**：`message` 类型的 `input` 必须是数组格式，而非创建 Session 时的字符串简写。不同事件类型之间字段不可混用，否则会被拒绝。详见 [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md)。

## 使用方式示例

### Python SDK 调用

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1" # 示例 Base URL
)

# 1. 创建 Session
session = client.beta.agents.sessions.create(
    environment={"type": "none"},
    agent={
        "model": "qwen-max",
        "instructions": "你是一个有帮助的助手。",
        "tools": []
    }
)
print(f"Created Session: {session.id}")

# 2. 提交消息
client.beta.agents.sessions.events.create(
    session.id,
    events=[{
        "type": "agent.session.input.message",
        "input": [{
            "role": "user",
            "content": [{"type": "input_text", "text": "你好"}]
        }]
    }]
)

# 3. 获取 Session 状态
updated_session = client.beta.agents.sessions.retrieve(session.id)
print(f"Status: {updated_session.status}")
```

### Curl 调用

```bash
# 创建 Session
curl -X POST "$BASE_URL/agents/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "environment": {"type": "none"},
    "agent": {
      "model": "qwen-max",
      "instructions": "Hello"
    }
  }'

# 获取 Session
curl -sS "$BASE_URL/agents/sessions/sess_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

## 限制与注意事项

1.  **状态判断**：`status=idle` 或 HTTP `200` 不充分证明上一轮 Turn 成功。必须结合 Turn 的终态（`completed`, `failed`, `cancelled`）来判断执行结果。`waiting` 不是成功终态。
2.  **Token 用量**：`usage` 字段在相关计数不齐时为 `null`。需检查 `input_tokens_details.cached_tokens` 和 `output_tokens_details.reasoning_tokens` 以优化成本。
3.  **分页机制**：所有列表接口（Sessions, Items, Turns, Subagents, Artifacts）均使用游标分页。首次请求不传 `after`，后续传入上一页返回的 `last_id`。`before` 参数通常被忽略，反向翻页请使用 `order=asc/desc` 配合 `after`。
4.  **Artifact 可见性**：Artifact 仅在托管环境且工作空间开通产物能力时产生。使用 `environment.type=none` 的 Session 没有关联环境，产物列表可能返回空或 `404`。
5.  **删除行为**：删除 Session 会停止执行并清理公开历史。删除成功后再次 DELETE 仍返回 `200`，但再次 GET 返回 `404`。删除 Artifact 不等于删除沙箱中的原文件。
6.  **兼容性头**：部分接口要求请求头中包含 `OpenAI-Beta: agents=v1` 以确保行为一致性。

关于事件流的详细订阅方式和事件类型定义，请参考 [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md)。

## 来源文档

- [Sessions](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-session.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session)
- [创建 Session](../../raw/_short/openai-compatible-agents-api-session-create-82108dd4f418e8ad.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-create)
- [获取 Session](../../raw/_short/openai-compatible-agents-api-session-get-87a5c7829bfca12d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-get)
- [列出 Session](../../raw/_short/openai-compatible-agents-api-session-list-7bc7c004f1109054.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list)
- [更新 Session](../../raw/_short/openai-compatible-agents-api-session-update-891e31443da446d8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update)
- [删除 Session](../../raw/_short/openai-compatible-agents-api-session-delete-91fd897352d1c0fa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-delete)
- [Events](../../raw/_short/openai-compatible-agents-api-event-e5798de5ec27ab06.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event)
- [提交 Event](../../raw/_short/openai-compatible-agents-api-event-post-42700c0e7515ab32.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-post)
- [Items](../../raw/_short/openai-compatible-agents-api-items-452e85c148d6a0f0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-items)
- [订阅 Event stream](../../raw/_short/openai-compatible-agents-api-event-stream-44413a434b916d13.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-event-stream)
- [列出 Item](../../raw/_short/openai-compatible-agents-api-item-list-f6132444f11ece8f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-item-list)
- [列出 Turn](../../raw/_short/openai-compatible-agents-api-turn-list-dc0b621b98536a27.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-list)
- [获取 Turn](../../raw/_short/openai-compatible-agents-api-turn-get-726d65ac7690b0cf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-get)
- [Subagents](../../raw/_short/openai-compatible-agents-api-subagents-25d072bdcd7f5686.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagents)
- [Turns](../../raw/_short/openai-compatible-agents-api-turns-0aaad77002ed96fb.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turns)
- [列出 Turn 的 Item](../../raw/_short/openai-compatible-agents-api-turn-item-list-f27f034171f9a2c9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-turn-item-list)
- [获取 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-get-4c95133f4bda819b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-get)
- [列出 Subagent 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-item-list-1076d81e881bd5d7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-item-list)
- [列出 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-list-23004aa98744fbe7.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-list)
- [获取 Subagent 的 Turn](../../raw/_short/openai-compatible-agents-api-subagent-turn-get-7a3085b47ff396cd.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-get)
- [列出 Subagent Turn 的 Item](../../raw/_short/openai-compatible-agents-api-subagent-turn-item--1fb58c8f3e4f3173.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-turn-item-list)
- [列出 Subagent](../../raw/_short/openai-compatible-agents-api-subagent-list-9276f4afd512a8dc.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-subagent-list)
- [列出 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-list-4888186c4dc2af17.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-list)
- [Artifacts](../../raw/_short/openai-compatible-agents-api-artifact-320164f67e4f22df.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact)
- [获取 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-get-dbe5d4fee6d39f0d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-get)
- [下载 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-download-02f3054b9fdc267c.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-download)
- [删除 Artifact](../../raw/_short/openai-compatible-agents-api-artifact-delete-7eebccb39841b095.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-artifact-delete)


