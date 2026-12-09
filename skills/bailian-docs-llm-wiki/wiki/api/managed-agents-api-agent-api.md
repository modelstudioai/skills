# managed agents api agent api

Agent API 用于管理百炼平台中的智能体（Agent）配置，包括创建、查询、更新、归档及版本历史。每个 Agent 是一份可复用的配置快照（模型、系统提示词、工具包、技能），通过整数版本号跟踪变更历史，会话创建时锁定当时版本，后续更新不影响已有会话。

## 核心概念与版本机制

智能体使用 `version` 整数字段实现乐观锁与版本追踪：

- **创建**时初始 `version` 为 1。
- **更新**采用全量替换语义，请求体必须携带当前 `version`；若与服务端不一致返回 **409 冲突**，成功后自动 +1。缺省字段视为清空。
- **会话绑定**：会话创建时锁定当时的 `version`，已有会话不受后续更新影响。
- **归档**为软操作，填入 `archived_at` 时间戳；归档后不可新建会话，但不改变版本号，已有会话继续运行。

详见 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) 中的版本机制说明。

## API 端点一览

| 操作 | 方法与路径 | 说明 |
|------|-----------|------|
| 创建 | `POST /agents` | 初始 version=1 |
| 获取 | `GET /agents/{agent_id}` | 默认最新；`?version=N` 读历史 |
| 列出 | `GET /agents` | 分页，按 created_at 倒序 |
| 更新 | `POST /agents/{agent_id}` | 全量替换，需带 version 乐观锁 |
| 归档 | `POST /agents/{agent_id}/archive` | 软归档 |
| 列出版本 | `GET /agents/{agent_id}/versions` | 按版本号倒序分页 |

## 关键参数

### 模型配置 (`model`)

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string（必填） | 模型 ID，如 `qwen3.7-max` |
| `enable_thinking` | boolean | 是否启用思考模式 |
| `max_tokens` | integer | 最大生成长度 |
| `temperature` | number | 温度参数 |
| `thinking_budget` | integer | 思考预算长度 |

> **注意**：原始文档中请求示例使用 `qwen3.7-max`，而响应示例返回 `qwen3.8-max`，两者不一致。实际使用时请以控制台可用模型列表为准，确认正确的模型 ID。

### 工具包 (`tools`)

工具按类型分组，`builtin_toolkit` 至多一项，`mcp_toolkit` 可多项。

- **`default_config`**：包含 `enabled`（布尔）和 `permission_policy`（审批策略）。`enabled: true` 时未单独配置的内置工具默认启用；`false` 时仅启用 `configs` 中显式开启的工具。
- **`configs`**：逐工具覆盖配置，支持 `params` 传入工具专属参数。
- **审批策略**：`always_allow`（直接执行）或 `always_ask`（暂停等待人工确认）。工具审批仅支持主智能体，不支持子智能体。

内置工具包括：`bash`、`write`、`read`、`edit`、`glob`、`grep`、`web_search`、`web_fetch`、`todo_write`、`mark_artifacts`、`search_knowledgebases`。

启用 `search_knowledgebases` 时必须提供 `params.knowledge_application_id`（知识检索服务 ID，非单个知识库 ID），缺少则返回 400。详见 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) 中的知识检索配置示例。

### MCP Server 引用 (`mcp_servers`)

每项含 `type`（`official` / `customer`）和 `name`。MCP 工具的审批策略在 `tools[].type=mcp_toolkit` 的 `default_config` / `configs` 中设置，不在 `mcp_servers[]` 中。

### 技能 (`skills`)

每项含 `type`（`official` / `customer`）、`skill_id` 和 `version`（必须锁定到具体版本号）。

### 多智能体协作 (`multiagent`)

不传或为空表示单智能体。配置后该智能体作为 coordinator 编排编队成员：

- `type`：当前仅 `coordinator`
- `agents`：编队条目 1–20 个，每项 `type` 为 `agent`（引用另一 Agent）或 `self`（coordinator 自身，最多一个）
- `workflows`：内联脚本配置，含 `inline_agents`（是否允许使用 Session 默认 Agent）和 `predefined_agents`（固定 Agent 版本列表，最多 20 项）
- `reuse_workflows`：已发布动态工作流复用，最多 20 项

### 其他字段

- `name`（string，必填）：智能体名称
- `description`（string，可选）：用途说明
- `system`（string，可选）：系统提示词
- `metadata`（object，可选）：业务自定义键值，不影响模型行为

## 使用方式

### 认证

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 头，Endpoint 通过环境变量 `$AGENTSTUDIO_URL` 配置。

### 创建示例（curl）

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-analyst",
    "model": {"id": "qwen3.7-max"},
    "system": "你是数据分析专家。",
    "tools": [{
      "type": "builtin_toolkit",
      "default_config": {"enabled": false, "permission_policy": {"type": "always_allow"}},
      "configs": [
        {"name": "bash", "enabled": true, "permission_policy": {"type": "always_ask"}},
        {"name": "read", "enabled": true}
      ]
    }]
  }'
```

### 更新示例（Python）

更新前务必先获取当前版本号，全量提交配置：

```python
current = client.agents.retrieve("agent_xxx")
agent = client.agents.update(
    "agent_xxx",
    version=current.version,
    name="data-analyst",
    model="qwen3.8-max",
    system_prompt="你是资深数据分析师。",
    tools=[],
    mcp_servers=[],
    skills=[],
    metadata={"team": "data"},
)
```

详见 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) 中的完整请求体说明。

### 分页查询

列出 Agent 和列出版本均使用游标分页：`limit`（默认 20，最大 100）+ `page`（传上次响应的 `next_page`）。列出 Agent 支持 `include_archived=true` 包含已归档项。

### 获取历史版本

```bash
curl "$AGENTSTUDIO_URL/agents/agent_xxx?version=3" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

`version` 参数接受正整数字符串或 `latest`。

## 限制与注意事项

1. **全量替换风险**：更新接口缺省字段视为清空，包括 `tools`、`skills`、`multiagent` 等嵌套对象。务必先 GET 当前配置再合并修改后提交，不要依赖服务端逐字段合并。
2. **乐观锁冲突**：并发更新同一 Agent 时，后提交的请求因 `version` 不匹配返回 409，需重新获取最新版本后重试。
3. **版本摘要不完整**：[列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) 返回的是摘要对象，不保证包含 `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置。需要完整配置时应调用获取 Agent 接口并指定 `version` 参数。
4. **归档不可逆用于新会话**：归档后的 Agent 不可用于新建会话，但已有会话不受影响，且归档不改变版本号。
5. **编队上限**：`multiagent.agents` 最多 20 个条目；`predefined_agents` 和 `reuse_workflows.workflows` 各最多 20 项，同一列表中 ID 不可重复。
6. **知识检索工具唯一性**：一个智能体最多配置一个 `search_knowledgebases` 工具。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)


