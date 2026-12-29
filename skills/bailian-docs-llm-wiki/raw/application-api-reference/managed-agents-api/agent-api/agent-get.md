---
source_url: https://help.aliyun.com/zh/model-studio/agent-get
---

# 获取 Agent

根据智能体 ID 返回完整配置。默认返回最新版本，可通过 version 参数指定历史版本。

<a id="前提"></a>

<a id="h-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-get-endpoint"></a>

## 接口

GET`/agents/{agent_id}`

<a id="路径参数"></a>

<a id="h-get-path"></a>

## 路径参数

`agent_id`string必填

Agent ID，格式 `agent_<ULID>`

<a id="查询参数"></a>

<a id="h-get-query"></a>

## 查询参数

`version`string可选

版本号（大于等于 1 的整数字符串）或 `latest`；不传时返回最新版本，传正整数字符串时读取固定版本快照

<a id="请求示例"></a>

<a id="h-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
# 默认返回最新版本
curl "$AGENTSTUDIO_URL/agents/agent_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 指定版本
curl "$AGENTSTUDIO_URL/agents/agent_xxx?version=3" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
# 默认返回最新版本
agent = client.agents.retrieve("agent_xxx")

# 指定版本
agent = client.agents.retrieve("agent_xxx", version=3)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
// 默认返回最新版本
Agent agent = client.agents().retrieve("agent_xxx");

// 指定版本
Agent agentV2 = client.agents().retrieve("agent_xxx", 2);
```

<a id="响应字段"></a>

<a id="h-get-dto"></a>

## 响应字段

`id`string

智能体 ID，格式 `agent_<ULID>`

`type`string

固定为 `agent`

`version`int

当前版本号，每次更新自动递增；会话创建时锁定该值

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

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-get-resp"></a>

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
  "multiagent": {
    "type": "coordinator",
    "agents": [
      {"type": "self"},
      {"type": "agent", "id": "agent_researcher", "version": 3}
    ],
    "advisor": {
      "type": "enabled",
      "model": "qwen3.8-max"
    },
    "workflows": {
      "type": "enabled",
      "inline_agents": {"type": "enabled"},
      "predefined_agents": []
    },
    "reuse_workflows": {
      "type": "enabled",
      "workflows": [
        {"id": "wf_01M7RMD9PRNVEPY2QKW1MA36TE", "version": 1}
      ]
    }
  },
  "metadata": {},
  "version": 1,
  "created_at": "2026-05-28T16:23:11.456+08:00",
  "updated_at": "2026-05-28T16:30:00.000+08:00",
  "archived_at": null,
  "workspace_id": "ws_xxx",
  "request_id": "req_xxx"
}
```
