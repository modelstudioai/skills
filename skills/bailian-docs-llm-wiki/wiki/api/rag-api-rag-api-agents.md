# rag api rag api agents

Knowledge（原 RAG）Agent 管理 API 提供 Agent 实例的全生命周期管理能力，覆盖创建、更新、发布、查询、复制和删除。Agent 是知识检索（`knowledge/search`）与知识问答（`knowledge/chat`）的运行主体，其 `agent_config` 承载模型选择与检索策略；通过本组接口可完全以代码方式完成配置与发布，无需在控制台手动操作。典型流程为：先创建并发布 Agent 获取 `agent_id`，再调用运行时 API 发起检索或问答。

## 场景与支持的模型

Agent 分为两种场景（`agent_scene`），两者的 `agent_config` 结构不同：

| 场景 | 值 | 用途 | 对应运行时 API |
| --- | --- | --- | --- |
| 知识问答 | `chat` | 配置问答模型、引用标注、拒答等 | `knowledge/chat` |
| 知识检索 | `search` | 配置多库路由、混排、检索参数等 | `knowledge/search` |

> **注意**：对外统一使用 `chat`，内部映射为 `general`；`search` 内外一致。请勿直接传入 `general`。

模型相关字段：

- `agent_model`：问答主模型，如 `qwen3.7-plus`、`qwen3.6-plus`。
- `kb_router_model`：知识库路由模型，`enable_kb_router=true` 时必填，须在平台白名单内。
- `rerank.model_name` / `hybrid_rerank.model_name`：重排序/混排模型，如 `gte-rerank-hybrid`。**含 VL（视觉）知识库时，混排模型仅限多模态模型**。
- `agent_policy`：`turbo`（极速模式）或 `agentic`（智能体模式）。

详见 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md)。

## API 列表与鉴权

所有端点均为 **POST + JSON body**，路径前缀 `/api/v1/indices/rag/app/`。

| 操作 | 端点 | 所需权限 |
| --- | --- | --- |
| 创建 | `/app/create` | 知识库-创建 |
| 更新 | `/app/update` | 知识库-修改 |
| 发布 | `/app/deploy` | 知识库-修改 |
| 删除 | `/app/delete` | 知识库-删除 |
| 复制 | `/app/copy` | 知识库-创建 |
| 查询列表 | `/app/list` | 仅需 API Key |
| 查询详情 | `/app/get` | 仅需 API Key |

请求地址 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），鉴权头 `Authorization: Bearer $BAILIAN_API_KEY`。写操作权限由业务空间成员角色决定，拥有 `知识库-操作(FullAccess)` 可执行全部写操作；返回 **403** 表示缺少对应权限，需联系管理员调整角色。完整说明见 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

## 关键参数

### agent_config 顶层字段

| 字段 | 类型 | 取值/范围 | 适用场景 |
| --- | --- | --- | --- |
| `agent_model` | string | 模型名称 | chat |
| `agent_policy` | string | `turbo` / `agentic` | 通用 |
| `temperature` | number | [0, 2] | chat |
| `max_completion_tokens` | integer | ≥ 1 | chat |
| `max_num_llm_calls` | integer | [1, 30] | chat |
| `session_file_max_parse_length` | integer | < 模型 max_context_length | chat |
| `enable_session_file` / `enable_refusal` / `enable_anti_leak` / `enable_rich_text` / `enable_citation` | boolean | true / false | chat |
| `user_system_prompt` | string | 自定义系统提示词，透传不校验 | chat |
| `enable_kb_router` | boolean | true / false | search |
| `kb_router_model` | string | 白名单内模型 | search |
| `rerank_top_n` | integer | [1, 20] | search |
| `hybrid_rerank` | object | 全局混排配置 | search |
| `kb_search_configs` | array | 知识库检索配置列表 | 通用 |

> **注意**：自定义系统提示词的字段名是 `user_system_prompt`，**不是** `system_prompt`；该字段放在 `agent_config` 顶层，长度与生效由下游运行时决定。

### kb_search_configs[] 元素

| 字段 | 类型 | 取值/范围 |
| --- | --- | --- |
| `id` | string | 关联知识库 Pipeline ID |
| `weight` | number | > 0，默认 1（控制台检索服务可配 0.5～2） |
| `credibility_level` | string | `low` / `medium` / `high`，默认回填 `medium` |
| `dense_similarity_top_k` | integer | [1, 100] |
| `sparse_similarity_top_k` | integer | [0, 100] |
| `rerank_top_n` | integer | [1, 20] |
| `rerank_min_score` | number | [0, 1]，低于阈值的切片被过滤 |
| `rerank` | object | `model_name` / `rerank_mode` / `rerank_instruct` |
| `search_filters` | array | 按知识库 schema 校验 |

