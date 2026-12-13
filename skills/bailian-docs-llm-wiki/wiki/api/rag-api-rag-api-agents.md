# rag api rag api agents

Knowledge（原 RAG）Agent 管理 API 提供 RAG Agent 实例的全生命周期管理能力：创建、更新、发布、复制、查询与删除，全部通过代码完成，无需进入控制台操作。Agent 是知识检索（`knowledge/search`）与知识问答（`knowledge/chat`）的运行主体，`agent_config` 承载模型与检索策略；管理 API 产出的 `agent_id` 即为运行时 API 的入参。本文汇总七个端点的参数、调用方式与常见坑点，细节以 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) 及各接口文档为准。

## 适用范围与端点

所有端点均为 **POST + JSON body**，路径前缀 `/api/v1/indices/rag/app/`。

| 操作 | 端点 | 关键入参 | 返回要点 |
| --- | --- | --- | --- |
| 创建 | `app/create` | `agent_name`、`agent_scene`、`agent_config` | `agent_id`，版本 `beta`，状态 `draft` |
| 更新 | `app/update` | `agent_id`、`agent_version`、`agent_config` | `agent_id` |
| 发布 | `app/deploy` | `agent_id`、`agent_version_desc` | 数字版本号，状态 `deployed` |
| 删除 | `app/delete` | `agent_id` | 状态 `deleted`（软删除、幂等） |
| 列表 | `app/list` | `agent_scene`、过滤项、分页 | `rows[]` + `total_count` |
| 详情 | `app/get` | `agent_id`、`agent_version` | `agent_details[]`（各版本配置） |
| 复制 | `app/copy` | `agent_id` | 新 `agent_id`，名称加 `copy_` 前缀 |

### 场景（agent_scene）

| 值 | 用途 | 对应运行时 API |
| --- | --- | --- |
| `chat` | 知识问答：问答模型、引用、拒答、防泄漏等 | `knowledge/chat` |
| `search` | 知识检索：多库路由、混排、检索参数等 | `knowledge/search` |

两种场景的 `agent_config` 结构不同。对外统一使用 `chat`（内部映射为 `general`），`search` 内外一致。

## 生命周期与状态

```text
create ─▶ draft(beta)
            ├─ update（改草稿配置）
            ├─ deploy ─▶ deployed（版本号自增 1、2 …）
            │             ├─ update：仅可改 agent_version_desc
            │             ├─ 改配置：update(beta) ─▶ deploy 新版本
            │             ├─ copy ─▶ 新 Agent（draft/beta）
            │             └─ delete ─▶ deleted
            └─ delete ─▶ deleted
```

- `agent_config` **只能改 `beta` 草稿**；已发布版本仅允许修改 `agent_version_desc`。
- 删除为软删除且幂等，重复调用不报错，但**不可恢复**，`agent_id` 随即失效。
- deploy 具备并发发布安全性（DB 唯一索引 + 冲突重试）。

> **注意**：概述的生命周期图把 `draft / beta` 并列书写，容易混淆——`draft`/`deployed`/`edited`/`deleted` 是 `agent_status`，`beta`/`1`/`2` 是 `agent_version`，二者是不同字段。另外 [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) 中过滤值 `deployed` 含 `edited`，但响应 `rows[].agent_status` 仍可能返回 `edited`，客户端做状态判断时需兼容。

## 关键参数

### 请求体顶层

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `agent_name` | create 必填 | ≤200 字符，**同租户同场景下唯一** |
| `agent_desc` | 否 | ≤1000 字符 |
| `agent_scene` | create/list 必填 | `chat` / `search` |
| `agent_id` | 除 create 外必填 | Agent ID |
| `agent_version` | 否 | update 默认 `beta`；get 不传则返回所有版本 |
| `agent_config` | 否 | 不传使用默认配置 |

### agent_config 常用字段

| 字段 | 适用场景 | 约束 |
| --- | --- | --- |
| `agent_model` | chat | 模型名，如 `qwen3.7-plus`、`qwen3.6-plus` |
| `agent_policy` | 两者 | `turbo`（极速）/ `agentic`（智能体） |
| `temperature` | chat | [0, 2] |
| `max_completion_tokens` | chat | ≥1 |
| `max_num_llm_calls` | chat | [1, 30] |
| `session_file_max_parse_length` | chat | 须小于模型 `max_context_length` |
| `enable_session_file` / `enable_refusal` / `enable_anti_leak` / `enable_rich_text` / `enable_citation` | chat | boolean 开关 |
| `user_system_prompt` | chat | 置于 `agent_config` **顶层**，透传不校验 |
| `enable_kb_router` / `kb_router_model` | search | 开启路由时 `kb_router_model` 必填且须在平台白名单内 |
| `rerank_top_n` | search | 全局混排 Top N，[1, 20] |
| `hybrid_rerank` | search | 全局混排：`model_name`、`rerank_mode`、`rerank_instruct` |
| `kb_search_configs[]` | 两者 | 关联知识库及检索参数 |

> **注意**：自定义系统提示词的字段名是 `user_system_prompt`，**不是** `system_prompt`；写错不会报错但不会生效。

### kb_search_configs[] 元素

