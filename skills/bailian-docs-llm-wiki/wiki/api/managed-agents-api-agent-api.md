# managed agents api agent api

Agent（智能体）是百炼托管智能体（Managed Agents）中一份可复用的配置对象，包含模型、系统提示词、工具包、MCP Server、技能与多智能体编队。Agent API 提供创建、获取、列出、更新、归档与版本列举六个接口；每次更新自动递增 `version`，会话创建时锁定当时的版本快照，因此配置变更不会影响进行中的会话。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /agents` | 返回完整 Agent 对象，初始 `version = 1` |
| 获取 | `GET /agents/{agent_id}` | 默认最新版本，可用 `version` 读取历史快照 |
| 列出 | `GET /agents` | 按 `created_at` 倒序，游标分页 |
| 更新 | `POST /agents/{agent_id}` | 全量替换 + 乐观锁 |
| 归档 | `POST /agents/{agent_id}/archive` | 软归档，不改变版本号 |
| 版本列表 | `GET /agents/{agent_id}/versions` | 按版本号倒序，返回版本摘要 |

所有接口均需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。接口分组与语义见 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)。

## 核心配置字段

### model（必填）

对象结构，子字段：

- `id`：模型 ID，如 `qwen3.7-max`
- `enable_thinking`：是否启用思考模式
- `thinking_budget`：思考预算长度
- `max_tokens`：最大生成长度
- `temperature`：随机性控制

> **注意**：原始文档中模型 ID 示例不一致——字段说明与 curl/Java 示例使用 `qwen3.7-max`，而 Python 示例与全部响应示例使用 `qwen3.8-max`。请以控制台实际可用模型列表为准，示例值仅供参考。

### tools（工具包）

按类型分组的数组，每项含 `type`、`default_config`、`configs`，MCP 类还需 `mcp_server_name`：

- `type`：`builtin_toolkit`（**至多一项**）或 `mcp_toolkit`（可多项）
- `default_config`：`enabled` + `permission_policy`。`enabled: true` 时未单独配置的内置工具默认启用；`false` 时仅启用 `configs` 中显式 `enabled: true` 的工具
- `configs[]`：逐工具覆盖，字段 `name`、`enabled`、`permission_policy`、`params`（同级，传工具专属参数）

内置工具：`bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`。

`permission_policy.type`：

- `always_allow`：直接执行
- `always_ask`：调用前暂停等待人工确认

审批策略**仅支持主智能体**，子智能体不支持；MCP 工具的审批配置写在 `tools[].type=mcp_toolkit` 的 `default_config` / `configs` 中，**不在 `mcp_servers[]` 里设置**。

### 知识检索工具

启用 `search_knowledgebases` 时必须提供非空 `params.knowledge_application_id`（知识检索服务 ID，形如 `aid-...`，**不是单个知识库 ID**），缺失或为空时创建返回 400；一个 Agent 最多配置一个该工具。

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

### mcp_servers 与 skills

- `mcp_servers[]`：`type`（`official` / `customer`）+ `name`（控制台 **MCP 管理** 服务卡片查看）
- `skills[]`：`type`（`official` / `customer`）+ `skill_id`（控制台 **技能管理** 详情页）+ `version`，**必须锁定到具体版本号**

### multiagent（多智能体 / 动态工作流）

不传或为空表示单智能体；配置后该 Agent 作为 coordinator 编排编队。

- `type`：当前仅 `coordinator`
- `agents[]`：编队条目，每项 `type`（`agent` 引用其他 Agent / `self` 表示 coordinator 自身，最多一个）、`id`（`type=agent` 必填，≤64 字符）、`version`（可选，≥1，不传取最新）
- `workflows`：`type`（`enabled` / `disabled`，提供该对象时必填）、`inline_agents.type`（缺省 `disabled`）、`predefined_agents`（固定 Agent 版本列表，≤20 项，`id` 不可重复）
- `reuse_workflows`：`type`（缺省 `disabled`）、`workflows[]`（已发布工作流的 `id` + `version`，≤20 项，ID 不可重复）

限制内联脚本只能调用固定 Agent 的做法：`workflows.inline_agents.type = disabled` + 在 `predefined_agents` 中列出可用 Agent 的 `id`/`version`。

> **注意**：[创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) 中 `agents` 描述为「1-20 个」，但同时说明「传空数组表示清空编队」，且动态工作流示例中 `agents` 为 `[]`。实际语义应为：非空编队时条目数 1-20，空数组用于清空。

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

`version` 为大于等于 1 的整数字符串或 `latest`；不传返回最新版本。详见 [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md)。

### 分页列出

查询参数：`limit`（默认 20，最大 100）、`page`（游标，首次不传，后续传上次响应的 `next_page`）、`include_archived`（默认 `false`）。

```python
for agent in client.agents.list(limit=20, include_archived=True):
    print(agent.id, agent.name, agent.model['id'])
