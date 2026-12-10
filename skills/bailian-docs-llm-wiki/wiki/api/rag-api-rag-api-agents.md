# rag api rag api agents

Knowledge（原 RAG）Agent 管理 API 提供 Agent 实例的全生命周期管理能力，覆盖创建、更新、发布、查询、复制和删除。Agent 是知识检索（`knowledge/search`）与知识问答（`knowledge/chat`）运行时服务的执行主体，其 `agent_config` 承载模型选择、检索策略与安全策略；通过本组接口可用代码完成配置与发布，无需在控制台手动操作。

## 与运行时 API 的关系

```text
管理 API                                    运行时 API
create / update / deploy ── 产出 agent_id ─▶ knowledge/search
list / get               ── 产出 agent_id ─▶ knowledge/chat
copy / delete
```

标准流程：先 create → （可选 update 调整草稿）→ deploy 发布，拿到 `agent_id` 后再调用运行时接口发起检索或问答。详见 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

## 场景与支持的能力

Agent 分为两种场景（`agent_scene`），`agent_config` 结构随场景不同：

| 场景 | 值 | 主要配置项 | 对应运行时 API |
| --- | --- | --- | --- |
| 知识问答 | `chat` | `agent_model`、`agent_policy`、`temperature`、`max_num_llm_calls`、`max_completion_tokens`、引用/拒答/防泄漏开关、`enable_session_file`、`session_file_max_parse_length`、`user_system_prompt`、`kb_search_configs` | `knowledge/chat` |
| 知识检索 | `search` | `agent_policy`、`enable_kb_router`、`kb_router_model`、`rerank_top_n`、`hybrid_rerank`、`kb_search_configs` | `knowledge/search` |

- **模型**：`agent_model` 填写平台模型名（文档示例为 `qwen3.7-plus`、`qwen3.6-plus`）；重排序/混排模型如 `gte-rerank-hybrid`；`kb_router_model` 须在平台白名单内。含 VL（多模态）知识库时，`hybrid_rerank.model_name` 仅限多模态模型。
- **策略**：`agent_policy` 取 `turbo`（极速模式）或 `agentic`（智能体模式）。
- **检索类型**：`search` 场景下可通过 list 接口的 `search_type` 区分 `chunk`（向量检索）与 `wiki`（Wiki 检索）。知识库开启 Wiki 后系统自动创建 Wiki 检索服务，用 `agent_scene=search` + `search_type=wiki` 筛出其 `agent_id`；关闭 Wiki 不会删除该服务，重新开启后原 `agent_id` 恢复可用。

> **注意**：对外统一使用 `chat`，内部映射为 `general`；`search` 内外一致。请勿直接传 `general`。

## API 列表

所有端点均为 **POST + JSON body**，路径前缀 `/api/v1/indices/rag/app/`。

| 操作 | 端点 | 关键入参 | 说明 |
| --- | --- | --- | --- |
| 创建 | `/app/create` | `agent_name`、`agent_scene`、`agent_config` | 初始状态 `draft`，版本 `beta`；名称同租户同场景唯一 |
| 更新 | `/app/update` | `agent_id`、`agent_version`、`agent_config` | 仅 `beta` 可改配置 |
| 发布 | `/app/deploy` | `agent_id`、`agent_version_desc` | beta → 数字版本，状态 `deployed` |
| 删除 | `/app/delete` | `agent_id` | 软删除，幂等 |
| 查询列表 | `/app/list` | `agent_scene`（必填）、过滤与分页参数 | 分页返回 |
| 查询详情 | `/app/get` | `agent_id`、`agent_version` | 不传版本返回全部版本 |
| 复制 | `/app/copy` | `agent_id` | 新 Agent 名称加 `copy_` 前缀 |

完整入口见 [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md)。

## 生命周期与状态

