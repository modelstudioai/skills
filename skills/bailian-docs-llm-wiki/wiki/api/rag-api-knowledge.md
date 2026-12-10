# rag api knowledge

百炼知识检索与问答 API 属于 **DashScope 应用网关**体系，通过 HTTP REST 调用、API Key Bearer 鉴权，提供「知识检索」（跨知识库联合语义检索，返回排序切片）与「知识问答」（基于知识库的 SSE 流式智能问答）两个接口。两者均要求先在控制台创建并**发布**对应的服务实例，调用时只传检索意图与 `agent_id`，检索/问答策略在控制台侧配置。本页汇总接口路径、关键参数、响应结构与限流、缓存等开发者需要关注的约束，详见 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

## 接口概览

| 接口 | 路径 | 说明 |
| --- | --- | --- |
| 知识检索 | `POST /api/v1/indices/knowledge/search` | 跨多个知识库联合语义检索，返回按相关性排序的切片；同一接口也用于 Wiki 检索 |
| 知识问答 | `POST /api/v2/apps/knowledge/chat` | 基于知识库的问答，SSE 流式输出规划 → 工具调用 → 生成三阶段 |

> **注意**：本体系与 OpenAPI 的 RPC 接口（`CreateIndex`、`ListIndices`、`Retrieve` 等）不同，不要混用鉴权方式与 Endpoint。

## 鉴权与调用方式

- Base URL：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，`{workspaceId}` 为业务空间 ID。
- 请求头：`Authorization: Bearer <API-Key>`、`Content-Type: application/json`；问答接口额外需要 `Accept: text/event-stream`。
- API Key 在控制台 API Key 页面获取，业务空间 ID 在业务空间管理页面获取。
- 前置条件：在控制台「知识检索服务」/「知识问答服务」页面创建并发布服务，拿到 `agent_id`；未发布时返回 Agent 未发布错误。

> **注意**：`agent_id` 是**服务实例 ID**，不是知识库 ID（`pipeline_id`）。误传知识库 ID 会返回 `RagAgentGroupNotExist`（`Agent application not found.`）。

## 知识检索

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `agent_id` | string | 是 | 已发布的知识检索服务 ID |
| `query` | string | 条件必填 | 文本检索意图；与 `images` 至少传一个，纯图搜可传空串 |
| `images` | array\<string> | 条件必填 | 图片 URL（须公网可访问），可与 `query` 同时传入做多模态检索 |
| `agent_version` | string | 否 | agent 版本 |
| `kb_search_configs` | array\<object> | 否 | 按知识库指定运行时过滤条件 |

其余检索策略（多库权重、知识路由、混排模型及模式等）保存在服务端 `agent_config`，**不在请求中暴露**。

### kb_search_configs 与过滤语法

- `kb_search_configs[].id`：必须是该 agent 已绑定的知识库 ID，同一请求内不可重复。
- `search_filters`：JSON 对象数组，支持 `doc_id`（支持多值 IN）、`tags`、自定义 meta 字段，以及操作符（`gte`/`lte`/`like`）与 `_operator: OR` + `_conditions` 嵌套分组。
- **合并策略**：在线条件追加到离线 `search_filters` 末尾，两者 AND 生效，不是替换；若只想用在线条件，离线不要配置 filters。
- 可过滤字段须在入卷时声明于 `index_config.fields`，否则过滤不生效。

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "aid-xxxxxxxxxxxxxxxx",
    "query": "推荐一件适合秋冬的运动夹克",
    "kb_search_configs": [
      {"id": "kb_product_001", "search_filters": [{"tags": ["秋冬", "运动"]}]}
    ]
  }'
