---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-update
---

# 更新 Session

更新 Session 的 metadata、模型、推理强度与服务档位，只影响后续 Turn。

<a id="接口"></a>

<a id="h-oa-session-update-endpoint"></a>

## 接口

成功返回 `200` 和更新后的完整 Session。更新只支持 `metadata`、`prompt_cache_options`、`agent.model` 和 `agent.reasoning.effort`。

更新只影响后续 Turn，不改变正在执行的 Turn，也不回写已保存的 Agent。并发更新冲突时返回 `409 conflict_error`，重新读取后重试。

POST`/agents/sessions/{session_id}`

<a id="路径参数"></a>

<a id="h-oa-session-update-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

<a id="请求体"></a>

<a id="h-oa-session-update-body"></a>

## 请求体

`metadata`object / null可选

元数据，整体替换，缺失保持原值，`null` 或 `{}` 清空。最多 16 项，key 非空且不超过 64 字符，value 为字符串且不超过 512 字符

`prompt_cache_options`object / null可选

提示词缓存配置。缺失保持原值；`null` 清除配置；`{}` 按 `5m` 处理。只支持 `ttl`，传入其他字段返回 `400 unknown_parameter`。需要在消息内容块中设置 `prompt_cache_breakpoint` 配合使用，详见[显式缓存（Qwen4）](../model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md)。

`ttl`string可选

缓存时长，`5m` 或 `1h`，缺失为 `5m`；其他值返回 `400 invalid_value`

`agent`object可选

会话级设置，缺失保持原值，`null` 拒绝，`{}` 合法但不修改设置。未知字段拒绝

`model`string可选

后续 Turn 使用的模型，缺失保持原值，`null` 或全空白拒绝。更新入口上限 1,048,576 字符，模型变更必须属于当前工作空间可用的模型

`reasoning`object可选

只能包含 `effort`，不能传 `summary`，缺失保持原值，`null` 拒绝

`effort`string / null可选

推理强度，`none`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`、`ultra`；`null` 重置为模型默认值

`metadata`、`prompt_cache_options` 和 `agent` 至少出现一个。`spend_control` 当前不支持配置，传入返回 `400`（`unknown_parameter`）。空请求体、JSON `null` 或整个请求体为 `{}` 时返回 `400`。

`agent: {}` 本身合法，但不会修改任何设置。更新先校验设置，再读取和合并资源；非法设置与资源不存在同时发生时，可能先返回 `400`。

<a id="请求示例"></a>

<a id="h-oa-session-update-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/sessions/sess_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": {"source": "updated"},
    "agent": {
      "model": "qwen3.8-max",
      "reasoning": {"effort": "medium"}
    }
  }'
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
session = client.beta.agents.sessions.update(
    "sess_xxx",
    metadata={"source": "updated"},
    agent={
        "model": "qwen3.8-max",
        "reasoning": {"effort": "medium"},
    },
)
print(session.status)
```

<a id="响应字段"></a>

<a id="h-oa-session-update-response"></a>

## 响应字段

返回更新后的完整 Session 对象。 字段不齐时为 `null`。

`id`string

Session ID，继续对话时复用

`prompt_cache_options`object

提示词缓存配置；未设置时省略

`ttl`string

缓存时长，`5m` 或 `1h`

`object`string

Session 对象类型，固定为 `agent.session`

`created_at`integer

创建时间，Unix 秒

`last_active_at`integer

最近活动时间，Unix 秒；不是版本号或锁

`status`string

Session 状态：`idle`、`in_progress`、`requires_action`、`failed`

`agent`object

当前生效的 Agent 快照。

`id`string

Agent ID；内联配置生成的是会话快照 ID，不是可复用的已保存 Agent，不能通过 Agent GET 查询

`model`string

模型 ID

`instructions`string / null

自定义指令

`name`string / null

展示名称

`reasoning`object / null

推理配置，包含 `effort`、`summary`

`text`object / null

文本输出配置；包含 `format` 和 `verbosity`

