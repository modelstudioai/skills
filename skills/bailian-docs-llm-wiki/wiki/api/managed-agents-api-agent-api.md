# managed agents api agent api

Agent（智能体）是百炼托管智能体（Managed Agents）中一份可复用的配置集合，包含模型、系统提示词、工具包、MCP Server、技能与多智能体编队。Agent API 提供创建、查询、列表、更新、归档与版本历史六个接口，所有写操作都会自动递增 `version`，会话（Session）创建时锁定当时的版本快照，后续更新不影响进行中的会话。

## 接口一览

所有接口均需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /agents` | 返回完整 Agent 对象，初始 `version=1` |
| 获取 | `GET /agents/{agent_id}` | 默认最新版本，可用 `version` 读历史快照 |
| 列出 | `GET /agents` | 按 `created_at` 倒序，默认不含归档项 |
| 更新 | `POST /agents/{agent_id}` | 全量替换 + 乐观锁 |
| 归档 | `POST /agents/{agent_id}/archive` | 软归档，不改变 `version` |
| 版本列表 | `GET /agents/{agent_id}/versions` | 按版本号倒序，返回版本摘要 |

接口定义与字段全集见 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) 及其子文档。

## 核心配置字段

### model（必填）

```json
{"id": "qwen3.7-max", "enable_thinking": true, "max_tokens": 4096,
 "temperature": 0.7, "thinking_budget": 2048}
```

仅 `id` 必填，其余为可选的生成参数。

> **注意**：原始文档中模型 ID 示例不统一——请求示例与字段说明使用 `qwen3.7-max`，而 Python 示例与全部响应示例使用 `qwen3.8-max`。请以控制台实际可用的模型 ID 为准，不要直接照抄示例值。

### tools（工具包）

按类型分组，`builtin_toolkit` **至多一项**，`mcp_toolkit` 可多项。每项结构：

- `type`：`builtin_toolkit` / `mcp_toolkit`
- `default_config`：`{enabled, permission_policy}`，作用于该包下全部工具
- `configs[]`：逐工具覆盖，字段 `name`、`enabled`、`permission_policy`、`params`（与前三者同级）
- `mcp_server_name`：MCP 类必填

`default_config.enabled=true` 时未单独配置的工具默认启用；为 `false` 时仅启用 `configs` 中显式 `enabled: true` 的工具。

内置工具：`bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`。

审批策略 `permission_policy.type`：

- `always_allow`：直接执行
- `always_ask`：调用前暂停等待人工确认

> **注意**：工具审批仅支持主智能体，子智能体不支持。MCP 工具的审批策略必须写在 `tools[].type=mcp_toolkit` 的 `default_config` / `configs` 中，**不能**配置在 `mcp_servers[]` 里。

### 知识检索 search_knowledgebases

```json
{"tools": [{"type": "builtin_toolkit", "configs": [
  {"name": "search_knowledgebases", "enabled": true,
   "params": {"knowledge_application_id": "aid-xxxxxxxx"}}]}]}
```

- `params.knowledge_application_id` 必须非空，值为**知识检索服务 ID**（`aid-...`），不是单个知识库 ID；缺失或为空时创建返回 **400**。
- 一个 Agent 最多配置一个该工具；未配置即不启用检索，模型按需调用并结合多轮对话生成检索问题。
- 更新时需一并保留其他仍在使用的工具配置（全量替换语义）。

完整请求体与示例见 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md)。

### mcp_servers 与 skills

- `mcp_servers[]`：`type`（`official` / `customer`）+ `name`（控制台 **MCP 管理** 服务卡片查看，自定义服务在创建时指定）。
- `skills[]`：`type`（`official` / `customer`）+ `skill_id`（控制台 **技能管理** 详情页）+ `version`，**必须锁定到具体版本号**。

### multiagent（多智能体与动态工作流）

不传或为空表示单智能体；配置后该 Agent 作为 coordinator 编排编队。

- `type`：当前仅 `coordinator`
- `agents[]`：编队条目 1–20 个。`type=agent` 时 `id` 必填（≤64 字符）、`version` 可选（≥1，不传取最新）；`type=self` 表示 coordinator 自身，编队中最多一个，且不可传 `id` / `version`。传空数组表示清空编队。
- `workflows`：`type`（`enabled` / `disabled`，提供该对象时必填）、`inline_agents.type`（缺省 `disabled`）、`predefined_agents`（固定 Agent 版本列表，≤20 项，`id` 不可重复）
- `reuse_workflows`：`type`（缺省 `disabled`）、`workflows[]`（已发布工作流的 `id` + `version`，≤20 项，ID 不可重复）

限制内联脚本只能调用固定 Agent 的写法：`workflows.inline_agents.type=disabled` + 在 `predefined_agents` 中列出可用 Agent 的 `id`/`version`；允许使用 Session 默认 Agent 时保持 `inline_agents.type=enabled`。`workflows` 与 `reuse_workflows` 可独立开启，仅复用时可省略 `workflows`。

### metadata

业务自定义键值，不影响模型行为。

## 使用方式

### 创建

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-analyst",
    "model": {"id": "qwen3.7-max"},
    "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
    "tools": [{
      "type": "builtin_toolkit",
      "default_config": {"enabled": false, "permission_policy": {"type": "always_allow"}},
      "configs": [
        {"name": "bash", "enabled": true, "permission_policy": {"type": "always_ask"}},
        {"name": "read", "enabled": true},
        {"name": "write", "enabled": true}
      ]
    }],
    "skills": [{"type": "customer", "skill_id": "skill_xxx", "version": "1.0"}],
    "multiagent": {"type": "coordinator", "agents": [
      {"type": "self"}, {"type": "agent", "id": "agent_researcher", "version": 3}]}
  }'
```

