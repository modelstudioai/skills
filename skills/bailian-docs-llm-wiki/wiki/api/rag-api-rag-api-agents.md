# rag api rag api agents

RAG Agent 管理 API 提供了对知识问答（chat）和知识检索（search）Agent 实例的全生命周期管理能力，包括创建、配置、发布、查询及删除。通过该组接口，开发者可以完全脱离控制台，以代码方式自动化管理 RAG 服务的运行主体及其关联的检索策略配置。

## 核心概念与场景

Agent 是 [知识检索](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) 和 [知识问答](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) 服务的运行载体。根据 `agent_scene` 的不同，Agent 分为两种主要场景，其配置结构（`agent_config`）存在显著差异：

| 场景 | 值 (`agent_scene`) | 用途 | 对应运行时 API |
| :--- | :--- | :--- | :--- |
| **知识问答** | `chat` | 配置问答模型、引用标注、拒答策略等 | `knowledge/chat` |
| **知识检索** | `search` | 配置多库路由、混排策略、检索参数等 | `knowledge/search` |

> **注意**：对外使用 `chat` 标识（内部映射为 `general`），而 `search` 内外一致。两种场景的 `agent_config` 字段组成不同，详见下文关键参数部分。

## Agent 生命周期管理

Agent 的状态流转遵循严格的版本控制逻辑，确保线上服务的稳定性。具体流程如下：

1.  **创建 (Create)**：生成初始状态为 `draft`、版本为 `beta` 的 Agent。
2.  **更新 (Update)**：仅允许修改 `beta` 版本的 `agent_config`。已发布的正式版本仅能修改描述信息。
3.  **发布 (Deploy)**：将 `beta` 草稿发布为新版本（版本号自增，如 `1`, `2`...），状态变为 `deployed`。
4.  **复制 (Copy)**：基于现有 Agent 生成新的 `draft/beta` 副本，名称自动添加 `copy_` 前缀。
5.  **删除 (Delete)**：执行软删除，状态标记为 `deleted`，接口幂等。

> **注意**：如需更新已发布 Agent 的配置，必须遵循“先 Update beta 草稿 -> 再 Deploy 新版本”的流程。直接修改已发布版本的配置是不允许的。参见 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

## 关键接口与参数

所有管理接口均为 `POST` 请求，路径前缀为 `/api/v1/indices/rag/app/`。鉴权需携带阿里云百炼 API Key。

### 1. 创建 Agent (`/app/create`)

创建一个新的 Agent 实例。

*   **必填参数**：
    *   `agent_name`: Agent 名称，同租户同场景下唯一，最长 200 字符。
    *   `agent_scene`: 场景类型，`chat` 或 `search`。
*   **可选参数**：
    *   `agent_desc`: 描述信息。
    *   `agent_config`: 配置对象，不传则使用默认配置。

**`agent_config` 核心字段说明：**

*   **通用字段**：
    *   `agent_model`: 使用的 LLM 模型名称（如 `qwen3.7-plus`）。
    *   `agent_policy`: 策略模式，`turbo`（极速）或 `agentic`（智能体）。
    *   `kb_search_configs`: 知识库检索配置列表，包含 `id` (Pipeline ID), `weight`, `dense_similarity_top_k`, `rerank` 等子字段。
*   **Chat 场景特有**：
    *   `enable_citation`: 是否开启引用标注。
    *   `enable_refusal`: 是否开启拒答功能。
    *   `user_system_prompt`: 自定义系统提示词（注意字段名非 `system_prompt`）。
*   **Search 场景特有**：
    *   `enable_kb_router`: 是否启用知识库路由。
    *   `hybrid_rerank`: 全局混排配置。

详细参数定义请参考 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md)。

### 2. 更新 Agent (`/app/update`)

用于修改 Agent 的名称、描述或草稿配置。

*   **约束**：
    *   传入 `agent_version="beta"` 时，可修改 `agent_config`。
    *   传入已发布版本号（如 `"1"`）时，仅允许修改 `agent_version_desc`。
*   **权限**：需要“知识库-修改”权限。

### 3. 发布 Agent (`/app/deploy`)

将当前的 `beta` 草稿版本发布为正式版本。

*   **行为**：版本号自增，状态变更为 `deployed`。
*   **并发安全**：底层支持并发发布，通过 DB 唯一索引保证一致性。

### 4. 查询与列表 (`/app/list`, `/app/get`)

*   **List**: 支持按 `agent_scene`, `agent_status`, `pipeline_id` 等过滤。对于 Search 场景，可通过 `search_type` (`chunk` 或 `wiki`) 区分向量检索和 Wiki 检索服务。
*   **Get**: 获取 Agent 完整详情。若不指定 `agent_version`，返回所有版本信息；若指定，返回特定版本配置。不支持传入 `"release"` 作为版本号。

### 5. 删除与复制 (`/app/delete`, `/app/copy`)

*   **Delete**: 软删除操作，不可逆。删除后 `agent_id` 无法用于运行时调用。
*   **Copy**: 快速克隆 Agent 配置到新草稿，便于 A/B 测试或迭代开发。

## 权限要求

写操作（create, update, deploy, delete, copy）受业务空间角色权限控制，读操作（list, get）仅需 API Key。

| 操作 | 所需权限 |
| :--- | :--- |
| Create / Copy | 知识库-创建 |
| Update / Deploy | 知识库-修改 |
| Delete | 知识库-删除 |
| List / Get | API Key (无特殊角色限制) |

拥有 `知识库-操作(FullAccess)` 权限的用户可执行上述所有操作。若返回 403 错误，请联系管理员调整角色权限。

## 注意事项与最佳实践

1.  **配置校验**：在 Search 场景下，建议显式配置 `rerank_min_score`、`dense_similarity_top_k` 等检索参数。缺失这些参数可能导致发布后的查询报错（如 `rerank_min_score is required`）。
2.  **权重范围**：`kb_search_configs[].weight` 取值须大于 0。控制台知识检索服务通常限制在 0.5~2 之间，但 API 层面可能更宽松，请谨慎设置以避免排序异常。
3.  **Wiki 检索**：开启知识库 Wiki 功能后，系统会自动创建对应的 Wiki 检索 Agent。可通过 `agent_scene=search` + `search_type=wiki` 查询其 `agent_id`。关闭 Wiki 不会删除该 Agent，重新开启后原 ID 恢复可用。
4.  **幂等性**：删除接口是幂等的，重复调用不会报错。
5.  **模型白名单**：若启用 `enable_kb_router`，指定的 `kb_router_model` 必须在平台白名单内，否则创建或更新会失败。

## 来源文档

- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agents)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-overview)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-create)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-delete)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-list)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-get)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-copy)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-update)


