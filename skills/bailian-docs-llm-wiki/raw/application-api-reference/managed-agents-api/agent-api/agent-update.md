---
source_url: https://help.aliyun.com/zh/model-studio/agent-update
---

# 更新 Agent

采用全量替换语义：请求体须包含 version（当前版本号，用于乐观锁）以及完整的智能体配置，缺省的字段视为清空；不传 multiagent 时保留原多智能体配置。若 version 与服务端不一致返回 409 冲突；成功后 version 自动递增，已绑定旧版本的会话不受影响。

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

采用**全量替换**：请求体须包含 `version`（当前版本号，用于乐观锁）以及完整的 `name`、`model`、`system`、`tools` 等字段，缺省的字段视为清空。`multiagent` 例外：不传时保留历史配置（含 `advisor`）；传入时按整体替换处理，其中省略 `advisor` 键时保留历史 Advisor 配置。成功后响应中 `version` 自动递增；已绑定旧版本的会话不受影响。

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

工具列表，按类型分组：工具包（`builtin_toolkit`、`mcp_toolkit`、`multimodal_toolkit`）或自定义工具（`function`）。函数对象直接包含 `type`、`name`、`description` 和 `parameters`。`builtin_toolkit`、`multimodal_toolkit` 至多一项，`mcp_toolkit`、`function` 可多项，缺省视为清空

`type`string

`builtin_toolkit`、`mcp_toolkit`、`multimodal_toolkit` 或 `function`

`default_config`object

默认工具配置，包含 `enabled` 与 `permission_policy`

`configs`array<object>

逐工具配置，覆盖 `default_config`；支持 `params`

`mcp_server_name`string

MCP 类工具需指定

`name`string

函数名，`type=function` 时必填。不能为空或全为空白字符；同一 Agent 中须唯一，不能与任何内置工具或已启用的 MCP 工具重名

`description`string

函数说明，`type=function` 时必填。描述何时调用函数以及返回什么，不能为空或全为空白字符

`parameters`object

函数入参的 JSON Schema，`type=function` 时必填。根节点 `type` 必须为 `object`；无入参时可传 `{"type":"object"}`。包含 `properties` 与 `required` 等 JSON Schema 字段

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

多智能体协作配置。不传 `multiagent` 表示保留历史配置（含 `advisor`）；传入时按整体替换处理，并在 `multiagent` 内省略 `advisor` 键时保留历史 Advisor 配置，显式传 `null` 才清空。传入时一并发送需要保留的 `agents`、`workflows` 与 `reuse_workflows`，不要依赖服务端逐字段合并嵌套对象

`type`string

当前仅 `coordinator`

`agents`array<object>

编队条目，1-20 个；每项含 `type`、`id`、`version`

`advisor`object / null

Advisor 同步咨询配置。省略该键表示保留历史配置；传入与当前一致的配置视为未变更，不重新触发准入校验；传 `null` 表示清空；提供对象时 `type` 与 `model` 均必填

`metadata`object可选

业务自定义键值，缺省视为清空

以上字段为完整请求体；未传字段视为清空，`multiagent` 与 `multiagent.advisor` 除外：不传 `multiagent` 时保留原配置，`multiagent` 内省略 `advisor` 时保留历史 Advisor 配置。

<a id="请求示例"></a>

<a id="h-update-eg"></a>

## 请求示例

以下示例包含可选字段，实际使用时按需保留；`agent_researcher`、`wf_xxxxxxxx`、`aid-xxxxxxxx`、`skill_xxx` 需替换为真实值。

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
    "model": {"id": "qwen3.8-max"},
    "system": "你是资深数据分析师，输出结论时附带置信度。",
    "tools": [
      {
        "type": "builtin_toolkit",
        "default_config": {"enabled": false, "permission_policy": {"type": "always_allow"}},
        "configs": [
          {"name": "bash", "enabled": true, "permission_policy": {"type": "always_ask"}},
          {"name": "read", "enabled": true},
          {"name": "write", "enabled": true},
          {"name": "search_knowledgebases", "enabled": true, "params": {"knowledge_application_id": "aid-xxxxxxxx"}}
        ]
      }
    ],
    "mcp_servers": [],
    "skills": [
      {"type": "customer", "skill_id": "skill_xxx", "version": "1.0"}
    ],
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
          {"id": "wf_xxxxxxxx", "version": 1}
        ]
      }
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
    tools=[
        {"type": "builtin_toolkit",
         "default_config": {"enabled": False},
         "configs": [
             {"name": "bash", "enabled": True},
             {"name": "read", "enabled": True},
             {"name": "write", "enabled": True},
             {"name": "search_knowledgebases", "enabled": True,
              "params": {"knowledge_application_id": "aid-xxxxxxxx"}},
         ]}
    ],
    mcp_servers=[],
    skills=[{"type": "customer", "skill_id": "skill_xxx", "version": "1.0"}],
    multiagent={
        "type": "coordinator",
        "agents": [
            {"type": "self"},
            {"type": "agent", "id": "agent_researcher", "version": 3},
        ],
        "advisor": {"type": "enabled", "model": "qwen3.8-max"},
        "workflows": {
            "type": "enabled",
            "inline_agents": {"type": "enabled"},
            "predefined_agents": [],
        },
        "reuse_workflows": {
            "type": "enabled",
            "workflows": [{"id": "wf_xxxxxxxx", "version": 1}],
        },
    },
    metadata={"team": "data"},
)
```

<a id="fig-code-group-java-tab"></a>

java

<a id="code-code-group-java"></a>

```java
Agent current = client.agents().retrieve("agent_xxx");

