# managed agents api agent api

Agent API 用于管理百炼平台上的智能体配置（模型、系统提示词、工具包、技能与多智能体编队）。每个智能体是一份可复用的版本化配置，会话创建时锁定当时版本，后续更新不影响已有会话。本文汇总 Agent 的 CRUD、归档与版本查询接口，以及关键参数和使用约束。

## 核心概念：版本机制

智能体通过整数 `version` 字段跟踪配置历史，行为如下（详见 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)）：

- **全量替换**：更新接口成功后 `version` 自动 +1；请求体必须携带当前 `version` 作为乐观锁，不一致返回 `409`。
- **会话锁定**：会话创建时锁定当时的 `version`，已有会话不受后续更新影响。
- **软归档**：归档只填入 `archived_at`，不删除数据；归档后不可用于新建会话，已有会话不受影响。
- **历史查询**：`GET /agents/{agent_id}?version=N` 读取固定版本快照。

## 接口一览

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /agents` | 初始 `version` 为 1 |
| 获取 | `GET /agents/{agent_id}` | 默认最新版本，`?version=N` 或 `latest` 指定版本 |
| 列出 | `GET /agents` | 按 `created_at` 倒序分页，默认不含已归档 |
| 更新 | `POST /agents/{agent_id}` | 全量替换，需带 `version` 乐观锁 |
| 归档 | `POST /agents/{agent_id}/archive` | 软归档，不改变版本号 |
| 列出版本 | `GET /agents/{agent_id}/versions` | 按版本号倒序分页返回历史摘要 |

所有接口需先完成 Endpoint 与鉴权配置（Bearer Token，使用 `DASHSCOPE_API_KEY`），请求基址为 `$AGENTSTUDIO_URL`。

## 关键参数

### 模型配置（`model`，必填）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 模型 ID，如 `qwen3.7-max` |
| `enable_thinking` | boolean | 是否启用思考模式 |
| `thinking_budget` | integer | 思考预算长度 |
| `max_tokens` | integer | 最大生成长度 |
| `temperature` | number | 温度参数，控制随机性 |

> **注意**：原始文档中模型 ID 示例不一致——curl/Java 示例使用 `qwen3.7-max`，而 Python 示例与响应示例使用 `qwen3.8-max`。请以控制台实际可用的模型 ID 为准，示例中的模型名仅供参考。

### 工具包（`tools`）

按类型分组，每项含 `type`、`default_config`、`configs`：

- `type`：`builtin_toolkit`（至多一项）或 `mcp_toolkit`（可多项，需附 `mcp_server_name`）。
- `default_config`：包含 `enabled` 与 `permission_policy`。
- `configs[]`：逐工具配置，覆盖 `default_config`；支持 `params` 传入工具专属参数（与 `name`、`enabled`、`permission_policy` 同级）。

审批策略 `permission_policy.type`：

- `always_allow`：直接执行。
- `always_ask`：每次调用前暂停等待人工确认。

约束：

- 工具审批仅支持主智能体，不支持子智能体。
- MCP 工具的审批策略配置在 `tools[].type=mcp_toolkit` 项中，**不在** `mcp_servers[]` 中设置。
- 启用 `search_knowledgebases` 时必须提供非空 `params.knowledge_application_id`（知识检索服务 ID，形如 `aid-...`，不是单个知识库 ID），缺失或为空返回 `400`；一个智能体最多配置一个该工具。

### MCP Server 引用（`mcp_servers`）

每项含 `type`（`official` / `customer`）与 `name`。名称可在百炼控制台 **MCP 管理**菜单的服务卡片查看，自定义服务在创建时指定。

### 技能（`skills`）

每项含 `type`（`official` / `customer`）、`skill_id`（控制台**技能管理**详情页查看）、`version`（**必须锁定到具体版本号**，字符串类型）。

### 多智能体协作（`multiagent`）

不传或为空表示单智能体；配置后该智能体作为 coordinator 编排编队成员：

- `type`：当前仅 `coordinator`。
- `agents`：编队条目 1–20 个，传空数组表示清空编队。每项：
  - `type=agent`：引用另一个 Agent，`id` 必填（最长 64 字符），`version` 可选（≥1，不传取最新）。
  - `type=self`：coordinator 自身，编队中最多一个，不可传 `id` / `version`。
- `workflows`：内联脚本配置。`type`（`enabled` / `disabled`，提供对象时必填）、`inline_agents.type`（缺省 `disabled`）、`predefined_agents`（固定 Agent 版本列表，最多 20 项，`id` 不可重复）。
- `reuse_workflows`：已发布动态工作流复用。`type` 缺省 `disabled`；`workflows[]` 每项含 `id` 与 `version`，最多 20 项，同一工作流 ID 不可重复。

限制内联脚本只能调用固定 Agent 时：设 `workflows.inline_agents.type=disabled`，再在 `predefined_agents` 填入可用 Agent 的 `id` 与 `version`。`workflows` 与 `reuse_workflows` 可独立开启，只复用时可省略 `workflows`。

### 其他字段

- `name`（string，必填）：智能体名称。
- `description` / `system`（string，可选）：用途说明与系统提示词。
- `metadata`（object，可选）：业务自定义键值，不影响模型行为。

## 使用方式

### 创建智能体

完整请求体与响应字段见 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-analyst",
    "model": {"id": "qwen3.7-max"},
    "system": "你是数据分析专家，使用 pandas 处理 CSV 文件。",
    "tools": [
      {
        "type": "builtin_toolkit",
        "default_config": {"enabled": true, "permission_policy": {"type": "always_allow"}},
        "configs": [
          {"name": "bash", "enabled": true, "permission_policy": {"type": "always_ask"}},
          {"name": "read", "enabled": true},
          {"name": "write", "enabled": true}
        ]
      }
    ],
    "skills": [{"type": "customer", "skill_id": "skill_xxx", "version": "1.0"}]
  }'
```

