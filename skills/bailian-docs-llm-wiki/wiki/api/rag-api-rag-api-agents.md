# rag api rag api agents

RAG Agent 管理 API 提供了对知识问答（chat）和知识检索（search）Agent 实例的全生命周期管理能力，包括创建、配置、发布、查询及删除。通过该组接口，开发者可以完全脱离控制台，以代码方式自动化管理 Agent 的配置与版本，获取 `agent_id` 后即可调用运行时 API 进行业务交互。

## 核心概念与场景

Agent 是 RAG 服务的运行主体，其配置由 `agent_config` 承载。根据用途不同，Agent 分为两种场景（`agent_scene`），两者的配置结构存在差异：

| 场景 | 值 | 用途 | 对应运行时 API |
| :--- | :--- | :--- | :--- |
| **知识问答** | `chat` | 配置问答模型、引用标注、拒答策略等 | [`knowledge/chat`](../knowledge/knowledgechat.md) |
| **知识检索** | `search` | 配置多库路由、混排策略、检索参数等 | [`knowledge/search`](../knowledge/knowledgesearch.md) |

> **注意**：对外使用 `chat` 标识（内部映射为 `general`），而 `search` 内外一致。详见 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

## Agent 生命周期管理

Agent 的状态流转遵循严格的版本控制逻辑，主要涉及草稿（beta）、已发布（deployed）和已删除（deleted）三种状态。

1.  **创建 (Create)**：生成初始状态为 `draft`、版本为 `beta` 的 Agent。
2.  **更新 (Update)**：仅允许修改 `beta` 版本的 `agent_config`。若需修改已发布版本的配置，必须先更新 `beta` 草稿，再重新发布。
3.  **发布 (Deploy)**：将 `beta` 草稿发布为新版本，版本号自增（如 `1`, `2`...），状态变为 `deployed`。
4.  **复制 (Copy)**：基于现有 Agent 生成新的 `beta` 草稿，名称自动添加 `copy_` 前缀。
5.  **删除 (Delete)**：软删除操作，幂等执行。删除后 Agent 不可恢复且无法用于运行时调用。

详细的状态流转图及权限要求请参考 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

## 关键配置参数 (agent_config)

`agent_config` 的结构取决于 `agent_scene`。以下是通用及特定场景的核心字段说明：

### 通用字段
*   **agent_model**: 使用的 LLM 模型名称（如 `qwen3.7-plus`）。
*   **agent_policy**: 策略模式，可选 `turbo`（极速）或 `agentic`（智能体）。
*   **kb_search_configs**: 关联的知识库列表及其检索配置。每个元素包含：
    *   `id`: 知识库 Pipeline ID。
    *   `weight`: 权重（默认 1，范围 >0）。
    *   `credibility_level`: 可信度等级 (`low`/`medium`/`high`)。
    *   `rerank`: 重排序配置，含 `model_name` 和 `rerank_mode` (`qa`/`similar`/`custom`)。
    *   `dense_similarity_top_k` / `sparse_similarity_top_k`: 向量/稀疏检索 Top-K。

### Chat 场景特有字段
*   **enable_refusal**: 是否开启拒答功能。
*   **enable_citation**: 是否开启引用标注。
*   **enable_session_file**: 是否支持会话文件解析。
*   **user_system_prompt**: 自定义系统提示词（注意字段名非 `system_prompt`）。

### Search 场景特有字段
*   **enable_kb_router**: 是否启用知识库路由。
*   **hybrid_rerank**: 全局混排配置。
*   **rerank_top_n**: 混排保留的 Top N 数量。

具体字段的取值范围和必填项约束，请参照 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) 文档中的详细表格。

## API 端点概览

所有接口均为 **POST** 请求，Content-Type 为 `application/json`。基础路径前缀为 `/api/v1/indices/rag/app/`。

| 操作 | 端点 | 说明 |
| :--- | :--- | :--- |
| 创建 | `POST /create` | 创建新 Agent，返回 `agent_id` |
| 更新 | `POST /update` | 更新名称、描述或 beta 版配置 |
| 发布 | `POST /deploy` | 将 beta 版发布为正式版本 |
| 删除 | `POST /delete` | 软删除 Agent |
| 列表 | `POST /list` | 分页查询 Agent，支持按场景、状态过滤 |
| 详情 | `POST /get` | 获取 Agent 完整信息及指定版本配置 |
| 复制 | `POST /copy` | 复制 Agent 生成新草稿 |

鉴权方式统一使用阿里云百炼 API Key，需在 Header 中携带 `Authorization: Bearer <API_KEY>`。

## 限制与注意事项

1.  **权限控制**：写操作（create/update/deploy/delete/copy）需要对应的知识库角色权限（如“知识库-创建”、“知识库-修改”等）。读操作（list/get）仅需有效的 API Key。若返回 403，请联系管理员调整角色权限。
2.  **配置修改限制**：已发布的版本（非 beta）仅能修改 `agent_version_desc`，不能直接修改 `agent_config`。必须通过“更新 beta -> 发布新版本”的流程来变更配置。
3.  **Wiki 检索服务**：当知识库开启 Wiki 功能时，系统会自动创建对应的 Wiki 检索 Agent。可通过 `agent_scene=search` 且 `search_type=wiki` 在列表接口中筛选获取其 `agent_id`。关闭 Wiki 不会删除该 Agent，重新开启后原 ID 可用。
4.  **错误处理**：常见错误码 `Index.InvalidParameter` (HTTP 400) 通常表示参数缺失、类型错误或取值非法（如 `rerank_min_score` 未配置导致后续查询报错）。建议在集成测试阶段严格校验 `kb_search_configs` 中的必填检索参数。

## 来源文档

- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agents)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-overview)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-create)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-update)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-delete)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-get)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-list)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-copy)


