---
source_url: https://help.aliyun.com/zh/model-studio/agent-create
---

# 创建 Agent

创建一个智能体。请求体包含模型、系统提示词、工具包与技能配置；响应返回完整的 Agent 对象，初始 version 为 1。

<a id="前提"></a>

<a id="h-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-create-endpoint"></a>

## 接口

POST`/agents`

<a id="请求体"></a>

<a id="h-create-req"></a>

## 请求体

`name`string必填

智能体名称，用于在控制台与列表中辨识

`description`string可选

智能体用途说明

`model`object必填

模型配置。包含以下子字段：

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

`system`string可选

系统提示词，定义角色与行为约束

`tools`array<object>可选

工具列表，按类型分组：工具包（`builtin_toolkit`、`mcp_toolkit`、`multimodal_toolkit`）或自定义工具（`function`）。函数对象直接包含 `type`、`name`、`description` 和 `parameters`，无需再套一层 `function` 或放入 `configs`。

`type`string

`builtin_toolkit`、`mcp_toolkit`、`multimodal_toolkit` 或 `function`；`builtin_toolkit`、`multimodal_toolkit` 至多一项，`mcp_toolkit` 可多项，`function` 可多项

`default_config`object

该工具包下工具的默认配置，包含以下字段。`multimodal_toolkit` 默认关闭（`enabled` 为 `false`），审批策略默认 `always_allow`；单项启用状态和审批策略分别继承默认值，可单独覆盖。仅在 `configs[]` 中设置 `params.model` 不会启用工具：

`enabled`boolean

是否默认启用该工具包下的工具。`enabled: true` 时，未在 `configs` 中单独配置的内置工具默认启用；`false` 时，仅启用 `configs` 中显式设为 `enabled: true` 的工具

`permission_policy`object

该工具包的默认审批策略，包含 `type` 子字段。工具审批仅支持主智能体，不支持在子智能体中使用。

`type`string

`always_allow`（直接执行）或 `always_ask`（每次调用前暂停等待人工确认）

`configs`array<object>

逐工具配置，覆盖 `default_config`。每项包含以下字段：

`name`string

工具名称。`builtin_toolkit` 的内置工具包括 `bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`；`search_knowledgebases` 未配置时不启用检索。`multimodal_toolkit` 的工具名包括 `video_generate`、`image_generate`、`speech_recognition`、`speech_synthesis`，同组内名称不可重复

`enabled`boolean

是否启用该工具

`permission_policy`object

该工具的审批策略，覆盖 `default_config.permission_policy`，包含 `type` 子字段。工具审批仅支持主智能体，不支持在子智能体中使用。

`type`string

`always_allow`（直接执行）或 `always_ask`（每次调用前暂停等待人工确认）

`params`object

工具专属参数。不同工具使用以下字段：

`knowledge_application_id`string

知识检索服务 ID（形如 `aid-...`，不是单个知识库 ID）；缺少或为空时创建 Agent 返回 400。一个智能体最多配置一个 `search_knowledgebases` 工具

`model`string

多模态工具使用的模型 ID，可选。省略时使用工具默认模型；实际可选型号以所在地域的工具配置页为准

`mcp_server_name`string

MCP 类工具需指定。MCP 工具的审批策略配置在本工具项的 `default_config` / `configs` 中，不在 `mcp_servers[]` 中设置

`name`string

函数名，`type=function` 时必填。不能为空或全为空白字符；同一 Agent 中须唯一，不能与任何内置工具或已启用的 MCP 工具重名

`description`string

函数说明，`type=function` 时必填。描述何时调用函数以及返回什么，不能为空或全为空白字符

`parameters`object

函数入参的 JSON Schema，`type=function` 时必填。根节点 `type` 必须为 `object`；无入参时可传 `{"type":"object"}`。包含 `properties`（各参数的名称和定义）与 `required`（必填参数名列表）等 JSON Schema 字段

`mcp_servers`array<object>可选

MCP Server 引用列表。

`type`string

`official` 或 `customer`

`name`string

MCP Server 名称，可在百炼控制台 **MCP 管理**菜单的服务卡片上查看（自定义服务在创建时指定）

`skills`array<object>可选

挂载的技能列表。

`type`string

`official` 或 `customer`

`skill_id`string

Skill ID，在百炼控制台 **技能管理**菜单的技能详情页查看

`version`string

必须锁定到具体版本号

`multiagent`object可选

多智能体协作配置。不传或为空表示单智能体。

`type`string

当前仅 `coordinator`

`agents`array<object>

编队条目列表，1-20 个；传空数组表示清空编队。每项包含以下字段：

`type`string