Python SDK 中对应 `client.agents.create(...)`，系统提示词参数名为 `system_prompt`；Java SDK 中为 `.instructions(...)`。响应返回完整 Agent 对象，`id` 格式为 `agent_<ULID>`，初始 `version` 为 1。

### 更新智能体（全量替换）

更新语义为**全量替换**：请求体须包含 `version` 及完整配置，**缺省字段视为清空**。推荐先 retrieve 当前配置再修改提交：

```python
current = client.agents.retrieve("agent_xxx")
agent = client.agents.update(
    "agent_xxx",
    version=current.version,   # 乐观锁，不一致返回 409
    name="data-analyst",
    model="qwen3.8-max",
    system_prompt="你是资深数据分析师，输出结论时附带置信度。",
    tools=[], mcp_servers=[], skills=[],
    metadata={"team": "data"},
)
```

`multiagent` 同样整体替换：需要保留的 `agents`、`workflows`、`reuse_workflows` 必须一并发送，不要依赖服务端逐字段合并嵌套对象。详见 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)。

### 分页列出与版本查询

列表与版本接口均使用游标分页：`limit` 默认 20、最大 100；首次不传 `page`，后续传上次响应的 `next_page`，无更多数据时 `next_page` 为 `null` 或不返回。

```bash
# 列出智能体（含已归档）
curl "$AGENTSTUDIO_URL/agents?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 列出历史版本
curl "$AGENTSTUDIO_URL/agents/agent_xxx/versions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

> **注意**：[列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) 返回的是**版本摘要**（`config` 内使用 `mcpServers`、`gmtCreate` 等驼峰字段，与其他接口的蛇形命名不同），且不保证包含 `multiagent.workflows` 与 `multiagent.reuse_workflows` 的完整配置。需要完整配置时，请调用获取接口并传 `version` 参数读取固定版本快照。

### 归档

```bash
curl -X POST "$AGENTSTUDIO_URL/agents/agent_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应返回完整 Agent 对象，`archived_at` 填入归档时间（ISO 8601），版本号不变。归档后默认不出现在列表中（除非 `include_archived=true`），不可用于新建会话，已有会话不受影响。

## 限制和注意事项

- **乐观锁冲突**：更新时 `version` 与服务端不一致返回 `409`，需重新获取最新版本后重试。
- **全量替换风险**：更新请求中未传的可选字段（`tools`、`skills`、`mcp_servers`、`multiagent`、`metadata` 等）会被清空，务必发送完整配置。
- **数量上限**：`builtin_toolkit` 至多 1 项；编队成员 1–20 个（`self` 最多 1 个）；`predefined_agents` 与 `reuse_workflows.workflows` 各最多 20 项且 ID 不可重复；`search_knowledgebases` 每智能体最多 1 个。
- **版本锁定**：`skills[].version` 必须锁定具体版本号；编队中 `type=agent` 的 `version` 不传则取最新，建议显式锁定以保证行为可复现。
- **审批范围**：`always_ask` 工具审批仅在主智能体生效，子智能体不支持。
- **示例中的占位 ID**：`skill_xxx`、`wf_01M7RMD9PRNVEPY2QKW1MA36TE`、`aid-xxxxxxxx` 等均为占位值，不能原样运行，需替换为工作空间内的真实 ID。
- **排查问题**：响应中的 `request_id` 为请求唯一标识，提交工单时请附带。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)


