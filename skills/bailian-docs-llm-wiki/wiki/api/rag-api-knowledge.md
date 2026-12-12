# rag api knowledge

百炼 RAG 知识类 API 提供两个 DashScope 应用网关接口：**知识检索**（跨知识库联合语义检索，返回排序切片）与**知识问答**（基于知识库的 Agent 问答，SSE 流式返回规划／工具调用／生成三阶段）。两者均通过 HTTP REST + API Key Bearer 鉴权调用，检索策略与模型配置在控制台的服务实例中预先发布，请求侧只传意图与少量运行时过滤参数。整体接口体系与定位见 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

## 接口概览

| 接口 | 路径 | 方法 | 响应形式 |
| --- | --- | --- | --- |
| 知识检索 | `/api/v1/indices/knowledge/search` | POST | 一次性 JSON |
| 知识问答 | `/api/v2/apps/knowledge/chat` | POST | SSE 流式（`text/event-stream`） |

两者属于 **DashScope 应用网关**，与 `CreateIndex`、`ListIndices`、`Retrieve` 等 OpenAPI RPC 接口不是同一套体系，不要混用鉴权方式。

## 鉴权与调用方式

```text
Host: {workspaceId}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer <API-Key>
Content-Type: application/json
```

- `{workspaceId}` 为业务空间 ID，在控制台「业务空间管理」获取；API Key 在控制台「API Key」页面获取。
- **前置条件**：必须先在控制台创建并**发布**对应服务，拿到 `agent_id`（检索服务在「知识检索服务」页面，问答服务在「知识问答服务」页面）。未发布会报 Agent 未发布错误。
- `agent_id` 是**服务实例 ID**，不是知识库 ID（`pipeline_id`）。误传知识库 ID 会返回 `RagAgentGroupNotExist`。

## 知识检索

详细参数与响应字段见 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `agent_id` | string | 是 | 已发布的检索服务 ID |
| `query` | string | 条件必填 | 文本意图；与 `images` 至少传一个，纯图搜可传空串 |
| `images` | array\<string\> | 条件必填 | 公网可访问的图片 URL，可与 `query` 同时传入做多模态检索 |
| `agent_version` | string | 否 | agent 版本 |
| `kb_search_configs` | array\<object\> | 否 | 按知识库的运行时过滤配置，元素含 `id` + `search_filters` |

多库权重、知识路由、混排模型等策略均在服务端 `agent_config` 中，**不在请求中暴露**。

### 运行时过滤 search_filters

- `kb_search_configs[].id` 必须是该 agent 已绑定的知识库，同一请求内不可重复，每个元素必须带 `id`。
- 在线条件**追加**到离线配置的 filters 末尾，两者 AND 生效，不是替换；若只想用在线条件，离线就不要配置 filters。
- 非结构化知识库仅允许 `tags`、`meta` 两种 key；`tags` 值必须是数组。
- 可过滤字段须在入卷时声明于 `index_config.fields`，否则过滤不生效。
- 同一条件内多标签为 OR，多个条件之间为 AND。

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

> **注意**：[知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) 的 `search_filters` 语法示例中出现了 `doc_id`、自定义字段、`gte/lte/like` 操作符与 `_operator: OR` 嵌套分组，但同文档又声明"非结构化知识库仅允许 `tags` 和 `meta`"。对非结构化（文档类）知识库请以 `tags`/`meta` 为准，其余写法仅适用于结构化/表格型知识库，使用前先小流量验证。

### 响应要点

- **以 `success` 字段作为主判定**，不要只看 HTTP 状态码；排查问题提供 `request_id`。
- `data.total` 命中总数、`data.nodes[]` 结果列表（按相关性排序）、`data.cost_time` 耗时（毫秒）。
- `nodes[].text` 为拼接好的切片文本，`nodes[].metadata` 含 `doc_id`、`doc_name`、`content`、`hier_title`、`page_number`、`pipeline_id` 等。
- 以 `_` 开头的字段（`_score`、`_rc_v_score`、`_rank_weight` 等）为内部打分字段，**版本间可能变化，不要写进业务逻辑**。

### Wiki 检索

知识库开启 Wiki 后会自动创建 Wiki 检索服务，通过「查询 Agent 列表」（`agent_scene=search` + `search_type=wiki`）取得其 `agent_id`，调用同一个 search 接口即可。检索类型在服务创建时确定，调用时不可切换。

