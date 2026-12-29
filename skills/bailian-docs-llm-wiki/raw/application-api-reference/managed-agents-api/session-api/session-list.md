---
source_url: https://help.aliyun.com/zh/model-studio/session-list
---

# 列出 Session

分页列出会话，按 created\_at 倒序返回。支持按智能体、状态、创建时间范围过滤。

<a id="前提"></a>

<a id="h-sl-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-sl-endpoint"></a>

## 接口

GET`/sessions`

<a id="查询参数"></a>

<a id="h-sl-q"></a>

## 查询参数

`agent_id`string默认 —

按智能体过滤

`statuses[]`string默认 —

多状态过滤，可重复传入。如 `?statuses[]=idle&statuses[]=running`

`created_at[gte] / created_at[lte]`string默认 —

创建时间范围，ISO 8601

`limit`int默认 20

每页数量，最大 100

`page`string默认 —

首次不传，后续传上一次响应的 `next_page`

<a id="请求示例"></a>

<a id="h-sl-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/sessions?agent_id=agent_xxx&statuses[]=idle&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
for session in client.sessions.list(
    limit=20,
    agent_id="agent_xxx",
    statuses=["idle"],
):
    print(session.id, session.status, session.title)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
CursorPage<Session> page = client.sessions().list(SessionListParam.builder()
    .limit(20)
    .agentId("agent_xxx")
    .statuses(Arrays.asList("idle"))
    .build());
for (Session s : page.getData()) {
    System.out.println(s.getId() + " " + s.getStatus() + " " + s.getTitle());
}
```

<a id="响应字段"></a>

<a id="h-sl-resp-2"></a>

## 响应字段

`data`array<Session>

Session 对象数组

<a id="accordion-data-session-对象字段"></a>

data\[\] Session 对象字段

<a id="h-sl-dto"></a>

`id`string

会话 ID，格式 `sesn_<ULID>`

`type`string

固定为 `session`

`status`string

会话状态：`idle` / `running` / `terminated`

`stop_reason`object / null

会话回到 `idle` 的原因，判别联合。`null` / `{"type":"end_turn"}` / `{"type":"retries_exhausted"}` / `{"type":"requires_action",...}`。等待工具审批时包含 `pending_batch_id` 与 `pending_call_ids`；等待自定义工具结果回填时包含 `pending_function_call_ids`，两者可以同时出现。仅在 `status=idle` 时用于判断交互状态

`type`string

`end_turn` / `requires_action` / `retries_exhausted`

`pending_batch_id`string

待处理的工具审批批次 ID；仅等待工具审批时出现

`pending_call_ids`array<string>

待裁决的工具调用 ID 列表；仅等待工具审批时出现

`pending_function_call_ids`array<string>

待回填的自定义工具调用 ID 列表；仅等待自定义工具结果时出现。每个 ID 对应一条 `function_call`

`agent`object

智能体配置快照，含 `id` / `version` / `name` / `model` / `system` / `tools` 等

`id`string

Agent ID，格式 `agent_xxx`

`version`integer

要锁定的版本号；不传使用最新版本

`multiagent.advisor`object

当前 Session 生效的 Advisor 快照，仅返回 `type` 与 `model`；未配置或已降级关闭时不返回或为 `null`

`capabilities.advisor`object

Advisor 冻结状态，包含 `configured`、`enabled` 与 `reason`

`environment_id`string

绑定的运行环境 ID

`title`string

会话标题

`metadata`object

业务自定义键值

`resources`array of object

挂载的资源列表。按 `type` 区分文件、记忆库和 Git 仓库；Git 仓库不返回 `authorization_token`。字段与[获取 Session](session-get.md)的 `resources` 一致，包括 `id`、`type`、`url`、`mount_path`、`checkout`、`created_at`、`updated_at`。

`archived_at`string / null

归档时间，未归档时为 `null`

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`environment_variables`object

会话运行时注入的环境变量，字符串键值对，沙箱代码中可直接按名读取

`next_page`string / null

下一页游标；无更多数据时不返回或为 `null`

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-sl-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "data": [
    {
      "id": "sesn_xxx",
      "type": "session",
      "status": "idle",
      "stop_reason": null,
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
      "resources": [
        {
          "id": "sesrsc_zzz",
          "type": "git_repository",
          "url": "https://gitlab.com/group/project",
          "mount_path": "/workspace/project",
          "checkout": {"type": "branch", "name": "main"},
          "created_at": "2026-11-28T02:00:55Z",
          "updated_at": "2026-11-28T02:00:55Z"
        }
      ],
      "metadata": {"biz_ticket_id": "1234"},
      "archived_at": null,
      "created_at": "2026-05-28T08:23:11.456000Z",
      "updated_at": "2026-05-28T08:23:25.789000Z",
      "environment_variables": {"API_BASE_URL": "https://api.example.com", "LOG_LEVEL": "info"}
    }
  ],
  "next_page": "xxx",
  "request_id": "xxx"
}
```