`agent`（引用另一个 Agent）或 `self`（coordinator 自身，编队中最多一个）

`id`string

被引用的 Agent ID。`type=agent` 时必填，最长 64 字符；`type=self` 时不可传

`version`integer

被引用的 Agent 版本号。`type=agent` 时可选，>=1，不传取最新；`type=self` 时不可传

`advisor`object / null

Advisor 同步咨询配置。不传或为 `null` 表示不启用；启用时 `type` 与 `model` 均必填。详见 [多智能体协作](../../../application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-multiagent.md)。

`type`string

当前仅 `enabled`；关闭 Advisor 时传 `null`，不支持 `disabled`

`model`string

精确固定模型 ID，须为平台允许的 Advisor 模型且当前账号可用

`workflows`object

内联脚本配置。不传表示关闭；与 `reuse_workflows` 可以独立开启，只复用时可以省略。配置后主 Agent 可生成并提交 JavaScript 脚本。包含以下字段：

`type`string

`enabled` 或 `disabled`；提供该对象时必填

`inline_agents`object

内联脚本调用 Agent 的权限配置，包含 `type` 子字段。`type=disabled` 时禁止内联脚本使用 Session 默认 Agent，只能调用 `predefined_agents` 中的固定 Agent；`type=enabled` 时允许使用默认 Agent，`predefined_agents` 可以为空。

`type`string

`enabled` 或 `disabled`，缺省 `disabled`

`predefined_agents`array<object>

内联脚本可调用的固定 Agent 版本列表，最多 20 项，同一列表中的 `id` 不能重复；每项含 `id` 与 `version`

`reuse_workflows`object

已发布动态工作流复用配置。包含以下字段：

`type`string

`enabled` 或 `disabled`，缺省 `disabled`

`workflows`array<object>

固定发布版本引用列表，最多 20 项，同一工作流 ID 不能重复；`id` 需替换为已绑定的工作流 ID，不能原样运行。每项含 `id` 与 `version`

`metadata`object可选

业务自定义键值，不影响模型行为

<a id="请求示例"></a>

<a id="h-create-eg"></a>

## 请求示例

以下示例包含可选字段，实际使用时按需保留；`agent_researcher`、`wf_xxxxxxxx`、`aid-xxxxxxxx`、`skill_xxx` 需替换为真实值。

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-analyst",
    "description": "数据分析助手",
    "model": {"id": "qwen3.8-max"},
    "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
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
agent = client.agents.create(
    name="data-analyst",
    model="qwen3.8-max",
    description="数据分析助手",
    system_prompt="你是数据分析专家，使用 pandas 处理 CSV 文件。",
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
print(agent.id)       # "agent_xxx"
print(agent.version)  # 1
```

<a id="fig-code-group-java-tab"></a>

java

<a id="code-code-group-java"></a>

```java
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

Agent agent = client.agents().create(AgentCreateParam.builder()
    .name("data-analyst")
    .model("qwen3.8-max")
    .description("数据分析助手")
    .systemPrompt("你是数据分析专家，使用 pandas 处理 CSV 文件。")
    .tools(List.of(toolkit))
    .mcpServers(List.of())
    .skills(List.of(skill))
    .multiagent(multiagent)
    .metadata(Map.of("team", "data"))
    .build());
System.out.println(agent.getId());
```

<a id="自定义工具示例"></a>

<a id="h-create-fn-eg"></a>

## 自定义工具示例

在 `tools` 中添加 `type=function` 的对象，以下示例声明查订单函数并创建 Agent：

<a id="code-block"></a>

```bash
curl -sS -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "order-assistant",
    "model": {"id": "qwen3.7-max"},
    "system": "询问订单状态时，调用 get_order_status，根据查询结果回答。查询失败时说明原因。",
    "tools": [
      {
        "type": "function",
        "name": "get_order_status",
        "description": "根据订单号查询发货状态和预计送达日期。",
        "parameters": {
          "type": "object",
          "properties": {
            "order_id": {"type": "string", "description": "订单号，如 A123"}
          },
          "required": ["order_id"]
        }
      }
    ]
  }'
```

<a id="响应字段"></a>

<a id="h-create-dto"></a>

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

智能体用途说明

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

该工具包下工具的默认配置，包含 `enabled` 与 `permission_policy`；`configs` 按工具覆盖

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

本次请求的唯一标识，排查问题时附带

<a id="响应示例"></a>

<a id="h-create-resp"></a>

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
  "version": 1,
  "created_at": "2026-05-28T16:23:11.456+08:00",
  "updated_at": "2026-05-28T16:30:00.000+08:00",
  "archived_at": null,
  "workspace_id": "ws_xxx",
  "request_id": "req_xxx"
}
```