| 字段 | 约束 |
| --- | --- |
| `id` | 知识库 Pipeline ID |
| `weight` | 默认 1，须 >0；控制台知识检索可配 0.5～2，问答控制台不展示 |
| `credibility_level` | `low` / `medium` / `high`，不传回填 `medium` |
| `dense_similarity_top_k` | [1, 100] |
| `sparse_similarity_top_k` | [0, 100] |
| `rerank_top_n` | [1, 20] |
| `rerank_min_score` | [0, 1]，低于阈值的切片被过滤 |
| `rerank` | `model_name`（如 `gte-rerank-hybrid`）、`rerank_mode`（`qa`/`similar`/`custom`）、`rerank_instruct`（≤500 字符，仅 `custom` 生效） |
| `search_filters` | 按知识库 schema 校验 |

`hybrid_rerank.model_name`：知识库含 VL（多模态）时只能选多模态排序模型，其他情况支持全部排序模型。非 `custom` 模式下 `rerank_instruct` 会被自动清空。

> **注意**：[创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) 的参数表把 `rerank_min_score`、`rerank_top_n`、`dense_similarity_top_k`、`sparse_similarity_top_k` 标为"否（选填）"，但同文档又说明 **search 场景必须显式配置**这些检索参数，否则发布后查询会报 `rerank_min_score is required`、`dense_similarity_top_k missing or invalid`。实践中按 search 场景必填处理。

> **注意**：`name`、`desc`、`knowledge_type` 等字段由系统从知识库回填，创建/更新时传入会被忽略并覆盖；[查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) 返回的 `agent_config` 还包含 `anti_leak_prompt`、`refusal_prompt`、`credibility_prompt`、`enable_thinking`、`enable_temperature`、`enable_credibility`、`session_file_parse_mode`、`kb_search_configs[].enable_rewrite` 等字段，这些在 create/update 的入参表中并未列出，属于只读回填字段，不要假设可写。

## 使用方式

### 鉴权与 BASE_URL

- `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`workspace_id` 为业务空间 ID）
- Header：`Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`

### 典型流程：创建 → 发布 → 调用运行时

```bash
# 1. 创建（chat 场景）
curl -X POST "$BASE_URL/api/v1/indices/rag/app/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_name": "客服知识问答助手",
    "agent_scene": "chat",
    "agent_config": {
      "agent_policy": "agentic",
      "agent_model": "qwen3.7-plus",
      "enable_refusal": true,
      "enable_citation": true,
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

# 2. 发布，取返回的数字版本号
curl -X POST "$BASE_URL/api/v1/indices/rag/app/deploy" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "aid-xxxx", "agent_version_desc": "首版发布"}'

# 3. 用 agent_id 调用 knowledge/chat 或 knowledge/search
```

### 列表过滤与 Wiki 检索服务

`app/list` 支持 `agent_status`、`agent_name`（模糊）、`agent_id`（精确）、`pipeline_id`、`search_type` 过滤；`page_number` 默认 1，`page_size` 默认 10、上限 100。

`search_type` 仅在 `agent_scene=search` 时有意义：`chunk`（向量检索）/ `wiki`（Wiki 检索）。知识库开启 Wiki 后系统会自动创建 Wiki 检索服务，用 `agent_scene=search` + `search_type=wiki`（可加 `pipeline_id`）筛出其 `agent_id`，供知识检索按页面召回；关闭 Wiki 不会删除该服务，重新开启后原 `agent_id` 恢复可用。

### 统一响应结构

成功返回 HTTP 200，body 含 `request_id`、`status_code`、`code`（`Success`）、`message`、`status`（`SUCCESS`/`FAILED`）、`success`、`data`。排查问题时提供 `request_id`。

常见错误：`400 Index.InvalidParameter`（参数缺失、类型错误或取值非法，如 `agent_scene` 缺失、`search_type` 非 `chunk`/`wiki`）；`403` 表示权限不足。

## 权限要求

写操作需要对应的知识库权限，由业务空间成员管理中的角色决定；读操作（list / get）仅需 API Key。

| 操作 | 权限 |
| --- | --- |
| create / copy | 知识库-创建 |
| update / deploy | 知识库-修改 |
| delete | 知识库-删除 |
| 全部写操作 | 知识库-操作（FullAccess） |

返回 403 时联系业务空间管理员调整角色。

## 限制与注意事项

- **命名唯一性**：`agent_name` 在同租户同场景下唯一；copy 自动加 `copy_` 前缀，多次复制可能触发重名冲突，建议复制后立即 update 改名。
- **版本语义**：`app/get` 的 `agent_version` 只接受 `beta` 或数字（如 `1`），**不支持 `"release"`**；不传则返回全部版本。`beta` 版本无 `publish_time`。
- **配置修改路径**：改线上配置必须走 `update(beta)` → `deploy`，直接对已发布版本传 `agent_config` 无效。
- **删除不可逆**：软删除后 `agent_id` 无法用于 `knowledge/search` / `knowledge/chat`；接口幂等，重复删除不报错。
- **透传字段**：`user_system_prompt` 不做校验，长度与实际生效由下游运行时决定。
- **模型白名单**：`kb_router_model` 须在平台白名单内；`hybrid_rerank.model_name` 受知识库是否含 VL 影响。

> **注意**：概述的生命周期图仅示意从 `deployed` 状态执行 copy，而 [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) 未对源 Agent 状态作限制；若需复制草稿态 Agent，建议先实测确认。各接口文档的错误码表目前只列出 `400 Index.InvalidParameter`，实际调用还可能遇到 403 等未在表中列出的状态码。

更多端点索引见 [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md)。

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


