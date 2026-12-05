# managed agents api agent api

Managed Agents API 中的 Agent 接口用于创建、查询、更新和归档可复用的智能体配置。一个 Agent 包含模型、系统提示词、工具包、MCP Server、技能以及可选的多智能体协作配置；每次更新会生成新版本，会话创建时锁定当时的版本快照。

## 适用场景与核心能力

Agent API 适合需要在服务端管理智能体配置的开发者，例如：

- 创建数据分析、知识问答、任务编排等智能体。
- 为智能体绑定内置工具、MCP 工具、技能。
- 通过版本号追踪配置变更，保证已有会话不受后续更新影响。
- 使用 coordinator 模式组织多个 Agent 或复用已发布动态工作流。

核心行为可参考 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)：Agent 是可复用配置，更新采用版本递增机制，归档是软操作。

## 前提条件

调用前需完成 Endpoint 与鉴权配置。示例中使用：

```bash
$AGENTSTUDIO_URL
Authorization: Bearer $DASHSCOPE_API_KEY
```

具体认证方式以 Managed Agents API 总览为准。

## 接口一览

| 操作 | HTTP 方法与路径 | 说明 |
|---|---|---|
| 创建 Agent | `POST /agents` | 创建智能体，初始 `version=1` |
| 获取 Agent | `GET /agents/{agent_id}` | 默认返回最新版本，可指定历史版本 |
| 列出 Agent | `GET /agents` | 分页列出当前工作空间下的 Agent |
| 更新 Agent | `POST /agents/{agent_id}` | 全量替换配置，成功后版本递增 |
| 归档 Agent | `POST /agents/{agent_id}/archive` | 软归档，不可用于新建会话 |
| 列出 Agent 版本 | `GET /agents/{agent_id}/versions` | 分页查看历史版本摘要 |

## 关键参数

### Agent 基础字段

| 字段 | 类型 | 创建时 | 更新时 | 说明 |
|---|---|---|---|---|
| `name` | string | 必填 | 必填 | 智能体名称 |
| `description` | string | 可选 | 可选 | 用途说明；更新时缺省视为清空 |
| `model` | object | 必填 | 必填 | 模型配置，至少包含 `model.id` |
| `system` | string | 可选 | 可选 | 系统提示词；更新时缺省视为清空 |
| `tools` | array<object> | 可选 | 可选 | 工具包配置；更新时缺省视为清空 |
| `mcp_servers` | array<object> | 可选 | 可选 | MCP Server 引用列表 |
| `skills` | array<object> | 可选 | 可选 | 技能列表，必须锁定具体版本 |
| `multiagent` | object | 可选 | 可选 | 多智能体协作配置 |
| `metadata` | object | 可选 | 可选 | 业务自定义键值，不影响模型行为 |
| `version` | int | 响应返回 | 请求必填 | 更新时作为乐观锁使用 |

### model 配置

`model` 用于指定模型及生成参数：

```json
{
  "id": "qwen3.7-max",
  "enable_thinking": true,
  "max_tokens": 4096,
  "temperature": 0.7,
  "thinking_budget": 1024
}
```

字段说明：

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | 模型 ID，例如 `qwen3.7-max` |
| `enable_thinking` | boolean | 是否启用思考模式 |
| `max_tokens` | integer | 最大生成长度 |
| `temperature` | number | 随机性控制参数 |
| `thinking_budget` | integer | 思考预算长度 |

> **注意**：原始文档中同时出现了 `qwen3.7-max` 与 `qwen3.8-max` 示例，且 Python 示例的 `model` 参数写法与 REST 请求体中的 `model.id` 结构不同。实际接入时应以当前可用模型列表和所用 SDK 的参数定义为准。

### tools 工具包

`tools` 按工具包类型分组：

| 字段 | 说明 |
|---|---|
| `type` | `builtin_toolkit` 或 `mcp_toolkit` |
| `default_config` | 默认工具配置，包含 `enabled`、`permission_policy` |
| `configs` | 单个工具配置，覆盖默认配置 |
| `mcp_server_name` | MCP 工具包需要指定的 MCP Server 名称 |