`tools`array

工具配置

`multi_agent`object / null

子 Agent 配置；包含 `enabled`、`max_concurrent_subagents`

`environment`object

环境安全摘要；`type=none` 时只有 `type`。

`type`string

环境类型；`none` 或 `openai_hosted`

`id`string

环境 ID，无权威来源时省略

`status`string

环境状态：无权威来源时省略

`environment_template_id`string

环境模板 ID；无权威来源时省略

`workspace_directory`string

工作目录；无权威来源时省略

`error`string / null

环境错误说明；无权威来源时省略

`desktop`object / null

桌面配置；包含 `enabled`

`capability_directories`array<string> / null

能力发现目录

`network`object / null

网络策略；包含 `access`、`allowed_domains`

`packages`object / null

包列表；包含 `npm`、`python`、`system`

`files`array

环境文件安全元数据

`skills`array

Skill 安全元数据

`plugins`array

插件信息，当前托管环境为 `[]`

`metadata`object

Session 元数据，空值为 `{}`

`vault_ids`array<string>

创建时记录的 Vault ID，不代表挂载已完成

`required_actions`array

需要客户端处理的 Function 调用；空时为 `[]`。

`type`string

Item 类型，固定为 `function_call`

`turn_id`string

公开 Turn ID

`call_id`string

Function 调用 ID

`name`string

函数名

`arguments`object

已解析的调用参数

`error`string / null

Session 级错误说明，与 Turn 的结构化 error 不同

`usage`object / null

Token 用量。

`input_tokens`integer

输入 Token 数

`input_tokens_details`object

输入 Token 明细。

`cached_tokens`integer

命中缓存的输入 Token 数

`output_tokens`integer

输出 Token 数

`output_tokens_details`object

输出 Token 明细。

`reasoning_tokens`integer

推理 Token 数

`total_tokens`integer

总 Token 数

<a id="响应示例"></a>

<a id="h-oa-session-update-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "sess_xxx",
  "object": "agent.session",
  "created_at": 1794118835,
  "last_active_at": 1794119300,
  "status": "idle",
  "agent": {
    "id": "agent_xxx",
    "model": "qwen3.8-max",
    "instructions": "回答简洁。",
    "reasoning": {"effort": "medium", "summary": "auto"},
    "text": {"format": {"type": "text"}, "verbosity": "medium"},
    "tools": [],
    "multi_agent": {"enabled": false, "max_concurrent_subagents": null},
    "name": null
  },
  "environment": {"type": "none"},
  "metadata": {"source": "updated"},
  "required_actions": [],
  "vault_ids": [],
  "error": null,
  "usage": {
    "input_tokens": 12,
    "input_tokens_details": {"cached_tokens": 0},
    "output_tokens": 8,
    "output_tokens_details": {"reasoning_tokens": 0},
    "total_tokens": 20
  }
}
```

<a id="错误码"></a>

<a id="h-oa-session-update-errors"></a>

## 错误码

业务错误返回 `error` 对象，包含 `type`、`code`、`message` 和 `param`。常见错误如下：

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error` | 至少传入 `metadata`、`prompt_cache_options` 或 `agent` 之一，并发送合法 JSON 对象 |
| `400` | `invalid_request_error` / `unknown_parameter`、`invalid_type`、`invalid_value` | 删除未知字段，按字段说明修正类型和枚举值 |
| `400` | `invalid_request_error` / `object_above_max_properties`、`empty_property_name`、`property_name_above_max_length`、`string_above_max_length` | 按字段说明缩短 `metadata` 或字符串字段 |
| `401` | `authentication_error` / `invalid_api_key` | 在请求头携带有效的 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| `404` | `not_found_error` / `not_found_error` | 使用当前工作空间中未归档且格式正确的 Session ID |
| `409` | `conflict_error` / `conflict_error` | 重新读取 Session 后重试 |
| `502` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试；持续失败时提交工单并提供响应头中的 `x-request-id` |