- `query` 必填，空串报 `InvalidParameter`。
- 不支持 `file_id_list`（非空即报错），不支持 `doc_id`/`tags`/自定义 meta 过滤；`search_filters` 仅支持 `page_type`、`folder_id`、`category_path`。
- `page_type` 枚举：`SUMMARY`/`ENTITY`/`CONCEPT`/`INDEX`/`SYNTHESIS`/`COMPARISON`，大小写不敏感；**值拼错不报错，只返回空结果**。
- 命中结果 `metadata.source_type = WIKI_PAGE`，`text` 仅由标题+摘要组成，**不保证完整正文**，关键内容需回溯 `source_doc_ids`。
- 绑定知识库未全部开启 Wiki 时报 `WikiNotEnabled`。

## 知识问答

完整参数、SSE 帧结构与工具清单见 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)。

### 请求体结构

请求体分 `input` / `parameters` / `stream` 三部分：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `input.messages[]` | 是 | DashScope 标准格式，`role` 为 `user`/`assistant`，`content` 支持字符串或多模态 ContentPart 数组 |
| `input.request_id` | 否 | 业务自定义请求 ID，回显在 `output.request_id` |
| `parameters.agent_options.agent_id` | 是 | 已发布的问答服务 ID |
| `parameters.agent_options.session_files` | 否 | 临时会话文件 ID，最多 10 个，需控制台开启文件预解析；ID 由 `addFile` 接口获取 |
| `parameters.agent_options.enable_cache_control` | 否 | 显式上下文缓存开关，默认 `false` |
| `parameters.agent_options.kb_search_configs` | 否 | 按知识库的运行时标签过滤，结构同检索接口 |
| `stream` | 是 | **必须为 `true`**，当前版本仅支持流式；`false` 或不填直接失败 |

关键约束：

- 请求头需带 `Accept: text/event-stream`。
- **平台不保存对话状态**，多轮需自行回传完整 `messages`（建议截断到最近 10 轮），响应不返回 `session_id`。
- `search_filters` 必须放在 `kb_search_configs` 元素内，放顶层会被静默忽略；`id` 未绑定该服务返回 400 `ParamValue.Error`。
- 请求时条件与服务预设条件 AND 生效，只能收窄；传 `search_filters: []` 不会清除预设条件。

> **注意**：过滤条件数量上限两篇文档不一致——[知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) 写"每个知识库最多 20 个过滤条件"，[知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) 写"数组长度不超过 1000、总字节不超过 80000"。按接口分别取值，问答侧按 20 条设计更稳妥。

### SSE 阶段与帧解析

`output.choices` 长度恒为 1，阶段信息在 `message.extra`：

| 字段 | 取值 |
| --- | --- |
| `group` | `planning` / `generating`（工具调用期间 group 仍为 `planning`） |
| `step` | `planning` / `tool_calling` / `generating` |
| `step_change` | `plan_start` / `plan_end` / `tool_calling` / `tool_return` / `generation_start` / `generation_end` / 空 |

解析建议：

- **以 `step` 为准**，`step_change` 有时不返回。
- `tool_calling` 帧携带完整 `message.tool_calls`，其中 `function.arguments` 是 **JSON 字符串，需二次解析**。
- `tool_return` 帧 `role=tool`，结构化结果在 `additional_kwargs.extra_json`（检索类工具为 `docs` 切片数组），用 `tool_call_id` 关联触发帧。
- `usage` 只出现在 `tool_calling`、`generation_end` 等结算帧，普通片段不带。
- 尾包 `finish_reason = stop`。

### 内置工具

| `function.name` | 用途 | 关键 arguments |
| --- | --- | --- |
| `semantic_search` | 知识库语义搜索 | `query`、`target_ids` |
| `obtain_file` | 取文件全文 | `file_id`、`max_tokens` |
| `execute_sql` | NL2SQL 查询 | `sql`、`knowledge_base_id` |
| `section_browse` | 章节检索（前 300 字预览） | `knowledge_base_id`、`file_id`、`section_path` |
| `section_peruse` | 章节精读 | 同上 + `max_tokens` |

`max_tokens` 为**字符串形式的数字**；`target_ids`/`knowledge_base_id` 即 pipeline ID；`section_path` 用 `>` 分隔层级。一次请求可串联多个工具（如 `semantic_search` → `obtain_file`）。

