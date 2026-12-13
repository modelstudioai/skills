# rag api knowledge

百炼知识检索与问答 API 属于 **DashScope 应用网关**体系，通过 HTTP REST 调用，使用 API Key Bearer 鉴权，与 `CreateIndex` / `ListIndices` / `Retrieve` 等 OpenAPI RPC 接口不是同一套体系。它包含两个接口：**知识检索**（跨知识库联合语义检索，返回排序后的切片）和**知识问答**（基于知识库的 Agent 式问答，SSE 流式返回规划、工具调用、生成三阶段）。两者的检索/问答策略均在控制台预先配置并发布为服务实例，调用方只传意图与 `agent_id`。

## 接口概览

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) | `POST /api/v1/indices/knowledge/search` | 跨多个知识库联合语义检索，一次性返回按相关性排序的切片 |
| [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) | `POST /api/v2/apps/knowledge/chat` | 知识库智能问答，SSE 流式输出，含工具调用与引用切片 |

接口体系与鉴权总体说明见 [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md)。

## 鉴权与调用方式

- Base URL：`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，`{workspaceId}` 为业务空间 ID。
- 请求头：`Authorization: Bearer <API-Key>`、`Content-Type: application/json`；问答接口另需 `Accept: text/event-stream`。
- API Key 在控制台 API Key 页面获取，业务空间 ID 在业务空间管理页面获取。
- **前置条件**：必须先在控制台创建并**发布**对应服务（知识检索服务 / 知识问答服务），拿到 `agent_id`；未发布调用会报 Agent 未发布错误。多库权重、知识路由、混排模型等策略在控制台配置，不在请求中暴露。

> **注意**：`agent_id` 是服务实例 ID（形如 `aid-xxxx`），**不是**知识库 ID（`pipeline_id`）。误传知识库 ID 会返回 `RagAgentGroupNotExist`（`Agent application not found.`）。

## 知识检索：关键参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `agent_id` | string | 是 | 已发布的知识检索服务 ID，服务端据此加载 `agent_config` |
| `agent_version` | string | 否 | agent 版本 |
| `query` | string | 条件必填 | 文本意图；与 `images` 至少传一个，纯图搜可传空串 |
| `images` | array\<string> | 条件必填 | 图片 URL（须公网可访问），可与 `query` 同时传入实现多模态检索 |
| `kb_search_configs` | array\<object> | 否 | 按知识库指定运行时过滤条件 |
| `kb_search_configs[].id` | string | 是 | 知识库 ID，必须已绑定到该 agent，同一请求内不可重复 |
| `kb_search_configs[].search_filters` | array\<object> | 否 | 过滤条件数组 |

标准接口仅暴露以上字段，其余检索策略一律走离线 `agent_config`。

### search_filters 语法

支持三种维度，每个维度用独立 JSON 对象表达：

```json
"search_filters": [
  { "doc_id": ["file_abc_123", "file_def_456"] },
  { "tags": ["合同", "2024年"] },
  { "price": { "gte": 100, "lte": 500 } },
  { "name": { "like": "张%" } },
  { "_operator": "OR",
    "_conditions": [ { "status": "active" }, { "priority": { "gte": 5 } } ] }
]
```

约束（详见 [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md)）：

- 可过滤字段须在知识库入卷时声明于 `index_config.fields`，否则过滤不生效。
- 非结构化知识库仅允许 `tags`、`meta` 两种 key，数组长度 ≤ 1000；`search_filters` 总字节数 ≤ 80,000。
- **合并策略**：在线条件追加到离线 `search_filters` 末尾，两者 AND 生效，不是替换。若要“只用在线条件”，离线配置不要设置 filters。

### 响应结构

顶层以 `success`（boolean）为主判定，`code` / `status` / `status_code` / `message` 为辅助，`request_id` 用于排查。`data` 含 `total`（命中总数）、`nodes`（结果列表）、`cost_time`（毫秒）。

`data.nodes[]`：`score`（0~1 相关性）、`text`（按 `字段名: 值` 拼接的切片文本）、`metadata`。常用 metadata 字段：`doc_id`、`doc_name`、`title`、`hier_title`、`content`、`pipeline_id`、`page_number`、`doc_url`、`image_url` / `audio_url` / `video_url`、`_knowledge_type`、`_knowledge_scene`。

> **注意**：以 `_` 开头的字段（`_score`、`_rc_v_score`、`_rank_weight` 等）为内部打分字段，版本间可能变化，不要写进业务逻辑。表格型知识库还会额外返回业务列字段（如 `product_id`、`category`），不在文档字段表内。

### Wiki 检索

知识库开启 Wiki 后会自动创建 Wiki 检索服务，通过查询 Agent 列表（`agent_scene=search` + `search_type=wiki`）取其 `agent_id`，复用同一接口。检索类型在服务创建时确定，调用时不可切换。差异：

- `query` 必填，空串报 `InvalidParameter`。
- 不支持 `file_id_list`（空数组等同不传）、`doc_id`、`tags` 与自定义 meta；`search_filters` 仅支持 `page_type`、`folder_id`、`category_path`。
- `page_type` 取值：`SUMMARY` / `ENTITY` / `CONCEPT` / `INDEX` / `SYNTHESIS` / `COMPARISON`（大小写不敏感）；`folder_id` 空串表示根目录。
- 命中 `metadata.source_type` 为 `WIKI_PAGE`，返回 `wiki_page_id`、`slug`、`wiki_path`、`source_doc_ids`、`version` 等；`text` 仅由标题与摘要组成，**不保证完整正文**，关键内容需回溯 `source_doc_ids`。
- 过滤字段的**值**非法（如 `page_type` 拼错）不报错，而是返回空结果。
- 绑定的知识库未全部开启 Wiki 时报 `WikiNotEnabled`。

## 知识问答：关键参数

请求体三段：`input` / `parameters` / `stream`。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `input.messages` | array\<object> | 是 | DashScope 标准消息列表，`role` 为 `user` / `assistant` |
| `messages[].content` | string \| array | 是 | 纯文本传字符串；多模态传 ContentPart 数组（`{"type":"text",...}` / `{"type":"image_url",...}`） |
| `input.request_id` | string | 否 | 业务自定义请求 ID，回显在 `output.request_id` |
| `parameters.agent_options.agent_id` | string | 是 | 已发布的问答服务应用 ID |
| `parameters.agent_options.session_files` | array\<string> | 否 | 临时会话文件 ID，最多 10 个；需控制台开启文件预解析，ID 由 `addFile` 接口获取 |
| `parameters.agent_options.kb_search_configs` | array\<object> | 否 | 按知识库传入 `search_filters`（`tags` 过滤） |
| `parameters.agent_options.enable_cache_control` | boolean | 否 | 显式上下文缓存开关，默认 `false` |
| `stream` | boolean | 是 | **必须为 `true`**，当前版本仅支持流式 |

问答侧标签过滤要点（见 [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md)）：

- `search_filters` 必须放在 `kb_search_configs` 元素内，放请求顶层会被忽略；`id` 未绑定到该服务返回 HTTP 400 / `ParamValue.Error`。
- 非结构化知识库仅支持 `tags`、`meta`；`tags` 值必须是数组，传标量可能静默返回空结果。
- 同一条件内多标签为 OR，多个条件之间为 AND：`[{"tags":["A","B"]}]` = 命中任一；`[{"tags":["A"]},{"tags":["B"]}]` = 同时包含。
- 服务预设条件与请求条件 AND 生效，只能进一步收窄；传 `search_filters: []` 不会清除预设条件。

> **注意**：两个接口的过滤能力与配额不一致——知识检索支持 `doc_id`、自定义 meta、操作符与 OR 分组，非结构化数组上限 1000、总字节 80,000；知识问答文档仅描述 `tags` / `meta`，且每个知识库最多 20 个过滤条件。跨接口复用同一份过滤配置前请按各自文档校验。

### 流式阶段与事件

`output.choices` 长度恒为 1，关键状态在 `message.extra`：

| 字段 | 取值 |
| --- | --- |
| `group` | `planning` / `generating`（工具调用期间仍为 `planning`） |
| `step` | `planning` / `tool_calling` / `generating` |
| `step_change` | `plan_start` / `plan_end` / `tool_calling` / `tool_return` / `generation_start` / `generation_end`，进行中为空 |

- 以 `step` 为准，`step_change` 有时缺失。
- `tool_calling` 帧携带完整 `message.tool_calls`（`function.arguments` 是 JSON 字符串，需二次解析）；`tool_return` 帧 `role=tool`，结构化结果在 `additional_kwargs.extra_json.docs`，用 `tool_call_id` 关联触发帧。
- `generation_end` 帧 `finish_reason=stop`，携带最终 `usage`（`input_tokens` / `output_tokens` / `total_tokens` / `cached_tokens`）；普通片段不带 `usage`。
- 平台级 `request_id` 全流不变。

### 工具清单

| `function.name` | 用途 | arguments |
| --- | --- | --- |
| `semantic_search` | 知识库搜索 | `query`、`target_ids` |
| `obtain_file` | 取文件全文 | `file_id`、`max_tokens` |
| `execute_sql` | NL2SQL 查询 | `sql`、`knowledge_base_id` |
| `section_browse` | 章节预览（前 300 字） | `knowledge_base_id`、`file_id`、`section_path` |
| `section_peruse` | 章节精读 | 同上 + `max_tokens` |

`max_tokens` 为字符串形式数字（如 `"989482"`）；`target_ids` / `knowledge_base_id` 即 pipeline ID；`section_path` 用 `>` 分隔层级。一次请求可串联多个工具（如 `semantic_search` → `obtain_file`）。

### 上下文缓存与模型支持

同一请求只生效一种缓存模式：

| | 隐式缓存 | 显式缓存 |
| --- | --- | --- |
| 启用 | 模型支持则默认生效，无法关闭 | `enable_cache_control: true` |
| 命中确定性 | 不确定 | 前缀一致即命中 |
| 创建计费 | 输入单价 100% | 输入单价 125% |
| 命中计费 | 输入单价 20% | 输入单价 10% |
| 有效期 | 系统定期清理 | 5 分钟，命中后重置 |
| 最小长度 | 1024 Token | 1024 Token |

模型由平台侧配置决定，接口不暴露模型选择参数。文档列出的支持情况：`qwen3.8-max`（当前默认）、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus` 均支持两种缓存；`qwen3.6-plus` **仅支持显式缓存**。

