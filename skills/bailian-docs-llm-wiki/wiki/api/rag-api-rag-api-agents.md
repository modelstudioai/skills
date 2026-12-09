# rag api rag api agents

Knowledge（原 RAG）Agent 管理 API 提供 Agent 实例的全生命周期管理能力，涵盖创建、更新、发布、查询、复制和删除。Agent 是知识检索（`knowledge/search`）和知识问答（`knowledge/chat`）运行时服务的配置载体，通过 `agent_config` 承载模型选择、检索策略和安全策略等核心参数。开发者可通过本组 API 以代码方式完成全部管理操作，无需前往控制台手动配置。

## 场景与运行时关系

Agent 分为两种场景（`agent_scene`），对应不同的运行时 API：

| 场景 | 值 | 用途 | 运行时 API |
|------|------|------|------------|
| 知识问答 | `chat` | 配置问答模型、引用标注、拒答、防泄漏等 | `knowledge/chat` |
| 知识检索 | `search` | 配置多库路由、混排、检索参数等 | `knowledge/search` |

典型工作流：先通过管理 API 创建并发布 Agent，获取 `agent_id`，再将其传入运行时 API 发起检索或问答请求。详见 [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md)。

> **注意**：对外使用 `chat`（内部映射为 `general`）；`search` 内外一致。两种场景的 `agent_config` 结构不同。

## 生命周期

```
create → draft/beta
  ├─ update（编辑草稿配置）
  ├─ deploy → deployed（版本号自增：1, 2, ...）
  │    ├─ update（仅改版本描述）
  │    ├─ update + deploy（改配置后发布新版本）
  │    ├─ copy → 新 Agent（draft/beta）
  │    └─ delete → deleted
  └─ delete → deleted
```

- `agent_config` **仅允许修改 `beta` 草稿版本**。已发布版本只能修改 `agent_version_desc`。
- 删除为软删除，接口幂等（重复删除不报错），但**不可逆**。

## API 端点一览

所有端点均为 **POST + JSON body**，路径前缀 `/api/v1/indices/rag/app/`。

| 操作 | 端点 | 说明 |
|------|------|------|
| 创建 | `/app/create` | 新建 Agent，初始状态 `draft`，版本 `beta` |
| 更新 | `/app/update` | 修改名称、描述或草稿配置 |
| 发布 | `/app/deploy` | 将 beta 草稿发布为正式版本，版本号递增 |
| 删除 | `/app/delete` | 软删除，幂等 |
| 查询列表 | `/app/list` | 分页查询，支持按场景/状态/名称/Pipeline ID 过滤 |
| 查询详情 | `/app/get` | 获取完整信息，可指定版本号 |
| 复制 | `/app/copy` | 复制已有 Agent，生成新草稿（名称加 `copy_` 前缀） |

## 关键参数：agent_config

`agent_config` 的字段组成取决于场景。以下为核心参数摘要，完整字段定义见 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md)。

### chat 场景专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `agent_model` | string | 问答模型，如 `qwen3.7-plus`、`qwen3.6-plus` |
| `agent_policy` | string | `turbo`（极速模式）或 `agentic`（智能体模式） |
| `temperature` | number | 采样温度，[0, 2] |
| `max_num_llm_calls` | integer | 最大 LLM 调用次数，[1, 30] |
| `max_completion_tokens` | integer | 最大生成 token 数，≥1 |
| `enable_citation` | boolean | 引用标注 |
| `enable_refusal` | boolean | 拒答功能 |
| `enable_anti_leak` | boolean | 防泄漏 |
| `enable_rich_text` | boolean | 富文本输出 |
| `enable_session_file` | boolean | 会话文件 |
| `user_system_prompt` | string | 自定义系统提示词（注意字段名非 `system_prompt`） |

### search 场景专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `enable_kb_router` | boolean | 启用知识库路由 |
| `kb_router_model` | string | 路由模型（开启路由时必填，须在白名单内） |
| `rerank_top_n` | integer | 全局混排 Top N，[1, 20] |
| `hybrid_rerank` | object | 全局混排配置（model_name / rerank_mode / rerank_instruct） |

