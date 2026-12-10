# rag api knowledge

百炼平台的知识检索与问答 API 属于 DashScope 应用网关体系，提供两个核心接口：跨知识库的联合语义检索（知识检索）和基于知识库的流式智能问答（知识问答）。两者均通过 HTTP REST 调用，使用 API Key Bearer 鉴权，适用于需要在应用中集成 RAG 能力的开发者。本文汇总接口能力、关键参数、调用方式及限制事项。

## 接口概览

| 接口 | 路径 | 功能 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 跨多个知识库执行联合语义检索，返回按相关性排序的切片 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | 基于知识库的智能问答，SSE 流式输出规划→工具调用→生成三阶段结果 |

详细接口定义参见 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

> **注意**：这套接口与 OpenAPI 体系的 RPC 接口（如 `CreateIndex`、`ListIndices`、`Retrieve`）不同，不要混用鉴权方式和 Base URL。

## 鉴权与 Base URL

所有请求须满足：

- **Base URL**：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，其中 `{workspaceId}` 为业务空间 ID。
- **请求头**：`Authorization: Bearer <API-Key>`。
- API Key 在控制台 [API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key) 获取；业务空间 ID 在控制台[业务空间管理](https://bailian.console.aliyun.com/cn-beijing?tab=globalset#/efm/business_management)获取。

## 知识检索接口

### 前置条件

调用前须在控制台创建并发布**知识检索服务**，获取服务 ID（`agent_id`）。检索策略（多库权重、知识路由、混排模型等）预先在控制台配置并发布，调用方只需传入检索意图与 `agent_id`。未发布时返回 Agent 未发布错误。

### 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `agent_id` | string | 是 | 知识检索服务实例 ID，**不是**知识库 ID（`pipeline_id`） |
| `query` | string | 条件必填 | 文本检索意图，与 `images` 至少传一个 |
| `images` | array\<string\> | 条件必填 | 图片 URL 数组（须公网可访问），支持多模态检索 |
| `kb_search_configs` | array\<object\> | 否 | 按知识库指定运行时过滤条件 |

`kb_search_configs` 中每个元素包含 `id`（已绑定的知识库 ID）和 `search_filters`（过滤条件数组）。过滤支持三种维度：

```json
"search_filters": [
  {"doc_id": ["file_abc_123", "file_def_456"]},
  {"tags": ["合同", "2024年"]},
  {"price": {"gte": 100, "lte": 500}}
]
```

在线传入的 `search_filters` 会追加到离线配置末尾（AND 关系），而非替换。完整参数与过滤语法见 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。

### 响应结构

以 `success` 字段判断成功与否。`data.nodes[]` 按相关性排序，每个节点包含：

- `score`：相关性分数（0–1）
- `text`：拼接好的切片文本
- `metadata`：含 `doc_id`、`doc_name`、`content`、`pipeline_id` 等元数据

> **注意**：以 `_` 开头的 metadata 字段（如 `_score`、`_rc_v_score`）为内部打分字段，版本间可能变化，不要写进业务逻辑。

### Wiki 检索

知识库开启 Wiki 后，系统自动创建对应的 Wiki 检索服务。使用同一接口，但 `agent_id` 需换成 Wiki 类型的服务 ID。差异点：

- `query` 必填，不可为空串
- `search_filters` 仅支持 `page_type`、`folder_id`、`category_path`，不支持 `doc_id`、`tags`
- 返回的 `text` 由页面标题和摘要组成，不保证完整正文

## 知识问答接口

### 前置条件

须在控制台创建并发布**知识问答服务**，获取应用 ID（`agent_id`）。

### 关键请求参数

请求体分 `input`、`parameters`、`stream` 三部分：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `input.messages` | array\<object\> | 是 | 对话消息列表，每次需传完整历史（平台不保存状态） |
| `parameters.agent_options.agent_id` | string | 是 | 问答服务应用 ID |
| `parameters.agent_options.session_files` | array\<string\> | 否 | 临时文件 ID 列表，最多 10 个，需先开启文件预解析 |
| `parameters.agent_options.enable_cache_control` | boolean | 否 | 开启显式上下文缓存，默认 `false` |
| `parameters.agent_options.kb_search_configs` | array\<object\> | 否 | 按知识库设置标签过滤 |
| `stream` | boolean | 是 | **必须为 `true`**，当前仅支持流式响应 |

完整参数定义与流式响应结构见 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

### 流式响应阶段

SSE 流依次输出三个阶段，通过 `message.extra.step` 区分：

| step | group | 说明 |
| --- | --- | --- |
| `planning` | planning | 规划阶段，`content` 为规划文本流 |
| `tool_calling` | planning | 工具调用，携带 `tool_calls` 和工具返回的检索结果 |
| `generating` | generating | 最终回答文本流，尾包 `finish_reason` 为 `stop` |

可用工具包括 `semantic_search`（知识库搜索）、`obtain_file`（获取文件全文）、`execute_sql`（NL2SQL）、`section_browse`（章节检索）、`section_peruse`（章节精读）。

### 上下文缓存

问答链路支持隐式和显式两种 KV Cache 模式，**同一请求只生效一种**：

| 维度 | 隐式缓存 | 显式缓存 |
| --- | --- | --- |
| 启用方式 | 模型支持则默认生效 | `enable_cache_control: true` |
| 命中确定性 | 不确定 | 前缀一致即命中 |
| 创建计费 | 输入单价 100% | 输入单价 125% |
| 命中计费 | 输入单价 20% | 输入单价 10% |
| 有效期 | 不确定 | 5 分钟，命中后重置 |
| 最小长度 | 1024 Token | 1024 Token |

> **注意**：qwen3.6-plus 不支持隐式缓存。运行在该模型上时，不开启 `enable_cache_control` 将完全没有缓存生效，`cached_tokens` 始终为 0。其他支持的模型（qwen3.8-max、qwen3.8-flash、qwen4-max、qwen3.7-plus）均同时支持两种缓存。

**推荐开启显式缓存的场景**：单请求内多次检索与思考（收益最稳定）、多轮连续对话、长 System Prompt / 大表结构场景。

**不建议开启的场景**：一次性单轮短问答、前缀不足 1024 Token、请求间隔超过 5 分钟的低频调用。

通过响应终结帧 `usage.cached_tokens` 查看缓存命中量。

## 限流规则

两个接口共享相同的限流机制：

- 按实例绑定的**知识库（pipeline）维度**限流
- 绑定多个知识库时，取其中**最低并发能力**
- 标准版知识库：1 QPS（表现为每 10 秒最多 10 次请求）
- 旗舰版知识库：按 RCU 配置，1 RCU = 50 QPS
- 触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`

## 常见错误与注意事项

1. **`agent_id` 与 `pipeline_id` 混淆**：`agent_id` 是检索/问答服务 ID，误传知识库 ID 会报 `RagAgentGroupNotExist`。
2. **过滤条件位置**：知识问答的 `search_filters` 必须放在 `kb_search_configs` 元素内，顶层传入会被忽略。
3. **非结构化知识库过滤限制**：仅允许 `tags` 和 `meta` 两种 key；`tags` 值必须为数组，传标量可能静默返回空结果。
4. **多轮对话无状态**：知识问答平台不保存对话历史，每次请求需传完整 `messages`，建议限制最近 10 轮。
5. **`stream` 必须为 `true`**：知识问答当前版本仅支持流式，`false` 或不填会导致请求失败。
6. **始终以 `success` 字段判定结果**（知识检索），不要仅依赖 HTTP 状态码；排查问题时提供 `request_id`。

## 来源文档

- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)


