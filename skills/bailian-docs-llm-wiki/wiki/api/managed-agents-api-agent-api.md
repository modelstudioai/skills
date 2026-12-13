# managed agents api agent api

Agent 是百炼 Managed Agents 中一份可复用的配置集合，包含模型、系统提示词、工具包、MCP Server 引用、技能与多智能体编队。每次更新自动递增 `version`，会话创建时锁定当时的版本快照，因此修改 Agent 不会影响进行中的会话。本文汇总 Agent API 的六个端点、核心参数结构与使用约束。

## 接口一览

所有接口需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /agents` | 返回完整 Agent 对象，初始 `version = 1` |
| 获取 | `GET /agents/{agent_id}` | 默认最新版本，可用 `version` 读取历史快照 |
| 列出 | `GET /agents` | 按 `created_at` 倒序，默认不含归档项 |
| 更新 | `POST /agents/{agent_id}` | 全量替换 + 乐观锁，成功后 `version` 递增 |
| 归档 | `POST /agents/{agent_id}/archive` | 软归档，不改变 `version` |
| 列出版本 | `GET /agents/{agent_id}/versions` | 按版本号倒序返回版本摘要 |

端点定义与字段清单见 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)。

## Agent 对象核心字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | `agent_<ULID>` |
| `type` | string | 固定 `agent` |
| `version` | int | 每次更新自动递增；会话创建时锁定 |
| `name` / `description` | string | 名称与用途说明 |
| `system` | string | 系统提示词 |
| `model` | object | `id`（必填）、`enable_thinking`、`max_tokens`、`temperature`、`thinking_budget` |
| `tools` | array | 工具包分组配置 |
| `mcp_servers` | array | MCP Server 引用（`type`: `official`/`customer`，`name`） |
| `skills` | array | `type`、`skill_id`、`version`（必须锁定具体版本号） |
| `multiagent` | object | 多智能体协作配置 |
| `metadata` | object | 业务自定义键值，不影响模型行为 |
| `archived_at` | string/null | 归档时间，未归档为 `null` |
| `created_at` / `updated_at` | string | ISO 8601 |
| `workspace_id` / `request_id` | string | 工作空间 ID 与请求唯一标识 |

### 工具包配置

`tools[]` 每项包含 `type`、`default_config`、`configs`、`mcp_server_name`：

- `type`：`builtin_toolkit`（**至多一项**）或 `mcp_toolkit`（可多项）。
- `default_config`：`enabled` + `permission_policy`。`enabled: true` 时未单独配置的内置工具默认启用；`false` 时仅启用 `configs` 中显式 `enabled: true` 的工具。
- `configs[]`：逐工具覆盖，字段为 `name`、`enabled`、`permission_policy`、`params`（同级，传工具专属参数）。
- `permission_policy.type`：`always_allow`（直接执行）或 `always_ask`（调用前暂停等待人工确认）。

内置工具：`bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`。

知识检索工具需单独配置：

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

`knowledge_application_id` 是**知识检索服务 ID**（形如 `aid-...`），不是单个知识库 ID；缺失或为空时创建返回 400，且一个 Agent 最多配置一个该工具。完整参数说明见 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md)。

### 多智能体与动态工作流

`multiagent` 不传或为空表示单智能体；配置后该 Agent 作为 coordinator：

- `type`：当前仅 `coordinator`。
- `agents`：编队条目 1–20 个，传空数组表示清空。每项 `type` 为 `agent`（引用其他 Agent，`id` 必填、最长 64 字符，`version` 可选，不传取最新）或 `self`（coordinator 自身，编队中最多一个，不可传 `id`/`version`）。
- `workflows`：内联脚本配置。`type`（`enabled`/`disabled`，提供该对象时必填）、`inline_agents.type`（缺省 `disabled`）、`predefined_agents`（固定 Agent 版本列表，最多 20 项，`id` 不可重复）。
- `reuse_workflows`：复用已发布动态工作流。`type`（缺省 `disabled`）、`workflows[]`（`id` + `version`，最多 20 项，ID 不可重复）。

限制内联脚本只能调用固定 Agent 的做法：`workflows.inline_agents.type = disabled` + 在 `predefined_agents` 中列出可用的 `id`/`version`。两个开关可独立开启，仅复用时可省略 `workflows`。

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

### 获取指定版本

```bash
curl "$AGENTSTUDIO_URL/agents/agent_xxx?version=3" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

