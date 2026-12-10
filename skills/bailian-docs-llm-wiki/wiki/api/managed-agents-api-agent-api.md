# managed agents api agent api

Agent API 用于在百炼托管智能体（Managed Agents）中管理可复用的智能体配置，包括模型、系统提示词、工具包、MCP Server、技能与多智能体协作编排。每个 Agent 以版本号进行快照管理：创建时 `version=1`，每次更新自动递增，会话创建时锁定当时版本，后续更新不影响已运行的会话。本文汇总六个接口的调用方式、关键参数与使用约束。

## 接口总览

所有接口均需先完成 Endpoint 与鉴权配置（Bearer Token 方式使用 `DASHSCOPE_API_KEY`），请求基址为 `$AGENTSTUDIO_URL`。

| 操作 | 方法与路径 | SDK 方法（Python） |
| --- | --- | --- |
| 创建 | `POST /agents` | `client.agents.create(...)` |
| 获取 | `GET /agents/{agent_id}` | `client.agents.retrieve(id, version=...)` |
| 列出 | `GET /agents` | `client.agents.list(limit=..., include_archived=...)` |
| 更新 | `POST /agents/{agent_id}` | `client.agents.update(id, version=..., ...)` |
| 归档 | `POST /agents/{agent_id}/archive` | `client.agents.archive(id)` |
| 列出版本 | `GET /agents/{agent_id}/versions` | `client.agents.list_versions(id, limit=...)` |

接口清单与语义定义见 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)。注意更新与归档均使用 `POST`，而非 `PUT`/`PATCH`/`DELETE`。

## Agent 对象与关键参数

### 标识与版本

- `id`：格式 `agent_<ULID>`；`type` 固定为 `agent`。
- `version`：整数，创建为 1，更新后自动递增；归档不改变版本号。
- `created_at` / `updated_at` / `archived_at`：ISO 8601 时间，未归档时 `archived_at` 为 `null`。
- `workspace_id`、`request_id`：所属工作空间与请求追踪 ID，排查问题时请附带 `request_id`。

### 模型配置 `model`（必填）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 模型 ID，如 `qwen3.7-max` |
| `enable_thinking` | boolean | 是否启用思考模式 |
| `thinking_budget` | integer | 思考预算长度 |
| `max_tokens` | integer | 最大生成长度 |
| `temperature` | number | 随机性控制 |

> **注意**：原始文档中模型 ID 示例不一致——[创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) 的 curl/Java 示例与字段说明使用 `qwen3.7-max`，而 Python 示例及各接口响应示例返回 `qwen3.8-max`。请以控制台实际可用的模型 ID 为准，不要直接复制示例中的模型名。

### 工具包 `tools`

按类型分组，`builtin_toolkit` **至多一项**，`mcp_toolkit` 可多项。每项包含：

- `type`：`builtin_toolkit` / `mcp_toolkit`
- `default_config`：该工具包的默认开关与审批策略，含 `enabled` 与 `permission_policy`
- `configs`：逐工具配置，覆盖 `default_config`；`params` 与 `name`、`enabled`、`permission_policy` 同级，用于传工具专属参数
- `mcp_server_name`：MCP 类工具必填

`default_config.enabled=true` 时，未在 `configs` 中单独配置的内置工具默认启用；为 `false` 时仅启用 `configs` 中显式 `enabled: true` 的工具。

内置工具：`bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`。

审批策略 `permission_policy.type`：

- `always_allow`：直接执行
- `always_ask`：每次调用前暂停等待人工确认

工具审批**仅支持主智能体**，子智能体不支持。MCP 工具的审批策略配置在 `tools[].type=mcp_toolkit` 的 `default_config` / `configs` 中，**不在 `mcp_servers[]` 中设置**。

### 知识检索 `search_knowledgebases`

在 `builtin_toolkit.configs[]` 中启用，并通过 `params.knowledge_application_id` 指定知识检索服务 ID（形如 `aid-...`）：

```json
{
  "tools": [{
    "type": "builtin_toolkit",
    "configs": [{
      "name": "search_knowledgebases",
      "enabled": true,
      "params": {"knowledge_application_id": "aid-xxxxxxxx"}
    }]
  }]
}
```

约束：该值是**知识检索服务 ID，不是单个知识库 ID**；缺少或为空时创建返回 400；一个智能体最多配置一个该工具；未配置则不启用检索，模型按需调用并结合多轮对话生成检索问题。

### MCP Server 与技能

- `mcp_servers[]`：`type` 为 `official` / `customer`，`name` 可在控制台 **MCP 管理**的服务卡片查看（自定义服务在创建时指定）。
- `skills[]`：`type` 为 `official` / `customer`，`skill_id` 在控制台 **技能管理**详情页查看，`version` **必须锁定到具体版本号**。

### 多智能体协作 `multiagent`

不传或为空表示单智能体；配置后该智能体作为 coordinator 编排编队成员。