```text
create ─▶ draft / beta
            ├─ update（编辑草稿配置）
            ├─ deploy ─▶ deployed（版本号自增 1、2 …）
            │            ├─ 仅改描述 ─▶ update(agent_version_desc)
            │            ├─ 改配置 ─▶ update(beta) ─▶ deploy 新版本
            │            ├─ copy ─▶ 新 Agent（draft / beta）
            │            └─ delete ─▶ deleted
            └─ delete ─▶ deleted
```

状态取值：`draft`、`deployed`、`edited`（已发布后草稿被再次编辑）、`deleted`。list 接口按 `deployed` 过滤时会包含 `edited`。

## 关键参数

### 顶层请求字段

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `agent_name` | string | 最长 200 字符，同租户同场景唯一 |
| `agent_desc` | string | 最长 1000 字符 |
| `agent_scene` | string | `chat` / `search`，创建与 list 必填 |
| `agent_version` | string | 默认 `beta`；已发布版本为数字字符串 |
| `page_number` / `page_size` | integer | 默认 1 / 10，`page_size` 上限 100 |

### agent_config 常用字段与取值范围

| 字段 | 类型 | 范围 / 说明 |
| --- | --- | --- |
| `temperature` | number | [0, 2] |
| `max_num_llm_calls` | integer | [1, 30] |
| `max_completion_tokens` | integer | ≥ 1 |
| `session_file_max_parse_length` | integer | 须小于模型 `max_context_length` |
| `rerank_top_n`（顶层，search） | integer | [1, 20] |
| `enable_kb_router` / `kb_router_model` | boolean / string | 开启路由时模型必填且在白名单内 |
| `user_system_prompt` | string | chat 场景，置于 `agent_config` 顶层，透传不校验 |
| `enable_citation` / `enable_refusal` / `enable_anti_leak` / `enable_rich_text` / `enable_session_file` | boolean | 功能开关 |

> **注意**：自定义系统提示词的字段名是 `user_system_prompt`，**不是** `system_prompt`；长度与实际生效由下游运行时决定。

### kb_search_configs[] 元素

| 字段 | 类型 | 范围 / 说明 |
| --- | --- | --- |
| `id` | string | 关联知识库 Pipeline ID |
| `weight` | number | > 0，默认 1；控制台检索服务可配范围 0.5～2 |
| `credibility_level` | string | `low` / `medium` / `high`，缺省回填 `medium` |
| `dense_similarity_top_k` | integer | [1, 100] |
| `sparse_similarity_top_k` | integer | [0, 100] |
| `rerank_top_n` | integer | [1, 20] |
| `rerank_min_score` | number | [0, 1]，低于阈值的切片被过滤 |
| `search_filters` | array | 按知识库 schema 校验 |
| `rerank.model_name` | string | 如 `gte-rerank-hybrid` |
| `rerank.rerank_mode` | string | `qa` / `similar` / `custom` |
| `rerank.rerank_instruct` | string | 仅 `custom` 生效，最长 500 字符 |

`hybrid_rerank`（search 场景全局混排）子字段与 `rerank` 一致：`model_name`、`rerank_mode`、`rerank_instruct`。非 `custom` 模式下 `rerank_instruct` 会被自动清空。

> **注意**：`name`、`desc`、`knowledge_type` 等字段由系统从知识库自动回填，请求中传入会被忽略并覆盖。另外，get 接口返回的 `agent_config` 比写入时多出只读字段（如 `anti_leak_prompt`、`refusal_prompt`、`credibility_prompt`、`enable_thinking`、`enable_temperature`、`enable_credibility`、`enable_max_completion_tokens`、`session_file_parse_mode`，以及 `kb_search_configs[].enable_rewrite`），不要直接把 get 的响应体原样回灌到 create/update。

## 使用方式

### 鉴权与 Base URL

```text
BASE_URL = https://{workspace_id}.cn-beijing.maas.aliyuncs.com
Header:  Authorization: Bearer $BAILIAN_API_KEY
         Content-Type: application/json
```

`{workspace_id}` 为业务空间 ID。

