---
source_url: https://help.aliyun.com/zh/model-studio/session-inbox-get
---

# 查询等待队列

查询会话的等待消息列表。消息默认按 next\_turn 排队，delivery=steer 的消息进入队首并在有 active 轮时立即注入；可编辑、引导或撤回等待消息。

<a id="前提"></a>

<a id="h-sig-prereq"></a>

## 前提

已创建会话，详见[创建 Session](../session-create.md)。`{session_id}` 形如 `sesn_xxx...`。

<a id="接口"></a>

<a id="h-sig-endpoint"></a>

## 接口

GET`/sessions/{session_id}/inbox`

返回会话的等待消息列表。会话运行中发送的消息默认进入等待队列（`delivery=next_turn`），按到达顺序暂存，不打断当前轮；`delivery=steer` 的消息进入队首，有 active 轮时立即注入。

<a id="路径参数"></a>

<a id="h-sig-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

<a id="响应字段"></a>

<a id="h-sig-dto"></a>

## 响应字段

`items`array<object>

等待消息列表，按到达顺序（`seq` 升序）排列

`items[].event_id`string

事件 ID，编辑、引导、撤回时使用

`items[].type`string

消息类型，当前为 `message`

`items[].content`array<object>

消息正文的 ContentBlock 数组，结构同发送侧

`items[].status`string

投递状态，等待列表中为 `pending`

`items[].delivery`string

投递方式，等待列表中为 `next_turn`

`items[].version`int

正文版本，初始为 0，每次成功编辑加 1

`items[].thread_id`string

消息所属 thread

`items[].seq`long

消息到达顺序号

`items[].created_at`long

创建时间，epoch 毫秒

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-sig-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/sessions/sesn_xxx/inbox" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应示例"></a>

<a id="h-sig-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "items": [
    {
      "event_id": "sevt_xxx",
      "type": "message",
      "content": [{"type": "text", "text": "先补测试"}],
      "status": "pending",
      "delivery": "next_turn",
      "version": 0,
      "thread_id": "thrd_xxx",
      "seq": 1,
      "created_at": 1797220956692
    }
  ],
  "request_id": "req_xxx"
}
```

<a id="说明"></a>

<a id="h-sig-notes"></a>

## 说明

-   等待列表只包含可编辑、可引导、可撤回的 `pending + next_turn` 消息。
-   会话不存在或当前账号无权限时返回 HTTP 200 和空 `items`，不能据此区分会话不存在与队列为空。
-   `created_at` 为 epoch 毫秒；`version` 用于编辑冲突校验。
