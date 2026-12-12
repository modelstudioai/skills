# rag api rag api agents

Agent 管理 API 是 Knowledge（原 RAG）Agent 实例的全生命周期管理接口，覆盖创建、更新、发布、删除、查询与复制。Agent 是知识检索（`knowledge/search`）与知识问答（`knowledge/chat`）的运行主体，`agent_config` 承载模型与检索策略；管理 API 产出 `agent_id`，运行时 API 凭该 ID 发起检索或问答。所有接口均为 `POST` + JSON body，路径前缀 `/api/v1/indices/rag/app/`。

## 场景与支持的模型

Agent 通过 `agent_scene` 区分两种场景，二者的 `agent_config` 结构不同（见 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)）：

| 场景 | 值 | 配置重点 | 对应运行时 API |
| --- | --- | --- | --- |
| 知识问答 | `chat` | 问答模型、引用标注、拒答、防泄漏 | `knowledge/chat` |
| 知识检索 | `search` | 多库路由、混排、检索参数 | `knowledge/search` |

- `chat` 对外使用，内部映射为 `general`；`search` 内外一致。
- 问答/路由模型：`agent_model`、`kb_router_model`，示例值 `qwen3.7-plus`、`qwen3.6-plus`；`kb_router_model` 须在平台白名单内。
- 排序模型：`rerank.model_name` / `hybrid_rerank.model_name`，示例 `gte-rerank-hybrid`；知识库含 VL（多模态）时混排仅限多模态模型。
- 执行策略 `agent_policy`：`turbo`（极速模式）或 `agentic`（智能体模式）。

## API 列表与生命周期

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /app/create` | 新建 Agent，状态 `draft`、版本 `beta` |
| 更新 | `POST /app/update` | 改名称/描述/草稿配置 |
| 发布 | `POST /app/deploy` | `beta` 草稿发布为数字版本，状态 `deployed` |
| 删除 | `POST /app/delete` | 软删除，状态 `deleted`，幂等 |
| 列表 | `POST /app/list` | 分页 + 条件过滤 |
| 详情 | `POST /app/get` | 返回各版本配置，可指定版本 |
| 复制 | `POST /app/copy` | 生成新草稿，名称加 `copy_` 前缀 |

```text
create ─▶ draft/beta
            ├─ update（改草稿配置）
            ├─ deploy ─▶ deployed（版本号自增 1、2 …）
            │             ├─ 仅改描述 ─▶ update(agent_version_desc)
            │             ├─ 改配置 ─▶ update(beta) ─▶ deploy
            │             ├─ copy ─▶ 新 Agent（draft/beta）
            │             └─ delete ─▶ deleted
            └─ delete ─▶ deleted
```

完整入口见 [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md)。

## 关键参数

### 顶层请求字段

| 字段 | 适用接口 | 说明 |
| --- | --- | --- |
| `agent_id` | update/deploy/delete/get/copy | Agent ID |
| `agent_name` | create/update | ≤ 200 字符，同租户同场景唯一 |
| `agent_desc` | create/update | ≤ 1000 字符 |
| `agent_scene` | create（必填）、list（必填） | `chat` / `search` |
| `agent_version` | update/get | 默认 `beta`；get 不传返回全部版本 |
| `agent_version_desc` | update/deploy | 版本描述 |
| `agent_config` | create/update | 不传则用默认配置 |

### agent_config 常用字段

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `agent_model` | string | 问答模型名 |
| `agent_policy` | string | `turbo` / `agentic` |
| `temperature` | number | [0, 2] |
| `max_completion_tokens` | integer | ≥ 1 |
| `max_num_llm_calls` | integer | [1, 30] |
| `session_file_max_parse_length` | integer | 须小于模型 `max_context_length` |
| `enable_session_file` / `enable_refusal` / `enable_anti_leak` / `enable_rich_text` / `enable_citation` | boolean | chat 场景开关 |
| `user_system_prompt` | string | chat 场景自定义系统提示词，置于 `agent_config` 顶层，透传不校验；字段名不是 `system_prompt` |
| `enable_kb_router` / `kb_router_model` | boolean / string | search 场景；开启路由时模型必填 |
| `rerank_top_n` | integer | search 场景全局混排 Top N，[1, 20] |
| `hybrid_rerank` | object | `model_name`、`rerank_mode`、`rerank_instruct` |
| `kb_search_configs` | array | 知识库检索配置列表 |

### kb_search_configs[] 元素

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `id` | string | 知识库 Pipeline ID |
| `weight` | number | 默认 1，须 > 0；控制台检索服务可配 0.5～2 |
| `credibility_level` | string | `low` / `medium` / `high`，默认回填 `medium` |
| `dense_similarity_top_k` | integer | [1, 100] |
| `sparse_similarity_top_k` | integer | [0, 100] |
| `rerank_top_n` | integer | [1, 20] |
| `rerank_min_score` | number | [0, 1]，低于阈值的切片被过滤 |
| `rerank` | object | `model_name`、`rerank_mode`（`qa`/`similar`/`custom`）、`rerank_instruct`（≤ 500 字符，仅 `custom` 生效） |
| `search_filters` | array | 按知识库 schema 校验 |

字段全表与示例见 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) 与 [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md)。

> **注意**：`kb_search_configs[]` 中的检索参数在文档表格里标注为"否"（非必填），但 `search` 场景下若缺失 `rerank_min_score`、`rerank_top_n`、`dense_similarity_top_k`、`sparse_similarity_top_k`，发布后查询会报缺参错误（如 `rerank_min_score is required`）。search 场景请显式配置这些参数。

> **注意**：[查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) 的响应包含 create/update 请求表中未列出的字段（`anti_leak_prompt`、`refusal_prompt`、`credibility_prompt`、`enable_thinking`、`enable_temperature`、`enable_credibility`、`session_file_parse_mode`，以及 `kb_search_configs[].name`/`desc`/`enable_rewrite`）。这些字段以查询结果为准，不要假定可直接写入；`name`、`desc`、`knowledge_type` 由系统从知识库回填，传入会被忽略覆盖。

## 使用方式

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`workspace_id` 为业务空间 ID），鉴权用 `Authorization: Bearer $BAILIAN_API_KEY`。

典型链路：create → update（调参）→ deploy → 取 `agent_id` 调用 `knowledge/chat` 或 `knowledge/search`。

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

# 2. 发布草稿，得到数字版本
curl -X POST "$BASE_URL/api/v1/indices/rag/app/deploy" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "aid-xxxx", "agent_version_desc": "首次发布"}'
```

