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

工具包列表，按类型分组。每项含以下字段：

-   `type`：`builtin_toolkit` / `mcp_toolkit`
-   `default_config`：该工具包下全部内置工具的默认开关与审批策略。`enabled: true` 时，未在 `configs` 中单独配置的内置工具默认启用；`false` 时，仅启用 `configs` 中显式设为 `enabled: true` 的工具
-   `configs`：逐工具配置，覆盖 `default_config`；单个工具配置支持 `params` 传工具专属参数
-   `mcp_server_name`：MCP 类还需提供

`builtin_toolkit` 至多一项，`mcp_toolkit` 可多项

内置工具包括 `bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`；`search_knowledgebases` 需在 `configs[].params.knowledge_application_id` 单独配置。

`type`string

`builtin_toolkit` 或 `mcp_toolkit`

`default_config`object

该工具包下全部内置工具的默认配置，包含 `enabled` 与 `permission_policy`；`configs` 按工具覆盖

`configs`array<object>

逐工具配置，覆盖 `default_config`；支持 `params`

`mcp_server_name`string

MCP 类工具需指定

`mcp_servers`array<object>可选

MCP Server 引用列表。每项含以下字段：

-   `type`：`official` / `customer`
-   `name`：可在百炼控制台 **MCP 管理**菜单的服务卡片上查看（自定义服务在创建时指定）

`type`string

`official` 或 `customer`

`name`string

MCP Server 名称

`skills`array<object>可选

挂载的技能列表。每项含以下字段：

-   `type`：`official` / `customer`
-   `skill_id`：在百炼控制台 **技能管理**菜单的技能详情页查看
-   `version`：必须锁定到具体版本号

`type`string

`official` 或 `customer`

`skill_id`string

Skill ID

`version`string

必须锁定到具体版本号

`multiagent`object可选

多智能体协作配置。不传或为空表示单智能体；配置后该智能体作为 coordinator 编排编队成员。含 `type`（当前仅 `coordinator`）、`agents`（编队条目列表，1-20 个，传空数组表示清空编队）、`workflows`（内联脚本配置）与 `reuse_workflows`（已发布动态工作流复用配置）。`agents` 每项含 `type`（`agent` 引用另一个 Agent / `self` coordinator 自身，编队中最多一个）、`id`（`type=agent` 时必填，最长 64 字符；`type=self` 时不可传）、`version`（`type=agent` 时可选，>=1 不传取最新；`type=self` 时不可传）。`workflows` 含 `type`（`enabled` / `disabled`，提供该对象时必填）、`inline_agents`（`type` 为 `enabled` / `disabled`，缺省 `disabled`）与 `predefined_agents`（固定 Agent 版本列表，最多 20 项，同一列表中的 `id` 不能重复）；`reuse_workflows` 含 `type`（缺省 `disabled`）与 `workflows`（固定发布版本引用列表，最多 20 项，同一工作流 ID 不能重复，每项含 `id` 与 `version`）。详见 [动态工作流](../../../application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-dynamic-workflow.md)。

`type`string

当前仅 `coordinator`

`agents`array<object>

编队条目，1-20 个；每项含 `type`、`id`、`version`

`metadata`object可选

业务自定义键值，不影响模型行为

`permission_policy.type` 取值：

-   `always_allow`：直接执行
-   `always_ask`：每次调用前暂停等待人工确认

工具审批仅支持主智能体，不支持在子智能体中使用。MCP 工具的审批策略配置在 `tools[].type=mcp_toolkit` 项的 `default_config` / `configs` 中，不在 `mcp_servers[]` 中设置。

`configs[].params` 与 `name`、`enabled`、`permission_policy` 同级，用于传入工具专属参数。

启用 `search_knowledgebases` 时：

-   必须提供非空的 `params.knowledge_application_id`
-   值为知识检索服务 ID，不是单个知识库 ID
-   缺少或为空时创建 Agent 返回 400

一个智能体最多配置一个该工具。

<a id="请求示例"></a>

