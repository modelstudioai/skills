---
source_url: https://help.aliyun.com/zh/model-studio/session-inbox-steer
---

# 引导等待消息

把等待消息注入当前对话，不打断模型或工具，不新建轮次。

<a id="前提"></a>

<a id="h-sis-prereq"></a>

## 前提

已创建会话且存在等待消息。通过[查询等待队列](session-inbox-get.md)获取 `event_id` 即可。

<a id="接口"></a>

<a id="h-sis-endpoint"></a>

## 接口

POST`/sessions/{session_id}/inbox/events/{event_id}/steer`

把等待消息注入当前对话：消息从等待列表移除，保留原 `event_id` 和 `created_at`；有 active 轮时立即注入当前轮，无 active 轮时放到队首（等价于最优先的 `next_turn`），不打断模型或工具，不新建轮次。

<a id="路径参数"></a>

<a id="h-sis-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

`event_id`string必填

待引导消息 ID，从查询等待队列接口获取

<a id="响应字段"></a>

<a id="h-sis-dto"></a>

## 响应字段

`event_id`string

被引导的消息 ID，保持原 ID 不变

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-sis-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_xxx/inbox/events/sevt_xxx/steer" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应示例"></a>

<a id="h-sis-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "event_id": "sevt_xxx",
  "request_id": "req_xxx"
}
```

<a id="说明"></a>

<a id="h-sis-notes"></a>

## 说明

-   无请求体；不要传 `content`、`delivery` 或 `expected_version`（旧字段 `expected_turn_id` 也不再需要）。
-   引导成功表示消息已注入当前对话，不表示模型已处理。
-   有 active 轮时立即注入当前轮；无 active 轮时放到队首，等价于最优先的 `next_turn`。
-   无 409 状态冲突失败分支；session 或消息不存在/无权限时返回 404。同一 `event_id` 重复引导幂等成功，返回首次结果。