### 更新（全量替换 + 乐观锁）

请求体必须携带当前 `version` 与**完整配置**，缺省字段视为清空；`version` 与服务端不一致返回 **409**。成功后 `version` 自动递增，已绑定旧版本的会话不受影响。嵌套对象（尤其 `multiagent`）不做逐字段合并，需保留的 `agents`、`workflows`、`reuse_workflows` 必须一并发送。

```python
current = client.agents.retrieve("agent_xxx")
agent = client.agents.update(
    "agent_xxx",
    version=current.version,
    name="data-analyst",
    model="qwen3.8-max",
    system_prompt="你是资深数据分析师，输出结论时附带置信度。",
    tools=[], mcp_servers=[], skills=[],
    metadata={"team": "data"},
)
```

推荐流程：`retrieve` 取回当前配置 → 修改需要变更的字段 → 携带 `version` 全量提交。详见 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)。

> **注意**：SDK 与 HTTP 的参数形态不一致。HTTP 中 `model` 是对象、系统提示词字段名为 `system`；Python SDK 的 `model` 直接传字符串、提示词参数名为 `system_prompt`，Java SDK 则为 `.model(String)` 与 `.instructions(...)`。跨语言迁移代码时不要直接套用字段名。

### 查询与分页

```bash
# 最新版本 / 指定版本
curl "$AGENTSTUDIO_URL/agents/agent_xxx" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl "$AGENTSTUDIO_URL/agents/agent_xxx?version=3" -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 列表（含归档）
curl "$AGENTSTUDIO_URL/agents?limit=20&include_archived=true" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- 获取：`version` 为大于等于 1 的整数字符串或 `latest`，不传即最新版本。
- 列表 / 版本列表：`limit` 默认 20、最大 100；`page` 为游标，首次不传，后续传上次响应的 `next_page`；无更多数据时 `next_page` 为 `null` 或不返回。
- 列表额外支持 `include_archived`（默认 `false`）。

### 归档

```bash
curl -X POST "$AGENTSTUDIO_URL/agents/agent_xxx/archive" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

软归档：对象保留，`archived_at` 填入归档时间，`version` 不变；默认不出现在列表中，**不可用于新建会话**，已有会话不受影响。参见 [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md)。

### 版本历史

`GET /agents/{agent_id}/versions` 返回 `data[]`，每项含 `version`、`agent_id`、`created_at` 与 `config` 快照。会话创建时锁定当时 `version`，会话详情中也嵌入该版本的完整快照。

> **注意**：版本列表返回的是**摘要**，`config` 内使用 camelCase 字段（`mcpServers`、`gmtCreate`、`gmtModified`、`workspaceId` 等），与其他接口的 snake_case Agent 对象结构不同，且**不保证包含** `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置。需要完整配置时改用 `GET /agents/{agent_id}?version=N`。详见 [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md)。

## 响应对象要点

Agent 对象主要字段：`id`（`agent_<ULID>`）、`type`（固定 `agent`）、`version`、`name`、`description`、`system`、`model`、`tools`、`mcp_servers`、`skills`、`multiagent`、`metadata`、`archived_at`、`created_at`、`updated_at`、`workspace_id`、`request_id`。时间均为 ISO 8601；排查问题时请附带 `request_id`。

> **注意**：文档中的响应示例存在不一致，仅供参考，不要作为契约断言：创建接口示例把 `tools`/`mcp_servers`/`skills`/`metadata` 写成 `null`，获取接口同样场景写成 `[]`/`{}`；更新接口示例请求体带了 `multiagent`，响应却为 `null`。客户端应同时兼容 `null` 与空集合。

## 限制与注意事项速查

- `builtin_toolkit` 至多 1 项；`search_knowledgebases` 至多 1 个且必须配 `knowledge_application_id`（否则 400）。
- 技能必须锁定具体 `version`；编队成员 `version` 可省略（取最新）。
- 编队 1–20 项，`self` 最多 1 个；`predefined_agents` 与 `reuse_workflows.workflows` 各 ≤20 项且 ID 不可重复。
- 更新为全量替换，漏传即清空；`version` 不匹配返回 409。
- 工具审批（`always_ask`）仅主智能体可用；MCP 审批策略不写在 `mcp_servers[]`。
- 归档后不可新建会话；列表默认过滤归档项。
- 分页 `limit` 上限 100，游标式翻页，不要自行拼接页码。
- 示例中的 `wf_...`、`skill_xxx`、`aid-xxxxxxxx`、`agent_researcher` 均为占位值，需替换为工作空间内真实 ID 后才能运行。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)