约束：

- `builtin_toolkit` 至多一项。
- `mcp_toolkit` 可配置多项。
- `configs[].params` 与 `name`、`enabled`、`permission_policy` 同级，用于传入工具专属参数。
- MCP 工具的审批策略配置在 `tools[].type=mcp_toolkit` 的 `default_config` 或 `configs` 中，不在 `mcp_servers[]` 中设置。

权限策略：

| `permission_policy.type` | 行为 |
|---|---|
| `always_allow` | 直接执行 |
| `always_ask` | 每次调用前暂停，等待人工确认 |

工具审批仅支持主智能体，不支持在子智能体中使用。

### 知识检索工具

启用 `search_knowledgebases` 时，需要在 `builtin_toolkit.configs[]` 中配置：

```json
{
  "name": "search_knowledgebases",
  "enabled": true,
  "params": {
    "knowledge_application_id": "aid-xxxxxxxx"
  }
}
```

要求：

- `params.knowledge_application_id` 必须非空。
- 该值是知识检索服务 ID，不是单个知识库 ID。
- 缺少或为空时，创建 Agent 返回 `400`。
- 一个智能体最多配置一个 `search_knowledgebases` 工具。
- 使用前需先创建知识检索服务。

### mcp_servers

`mcp_servers` 用于引用 MCP Server：

```json
[
  {
    "type": "official",
    "name": "example-mcp-server"
  }
]
```

| 字段 | 说明 |
|---|---|
| `type` | `official` 或 `customer` |
| `name` | MCP Server 名称，可在百炼控制台 MCP 管理中查看；自定义服务在创建时指定 |

### skills

`skills` 用于挂载技能：

```json
[
  {
    "type": "customer",
    "skill_id": "skill_xxx",
    "version": "1.0"
  }
]
```

| 字段 | 说明 |
|---|---|
| `type` | `official` 或 `customer` |
| `skill_id` | 技能 ID，可在技能详情页查看 |
| `version` | 必须锁定到具体版本号 |

### multiagent 多智能体协作

不传或为空表示单智能体。配置后，该 Agent 作为 coordinator 编排成员。

核心字段：

| 字段 | 说明 |
|---|---|
| `type` | 当前仅支持 `coordinator` |
| `agents` | 编队条目，1–20 个；传空数组表示清空编队 |
| `workflows` | 内联脚本配置 |
| `reuse_workflows` | 已发布动态工作流复用配置 |

`agents[]` 支持：

| 字段 | 说明 |
|---|---|
| `type` | `agent` 表示引用另一个 Agent；`self` 表示 coordinator 自身 |
| `id` | `type=agent` 时必填，最长 64 字符；`type=self` 时不可传 |
| `version` | `type=agent` 时可选，需大于等于 1；不传取最新；`type=self` 时不可传 |

限制：

- 编队中最多一个 `self`。
- `workflows.predefined_agents` 最多 20 项，同一列表中 `id` 不能重复。
- `reuse_workflows.workflows` 最多 20 项，同一工作流 ID 不能重复。
- `reuse_workflows.workflows[].id` 必须是已绑定的真实工作流 ID，不能直接使用示例占位值。

## 使用方式

### 创建 Agent

创建接口详见 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md)。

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
        "default_config": {
          "enabled": true,
          "permission_policy": {"type": "always_allow"}
        },
        "configs": [
          {
            "name": "bash",
            "enabled": true,
            "permission_policy": {"type": "always_ask"}
          },
          {"name": "read", "enabled": true},
          {"name": "write", "enabled": true}
        ]
      }
    ],
    "mcp_servers": [],
    "skills": [
      {"type": "customer", "skill_id": "skill_xxx", "version": "1.0"}
    ],
    "metadata": {"team": "data"}
  }'
```

创建成功后返回完整 Agent 对象，初始版本为 `1`。

### 获取 Agent

默认获取最新版本：

```bash
curl "$AGENTSTUDIO_URL/agents/agent_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

获取指定历史版本：