- `type`：当前仅 `coordinator`
- `agents`：编队条目 1–20 个，传空数组表示清空编队。每项 `type` 为 `agent`（引用其他 Agent，`id` 必填且最长 64 字符，`version` 可选、>=1、不传取最新）或 `self`（coordinator 自身，编队中最多一个，不可传 `id`/`version`）
- `workflows`：内联脚本配置，含 `type`（`enabled`/`disabled`，提供该对象时必填）、`inline_agents.type`（缺省 `disabled`）、`predefined_agents`（固定 Agent 版本列表，最多 20 项，`id` 不可重复）
- `reuse_workflows`：已发布动态工作流复用，含 `type`（缺省 `disabled`）与 `workflows`（最多 20 项，工作流 ID 不可重复，每项含 `id` 与 `version`）

若需限制内联脚本只能调用固定 Agent，将 `workflows.inline_agents.type` 设为 `disabled` 并在 `predefined_agents` 填入可用 Agent 的 `id` 与 `version`；允许使用 Session 默认 Agent 时保持 `enabled`。`workflows` 与 `reuse_workflows` 可独立开启，只复用时可省略 `workflows`。示例中的工作流 ID 需替换为已绑定的真实 ID，不能原样运行。

### 其他

`name`（必填，用于控制台辨识）、`description`、`system`（系统提示词）、`metadata`（业务自定义键值，不影响模型行为）。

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
    "metadata": {"team": "data"}
  }'
```

响应返回完整 Agent 对象，`version` 为 1。

> **注意**：SDK 参数名与 REST 字段不完全一致——Python 用 `model="..."`（字符串）与 `system_prompt`，Java 用 `.model("...")` 与 `.instructions(...)`，而 REST 请求体为 `model: {"id": "..."}` 与 `system`。跨语言迁移代码时需做映射。

### 获取与版本读取

`GET /agents/{agent_id}` 默认返回最新版本；查询参数 `version` 可传大于等于 1 的整数字符串或 `latest`，读取固定版本快照。

```bash
curl "$AGENTSTUDIO_URL/agents/agent_xxx?version=3" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 列出

`GET /agents` 按 `created_at` 倒序分页返回。查询参数：`limit`（默认 20，最大 100）、`page`（游标，首次不传，后续传上次响应的 `next_page`）、`include_archived`（默认 `false`）。响应含 `data`、`next_page`（无更多数据时为 `null` 或不返回）。详见 [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md)。

### 更新（全量替换 + 乐观锁）

`POST /agents/{agent_id}` 采用**全量替换**语义：请求体必须携带 `version`（当前版本号）以及完整的 `name`、`model`、`system`、`tools` 等配置，**缺省字段视为清空**。`version` 与服务端不一致返回 **409 冲突**；成功后 `version` 自动递增，已绑定旧版本的会话不受影响。推荐先 retrieve 再 update：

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

`multiagent` 同样是整体替换：传入时需一并发送要保留的 `agents`、`workflows` 与 `reuse_workflows`，不要依赖服务端逐字段合并嵌套对象。更新工具配置时同理，需保留其他仍在使用的工具项。完整语义见 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)。

### 列出版本

`GET /agents/{agent_id}/versions` 按版本号倒序分页返回，参数为 `limit`（默认 20，最大 100）与 `page`。每项含 `version`、`agent_id`、`created_at` 与 `config` 摘要。

> **注意**：版本列表返回的是**摘要**，不保证包含 `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置；需要完整配置时改用获取 Agent 接口并传 `version`。另外该接口的 `config` 内部使用 camelCase 字段（`mcpServers`、`gmtCreate`、`gmtModified`、`workspaceId`、`userId`、`status`、`source.apiType`），与其他接口的 snake_case Agent 对象结构不同，解析时不要复用同一套 DTO。参见 [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md)。

### 归档

`POST /agents/{agent_id}/archive` 为软归档：智能体保留，`archived_at` 填入归档时间，版本号不变。归档后默认不出现在列表中（除非 `include_archived=true`），**不可用于新建会话**，已有会话不受影响。详见 [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md)。

## 限制与注意事项

- **数量上限**：`builtin_toolkit` 至多 1 项；`search_knowledgebases` 至多 1 个；`multiagent.agents` 1–20 个且 `self` 最多 1 个；`predefined_agents` 与 `reuse_workflows.workflows` 各最多 20 项且 ID 不可重复；分页 `limit` 最大 100。
- **版本锁定**：`skills[].version` 必须为具体版本号；会话创建时锁定 Agent 版本，更新与归档均不影响已存在会话。
- **并发写入**：更新务必携带最新 `version`，否则 409；建议 retrieve → 修改 → update 的重试流程。
- **字段清空风险**：更新为全量替换，遗漏 `tools`、`skills`、`mcp_servers`、`metadata`、`multiagent` 会导致配置被清空。
- **审批范围**：`always_ask` 仅在主智能体生效，子智能体不支持工具审批。
- **常见错误**：`search_knowledgebases` 缺少非空 `knowledge_application_id` → 400；`version` 不匹配 → 409。
- **空值表现不一致**：创建响应示例中 `tools`/`skills`/`metadata` 为 `null`，而列出/获取示例中为 `[]`/`{}`，客户端解析时应同时兼容 null 与空集合。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)


