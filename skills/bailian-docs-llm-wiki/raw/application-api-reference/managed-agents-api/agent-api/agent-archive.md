---
source_url: https://help.aliyun.com/zh/model-studio/agent-archive
---

# 归档 Agent

软归档：智能体保留但默认不出现在列表中（除非 include\_archived=true），且不可用于新建会话；已有会话不受影响。响应返回完整 Agent 对象，archived\_at 字段被填入归档时间。

<a id="前提"></a>

<a id="h-arc-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-arc-endpoint"></a>

## 接口

POST`/agents/{agent_id}/archive`

<a id="语义"></a>

<a id="h-arc-semantic"></a>

## 语义

软归档：响应返回完整 agent 对象，`archived_at` 字段被填入归档时间。归档后默认不出现在列表中（除非 `include_archived=true`），不可用于新建会话，已有会话不受影响。

<a id="路径参数"></a>

<a id="h-arc-path"></a>

## 路径参数

`agent_id`string必填

Agent ID，格式 `agent_<ULID>`

<a id="响应字段"></a>

<a id="h-arc-dto"></a>

## 响应字段

响应为 Agent 对象，`archived_at` 字段为归档时间。字段如下：

`id`string

智能体 ID

`type`string

固定为 `agent`

`version`int

当前版本号（归档不改变版本）

`name`string

智能体名称

`description`string

用途说明

`system`string

系统提示词

`model`object

模型配置，包含 `id` 等模型参数

`id`string

模型 ID，如 `qwen3.7-max`

`enable_thinking`boolean

是否启用思考模式

`max_tokens`integer

最大生成长度

`temperature`number

温度参数，控制随机性

`thinking_budget`integer

思考预算长度

`tools`array<object>

工具包列表，按类型分组

`type`string

`builtin_toolkit`、`mcp_toolkit` 或 `multimodal_toolkit`

`default_config`object

默认工具配置，包含 `enabled` 与 `permission_policy`

`configs`array<object>

逐工具配置，覆盖 `default_config`；支持 `params`

`mcp_server_name`string

MCP 类工具需指定

`mcp_servers`array<object>

MCP Server 引用列表

`type`string

`official` 或 `customer`

`name`string

MCP Server 名称

`skills`array<object>

挂载的技能列表

`type`string

`official` 或 `customer`

`skill_id`string

Skill ID

`version`string

必须锁定到具体版本号

`multiagent`object

多智能体协作配置

`type`string

当前仅 `coordinator`

`agents`array<object>

编队条目，1-20 个；每项含 `type`、`id`、`version`

`metadata`object

业务自定义键值，不影响模型行为

`archived_at`string

归档时间，ISO 8601；归档接口返回的对象中该字段一定非空

`created_at`string

创建时间

`updated_at`string

最近更新时间

`workspace_id`string

所属工作空间 ID

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-arc-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/agents/agent_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.agents.archive("agent_xxx")
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.agents().archive("agent_xxx");
```

<a id="响应示例"></a>

<a id="h-arc-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "type": "agent",
  "id": "agent_xxx",
  "name": "data-analyst",
  "model": {
    "id": "qwen3.8-max",
    "temperature": null,
    "max_tokens": null,
    "enable_thinking": null,
    "thinking_budget": null
  },
  "system": "你是数据分析专家。",
  "description": "数据分析助手",
  "tools": [],
  "mcp_servers": [],
  "skills": [],
  "multiagent": null,
  "metadata": {},
  "version": 2,
  "created_at": "2026-05-28T16:23:11.456+08:00",
  "updated_at": "2026-05-28T16:35:00.000+08:00",
  "archived_at": "2026-05-28T16:35:00.000+08:00",
  "workspace_id": "ws_xxx",
  "request_id": "req_xxx"
}
```
