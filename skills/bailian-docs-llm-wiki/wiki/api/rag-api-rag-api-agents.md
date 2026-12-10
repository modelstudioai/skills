# rag api rag api agents

Knowledge（原 RAG）Agent 是百炼知识检索（`knowledge/search`）与知识问答（`knowledge/chat`）服务的运行主体，`agent_config` 承载模型与检索策略。Agent 管理 API 提供创建、更新、发布、查询、复制、删除的全生命周期能力，可完全通过代码替代控制台操作。典型链路是：管理 API 创建并发布 Agent → 拿到 `agent_id` → 运行时 API 发起检索或问答。

## 场景与能力

Agent 通过 `agent_scene` 区分两种场景，二者的 `agent_config` 结构不同（见 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)）：

| 场景 | 值 | 主要配置项 | 对应运行时 API |
| --- | --- | --- | --- |
| 知识问答 | `chat` | 问答模型、引用标注、拒答、防泄漏、富文本、会话文件 | `knowledge/chat` |
| 知识检索 | `search` | 多库路由、全局混排、检索/重排参数 | `knowledge/search` |

> **注意**：对外统一使用 `chat`（内部映射为 `general`），`search` 内外一致。

可配置的模型相关字段：

- `agent_model`：问答主模型，文档示例为 `qwen3.7-plus`、`qwen3.6-plus`。
- `agent_policy`：`turbo`（极速模式）或 `agentic`（智能体模式）。
- `kb_router_model`：知识库路由模型，`enable_kb_router=true` 时必填，须在平台白名单内。
- `kb_search_configs[].rerank.model_name`：单库重排模型，如 `gte-rerank-hybrid`。
- `hybrid_rerank.model_name`：全局混排模型；知识库含 VL（多模态）时只能选多模态排序模型。

## API 列表

所有端点均为 **POST + JSON body**，路径前缀 `/api/v1/indices/rag/app/`。

| 操作 | 端点 | 关键入参 | 说明 |
| --- | --- | --- | --- |
| 创建 | `/app/create` | `agent_name`、`agent_scene`、`agent_config` | 初始 `draft` / `beta` |
| 更新 | `/app/update` | `agent_id`、`agent_version`、`agent_config` | 仅 `beta` 可改配置 |
| 发布 | `/app/deploy` | `agent_id`、`agent_version_desc` | 版本号自增，状态 `deployed` |
| 删除 | `/app/delete` | `agent_id` | 软删除，幂等 |
| 列表 | `/app/list` | `agent_scene`、过滤与分页参数 | 分页查询 |
| 详情 | `/app/get` | `agent_id`、`agent_version` | 不传版本返回全部版本 |
| 复制 | `/app/copy` | `agent_id` | 新 Agent 名加 `copy_` 前缀 |

完整目录见 [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md)。

## 关键参数

### 顶层请求体（create）

| 字段 | 必填 | 类型 | 约束 |
| --- | --- | --- | --- |
| `agent_name` | 是 | string | ≤200 字符，同租户同场景唯一 |
| `agent_desc` | 否 | string | ≤1000 字符 |
| `agent_scene` | 是 | string | `chat` / `search` |
| `agent_config` | 否 | object | 不传使用默认配置 |

### agent_config 常用字段

| 字段 | 类型 | 取值/范围 |
| --- | --- | --- |
| `agent_policy` | string | `turbo` / `agentic` |
| `agent_model` | string | 模型名称 |
| `temperature` | number | [0, 2] |
| `max_completion_tokens` | integer | ≥1 |
| `max_num_llm_calls` | integer | [1, 30] |
| `session_file_max_parse_length` | integer | 须小于模型 `max_context_length` |
| `enable_citation` / `enable_refusal` / `enable_anti_leak` / `enable_rich_text` / `enable_session_file` | boolean | chat 场景开关 |
| `enable_kb_router` / `kb_router_model` | boolean / string | search 场景多库路由 |
| `rerank_top_n` | integer | [1, 20]，search 场景全局混排 |
| `hybrid_rerank` | object | `model_name`、`rerank_mode`、`rerank_instruct` |
| `user_system_prompt` | string | chat 场景自定义系统提示词，透传不校验 |

字段名是 `user_system_prompt`，**不是** `system_prompt`；长度与生效行为由下游运行时决定。

### kb_search_configs[] 元素

| 字段 | 类型 | 取值/范围 |
| --- | --- | --- |
| `id` | string | 知识库 Pipeline ID |
| `weight` | number | 默认 1，须 >0 |
| `credibility_level` | string | `low` / `medium` / `high`，默认回填 `medium` |
| `dense_similarity_top_k` | integer | [1, 100] |
| `sparse_similarity_top_k` | integer | [0, 100] |
| `rerank_top_n` | integer | [1, 20] |
| `rerank_min_score` | number | [0, 1]，低于阈值的切片被过滤 |
| `rerank` | object | `model_name`、`rerank_mode`（`qa`/`similar`/`custom`）、`rerank_instruct`（≤500 字符，仅 `custom` 生效） |
| `search_filters` | array | 按知识库 schema 校验 |

完整字段表与示例见 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md)。