```

### 响应结构

顶层以 `success`（boolean）作为**主判定**，不要只看 HTTP 状态码；`request_id` 用于日志排查。`data` 含 `total`（命中总数）、`nodes`（结果列表）、`cost_time`（毫秒）。

`data.nodes[]`：`score`（0~1 相关性）、`text`（按 `字段名: 值` 拼接的切片文本）、`metadata`（`doc_id`、`doc_name`、`title`、`hier_title`、`content`、`image_url`/`audio_url`/`video_url`、`pipeline_id`、`page_number`、`doc_url` 等）。表格型知识库还会返回业务表字段。

> **注意**：`metadata` 中以 `_` 开头的字段（`_score`、`_rc_v_score`、`_rank_weight` 等）为内部打分字段，版本间可能变化，不要写进业务逻辑。

### Wiki 检索

知识库开启 Wiki 后会自动创建 Wiki 检索服务，通过「查询 Agent 列表」（`agent_scene=search` + `search_type=wiki`）取得其 `agent_id`，仍调用同一接口。检索类型在服务创建时确定，调用时不可切换。差异：

- `query` 必填，空串报 `InvalidParameter`。
- 不支持 `file_id_list`（空数组等同不传）、`doc_id`、`tags` 与自定义元数据过滤；`search_filters` 仅支持 `page_type`（`SUMMARY`/`ENTITY`/`CONCEPT`/`INDEX`/`SYNTHESIS`/`COMPARISON`，大小写不敏感）、`folder_id`（空串为根目录）、`category_path`。
- 结果 `metadata.source_type` 为 `WIKI_PAGE`，返回 `wiki_page_id`、`title`、`summary`、`slug`、`wiki_path`、`source_doc_ids`、`version` 等；`text` 仅由标题与摘要组成，**不保证完整正文**，关键内容需回溯 `source_doc_ids`。
- 过滤字段的**值**非法（如 `page_type` 拼错）不报错，而是返回空结果。
- 绑定的知识库未全部开启 Wiki 时报 `WikiNotEnabled`。

完整参数与错误场景见 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。

## 知识问答

### 请求体结构

请求体分 `input` / `parameters` / `stream` 三部分：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `input.messages` | 是 | DashScope 标准消息列表，`role` 为 `user`/`assistant`，`content` 支持字符串或多模态 ContentPart 数组 |
| `input.request_id` | 否 | 业务自定义请求 ID，回显在 `output.request_id` |
| `parameters.agent_options.agent_id` | 是 | 已发布的问答服务 ID |
| `parameters.agent_options.session_files` | 否 | 会话临时文件 ID，最多 10 个；需控制台开启文件预解析，文件 ID 由 `addFile` 接口获取 |
| `parameters.agent_options.kb_search_configs` | 否 | 按知识库传入 `search_filters`（`tags` 过滤） |
| `parameters.agent_options.enable_cache_control` | 否 | 显式上下文缓存开关，默认 `false` |
| `stream` | 是 | **必须为 `true`**，当前版本仅支持流式；`false` 或不填请求失败 |

多轮上下文由调用方维护：平台不保存对话状态，不返回 `session_id`，每次需传完整 `messages`（建议截断到最近约 10 轮）。

标签过滤要点：`search_filters` 必须放在 `kb_search_configs` 元素内，顶层传入会被忽略；`tags` 值必须是数组（传标量可能静默返回空结果）；同一条件内多标签为 OR，多个条件之间为 AND；与服务预设条件 AND 生效，传 `search_filters: []` 不会清除预设条件。

### SSE 阶段与关键字段

`output.choices` 长度恒为 1，阶段信息在 `message.extra`：

- `group`：`planning` / `generating`（工具调用期间 `group` 仍为 `planning`）。
- `step`：`planning` / `tool_calling` / `generating`，**以此字段为准**（`step_change` 可能缺失）。
- `step_change`：`plan_start` / `plan_end` / `tool_calling` / `tool_return` / `generation_start` / `generation_end`。

工具调用帧携带 `message.tool_calls`（`function.arguments` 是 JSON 字符串，需二次解析）；`tool_return` 帧 `role=tool`，结构化结果在 `additional_kwargs.extra_json.docs`，用 `tool_call_id` 关联触发帧。尾帧 `finish_reason=stop`。`usage`（`input_tokens`/`output_tokens`/`total_tokens`/`cached_tokens`）仅出现在 `tool_calling`、`generation_end` 等结算帧。

可用工具：

| function.name | 用途 | 主要 arguments |
| --- | --- | --- |
| `semantic_search` | 知识库搜索 | `query`、`target_ids` |
| `obtain_file` | 获取文件全文 | `file_id`、`max_tokens` |
| `execute_sql` | NL2SQL 查询 | `sql`、`knowledge_base_id` |
| `section_browse` | 章节预览（前 300 字） | `knowledge_base_id`、`file_id`、`section_path` |
| `section_peruse` | 章节精读 | 同上 + `max_tokens` |

`max_tokens` 为字符串形式数字；`section_path` 以 `>` 分隔层级；一次请求可串联多个工具。

### 上下文缓存

同一请求只生效一种缓存模式：

| | 隐式缓存 | 显式缓存 |
| --- | --- | --- |
| 启用 | 模型支持则默认生效，无法关闭 | `enable_cache_control: true` |
| 命中确定性 | 不确定 | 前缀一致即命中 |
| 创建计费 | 输入单价 100% | 输入单价 125% |
| 命中计费 | 输入单价 20% | 输入单价 10% |
| 有效期 | 系统定期清理 | 5 分钟，命中后重置 |
| 最小长度 | 1024 Token | 1024 Token |

模型由平台侧配置决定，接口不暴露模型选择参数。文档列出的可选模型中，仅 **qwen3.6-plus 不支持隐式缓存**——运行在该模型上且不开显式缓存时 `cached_tokens` 恒为 0，属模型能力限制而非接口异常。

收益判断：显式缓存首次写入多付 25%，之后每次命中省 90%，**至少命中一次即优于不用缓存**。单请求内多轮检索/思考的收益最稳定；跨请求适合多轮对话、长 System Prompt / 大表结构、长文档反复追问。不建议开启的场景：一次性短问答、前缀不足 1024 Token、请求间隔超 5 分钟、多模态文档的跨请求复用、频繁更换知识库或服务配置。

观测：终结帧 `usage.cached_tokens` 为本次请求内多轮模型调用的累计命中量；会话首轮必然为 0，第二轮起应大于 0。

完整字段与示例见 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

## 限流

按实例绑定的知识库（pipeline）维度限流；绑定多个知识库时取其中**最低**并发能力。触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`，应稍后重试。