- 收益最稳定的场景是**单请求内多轮检索与思考**（缓存断点随工具结果后移，不受 5 分钟有效期影响）；其次是多轮对话、长 System Prompt / 大表结构、同一长文档反复追问。
- 不划算场景：一次性短问答、前缀不足 1024 Token、间隔超 5 分钟的低频调用、多模态跨请求复用、每次换知识库/换服务配置。
- 显式缓存首次写入多付 25%，之后每次命中省 90%，**至少命中一次即总体更省**。
- 观测：终结帧 `usage.cached_tokens` 为本次请求内多轮模型调用的累计值；会话首轮必然为 0。

> **注意**：服务运行在 `qwen3.6-plus` 上时不开启 `enable_cache_control` 不会退化为隐式缓存兜底，而是完全没有缓存（`cached_tokens` 恒为 0），属模型能力限制。另：文档中“隐式命中率约为显式 75%”为内部实测参考值，非官方指标；计费比例与模型支持列表以官方上下文缓存文档及控制台账单为准。

## 使用示例

知识检索（向量检索 + 标签过滤）：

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

Wiki 检索只需换成 Wiki 类型 `agent_id` 与 Wiki 过滤字段：

```json
{
  "agent_id": "aid-wiki-xxxxxxxxxxxx",
  "query": "什么是混合检索",
  "kb_search_configs": [
    {"id": "kb_tech_001",
     "search_filters": [{"page_type": ["concept", "entity"]},
                        {"category_path": ["技术", "检索"]}]}
  ]
}
```

