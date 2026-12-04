---
source_url: https://help.aliyun.com/zh/model-studio/session-archive
---

# 归档 Session

归档会话：status 置为 terminated 终态，archived\_at 填入归档时间，事件历史仍可查询。

<a id="前提"></a>

<a id="h-sa-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-sa-endpoint"></a>

## 接口

POST`/sessions/{session_id}/archive`

<a id="路径参数"></a>

<a id="h-sa-path"></a>

## 路径参数

`session_id`string必填

Session ID，格式 `sesn_<ULID>`

<a id="响应字段"></a>

<a id="h-sa-dto"></a>

## 响应字段

响应为 Session 对象。字段如下：

`id`string

会话 ID

`type`string

固定为 `session`

`status`string

归档后置为 `terminated`（终态）

`agent`object

智能体配置快照

`id`string

Agent ID，格式 `agent_xxx`

`version`integer

要锁定的版本号；不传使用最新版本

`environment_id`string

绑定的运行环境 ID

`title`string

会话标题

`metadata`object

业务自定义键值

`archived_at`string

归档时间，ISO 8601；归档接口返回的对象中该字段一定非空

`created_at`string

创建时间

`updated_at`string

最近更新时间

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-sa-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions/sesn_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.sessions.archive("sesn_xxx")
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.sessions().archive("sesn_xxx");
```

<a id="响应示例"></a>

<a id="h-sa-resp"></a>

## 响应示例

返回完整 session 对象，`status` 置为 `terminated`，`archived_at` 被填入归档时间。

<a id="code-block"></a>

```json
{
  "id": "sesn_xxx",
  "type": "session",
  "status": "terminated",
  "agent": {
    "id": "agent_xxx",
    "type": "agent",
    "version": 1,
    "name": "data-analyst",
    "model": {"id": "qwen3.7-max"},
    "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
    "tools": []
  },
  "environment_id": "env_xxx",
  "title": "Q3 销售数据分析",
  "metadata": {"biz_ticket_id": "1234"},
  "archived_at": "2026-05-28T11:00:00Z",
  "created_at": "2026-05-28T08:23:11Z",
  "updated_at": "2026-05-28T11:00:00Z",
  "request_id": "xxx"
}
```