### 通用：kb_search_configs[]

每个元素关联一个知识库 Pipeline，核心字段：

| 参数 | 范围 | 说明 |
|------|------|------|
| `id` | — | 知识库 Pipeline ID |
| `weight` | >0（控制台 0.5~2） | 权重越大排序优先级越高 |
| `credibility_level` | low / medium / high | 可信度等级，默认 medium |
| `dense_similarity_top_k` | [1, 100] | 稠密检索 Top-K |
| `sparse_similarity_top_k` | [0, 100] | 稀疏检索 Top-K |
| `rerank_top_n` | [1, 20] | 重排序保留数量 |
| `rerank_min_score` | [0, 1] | 最低分数阈值 |
| `rerank.model_name` | — | 重排序模型，如 `gte-rerank-hybrid` |
| `rerank.rerank_mode` | qa / similar / custom | 重排序模式 |

> **注意**：search 场景下应显式配置 `rerank_min_score`、`rerank_top_n`、`dense_similarity_top_k`、`sparse_similarity_top_k` 等检索参数；缺失时服务发布后查询会报缺参错误（如 `rerank_min_score is required`）。参见 [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) 中的说明。

## 使用方式

### 鉴权与基础 URL

```
BASE_URL = https://{workspace_id}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer {BAILIAN_API_KEY}
Content-Type: application/json
```

### 典型流程示例

```bash
# 1. 创建 Agent
curl -X POST "$BASE_URL/api/v1/indices/rag/app/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_name": "客服问答助手",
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
# → 返回 agent_id, agent_status=draft

# 2. 发布
curl -X POST "$BASE_URL/api/v1/indices/rag/app/deploy" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "aid-xxx", "agent_version_desc": "首次发布"}'
# → agent_version=1, agent_status=deployed

# 3. 用 agent_id 调用运行时 knowledge/chat 或 knowledge/search
```

### 查询列表过滤

[查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) 支持 `search_type` 参数区分向量检索（`chunk`）和 Wiki 检索（`wiki`）。知识库开启 Wiki 后系统自动创建 Wiki 检索服务，可通过 `agent_scene=search` + `search_type=wiki` 筛出对应 `agent_id`。

## 权限要求

| 操作 | 所需权限 |
|------|----------|
| create / copy | 知识库-创建 |
| update / deploy | 知识库-修改 |
| delete | 知识库-删除 |
| list / get | 仅需 API Key |

拥有 `知识库-操作(FullAccess)` 可执行所有写操作。返回 403 时请联系业务空间管理员调整角色。

## 限制与注意事项

- **名称唯一性**：`agent_name` 在同租户同场景下唯一，最长 200 字符。
- **版本修改限制**：已发布版本的 `agent_config` 不可直接修改，必须先 update beta 草稿再 deploy 新版本。
- **删除不可逆**：删除后 `agent_id` 永久失效，无法用于运行时调用。
- **并发发布安全**：deploy 接口底层通过 DB 唯一索引 + 冲突重试保证并发安全。
- **系统回填字段**：`kb_search_configs` 中的 `name`、`desc`、`knowledge_type` 由系统从知识库自动回填，传入会被忽略覆盖。
- **混排模型约束**：含 VL（视觉语言）知识库时，`hybrid_rerank.model_name` 仅限多模态模型。
- **分页上限**：list 接口 `page_size` 上限 100。
- **get 接口不支持 `"release"`**：`agent_version` 只接受 `beta` 或具体数字版本号。

## 来源文档

- [Agent 管理](../../raw/application-api-reference/rag-api/rag-api-agents.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agents)
- [Agent 管理概述](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-overview)
- [创建 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-create.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-create)
- [更新 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-update.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-update)
- [删除 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-delete)
- [发布 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-deploy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-deploy)
- [查询 Agent 详情](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-get.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-get)
- [查询 Agent 列表](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-list)
- [复制 Agent](../../raw/application-api-reference/rag-api/rag-api-agents/rag-api-agent-copy.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-agent-copy)