知识问答（开启显式缓存）：

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "input": {"messages": [{"role": "user", "content": "这几款酒的产区分别是什么？"}]},
    "parameters": {"agent_options": {"agent_id": "aid-xxxxxxxxxxxxxxxx", "enable_cache_control": true}},
    "stream": true
  }'
```

## 限制与注意事项

**限流**：按实例绑定的知识库（pipeline）维度限流，绑定多个知识库时取其中最低并发能力；旗舰版按 RCU 配置，1 RCU = 50 QPS。触发限流返回 HTTP 429、错误码 `THROTTLING.pipelineQPSLimit`，需退避重试。

> **注意**：标准版知识库的限流表述在文档间不一致——[知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) 仅写“每 10 秒最多 10 次请求”，而两篇接口文档写“1 QPS（接口表现为每 10 秒最多 10 次请求）”。二者对应的实际突发能力不同，压测与并发控制请以限流专页及实测为准。

**错误处理**：

- 检索接口失败时 `success=false`、`status=ERROR`，**始终校验 `success`，不要只看 HTTP 状态码**；排查时提供 `request_id`。
- `400 InvalidParameter` 覆盖多种参数错误，需读 `message` 定位，常见如 `agent_id is required`、`kb not bound to agent: {id}`、`duplicate kb id in kb_search_configs: {id}`、`search_filters total bytes must less than 80000`。
- `401 InvalidApiKey`：API Key 无效或缺失。
- 问答接口未绑定知识库返回 `ParamValue.Error`（HTTP 400），与检索接口的 `InvalidParameter` 命名不同，错误码处理需分接口适配。

**其他**：

- 问答接口平台不保存对话状态，不返回 `session_id`，每次请求需传完整 `messages` 历史；建议截断（如最近 10 轮）以免超出上下文窗口。
- `stream=false` 或缺省会导致问答请求失败。
- `session_files` 最多 10 个，且依赖控制台开启文件预解析，否则不生效。
- Wiki 检索返回的 `text` 非完整正文，涉及事实性回答请核对 `source_doc_ids` 指向的原始文档。

## 来源文档

- [知识检索与问答](../../raw/application-api-reference/rag-api/knowledge.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledge)
- [知识检索](../../raw/application-api-reference/rag-api/knowledge/knowledgesearch.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgesearch)
- [知识问答](../../raw/application-api-reference/rag-api/knowledge/knowledgechat.md) · [官网](https://help.aliyun.com/zh/model-studio/knowledgechat)