### 列表过滤与 Wiki 检索

`list` 支持 `agent_status`、`agent_name`（模糊）、`agent_id`（精确）、`pipeline_id`、`search_type` 过滤，`page_number` 默认 1，`page_size` 默认 10、上限 100。

知识库开启 Wiki 后系统会自动创建 Wiki 检索服务，用 `agent_scene=search` + `search_type=wiki`（可加 `pipeline_id`）筛出其 `agent_id`：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/app/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_scene": "search", "search_type": "wiki", "page_number": 1, "page_size": 20}'
```

关闭 Wiki 不会删除已创建的 Wiki 检索服务，重新开启后原 `agent_id` 恢复可用。详见 [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md)。

## 权限要求

写操作需业务空间成员角色授予的知识库权限；读操作（list / get）仅需 API Key。

| 操作 | 权限 |
| --- | --- |
| create / copy | 知识库-创建 |
| update / deploy | 知识库-修改 |
| delete | 知识库-删除 |

拥有 `知识库-操作(FullAccess)` 可执行全部写操作。返回 403 表示权限不足，需联系业务空间管理员调整角色。

## 限制和注意事项

- **配置只能改草稿**：`agent_config` 仅 `beta` 版本可改；传已发布版本号时只能改 `agent_version_desc`。改已发布配置须 update(beta) → deploy 发新版本（见 [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md)）。
- **版本号取值**：`get` 的 `agent_version` 只接受 `beta` 或数字，不支持 `"release"`。
- **删除不可逆**：软删除后状态 `deleted`，`agent_id` 不能再用于 `knowledge/search` / `knowledge/chat`；接口幂等，重复删除不报错（见 [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md)）。
- **命名唯一性**：`agent_name` 在同租户同场景下唯一；`copy` 自动加 `copy_` 前缀，复制多次需自行改名避免冲突。
- **rerank_instruct 清空规则**：`rerank_mode` 非 `custom` 时，`rerank_instruct` 会被自动清空（`rerank` 与 `hybrid_rerank` 同规则）。
- **并发发布**：deploy 底层通过 DB 唯一索引 + 冲突重试保证并发安全。
- **错误码**：参数问题统一返回 400 `Index.InvalidParameter`；排查时提供响应中的 `request_id`。

> **注意**：`list` 的 `agent_status` 过滤值文档写为 `draft` / `deployed`（含 `edited`）/ `deleted`，而响应 `rows[].agent_status` 可能直接返回 `edited`。按 `deployed` 过滤时结果可能包含 `edited` 记录，客户端需自行判断。

> **注意**：`weight` 的取值约束在 API 侧为"大于 0"，控制台知识检索服务限制为 0.5～2，知识问答控制台当前不展示该参数。通过 API 设置超出 0.5～2 的值可能与控制台展示不一致，建议保持在该区间内。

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