`rerank_mode` 与 `hybrid_rerank.rerank_mode` 均支持 `qa`（问答匹配）、`similar`（相似度匹配）、`custom`（自定义指令）；仅 `custom` 模式下 `rerank_instruct` 生效（最长 500 字符），其他模式会被自动清空。

> **注意**：`name`、`desc`、`knowledge_type` 等字段由系统从知识库自动回填，传入将被忽略并覆盖。

## 使用方式

### 生命周期

```text
create ─▶ draft/beta
            ├─ update（编辑草稿配置）
            ├─ deploy ─▶ deployed（版本号自增）
            │             ├─ 改配置 ─▶ update(beta) ─▶ deploy 新版本
            │             ├─ copy ─▶ 新 Agent(draft/beta)
            │             └─ delete ─▶ deleted
            └─ delete ─▶ deleted
```

### 创建并发布示例

```bash
# 1. 创建（初始 draft / beta）
curl -X POST "$BASE_URL/api/v1/indices/rag/app/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_name": "客服知识问答助手",
    "agent_scene": "chat",
    "agent_config": {
      "agent_policy": "agentic",
      "agent_model": "qwen3.7-plus",
      "enable_citation": true,
      "temperature": 0.5,
      "kb_search_configs": [{
        "id": "pipeline-xxxxxx",
        "dense_similarity_top_k": 10,
        "rerank_top_n": 5,
        "rerank_min_score": 0.3,
        "rerank": {"model_name": "gte-rerank-hybrid", "rerank_mode": "qa"}
      }]
    }
}'

# 2. 发布（beta -> 数字版本，状态 deployed）
curl -X POST "$BASE_URL/api/v1/indices/rag/app/deploy" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "aid-8f3a1b2c4d5e6f70", "agent_version_desc": "首次发布"}'
```

发布成功后返回 `agent_version`（如 `1`、`2`）与 `agent_status=deployed`，即可用该 `agent_id` 调用运行时 API。发布逻辑见 [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md)。

### 查询与筛选

- `list` 必填 `agent_scene`，可按 `agent_status`、`agent_name`（模糊）、`agent_id`、`pipeline_id` 过滤，分页 `page_size` 上限 100。
- `search` 场景可用 `search_type` 区分 `chunk`（向量检索）与 `wiki`（Wiki 检索）。知识库开启 Wiki 后系统会自动创建 Wiki 检索服务，用 `agent_scene=search` + `search_type=wiki` 即可筛出其 `agent_id`。
- `get` 可通过 `agent_version` 指定版本（`beta` 或数字），不传返回所有版本。

## 限制与注意事项

- **配置修改仅限草稿**：`agent_config` 只能修改 `beta` 版本；已发布版本仅能改 `agent_version_desc`。要更新已发布配置，须先 `update` 草稿再 `deploy` 发布新版本。
- **search 场景检索参数须显式配置**：缺失 `rerank_min_score`、`rerank_top_n`、`dense_similarity_top_k`、`sparse_similarity_top_k` 等参数时，发布后查询会报缺参错误（如 `rerank_min_score is required`）。
- **命名唯一性**：`agent_name` 在同租户同场景下唯一，最长 200 字符；`agent_desc` 最长 1000 字符。
- **删除不可逆但幂等**：删除为软删除（状态置 `deleted`），重复删除不报错；删除后 `agent_id` 无法再用于检索/问答且不可恢复。
- **复制行为**：`copy` 生成的新 Agent 名称自动加 `copy_` 前缀，版本 `beta`、状态 `draft`，配置继承源 Agent。
- **get 不支持 release**：`agent_version` 不接受 `"release"`，请使用 `beta` 或具体数字版本。
- **并发发布安全**：`deploy` 底层通过 DB 唯一索引 + 冲突重试保证并发安全。
- **错误码**：参数不合法统一返回 HTTP 400 `Index.InvalidParameter`；权限不足返回 403。排查问题时请提供响应中的 `request_id`。

> **注意**：`list` 接口的 `agent_status` 过滤中 `deployed` 含 `edited` 状态，而响应 `rows[].agent_status` 可能单独返回 `edited`（表示已发布后草稿被再次编辑）。二者语义需区分，过滤时按 `deployed` 即可覆盖 `edited`。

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