> **注意**：`weight` 在 API 侧只要求 >0，而控制台知识检索服务的可配置范围为 0.5～2，知识问答控制台当前不展示该参数。通过 API 写入超出 0.5～2 的值可能与控制台展示不一致。

> **注意**：`name`、`desc`、`knowledge_type` 等字段由系统从知识库自动回填，创建/更新时传入会被忽略并覆盖。

## 使用方式

### 鉴权与 Base URL

```
BASE_URL = https://{workspace_id}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer $BAILIAN_API_KEY
Content-Type: application/json
```

`{workspace_id}` 为业务空间 ID。

### 生命周期

```text
create ─▶ draft / beta
            ├─ update（改草稿配置）
            ├─ deploy ─▶ deployed（版本号自增）
            │             ├─ 仅改描述 ─▶ update(agent_version_desc)
            │             ├─ 改配置 ─▶ update(beta) ─▶ deploy
            │             ├─ copy ─▶ 新 Agent（draft / beta）
            │             └─ delete ─▶ deleted
            └─ delete ─▶ deleted
```

### 创建并发布

```bash
# 1. 创建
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
      "enable_refusal": true,
      "temperature": 0.5,
      "kb_search_configs": [{
        "id": "pipeline-xxxxxx",
        "weight": 1,
        "credibility_level": "high",
        "dense_similarity_top_k": 10,
        "rerank_top_n": 5,
        "rerank_min_score": 0.3,
        "rerank": {"model_name": "gte-rerank-hybrid", "rerank_mode": "qa"}
      }]
    }
}'
# → data.agent_id / agent_version=beta / agent_status=draft

# 2. 发布
curl -X POST "$BASE_URL/api/v1/indices/rag/app/deploy" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "aid-xxxx", "agent_version_desc": "首版发布"}'
# → agent_version="1" / agent_status=deployed
```

发布支持并发安全（底层 DB 唯一索引 + 冲突重试），详见 [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md)。

### 查询已有 Agent

列表接口支持按 `agent_status`、`agent_name`（模糊）、`agent_id`（精确）、`pipeline_id` 过滤，`page_size` 默认 10、上限 100。`search_type` 仅在 `agent_scene=search` 时有意义：

```bash
# 取 Wiki 检索服务的 agent_id
curl -X POST "$BASE_URL/api/v1/indices/rag/app/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_scene":"search","search_type":"wiki","page_number":1,"page_size":20}'
```

知识库开启 Wiki 后系统会自动创建 Wiki 检索服务；关闭 Wiki 不会删除该服务，重新开启后原 `agent_id` 恢复可用。参数细节见 [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md)。

详情接口 `/app/get` 返回 `agent_details[]`（各版本的 `agent_version`、`agent_version_desc`、`publish_time`、`publish_user`、`agent_config`）。

### 统一响应结构

```json
{
  "request_id": "...",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": { }
}
```

排查问题时提供 `request_id`。参数类错误统一返回 HTTP 400 + `Index.InvalidParameter`；权限不足返回 403。

## 限制与注意事项

- **配置只能改草稿**：`agent_config` 仅允许修改 `beta` 版本；传入已发布版本号时只能改 `agent_version_desc`。改已发布配置的正确姿势是 update(beta) → deploy，见 [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md)。
- **search 场景检索参数需显式配置**：缺失 `rerank_min_score`、`rerank_top_n`、`dense_similarity_top_k`、`sparse_similarity_top_k` 时，发布后查询会报缺参错误（如 `rerank_min_score is required`、`dense_similarity_top_k missing or invalid`），创建接口本身可能不报错。
- **删除不可逆**：软删除后状态为 `deleted`，`agent_id` 不能再用于 `knowledge/search` / `knowledge/chat`；接口幂等，重复删除不报错。
- **命名唯一性**：`agent_name` 在同租户同场景下唯一；copy 会自动加 `copy_` 前缀，多次复制需自行改名避免冲突。
- **版本号取值**：`/app/get` 的 `agent_version` 只接受 `beta` 或数字（如 `1`），**不支持 `"release"`**。
- **权限**：写操作需业务空间角色授予对应知识库权限（create/copy → 创建，update/deploy → 修改，delete → 删除），`知识库-操作(FullAccess)` 覆盖全部；读操作（list/get）仅需 API Key。403 表示权限缺失，联系业务空间管理员调整角色。

> **注意**：`/app/get` 返回的 `agent_config` 包含 `anti_leak_prompt`、`refusal_prompt`、`credibility_prompt`、`enable_thinking`、`enable_temperature`、`enable_credibility`、`enable_max_completion_tokens`、`session_file_parse_mode` 以及 `kb_search_configs[].enable_rewrite` 等字段，这些字段未出现在 create/update 的请求参数表中。以读到的结构直接回写未必生效，写入前请以 create/update 文档的字段表为准。

> **注意**：列表接口的 `agent_status` 过滤值定义为 `draft` / `deployed`（含 `edited`）/ `deleted`，但响应 `rows[].agent_status` 可能返回 `edited`。按状态过滤与按返回值判断状态时需注意这一不对称。

## 来源文档

- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agents)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-overview)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-create)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-update)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-delete)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-list)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-get)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-copy)