## 上下文缓存与模型支持

问答链路适配 KV Cache，**同一请求只生效一种模式**：

| | 隐式缓存 | 显式缓存 |
| --- | --- | --- |
| 启用 | 模型支持则默认生效，无法关闭 | `enable_cache_control: true` |
| 命中确定性 | 不确定 | 前缀一致即命中 |
| 创建计费 | 输入单价 100% | 输入单价 125% |
| 命中计费 | 输入单价 20% | 输入单价 10% |
| 有效期 | 系统定期清理 | 5 分钟，命中后重置 |
| 最小长度 | 1024 Token | 1024 Token |

模型由平台侧配置决定，**接口不暴露模型选择参数**。原文列出的支持矩阵中，`qwen3.6-plus` 不支持隐式缓存——运行在该模型上时不开显式缓存则完全无缓存，`cached_tokens` 恒为 0。

> **注意**：[知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) 中的模型清单（qwen3.8-max / qwen3.8-flash / qwen4-max / qwen3.7-plus / qwen3.6-plus）与计费比例、5 分钟有效期均标注"以官方文档与控制台账单为准"，属易变信息；文中"隐式命中率约为显式 75%"为内部实测、非官方指标，不要作为容量或成本估算依据。

**开启建议**：

- 收益最大：单请求内多轮检索/思考（缓存断点随工具结果后移，不受 5 分钟有效期影响）。
- 推荐：多轮连续对话、长 System Prompt / 大表结构、同一长文档反复追问、对首包延迟敏感。
- 不划算：一次性单轮短问答、前缀不足 1024 Token、请求间隔 > 5 分钟、多模态跨请求复用、每次换知识库/换服务配置。
- 盈亏平衡：显式缓存只要发生**至少一次命中**，总成本即低于不用缓存。

观测方式：读终结帧 `usage.cached_tokens`（本次请求内多轮模型调用的**累计值**）。会话首轮必然为 0，属预期行为。

## 限流

按实例绑定的知识库（pipeline）维度限流，绑定多个知识库时**取其中最低并发能力**。旗舰版按 RCU 配置，1 RCU = 50 QPS。触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`，需退避重试。

> **注意**：标准版口径在原文中不自洽——[知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) 表述为"每 10 秒最多 10 次请求"，而 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) 与 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) 写作"1 QPS（接口表现为每 10 秒最多 10 次）"。1 QPS 与 10 次/10 秒并非等价，客户端建议按 **1 QPS 保守限速 + 429 指数退避**实现，实际配额以控制台与限流文档为准。

## 错误码与排查

| HTTP | 错误码 | 场景 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 检索接口参数错误（`agent_id`/`query` 缺失、kb 未绑定、kb id 重复、filters 超限或非法 key、Wiki 场景约束等） |
| 400 | `ParamValue.Error` | 问答接口 `kb_search_configs[].id` 未绑定到该问答服务 |
| 401 | `InvalidApiKey` | API Key 无效或缺失 |
| 429 | `THROTTLING.pipelineQPSLimit` | 触发 pipeline 维度限流 |
| — | `RagAgentGroupNotExist` | `agent_id` 传成了知识库 ID，或服务不存在 |
| — | `WikiNotEnabled` | 绑定知识库未全部开启 Wiki |

排查要点：

1. `InvalidParameter` 覆盖多种错误，**必须读 `message`** 才能定位（如 `kb not bound to agent: {id}`、`duplicate kb id in kb_search_configs: {id}`）。
2. 检索接口始终校验 `success`，不要只依赖 HTTP 状态码。
3. 保留 `request_id` 用于工单排查。

## 其他限制与注意事项

- **静默失败风险**：`tags` 传标量、Wiki `page_type` 拼写错误、过滤字段未在 `index_config.fields` 声明，这几类问题**不报错，只返回空结果**，不能靠接口报错发现，需在业务侧做结果校验。
- 问答接口 `stream=false` 直接失败，不要按非流式设计客户端。
- 临时会话文件最多 10 个，且依赖控制台开启文件预解析。
- 检索接口返回的表格型知识库会附带业务自定义字段（如 `product_id`、`category`），字段名随表结构变化，解析需容错。
- 检索接口请求参数表中未列出 `file_id_list`，但错误码表提到 Wiki 场景不支持该字段，说明存在未在标准参数表暴露的历史字段，新接入不要使用。

## 来源文档

- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)