RosterEntry self = new RosterEntry();
self.setType("self");

RosterEntry researcher = new RosterEntry();
researcher.setType("agent");
researcher.setId("agent_researcher");
researcher.setVersion(3);

WorkflowInlineAgentsConfig inlineAgents = new WorkflowInlineAgentsConfig();
inlineAgents.setType(WorkflowPermissionType.ENABLED);

WorkflowConfig workflows = new WorkflowConfig();
workflows.setType(WorkflowPermissionType.ENABLED);
workflows.setInlineAgents(inlineAgents);
workflows.setPredefinedAgents(List.of());

WorkflowResourceReference workflow = new WorkflowResourceReference();
workflow.setId("wf_xxxxxxxx");
workflow.setVersion(1);

ReuseWorkflowsConfig reuseWorkflows = new ReuseWorkflowsConfig();
reuseWorkflows.setType(WorkflowPermissionType.ENABLED);
reuseWorkflows.setWorkflows(List.of(workflow));

MultiAgentConfig multiagent = new MultiAgentConfig();
multiagent.setType("coordinator");
multiagent.setAgents(List.of(self, researcher));
multiagent.setWorkflows(workflows);
multiagent.setReuseWorkflows(reuseWorkflows);

PermissionPolicy defaultPolicy = new PermissionPolicy();
defaultPolicy.setType("always_allow");

DefaultConfig defaultConfig = new DefaultConfig();
defaultConfig.setEnabled(false);
defaultConfig.setPermissionPolicy(defaultPolicy);

PerToolConfig bash = new PerToolConfig();
bash.setName("bash");
bash.setEnabled(true);
PermissionPolicy ask = new PermissionPolicy();
ask.setType("always_ask");
bash.setPermissionPolicy(ask);

PerToolConfig read = new PerToolConfig();
read.setName("read");
read.setEnabled(true);

PerToolConfig write = new PerToolConfig();
write.setName("write");
write.setEnabled(true);

PerToolConfig knowledge = new PerToolConfig();
knowledge.setName("search_knowledgebases");
knowledge.setEnabled(true);
knowledge.setParams(Map.of("knowledge_application_id", "aid-xxxxxxxx"));

ToolConfig toolkit = new ToolConfig();
toolkit.setType("builtin_toolkit");
toolkit.setDefaultConfig(defaultConfig);
toolkit.setConfigs(List.of(bash, read, write, knowledge));

SkillConfig skill = new SkillConfig();
skill.setType("customer");
skill.setSkillId("skill_xxx");
skill.setVersion("1.0");

Agent updated = client.agents().update("agent_xxx", AgentUpdateParam.builder()
    .version(current.getVersion())
    .name("data-analyst")
    .model("qwen3.8-max")
    .description("数据分析助手")
    .systemPrompt("你是资深数据分析师，输出结论时附带置信度。")
    .tools(List.of(toolkit))
    .mcpServers(List.of())
    .skills(List.of(skill))
    .multiagent(multiagent)
    .metadata(Map.of("team", "data"))
    .build());
System.out.println(updated.getVersion());
```

关闭 Advisor 时显式传 `null`：

<a id="code-block"></a>

```json
{
  "version": 2,
  "multiagent": {
    "type": "coordinator",
    "agents": [],
    "advisor": null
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
  "tools": [
    {
      "type": "builtin_toolkit",
      "default_config": {"enabled": false, "permission_policy": {"type": "always_allow"}},
      "configs": [
        {"name": "bash", "enabled": true, "permission_policy": {"type": "always_ask"}},
        {"name": "read", "enabled": true},
        {"name": "write", "enabled": true},
        {"name": "search_knowledgebases", "enabled": true, "params": {"knowledge_application_id": "aid-xxxxxxxx"}}
      ]
    }
  ],
  "mcp_servers": [],
  "skills": [
    {"type": "customer", "skill_id": "skill_xxx", "version": "1.0"}
  ],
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
        {"id": "wf_xxxxxxxx", "version": 1}
      ]
    }
  },
  "metadata": {"team": "data"},
  "version": 2,
  "created_at": "2026-05-28T16:23:11.456+08:00",
  "updated_at": "2026-05-28T16:30:00.000+08:00",
  "archived_at": null,
  "workspace_id": "ws_xxx",
  "request_id": "req_xxx"
}
```
