# managed agents api agent api

Managed Agents API 提供了一套完整的智能体（Agent）生命周期管理接口，支持创建、获取、更新、归档及版本查询。智能体作为可复用的配置单元，封装了模型参数、系统提示词、工具包及多智能体协作逻辑，并在会话创建时锁定特定版本以确保行为一致性。

## 核心概念与功能

智能体是一份包含模型配置、系统提示词、工具集和技能的完整定义。每次对智能体配置的修改都会生成新的版本号，初始版本为 1。这种版本控制机制允许开发者在不影响现有运行中会话的前提下迭代优化智能体行为。

主要功能包括：
*   **基础 CRUD**：支持创建新智能体、读取指定版本或最新版本、列出工作空间内的所有智能体以及软归档不再使用的智能体。
*   **工具集成**：支持内置工具（如 `bash`, `web_search` 等）、MCP (Model Context Protocol) 服务器引用以及自定义技能挂载。
*   **多智能体协作**：通过 `multiagent` 字段配置 Coordinator 模式，编排子智能体或复用动态工作流。

详细的功能列表与子接口说明请参考 [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md)。

## 关键参数配置

在创建或更新智能体时，请求体中的关键字段决定了智能体的行为能力。以下是核心参数的详细说明：

### 模型配置 (`model`)
必填对象，包含以下子字段：
*   `id`: 模型 ID，例如 `qwen3.7-max` 或 `qwen3.8-max`。
*   `enable_thinking`: 布尔值，是否启用思考模式。
*   `max_tokens`: 整数，最大生成长度。
*   `temperature`: 数值，控制生成的随机性。
*   `thinking_budget`: 整数，思考预算长度。

> **注意**：不同文档示例中出现的模型 ID 存在差异（如 `qwen3.7-max` 与 `qwen3.8-max`），请以百炼平台当前支持的模型列表为准。

### 工具包配置 (`tools`)
数组类型，按类型分组。支持 `builtin_toolkit`（至多一项）和 `mcp_toolkit`（可多项）。
*   `default_config`: 设置该工具包下所有工具的默认开关 (`enabled`) 和审批策略 (`permission_policy`)。
*   `configs`: 逐工具覆盖配置。单个工具可设置 `params` 传递专属参数。
*   **知识检索**: 若启用 `search_knowledgebases`，必须在 `configs[].params.knowledge_application_id` 中提供非空的知识检索服务 ID，否则创建将返回 400 错误。

### 多智能体协作 (`multiagent`)
可选对象，用于配置 Coordinator 模式。
*   `type`: 当前仅支持 `coordinator`。
*   `agents`: 编队成员列表（1-20 个）。每项包含 `type` (`agent` 或 `self`)、`id` 和 `version`。
*   `workflows`: 内联脚本配置，支持限制可调用的 Agent 范围。
*   `reuse_workflows`: 引用已发布的动态工作流。

关于创建接口的完整参数定义及示例，请参阅 [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md)。

## 使用方式

API 遵循 RESTful 风格，所有请求需携带 Bearer Token 进行鉴权。以下是各操作的具体调用方式：

### 1. 创建 Agent
*   **Endpoint**: `POST /agents`
*   **说明**: 提交完整的配置 JSON。响应返回包含 `id` 和 `version: 1` 的 Agent 对象。
*   **示例**:
    ```json
    {
      "name": "data-analyst",
      "model": {"id": "qwen3.7-max"},
      "system": "你是数据分析专家。",
      "tools": [...]
    }
    ```

### 2. 获取 Agent
*   **Endpoint**: `GET /agents/{agent_id}`
*   **说明**: 默认返回最新版本。可通过查询参数 `version` 指定历史版本快照。
*   **参考**: [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md)

### 3. 更新 Agent
*   **Endpoint**: `POST /agents/{agent_id}`
*   **语义**: **全量替换**。请求体必须包含当前的 `version` 用于乐观锁校验，以及所有需要保留的配置字段。未传入的字段将被视为清空。
*   **冲突处理**: 若传入的 `version` 与服务端不一致，返回 409 Conflict。成功后 `version` 自动递增。
*   **参考**: [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md)

### 4. 列出 Agent
*   **Endpoint**: `GET /agents`
*   **说明**: 分页返回当前工作空间下的智能体，按创建时间倒序排列。默认不包含已归档项，可通过 `include_archived=true` 包含。

### 5. 归档 Agent
*   **Endpoint**: `POST /agents/{agent_id}/archive`
*   **说明**: 执行软归档。归档后的智能体不可用于新建会话，但已有会话不受影响。响应中 `archived_at` 字段将被填充。

### 6. 列出 Agent 版本
*   **Endpoint**: `GET /agents/{agent_id}/versions`
*   **说明**: 分页返回某智能体的全部历史版本摘要。注意版本摘要可能不包含完整的 Workflow 配置，如需完整信息请调用获取接口并指定版本号。

## 限制与注意事项

1.  **版本锁定机制**：会话创建时会锁定当时的 Agent 版本。后续对 Agent 的更新不会影响已创建的会话，确保生产环境的稳定性。
2.  **工具审批策略**：工具的人工确认（`always_ask`）仅支持主智能体，不支持在子智能体中使用。MCP 工具的审批策略需在 `tools[].type=mcp_toolkit` 中配置，而非 `mcp_servers[]` 中。
3.  **更新语义风险**：更新接口采用全量替换语义。如果在更新时遗漏了某些可选字段（如 `skills` 或 `metadata`），这些字段将被清空。建议在更新前先调用获取接口读取当前完整配置，修改后再提交。
4.  **知识检索依赖**：使用 `search_knowledgebases` 工具前，必须先在控制台创建知识检索服务，并确保 `knowledge_application_id` 有效。
5.  **分页游标**：列表接口使用游标分页（Cursor-based Pagination）。首次请求不传 `page`，后续请求需传入上一次响应中的 `next_page` 值以获取下一页数据。

## 来源文档

- [Agent](../../raw/application-api-reference/managed-agents-api/agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-api)
- [创建 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-create)
- [获取 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-get)
- [列出 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-list)
- [归档 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-archive)
- [更新 Agent](../../raw/application-api-reference/managed-agents-api/agent-api/agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-update)
- [列出 Agent 版本](../../raw/application-api-reference/managed-agents-api/agent-api/agent-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-versions)


