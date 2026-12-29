---
source_url: https://help.aliyun.com/zh/model-studio/agent-list
---

# 列出 Agent

分页列出当前工作空间下的智能体，按 created\_at 倒序返回。默认不包含已归档项，传 include\_archived=true 可包含。

<a id="前提"></a>

<a id="h-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-list-endpoint"></a>

## 接口

GET`/agents`

<a id="查询参数"></a>

<a id="h-list-query"></a>

## 查询参数

`limit`int可选

单页条数，默认 20，最大 100

`page`string可选

分页游标。首次不传，后续传上一次响应的 `next_page` 翻下一页

`include_archived`bool可选

是否包含已归档智能体，默认 `false`

<a id="请求示例"></a>

<a id="h-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/agents?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
for agent in client.agents.list(limit=20, include_archived=True):
    print(agent.id, agent.name, agent.model['id'])
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
CursorPage<Agent> page = client.agents().list(AgentListParam.builder()
    .limit(20).includeArchived(true).build());
for (Agent a : page.getData()) System.out.println(a.getId() + " " + a.getName());
```

<a id="响应字段"></a>

<a id="h-list-resp-2"></a>

## 响应字段

`data`array<Agent>

Agent 对象数组

<a id="accordion-data-agent-对象字段"></a>

data\[\] Agent 对象字段

<a id="h-list-dto"></a>

`id`string

智能体 ID，格式 `agent_<ULID>`

`type`string

固定为 `agent`

`version`int

当前版本号，每次更新自动递增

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

工具列表，按类型分组；`type=function` 项包含函数声明

`type`string

`builtin_toolkit`、`mcp_toolkit`、`multimodal_toolkit` 或 `function`

`default_config`object

默认工具配置，包含 `enabled` 与 `permission_policy`

`configs`array<object>

逐工具配置，覆盖 `default_config`；支持 `params`

`mcp_server_name`string

MCP 类工具需指定

`name`string

函数名，`type=function` 项返回

`description`string

函数说明，`type=function` 项返回

`parameters`object

函数入参的 JSON Schema，`type=function` 项返回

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

`advisor`object / null

Advisor 同步咨询配置；仅返回 `type` 与 `model`。未配置或已关闭时不返回该字段；若 `multiagent` 下无其他协作配置，则整个 `multiagent` 为 `null`

`metadata`object

业务自定义键值，不影响模型行为

`archived_at`string / null

归档时间，未归档时为 `null`

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`workspace_id`string

所属工作空间 ID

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

`type`string

`builtin_toolkit`、`mcp_toolkit` 或 `multimodal_toolkit`

`default_config`object

默认工具配置，包含 `enabled` 与 `permission_policy`

`configs`array<object>

逐工具配置，覆盖 `default_config`；支持 `params`

`mcp_server_name`string

MCP 类工具需指定

`type`string

`official` 或 `customer`

`name`string

MCP Server 名称

`type`string

`official` 或 `customer`

`skill_id`string

Skill ID

`version`string

必须锁定到具体版本号

`type`string

当前仅 `coordinator`

`agents`array<object>

编队条目，1-20 个；每项含 `type`、`id`、`version`

`advisor`object / null

Advisor 同步咨询配置；仅返回 `type` 与 `model`。未配置或已关闭时不返回该字段；若 `multiagent` 下无其他协作配置，则整个 `multiagent` 为 `null`

`next_page`string / null

下一页游标；无更多数据时不返回或为 `null`

<a id="响应示例"></a>

<a id="h-list-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "data": [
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
      "version": 1,
      "created_at": "2026-05-28T16:23:11.456+08:00",
      "updated_at": "2026-05-28T16:30:00.000+08:00",
      "archived_at": null,
      "workspace_id": "ws_xxx",
      "request_id": "req_xxx"
    }
  ],
  "next_page": "agent_xxx",
  "request_id": null
}
```