```

### 更新（全量替换 + 乐观锁）

请求体必须携带 `version`（当前版本号）与完整配置，**缺省字段视为清空**；`version` 与服务端不一致返回 **409**。成功后 `version` 自动递增，已绑定旧版本的会话不受影响。`multiagent` 同样整体替换，需一并发送要保留的 `agents`、`workflows`、`reuse_workflows`，不要依赖服务端逐字段合并嵌套对象。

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

推荐流程：先 `retrieve` 拿到当前完整配置与 `version`，在其基础上修改后整体回写，避免误清空工具与技能。语义细节见 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)。

### 归档

`POST /agents/{agent_id}/archive`，软归档：对象保留，`archived_at` 填入归档时间，版本号不变；默认不出现在列表中，**不可用于新建会话**，已有会话不受影响。

### 列出历史版本

`GET /agents/{agent_id}/versions`，按版本号倒序，分页参数同列表接口。每项含 `version`、`agent_id`、`created_at` 与 `config` 摘要（`model`、`tools`、`mcpServers`、`skills`、`metadata`、`gmtCreate` 等驼峰字段）。

> **注意**：版本列表返回的是**摘要**，不保证包含 `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置，且 `config` 内使用 `mcpServers`、`gmtCreate` 等驼峰命名，与 Agent 对象的 `mcp_servers`、`created_at` 不一致。需要完整配置请改用 `GET /agents/{agent_id}?version=N`。参见 [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md)。

## 响应对象主要字段

`id`（`agent_<ULID>`）、`type`（固定 `agent`）、`version`、`name`、`description`、`system`、`model`、`tools`、`mcp_servers`、`skills`、`multiagent`、`metadata`、`archived_at`（未归档为 `null`）、`created_at` / `updated_at`（ISO 8601）、`workspace_id`、`request_id`。列表接口额外返回 `data` 与 `next_page`。

> **注意**：创建接口的响应示例中 `tools` / `mcp_servers` / `skills` / `metadata` 为 `null`，而获取、列出、更新、归档的示例中为 `[]` / `{}`。客户端解析时应同时兼容空值与空集合。

## 限制与注意事项

- `builtin_toolkit` 至多一项；`search_knowledgebases` 至多一个且必须配 `knowledge_application_id`。
- 技能必须锁定具体 `version`；编队成员 `version` 可省略（取最新）。
- 编队 1-20 项，`self` 最多一个；`predefined_agents` 与 `reuse_workflows.workflows` 各最多 20 项且 ID 不重复。
- 工具人工审批仅主智能体可用。
- 更新为全量替换，未传字段清空；版本冲突返回 409。
- 归档不可逆用于新会话（文档未提供取消归档接口）。
- `metadata` 为业务自定义键值，不影响模型行为。
- SDK 参数命名与 REST 不一致：Python 用 `model="..."`（字符串）与 `system_prompt`，Java 用 `model("...")` 与 `instructions(...)`，REST 用 `model` 对象与 `system`。跨语言迁移时注意映射。
- 示例中的 `skill_xxx`、`wf_01M7RMD9PRNVEPY2QKW1MA36TE`、`aid-xxxxxxxx` 均为占位值，需替换为真实 ID 后才能运行。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)


