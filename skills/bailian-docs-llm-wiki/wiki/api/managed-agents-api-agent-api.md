# managed agents api agent api

Agent API 用于管理百炼平台中的托管智能体（Managed Agent）。一个 Agent 是一份可复用的配置快照，包含模型、系统提示词、工具包、技能与多智能体协作设置；每次更新自动递增版本号，会话创建时锁定当时的版本，后续更新不影响已运行的会话。本文汇总六个接口的调用方式、关键参数与注意事项。

## 接口总览

| 操作 | 方法与路径 | SDK 方法（Python） |
| --- | --- | --- |
| 创建 | `POST /agents` | `client.agents.create(...)` |
| 获取 | `GET /agents/{agent_id}` | `client.agents.retrieve(id, version=...)` |
| 列出 | `GET /agents` | `client.agents.list(...)` |
| 更新 | `POST /agents/{agent_id}` | `client.agents.update(id, version=..., ...)` |
| 归档 | `POST /agents/{agent_id}/archive` | `client.agents.archive(id)` |
| 列出版本 | `GET /agents/{agent_id}/versions` | `client.agents.list_versions(id, ...)` |

完整索引见 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)。所有接口均需先完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`），详见各文档「前提」章节引用的 API 总览与认证。

## Agent 对象与关键参数

### 基础字段

- `id`：格式 `agent_<ULID>`；`type` 固定为 `agent`。
- `version`：整数，创建时为 1，每次更新自动递增。
- `name`（必填）、`description`、`system`（系统提示词）、`metadata`（业务自定义键值，不影响模型行为）。
- `created_at` / `updated_at` / `archived_at`：ISO 8601 时间；未归档时 `archived_at` 为 `null`。
- `workspace_id`、`request_id`（排查问题时附带）。

### model

```json
{"id": "qwen3.7-max", "enable_thinking": true, "max_tokens": 4096,
 "temperature": 0.7, "thinking_budget": 2048}
```

仅 `id` 必填，其余可选：`enable_thinking`（思考模式开关）、`max_tokens`（最大生成长度）、`temperature`（随机性）、`thinking_budget`（思考预算长度）。

> **注意**：原始文档中模型 ID 示例不一致——请求示例与字段说明使用 `qwen3.7-max`，而 Python 示例与全部响应示例使用 `qwen3.8-max`。请以控制台实际可用的模型 ID 为准，不要直接照抄示例值。

### tools（工具包）

按类型分组，`builtin_toolkit` **至多一项**，`mcp_toolkit` 可多项：

- `default_config`：该工具包的默认开关与审批策略。`enabled: true` 时未单独配置的内置工具默认启用；`false` 时仅启用 `configs` 中显式 `enabled: true` 的工具。
- `configs[]`：逐工具覆盖 `default_config`，字段含 `name`、`enabled`、`permission_policy`、`params`（同级，传工具专属参数）。
- `mcp_server_name`：MCP 类工具包必填。

内置工具：`bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`。

`permission_policy.type`：
- `always_allow`：直接执行；
- `always_ask`：每次调用前暂停等待人工确认。

知识检索工具需单独配置，详见 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md)：

```json
{"tools": [{"type": "builtin_toolkit", "configs": [
  {"name": "search_knowledgebases", "enabled": true,
   "params": {"knowledge_application_id": "aid-xxxxxxxx"}}]}]}
```

- `knowledge_application_id` 必须非空，且是**知识检索服务 ID**（形如 `aid-...`），不是单个知识库 ID；缺失或为空返回 400。
- 一个智能体最多配置一个 `search_knowledgebases`；未配置则不启用检索，模型按需调用并结合多轮对话生成检索问题。

### mcp_servers 与 skills

- `mcp_servers[]`：`type`（`official` / `customer`）+ `name`（在控制台 **MCP 管理** 的服务卡片查看，自定义服务在创建时指定）。
- `skills[]`：`type`（`official` / `customer`）+ `skill_id`（控制台 **技能管理** 详情页查看）+ `version`，**必须锁定到具体版本号**。

### multiagent（多智能体协作）

不传或为空表示单智能体；配置后该 Agent 作为 coordinator 编排编队成员。

- `type`：当前仅 `coordinator`。
- `agents[]`：编队条目 1–20 个，传空数组表示清空编队。每项 `type` 为 `agent`（引用其他 Agent，`id` 必填、最长 64 字符，`version` 可选且 ≥1，不传取最新）或 `self`（coordinator 自身，编队中最多一个，不可传 `id` / `version`）。
- `workflows`：内联脚本配置。`type`（`enabled` / `disabled`，提供该对象时必填）、`inline_agents.type`（缺省 `disabled`）、`predefined_agents`（固定 Agent 版本列表，最多 20 项，`id` 不可重复）。
- `reuse_workflows`：已发布动态工作流复用。`type`（缺省 `disabled`）、`workflows[]`（`id` + `version`，最多 20 项，同一工作流 ID 不可重复）。

限制内联脚本只能调用固定 Agent 的写法：`workflows.inline_agents.type = disabled`（禁用 Session 默认 Agent）+ 在 `predefined_agents` 填入可用 Agent 的 `id` 与 `version`；允许默认 Agent 时保持 `enabled`，`predefined_agents` 可为空。`workflows` 与 `reuse_workflows` 可独立开启，只复用时可省略 `workflows`。

## 使用方式

### 创建

`POST /agents`，请求体含 `name`、`model` 必填，其余可选；响应返回完整 Agent 对象，`version` 为 1。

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
    "multiagent": {"type": "coordinator",
      "agents": [{"type": "self"}, {"type": "agent", "id": "agent_researcher", "version": 3}]}
  }'
```