`version` 接受大于等于 1 的整数字符串或 `latest`；不传返回最新版本。详见 [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md)。

### 更新（全量替换 + 乐观锁）

请求体必须携带当前 `version` 及完整配置，**缺省字段视为清空**；`version` 与服务端不一致返回 409。推荐先 retrieve 再 update：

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

`multiagent` 同样整体替换，不做嵌套字段合并：需要保留的 `agents`、`workflows`、`reuse_workflows` 必须一并发送。语义细节见 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)。

### 分页列出

```bash
curl "$AGENTSTUDIO_URL/agents?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- `limit`：默认 20，最大 100。
- `page`：游标，首次不传，后续传上次响应的 `next_page`；无更多数据时 `next_page` 为 `null` 或不返回。
- `include_archived`：默认 `false`。

版本列表 `GET /agents/{agent_id}/versions` 使用相同的 `limit`/`page` 分页规则，见 [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md)。

### 归档

```bash
curl -X POST "$AGENTSTUDIO_URL/agents/agent_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

软归档：`archived_at` 填入归档时间，默认不再出现在列表中，不可用于新建会话，已有会话不受影响，`version` 不变。参见 [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md)。

## 限制与注意事项

- `builtin_toolkit` 至多一项；`search_knowledgebases` 每个 Agent 最多一个。
- **工具审批（`always_ask`）仅支持主智能体，不支持子智能体**。
- MCP 工具的审批策略配置在 `tools[].type=mcp_toolkit` 的 `default_config` / `configs` 中，**不在 `mcp_servers[]` 里设置**。
- `skills[].version` 必须锁定具体版本号；`multiagent.agents[].version` 可省略（取最新）。
- 编队 1–20 个条目，`self` 最多一个；`predefined_agents` 与 `reuse_workflows.workflows` 各最多 20 项且 ID 不可重复。
- 更新为全量替换，遗漏 `tools`/`skills`/`metadata` 等字段会直接清空配置；更新知识检索工具时须保留其他仍在使用的工具配置。
- 版本列表返回的是**摘要**，不保证包含 `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置；需要完整配置时用获取 Agent 接口传 `version`。
- 排查问题时附带响应中的 `request_id`。

> **注意**：文档中模型 ID 示例不一致——curl 与 Java 示例使用 `qwen3.7-max`，Python 示例与响应示例使用 `qwen3.8-max`。请以控制台实际可用的模型 ID 为准，示例值仅示意结构。

> **注意**：系统提示词字段在不同接入方式下命名不同：HTTP 请求体为 `system`，Python SDK 为 `system_prompt`，Java SDK 为 `instructions`；`model` 在 HTTP 中为对象 `{"id": "..."}`，在 SDK 示例中可直接传模型 ID 字符串。跨语言迁移代码时需对应调整。

> **注意**：[列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) 的响应字段描述称 `data` 为「Agent 对象数组」，但实际结构为版本记录（`version`、`agent_id`、`created_at`、`config`），且 `config` 内使用驼峰命名（`mcpServers`、`gmtCreate`、`workspaceId`），与其他接口的下划线命名 Agent 对象不同，解析时不要复用同一模型类。

> **注意**：创建接口的响应示例中 `tools`、`mcp_servers`、`skills`、`metadata` 为 `null`，与请求示例中已传入的配置不一致；示例仅用于展示字段结构，实际响应会回显创建时提交的配置。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)