<a id="h-create-eg"></a>

## 请求示例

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
    "model": {"id": "qwen3.7-max"},
    "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
    "tools": [
      {
        "type": "builtin_toolkit",
        "default_config": {"enabled": false, "permission_policy": {"type": "always_allow"}},
        "configs": [
          {"name": "bash", "enabled": true, "permission_policy": {"type": "always_ask"}},
          {"name": "read", "enabled": true},
          {"name": "write", "enabled": true}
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
      ]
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
         ]}
    ],
    mcp_servers=[],
    skills=[{"type": "customer", "skill_id": "skill_xxx", "version": "1.0"}],
    metadata={"team": "data"},
)
print(agent.id)       # "agent_xxx"
print(agent.version)  # 1
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
Agent agent = client.agents().create(AgentCreateParam.builder()
    .name("data-analyst")
    .model("qwen3.7-max")
    .description("数据分析助手")
    .instructions("你是数据分析专家，使用 pandas 处理 CSV 文件。")
    .metadata(Map.of("team", "data"))
    .build());
System.out.println(agent.getId());       // "agent_xxx"
System.out.println(agent.getVersion());  // 1
```

<a id="动态工作流配置示例"></a>

<a id="h-create-dynamic-workflow"></a>

### 动态工作流配置示例

在 `multiagent` 中开启内联脚本与已发布动态工作流复用。`workflows` 与 `reuse_workflows` 可以独立开启；只复用时可以省略 `workflows`。如需限制内联脚本只能调用固定 Agent，先将 `workflows.inline_agents.type` 设为 `disabled`（禁止内联脚本使用 Session 默认 Agent），再在 `predefined_agents` 中填入当前工作空间可用的 Agent `id` 与 `version`；允许使用默认 Agent 时保持 `inline_agents.type=enabled`，`predefined_agents` 可以为空。`reuse_workflows.workflows[].id` 需替换为已绑定的工作流 ID，不能原样运行。以上片段只展示 `workflows` 与 `reuse_workflows` 字段；`agents` 为空表示不配置编队。

<a id="code-block"></a>

```json
{
  "multiagent": {
    "type": "coordinator",
    "agents": [],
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
  }
}
```

<a id="知识检索配置示例"></a>

<a id="h-create-knowledge"></a>

### 知识检索配置示例

在 `builtin_toolkit.configs[]` 中启用 `search_knowledgebases`，并通过 `params.knowledge_application_id` 指定知识检索服务（ID 形如 `aid-...`）：

<a id="code-block-2"></a>

```json
{
  "tools": [
    {
      "type": "builtin_toolkit",
      "configs": [
        {
          "name": "search_knowledgebases",
          "enabled": true,
          "params": {
            "knowledge_application_id": "aid-xxxxxxxx"
          }
        }
      ]
    }
  ]
}
```

-   `search_knowledgebases` 未配置时不启用检索。
-   模型按需调用，并结合多轮对话生成检索问题。
-   使用前需先创建知识检索服务，详见[知识检索](../../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)。
-   更新已有智能体时，保留其他仍在使用的工具配置。使用方式详见 [Agent 工具配置](../../../application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md#h-bt-knowledge)。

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

工具包列表，按类型分组

`type`string

`builtin_toolkit` 或 `mcp_toolkit`

`default_config`object

该工具包下全部内置工具的默认配置，包含 `enabled` 与 `permission_policy`；`configs` 按工具覆盖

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

<a id="code-block-3"></a>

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
  "tools": null,
  "mcp_servers": null,
  "skills": null,
  "multiagent": {
    "type": "coordinator",
    "agents": [
      {"type": "self"},
      {"type": "agent", "id": "agent_researcher", "version": 3}
    ],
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
  "metadata": null,
  "version": 1,
  "created_at": "2026-05-28T16:23:11.456+08:00",
  "updated_at": "2026-05-28T16:30:00.000+08:00",
  "archived_at": null,
  "workspace_id": "ws_xxx",
  "request_id": "req_xxx"
}
```