```bash
curl "$AGENTSTUDIO_URL/agents/agent_xxx?version=3" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

`version` 查询参数可为大于等于 1 的整数字符串，也可为 `latest`。不传时返回最新版本。

### 列出 Agent

```bash
curl "$AGENTSTUDIO_URL/agents?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

查询参数：

| 参数 | 默认值 | 说明 |
|---|---|---|
| `limit` | `20` | 单页条数，最大 `100` |
| `page` | 无 | 分页游标，首次不传，后续传上一次响应的 `next_page` |
| `include_archived` | `false` | 是否包含已归档 Agent |

列表按 `created_at` 倒序返回。

### 更新 Agent

更新接口采用全量替换语义，详见 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)。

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
    "metadata": {"team": "data"}
  }'
```

更新规则：

- 请求体必须带当前 `version`。
- 若 `version` 与服务端不一致，返回 `409`。
- 成功后 `version` 自动递增。
- 未传的可选字段视为清空。
- `multiagent` 也是整体替换，不会逐字段合并嵌套对象。
- 已绑定旧版本的会话不受影响。

### 归档 Agent

```bash
curl -X POST "$AGENTSTUDIO_URL/agents/agent_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

归档后：

- `archived_at` 被填入归档时间。
- 默认不出现在列表中，除非 `include_archived=true`。
- 不可用于新建会话。
- 已有会话不受影响。
- 归档不改变 `version`。

### 列出 Agent 版本

```bash
curl "$AGENTSTUDIO_URL/agents/agent_xxx/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

版本列表按版本号倒序返回，支持 `limit` 和 `page` 分页参数。

需要注意，版本列表返回的是版本摘要，不保证包含完整的 `multiagent.workflows` 与 `multiagent.reuse_workflows` 配置。如需读取某个版本的完整配置，应调用获取 Agent 接口并传入 `version` 参数。相关说明见 [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md)。

## 响应对象要点

常见 Agent 响应字段包括：

| 字段 | 说明 |
|---|---|
| `id` | Agent ID，格式为 `agent_<ULID>` |
| `type` | 固定为 `agent` |
| `version` | 当前版本号 |
| `name` | 智能体名称 |
| `description` | 用途说明 |
| `system` | 系统提示词 |
| `model` | 模型配置 |
| `tools` | 工具包配置 |
| `mcp_servers` | MCP Server 引用 |
| `skills` | 技能配置 |
| `multiagent` | 多智能体协作配置 |
| `metadata` | 业务自定义元数据 |
| `archived_at` | 归档时间，未归档时为 `null` |
| `created_at` | 创建时间，ISO 8601 |
| `updated_at` | 最近更新时间，ISO 8601 |
| `workspace_id` | 所属工作空间 ID |
| `request_id` | 请求唯一标识，排查问题时建议保留 |

> **注意**：不同原始响应示例中，空配置有时表现为 `null`，有时表现为 `[]` 或 `{}`；版本列表中还出现了 `mcpServers`、`gmtCreate`、`workspaceId` 等摘要字段命名。开发时不要假设所有接口返回的空值和字段命名完全一致，应按具体接口响应解析。

## 限制与注意事项

- 更新是全量替换，不是 PATCH。需要保留的工具、技能、MCP、metadata、multiagent 子字段都要一并发送。
- 更新时必须携带当前 `version`，否则无法正确执行乐观锁校验；版本冲突返回 `409`。
- 会话创建时锁定 Agent 版本，后续更新不会改变已有会话使用的配置。
- 归档是软归档，不会删除历史配置，也不会影响已有会话。
- `builtin_toolkit` 至多一个，`mcp_toolkit` 可多个。
- `search_knowledgebases` 必须配置非空 `knowledge_application_id`，且一个 Agent 最多配置一个该工具。
- 工具审批只支持主智能体，不支持子智能体。
- 技能必须指定具体 `version`。
- 多智能体编队数量为 1–20 个；动态工作流预定义 Agent 和复用工作流列表均最多 20 项。
- 版本列表是摘要视图，读取完整历史配置应使用 `GET /agents/{agent_id}?version=N`。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)