- 标准版知识库：1 QPS。
- 旗舰版知识库：按 RCU 配置，1 RCU = 50 QPS。

> **注意**：关于标准版限额，[知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) 表述为「每 10 秒最多 10 次请求」，而 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) 与 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) 表述为「1 QPS（接口表现为每 10 秒最多 10 次请求）」。两种口径不等价（1 QPS ≠ 10 秒 10 次的突发允许量），实际请以限流规则文档与线上返回为准，客户端建议按 1 QPS 平滑发送并实现 429 退避重试。

## 限制与注意事项

- **错误码口径不统一**：知识检索参数错误统一返回 `InvalidParameter`（需读 `message` 定位，如 `kb not bound to agent: {id}`、`duplicate kb id in kb_search_configs: {id}`）；知识问答中知识库未绑定返回 HTTP 400 + `ParamValue.Error`。鉴权失败为 401 `InvalidApiKey`。
- **过滤条件上限不一致**：知识检索侧 `search_filters` 总字节数 ≤ 80,000，非结构化知识库仅允许 `tags`/`meta` 两种 key、数组长度 ≤ 1,000；知识问答侧文档规定每个知识库最多 20 个过滤条件。跨接口复用同一套过滤配置时需按更严格的一侧裁剪。
- 检索策略、模型选择均在控制台/Agent 配置侧，请求不可覆盖；调用方只传意图与过滤条件。
- 未发布服务、`agent_id` 与知识库 ID 混用是最常见的接入错误。
- Wiki 检索的 `text` 非完整正文，引用前须核对来源文档。
- 问答必须流式消费，客户端需处理 SSE 分片、空 `content` 边界帧与缺失的 `step_change`。

## 来源文档

- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)


