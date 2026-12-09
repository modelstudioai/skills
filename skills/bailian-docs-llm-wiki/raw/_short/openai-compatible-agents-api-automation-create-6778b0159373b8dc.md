---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-create
---

# 创建 Automation

保存周期或一次性计划，触发时向 Session 交付输入。

<a id="接口"></a>

## 接口

**POST** `/agents/automations`

保存处于 `active` 状态的计划。成功返回 `201` 和 Automation 对象；不会立即启动 Session。相同请求再次提交会创建新的 Automation，不提供请求级幂等。

POST`/agents/automations`

<a id="请求体"></a>

## 请求体

`type`string必填

`periodic` 或 `once`；创建后不可修改

`name`string必填

展示名称，1–256 字符

`target`object必填

交付目标，见下文

`metadata`object可选

字符串键值对；省略返回 `{}`，不接受 `null`

`expression`string条件必填

五字段 cron，依次为分、时、日、月、星期；1–256 字符

`timezone`string条件必填

IANA 时区，例如 `Asia/Shanghai`；1–256 字符

`run_at`integer条件必填

将来时间的 Unix 秒时间戳，不能使用毫秒

`periodic` 不接收 `run_at`；`once` 不接收 `expression` 或 `timezone`。创建和更新时，未知字段会被拒绝。

<a id="target-已有-session"></a>

### target：已有 Session

`target.type`string必填

固定为 `existing_session`

`target.session_id`string必填

当前工作空间中已存在且有权限访问的 Session

`target.instructions`string必填

每次交付的通知内容

创建时校验 Session 是否可见；触发时仍可能因目标被删除或失败而交付失败。通知作为 Automations 输入，不会作为普通 user 消息出现在公开消息列表中。

<a id="target-新建-session"></a>

### target：新建 Session

`target.type`string必填

固定为 `new_session`

`target.agent_id`string条件必填

已保存的 Agent ID

`target.agent`object条件必填

内联 Agent 配置，必须显式填写 `model`

`target.environment`object必填

运行环境，支持 `none` 和 `openai_hosted`；`self_hosted` 不支持

`target.input`array必填

初始消息，最多 16,384 条；至少包含一段非空文本或一个非空图片 URL

`target.vault_ids`array<string> / null可选

每个新 Session 可用的 Vault；省略或 `null` 返回 `[]`

`target.metadata`object / null可选

新 Session 的字符串元数据；省略或 `null` 返回 `{}`

`agent_id` 与 `agent` 必须且只能提供一个。`target.input` 中每条消息的 `role` 固定为 `user`，`content[].type` 为 `input_text` 或 `input_image`。

<a id="请求示例"></a>

## 请求示例

周期计划，通知已有 Session：

<a id="code-block"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/automations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "periodic",
    "name": "每日项目进展",
    "expression": "0 9 * * *",
    "timezone": "Asia/Shanghai",
    "target": {
      "type": "existing_session",
      "session_id": "sess_xxx",
      "instructions": "汇总项目进展，并列出需要关注的问题。"
    }
  }'
```

周期计划，每次新建 Session：

<a id="code-block-2"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/automations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "periodic",
    "name": "每日新建会话生成报告",
    "expression": "0 9 * * *",
    "timezone": "Asia/Shanghai",
    "target": {
      "type": "new_session",
      "agent": {"model": "qwen3.8-max", "instructions": "简洁输出项目报告。"},
      "environment": {"type": "none"},
      "input": [
        {"role": "user", "content": [{"type": "input_text", "text": "生成今日项目报告。"}]}
      ]
    }
  }'
```

一次性计划：

<a id="code-block-3"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/automations" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "once",
    "name": "一次性项目提醒",
    "run_at": 1893456000,
    "target": {
      "type": "existing_session",
      "session_id": "sess_xxx",
      "instructions": "汇总项目进展。"
    }
  }'
```

使用 OpenAI Python SDK：

<a id="code-block-4"></a>

```python
automation = client.beta.agents.automations.create(
    type="periodic",
    name="每日项目进展",
    expression="0 9 * * *",
    timezone="Asia/Shanghai",
    target={
        "type": "existing_session",
        "session_id": "sess_xxx",
        "instructions": "汇总项目进展。",
    },
)
print(automation.id, automation.status)
```

<a id="响应字段"></a>

## 响应字段

成功返回 `201` 和完整 Automation 对象，字段说明见 [Automations](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md#h-oa-automation-object)。

`id`string

Automation ID，`auto_` 前缀

`object`string

固定为 `agent.automation`

`type`string

`periodic` 或 `once`

`created_at`integer

创建时间，Unix 秒

`name`string

展示名称

`metadata`object

字符串元数据

`created_by`object

创建者信息，包含 `type`；Agent 工具创建时含 `session_id` 和 `tool_call_id`

`target`object

保存的公开目标配置

`status`string

Automation 状态：`active`、`paused` 或 `completed`

`pause_reason`string / null

暂停原因

`expression`string

cron 表达式，仅 `periodic`

`timezone`string

IANA 时区，仅 `periodic`

`run_at`integer

一次性计划时间，Unix 秒，仅 `once`

<a id="响应示例"></a>

## 响应示例

<a id="code-block-5"></a>

```json
{
  "id": "auto_xxx",
  "object": "agent.automation",
  "type": "periodic",
  "created_at": 1796000000,
  "name": "每日项目进展",
  "expression": "0 9 * * *",
  "timezone": "Asia/Shanghai",
  "target": {
    "type": "existing_session",
    "session_id": "sess_xxx",
    "instructions": "汇总项目进展，并列出需要关注的问题。"
  },
  "metadata": {},
  "created_by": {"type": "developer"},
  "pause_reason": null,
  "status": "active"
}
```

<a id="错误码"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 说明 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error`、`invalid_value` | 参数不合法、能力不支持或计划格式错误 |
| `404` | `not_found_error` / `not_found_error` | 目标 Session 或 Agent 不存在或不可见 |
| `404` | `invalid_request_error` / `model_not_found` | 模型不存在或不可用 |
| `429` | `rate_limit_error` / `rate_limit_exceeded` | 生效的 Automation 达到配额 |
| `500` | `server_error` / `server_error` | 内部或下游错误 |
