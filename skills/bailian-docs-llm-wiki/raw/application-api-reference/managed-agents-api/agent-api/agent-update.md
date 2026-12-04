---
source_url: https://help.aliyun.com/zh/model-studio/agent-update
---

# 更新 Agent

采用全量替换语义：请求体须包含 version（当前版本号，用于乐观锁）以及完整的智能体配置，缺省的字段视为清空。若 version 与服务端不一致返回 409 冲突；成功后 version 自动递增，已绑定旧版本的会话不受影响。

<a id="前提"></a>

<a id="h-update-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-update-endpoint"></a>

## 接口

POST`/agents/{agent_id}`

<a id="语义"></a>

<a id="h-update-semantic"></a>

## 语义

采用**全量替换**：请求体须包含 `version`（当前版本号，用于乐观锁）以及完整的 `name`、`model`、`system`、`tools` 等字段，缺省的字段视为清空。成功后响应中 `version` 自动递增；已绑定旧版本的会话不受影响。

<a id="路径参数"></a>

<a id="h-update-path"></a>

## 路径参数

`agent_id`string必填

Agent ID，格式 `agent_<ULID>`

<a id="请求体"></a>

<a id="h-update-req"></a>

## 请求体

`version`int必填

当前版本号，用于乐观锁。若与服务端不一致返回 409 冲突

`name`string必填

智能体名称，缺省视为清空

`model`object必填

模型配置，结构 `{"id": "qwen3.7-max"}`，必填子字段 `id`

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

`description`string可选

智能体用途说明，缺省视为清空

`system`string可选

系统提示词，缺省视为清空

`tools`array<object>可选

工具包列表，按类型分组。`builtin_toolkit` 至多一项，`mcp_toolkit` 可多项，缺省视为清空

`type`string

`builtin_toolkit` 或 `mcp_toolkit`

`default_config`object

默认工具配置，包含 `enabled` 与 `permission_policy`

`configs`array<object>

逐工具配置，覆盖 `default_config`；支持 `params`

`mcp_server_name`string

MCP 类工具需指定

`mcp_servers`array<object>可选

MCP Server 引用列表，缺省视为清空

`type`string

`official` 或 `customer`

`name`string

MCP Server 名称

`skills`array<object>可选

挂载的技能列表，缺省视为清空

`type`string

`official` 或 `customer`

`skill_id`string

Skill ID

`version`string

必须锁定到具体版本号

`multiagent`object可选

多智能体协作配置，含义同创建，缺省视为清空。传入时一并发送需要保留的 `agents`、`workflows` 与 `reuse_workflows`，不要依赖服务端逐字段合并嵌套对象

`type`string

当前仅 `coordinator`

`agents`array<object>

编队条目，1-20 个；每项含 `type`、`id`、`version`

`metadata`object可选

业务自定义键值，缺省视为清空

以上字段为完整请求体；未传字段视为清空。

<a id="请求示例"></a>

<a id="h-update-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/agents/agent_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "version": 1,
    "name": "data-analyst",
    "description": "数据分析助手",
    "model": {"id": "qwen3.7-max"},
    "system": "你是资深数据分析师，输出结论时附带置信度。",
    "tools": [],
    "mcp_servers": [],
    "skills": [],
    "multiagent": {
      "type": "coordinator",
      "agents": [
        {"type": "self"},
        {"type": "agent", "id": "agent_researcher", "version": 3}
      ]
    },
    "metadata": {"team": "data"}
  }'
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
current = client.agents.retrieve("agent_xxx")
agent = client.agents.update(
    "agent_xxx",
    version=current.version,
    name="data-analyst",
    model="qwen3.8-max",
    description="数据分析助手",
    system_prompt="你是资深数据分析师，输出结论时附带置信度。",
    tools=[],
    mcp_servers=[],
    skills=[],
    metadata={"team": "data"},
)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
Agent current = client.agents().retrieve("agent_xxx");
Agent updated = client.agents().update("agent_xxx", AgentUpdateParam.builder()
    .version(current.getVersion())
    .name("data-analyst")
    .model("qwen3.7-max")
    .description("数据分析助手")
    .instructions("你是资深数据分析师，输出结论时附带置信度。")
    .metadata(Map.of("team", "data"))
    .build());
```

<a id="动态工作流配置示例"></a>

<a id="h-update-dynamic-workflow"></a>

### 动态工作流配置示例

更新已有 Agent 时，`multiagent` 采用整体替换。下面关闭内联脚本、保留已发布动态工作流复用，并清空编队；如需保留编队，一并发送 `agents`。示例中的工作流 ID 需替换为已绑定的真实 ID。

<a id="code-block"></a>

```json
{
  "version": 1,
  "multiagent": {
    "type": "coordinator",
    "agents": [],
    "workflows": {
      "type": "disabled",
      "inline_agents": {"type": "disabled"},
      "predefined_agents": []
    },
    "reuse_workflows": {
      "type": "enabled",
      "workflows": [
        {"id": "wf_01M7RMD9PRNVEPY2QKW1MA36TE", "version": 1}
      ]
    }
  }
}
```

<a id="响应字段"></a>

<a id="h-update-dto"></a>

## 响应字段

响应为更新后的 Agent 对象，`version` 自动递增。字段如下：

`id`string

智能体 ID

`type`string

固定为 `agent`

`version`int

新版本号（自动递增）；已绑定旧版本的会话不受影响

`name`string

请求体覆盖后的新值

`description`string

请求体覆盖后的新值

`system`string

请求体覆盖后的新值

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

`builtin_toolkit` 或 `mcp_toolkit`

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

`archived_at`string / null

归档时间，未归档时为 `null`

`created_at`string

创建时间

`updated_at`string

最近更新时间

`workspace_id`string

所属工作空间 ID

`request_id`string

本次请求的唯一标识

<a id="响应示例"></a>

<a id="h-update-resp"></a>

## 响应示例

<a id="code-block-2"></a>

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
  "updated_at": "2026-05-28T16:30:00.000+08:00",
  "archived_at": null,
  "workspace_id": "ws_xxx",
  "request_id": "req_xxx"
}
```