> **注意**：SDK 与 HTTP 字段名不同。Python 用 `model="..."`（字符串）、`system_prompt=`；Java 用 `.model("...")`、`.instructions(...)`；HTTP 请求体则是 `model: {"id": ...}` 与 `system`。跨语言迁移代码时需对应转换。

### 获取与版本读取

[获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md)：`GET /agents/{agent_id}`，查询参数 `version` 接受 ≥1 的整数字符串或 `latest`；不传返回最新版本，传正整数字符串读取固定版本快照。

```python
agent = client.agents.retrieve("agent_xxx")            # 最新
agent = client.agents.retrieve("agent_xxx", version=3) # 历史快照
```

### 列出与分页

`GET /agents`，按 `created_at` 倒序。查询参数：`limit`（默认 20，最大 100）、`page`（游标，首次不传，后续传上次响应的 `next_page`）、`include_archived`（默认 `false`）。响应为 `{data: [...], next_page, request_id}`，无更多数据时 `next_page` 为 `null` 或不返回。

### 更新（全量替换 + 乐观锁）

[更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) 采用**全量替换**语义：

- 请求体必须包含 `version`（当前版本号）、`name`、`model`；
- **未传的字段视为清空**，包括 `description`、`system`、`tools`、`mcp_servers`、`skills`、`multiagent`、`metadata`；
- `version` 与服务端不一致返回 **409 冲突**；成功后 `version` 自动递增，已绑定旧版本的会话不受影响。

推荐先 retrieve 再 update：

```python
current = client.agents.retrieve("agent_xxx")
agent = client.agents.update("agent_xxx", version=current.version,
    name="data-analyst", model="qwen3.8-max",
    system_prompt="你是资深数据分析师，输出结论时附带置信度。",
    tools=[], mcp_servers=[], skills=[], metadata={"team": "data"})
```

`multiagent` 同样整体替换：需要保留的 `agents`、`workflows`、`reuse_workflows` 必须一并发送，服务端不会逐字段合并嵌套对象。更新工具配置时也要保留其他仍在使用的工具项。

### 归档

`POST /agents/{agent_id}/archive`，无请求体。软归档语义：

- 响应返回完整 Agent 对象，`archived_at` 填入归档时间（一定非空）；
- 归档**不改变** `version`；
- 默认不出现在列表中（除非 `include_archived=true`），不可用于新建会话，已有会话不受影响。

### 列出版本

`GET /agents/{agent_id}/versions`，按版本号倒序，分页参数同列表接口（`limit` 默认 20 / 最大 100，`page` 游标）。

响应 `data[]` 每项为 `{version, agent_id, created_at, config}`，其中 `config` 是**版本摘要**，字段命名与主 Agent 对象不同（如 `mcpServers`、`gmtCreate`、`gmtModified`、`userId`、`workspaceId`、`status`、`source.apiType`）。

> **注意**：[列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) 返回的摘要**不保证包含** `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置。需要完整配置时，改用获取 Agent 接口并传入 `version` 参数读取固定版本。

## 限制与注意事项速查

- `builtin_toolkit` 至多 1 项；`search_knowledgebases` 至多 1 个且必须带非空 `params.knowledge_application_id`（否则 400）。
- 工具审批（`always_ask`）**仅支持主智能体**，不支持子智能体。
- MCP 工具的审批策略配置在 `tools[].type=mcp_toolkit` 的 `default_config` / `configs` 中，**不在** `mcp_servers[]` 里设置。
- `skills[].version` 必须锁定具体版本号；`multiagent.agents[].version` 可省略（取最新）。
- 编队 1–20 个成员，`self` 最多 1 个；`predefined_agents` 与 `reuse_workflows.workflows` 各最多 20 项且 ID 不可重复。
- 更新为全量替换，漏传即清空；并发更新用 `version` 乐观锁，冲突返回 409。
- 会话创建时锁定 Agent 版本，更新与归档均不影响已有会话；归档后不可用于新建会话。
- 示例中的 `wf_01M7RMD9PRNVEPY2QKW1MA36TE`、`skill_xxx`、`aid-xxxxxxxx` 等均为占位值，需替换为真实 ID 后才能运行。

## 来源文档

- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)


