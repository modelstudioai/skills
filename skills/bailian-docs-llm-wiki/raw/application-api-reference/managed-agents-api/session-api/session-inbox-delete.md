---
source_url: https://help.aliyun.com/zh/model-studio/session-inbox-delete
---

# 撤回等待消息

撤回等待中的消息，撤回后不进入模型输入，事件历史仍保留用于追溯。

<a id="前提"></a>

<a id="h-sid-prereq"></a>

## 前提

已创建会话且存在等待消息。通过[查询等待队列](session-inbox-get.md)获取待撤回消息的 `event_id`。

<a id="接口"></a>

<a id="h-sid-endpoint"></a>

## 接口

DELETE`/sessions/{session_id}/inbox/events/{event_id}`

撤回等待中的消息。撤回后消息不再进入模型输入，事件历史仍保留该消息用于追溯。

<a id="路径参数"></a>

<a id="h-sid-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

`event_id`string必填

待撤回消息 ID，从查询等待队列接口获取

<a id="响应字段"></a>

<a id="h-sid-dto"></a>

## 响应字段

`request_id`string

本次请求的唯一标识；响应仅包含 `request_id`

<a id="请求示例"></a>

<a id="h-sid-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$AGENTSTUDIO_URL/sessions/sesn_xxx/inbox/events/sevt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应示例"></a>

<a id="h-sid-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "request_id": "req_xxx"
}
```

<a id="说明"></a>

<a id="h-sid-notes"></a>

## 说明

-   session 不存在或无权限、event\_id 不存在、消息已 canceled，均按幂等成功返回 200。
-   只允许撤回 `pending + next_turn` 消息；已引导、已派发或非用户消息返回 409，不能撤回。
-   撤回不需要 `expected_version`；撤回后队列中其他消息的顺序不变。