### 典型流程：创建 → 发布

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
  -d '{"agent_id":"aid-8f3a1b2c4d5e6f70","agent_version_desc":"首版上线"}'
# → agent_version="1" / agent_status="deployed"
```

完整参数表与响应结构见 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) 与 [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md)。

### 修改已发布 Agent 的配置

已发布版本的 `agent_config` 不可直接改写，必须走「改草稿 → 再发布」两步，参见 [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md)：

```bash
# 1) 更新 beta 草稿（agent_version 省略即默认 beta）
curl -X POST "$BASE_URL/api/v1/indices/rag/app/update" ... \
  -d '{"agent_id":"aid-xxx","agent_config":{"temperature":0.7,"max_num_llm_calls":10}}'
# 2) 发布为新版本
curl -X POST "$BASE_URL/api/v1/indices/rag/app/deploy" ... \
  -d '{"agent_id":"aid-xxx","agent_version_desc":"调参与优化"}'
```

若只想修改某个已发布版本的说明文字，可在 update 中传入该版本号 + `agent_version_desc`，此时**只能**改描述。

### 查询与筛选

- 列表：`agent_scene` 必填，可叠加 `agent_status`、`agent_name`（模糊）、`agent_id`（精确）、`pipeline_id`、`search_type` 过滤，返回 `rows[]` 含 `pipeline_list`。用法见 [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md)。
- 详情：`agent_version` 传 `beta` 或数字版本号；不传则返回 `agent_details[]` 全部版本（含 `publish_time`、`publish_user`）。**不支持传 `"release"`**。

### 统一响应结构

```json
{
  "request_id": "...",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": { "agent_id": "aid-..." }
}
```

排查问题时请提供 `request_id`。失败时 `status=FAILED`、`success=false`，常见错误码为 HTTP 400 `Index.InvalidParameter`（参数缺失、类型错误或枚举取值非法，如 `agent_scene` 缺失、`search_type` 非 `chunk`/`wiki`）。

## 权限要求

写操作需要业务空间成员角色对应的知识库权限；读操作（list / get）仅需 API Key。

| 操作 | 所需权限 |
| --- | --- |
| create / copy | 知识库-创建 |
| update / deploy | 知识库-修改 |
| delete | 知识库-删除 |
| list / get | 仅需 API Key |

拥有 `知识库-操作(FullAccess)` 可执行全部写操作。返回 **403** 表示权限不足，需联系业务空间管理员调整角色。

## 限制与注意事项

- **配置只能改草稿**：`agent_config` 仅 `beta` 版本可写；已发布版本仅允许改 `agent_version_desc`。
- **search 场景检索参数需显式配置**：`rerank_min_score`、`rerank_top_n`、`dense_similarity_top_k`、`sparse_similarity_top_k` 虽在文档中标注为「否」（非必填），但缺失时发布后调用运行时会报缺参错误（如 `rerank_min_score is required`、`dense_similarity_top_k missing or invalid`）。建议 search 场景创建时一次性写全。
- **名称唯一性**：`agent_name` 在同租户同场景下唯一；copy 生成的名称自动加 `copy_` 前缀，多次复制同一 Agent 时需自行改名以避免冲突。
- **删除不可逆**：delete 为软删除且幂等（重复删除不报错），但 Agent 无法恢复，其 `agent_id` 不能再用于 `knowledge/search` / `knowledge/chat`。
- **并发发布**：deploy 底层通过 DB 唯一索引 + 冲突重试保证并发安全，版本号自增。
- **模型白名单**：`kb_router_model` 必须在平台白名单内；含 VL 知识库时混排模型只能选多模态模型。
- **权重差异**：`weight` 接口层要求 > 0，控制台知识检索服务限定 0.5～2，知识问答控制台当前不展示该参数——通过 API 设置超出控制台范围的值时，控制台侧展示/编辑行为可能与预期不一致。

## 来源文档

- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agents)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-overview)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-update)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-create)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-delete)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-list)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-get)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-copy)


