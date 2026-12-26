---
source_url: https://help.aliyun.com/zh/model-studio/session-inbox-update
---

# 编辑等待消息

替换等待消息的完整正文，保持原消息 ID、创建时间和队列位置。

<a id="前提"></a>

<a id="h-siu-prereq"></a>

## 前提

已创建会话且存在等待消息。通过[查询等待队列](session-inbox-get.md)获取待编辑消息的 `event_id` 和当前 `version`。

<a id="接口"></a>

<a id="h-siu-endpoint"></a>

## 接口

POST`/sessions/{session_id}/inbox/events/{event_id}`

替换等待消息的完整正文。编辑成功后消息保持原 `event_id`、`created_at` 和队列位置，`version` 加 1。

<a id="路径参数"></a>

<a id="h-siu-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

`event_id`string必填

待编辑消息 ID，从查询等待队列接口获取

<a id="请求体"></a>

<a id="h-siu-req"></a>

## 请求体

`expected_version`int必填

编辑基于的正文版本，必须等于当前 `version`，否则返回 409

`content`array<object>必填

编辑后的完整正文，非空 ContentBlock 数组，结构同[发送 Event](../session-events-api/event-post.md#h-ep-cb)，不是追加内容

`content[].type`string必填

内容块类型：`text`、`image`、`video`、`file`、`data`

`content[].text`string

文本内容，`type=text` 时使用；不能为空白

`content[].image_url`string

图片地址，`type=image` 时使用

`content[].video_url`string

视频地址，`type=video` 时使用

`content[].file_id`string

文件 ID，`type=file` 或 `image` / `video` 时使用

`content[].filename`string

文件名，`type=file` 时使用

`content[].data`object

结构化数据，`type=data` 时使用

<a id="响应字段"></a>

<a id="h-siu-dto"></a>

## 响应字段

`event_id`string

被编辑的消息 ID，保持原 ID 不变

`version`int

编辑后的新版本号，下一次编辑必须使用此版本

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-siu-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_xxx/inbox/events/sevt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "expected_version": 0,
    "content": [{"type": "text", "text": "先为登录失败场景补测试"}]
  }'
```

<a id="响应示例"></a>

<a id="h-siu-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "event_id": "sevt_xxx",
  "version": 1,
  "request_id": "req_xxx"
}
```

<a id="说明"></a>

<a id="h-siu-notes"></a>

## 说明

-   `expected_version` 必须等于查询返回的 `version`，否则返回 409。
-   版本不一致、消息已不可编辑、已撤回、已派发或不是用户消息时返回 409；编辑不改变投递方式。
-   缺少 `expected_version`、`content` 为空时返回 400；会话或消息不存在时返回 404。
