# managed agents api agent api

Managed Agents API 提供了一套完整的智能体（Agent）生命周期管理接口，支持创建、获取、更新、归档及版本查询。智能体作为可复用的配置单元，封装了模型参数、系统提示词、工具包及多智能体协作逻辑，并在会话创建时锁定特定版本以确保行为一致性。

## 核心概念与功能

智能体是一份包含模型、系统提示词、工具包和技能的配置集合。每次对智能体进行更新操作时，版本号会自动递增，而历史版本会被保留以便回溯或用于已存在的会话中 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)。

主要功能包括：
*   **基础 CRUD**：支持创建新智能体、获取指定版本配置、列出工作空间内的所有智能体以及更新现有配置。
*   **版本管理**：通过乐观锁机制确保并发更新的安全性，并支持查询历史版本列表。
*   **软归档**：允许将不再使用的智能体标记为归档状态，使其默认不出现在列表中且不可用于新建会话，但已有会话不受影响 [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md)。

## 关键参数说明

在创建或更新智能体时，请求体包含以下核心字段：

### 1. 模型配置 (`model`)
必填项，定义智能体使用的基础模型及其推理参数。
*   `id`: 模型 ID（如 `qwen3.7-max`）。
*   `enable_thinking`: 是否启用思考模式。
*   `max_tokens`: 最大生成长度。
*   `temperature`: 控制输出随机性的温度参数。
*   `thinking_budget`: 思考预算长度。

### 2. 工具包配置 (`tools`)
可选数组，按类型分组配置内置工具或 MCP 工具。
*   `type`: 取值为 `builtin_toolkit`（至多一项）或 `mcp_toolkit`（可多项）。
*   `default_config`: 该工具包下所有工具的默认开关与审批策略。
*   `configs`: 逐工具覆盖配置，支持传入专属参数 `params`。
    *   **注意**：启用 `search_knowledgebases` 时，必须在 `configs[].params.knowledge_application_id` 中提供非空的知识检索服务 ID，否则返回 400 错误 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md)。

### 3. 多智能体协作 (`multiagent`)
可选对象，用于配置 Coordinator 模式下的编队成员与工作流。
*   `type`: 当前仅支持 `coordinator`。
*   `agents`: 编队条目列表（1-20 个），每项引用其他 Agent 或自身（`self`）。
*   `workflows`: 内联脚本配置，支持限制可调用的 Agent 范围。
*   `reuse_workflows`: 引用已发布的动态工作流。

### 4. 技能挂载 (`skills`)
可选数组，挂载官方或自定义技能。
*   `skill_id`: 技能 ID。
*   `version`: **必须**锁定到具体版本号，不支持使用 `latest`。

## 使用方式

### 创建 Agent
调用 `POST /agents` 接口。初始版本号为 1。请求体需包含 `name`、`model` 等必填字段。

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-analyst",
    "model": {"id": "qwen3.7-max"},
    "system": "你是数据分析专家。",
    "tools": [...]
  }'
```

### 更新 Agent
调用 `POST /agents/{agent_id}` 接口。**采用全量替换语义**：请求体必须包含当前的 `version` 用于乐观锁校验，以及完整的配置字段。未传递的字段将被视为清空 [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)。

> **注意**：如果请求中的 `version` 与服务端当前版本不一致，API 将返回 409 Conflict 错误。建议在更新前先调用获取接口确认最新版本号。

### 获取与列出 Agent
*   **获取单个 Agent**：`GET /agents/{agent_id}`。可通过查询参数 `version` 指定读取历史版本快照，不传则返回最新版本。
*   **列出 Agent**：`GET /agents`。支持分页参数 `limit`（默认 20，最大 100）和游标 `page`。默认不包含已归档的智能体，如需包含请设置 `include_archived=true` [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md)。

### 查看版本历史
调用 `GET /agents/{agent_id}/versions` 可分页列出某智能体的全部历史版本摘要。需要注意的是，版本列表返回的是摘要信息，可能不包含 `multiagent.workflows` 等完整嵌套配置；若需获取特定版本的完整配置，应结合 `GET /agents/{agent_id}?version=X` 使用 [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md)。

## 限制与注意事项

1.  **版本锁定机制**：会话创建时会锁定当时指定的 Agent 版本。后续对 Agent 配置的更新不会影响已创建的会话，确保了运行时的稳定性。
2.  **工具审批策略**：工具的人工审批策略（`permission_policy`）仅支持在主智能体中配置，子智能体不支持此功能。MCP 工具的审批策略需在 `tools[].type=mcp_toolkit` 的配置项中设置，而非在 `mcp_servers[]` 中设置。
3.  **知识库检索限制**：一个智能体最多只能配置一个 `search_knowledgebases` 工具实例。
4.  **归档行为**：归档是软删除操作。归档后的 Agent 无法用于创建新会话，但可以通过 `include_archived=true` 在列表中查看，或通过直接 ID 访问其详情。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)


