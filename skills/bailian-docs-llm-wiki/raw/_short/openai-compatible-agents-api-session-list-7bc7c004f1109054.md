---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-session-list
---

# 列出 Session

分页列出当前工作空间中的 Session，可按 Agent 过滤。

<a id="接口"></a>

<a id="h-oa-session-list-endpoint"></a>

## 接口

成功返回 `200` 和列表信封，`data` 为 Session 对象数组。

GET`/agents/sessions`

<a id="查询参数"></a>

<a id="h-oa-session-list-query"></a>

## 查询参数

`limit`integer可选

每页数量，默认 20，范围 `1..100`；空串或不在此范围返回 `400`

`order`string可选

排序方向，`asc` 或 `desc`，默认 `desc`；非法值返回 `400`

`after`string可选

资源 ID 游标，最多 256 字节且不能为空白；不包含游标项

`agent_id`string可选

Agent ID 过滤条件，按已保存或内联 Agent ID 过滤，显式空值非法，重复传入返回 `400`

`metadata[key]`string可选

按 Session 的 metadata 键值筛选，格式为 `metadata[key]=value`。key 为 1..64 字符，value 最多 512 字符；最多 16 个键，多个键按 AND 组合。同一 key 重复传入、直接传入 `metadata` 或无键名返回 `400`

翻页时首次不传 `after`，后续传上一页的 `last_id`。列表按 `(created_at, 资源 ID)` 排序。`before` 等其他未知 Query 参数会被忽略，反向翻页请使用 `order` 和 `after`。

列表可能有短暂延迟，可能暂时看不到刚创建的 Session；需要确认最新状态时使用[获取 Session](openai-compatible-agents-api-session-get-87a5c7829bfca12d.md)。列表不提供全局快照或立即可见性保证。

<a id="请求示例"></a>

<a id="h-oa-session-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS "$BASE_URL/agents/sessions?limit=20&order=desc&agent_id=agent_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
page = client.beta.agents.sessions.list(
    limit=20,
    order="desc",
    agent_id="agent_xxx",
)
for session in page.data:
    print(session.id, session.status)
```

<a id="响应字段"></a>

<a id="h-oa-session-list-response"></a>

## 响应字段

`object`string

列表对象类型，固定为 `list`

`data`array

当页 Session 对象，空时为 `[]`

`first_id`string / null

当页首项 ID。空页为 `null`

`last_id`string / null

当页末项 ID。空页为 `null`，后续 `after` 使用该值

`has_more`boolean

当前检索方向是否还有下一页

<a id="session-字段"></a>

<a id="h-oa-session-list-fields"></a>

### Session 字段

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

字段不齐时为 `null`。

<a id="响应示例"></a>

<a id="h-oa-session-list-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "object": "list",
  "data": [],
  "first_id": null,
  "last_id": null,
  "has_more": false
}
```

<a id="错误码"></a>

<a id="h-oa-session-list-errors"></a>

## 错误码

业务错误返回 `error` 对象，包含 `type`、`code`、`message` 和 `param`。常见错误如下：

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `invalid_request_error` | 按查询参数说明修正 `limit`、`order`、`agent_id`，并移除重复参数 |
| `401` | `authentication_error` / `invalid_api_key` | 在请求头携带有效的 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| `404` | `not_found_error` / `not_found_error` | 确认父资源存在且属于当前工作空间；使用本集合上一页返回的 `last_id` 作为 `after` |
| `502` | `server_error` / `agents_api_upstream_unavailable` | 稍后重试；持续失败时提交工单并提供响应头中的 `x-request-id` |
