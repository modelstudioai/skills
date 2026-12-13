# 知识库与记忆库对比：RAG 检索与长期记忆如何选

## 为什么需要这次对比

百炼 Agent Context 下有两类容易被混淆的"上下文供给"服务：**知识库（Knowledge，原 RAG）** 与 **记忆库（Memory，长期记忆）**。两者都能"把额外信息塞进 Prompt"，都提供语义检索接口，甚至都支持 Rerank 与 Query 改写，因此在方案设计阶段经常被当作可互相替代的选项。

但它们解决的是两个不同问题：

- 知识库回答的是 **"世界/企业是什么样的"**——把文档、表格、图片、音视频等**外部客观资料**解析、切片、索引后供检索与带引用问答。
- 记忆库回答的是 **"这个用户是谁、发生过什么、这类任务怎么做"**——从**对话轨迹**中自动抽取事实、画像与技能，按 `user_id` 隔离持久化，跨会话召回。

本文从输入输出、模型、端点、计费等维度做逐项对照，并给出面向开发者的选型路径与组合架构建议。文中参数与单价均来自现有产品文档，实际以控制台与 API 参考为准。

---

## 一、关键维度总览

| 维度 | 知识库（Knowledge / RAG） | 记忆库（Memory / 长期记忆） |
| --- | --- | --- |
| 核心定位 | 外部资料的检索增强与知识问答 | 跨会话的个体长期记忆托管 |
| 数据来源 | 人工上传/导入的文档、表格、图片、音视频 | 运行时对话消息，或调用方自定义内容 |
| 输入格式 | PDF / Word / Markdown / HTML / Excel / CSV / RDS 表格 / 图片 / 音视频；检索时传 `query` 字符串 | `messages[]`（`user` / `assistant` / `tool`，支持多模态数组与 OpenAI 格式 `tool_calls`）或 `custom_content` |
| 数据加工链路 | 解析 → 切片 → 向量化 → 索引 → 检索 → 重排 → 生成 | 写入 → 自动抽取（事实/画像/技能）→ 持久化 → 语义检索（可选重排） |
| 输出格式 | 检索：切片列表（含分数、来源）；问答：SSE 流式回答 + 引用标注 | `memory_nodes[]`（含 `memory_node_id`、`content`、`event`）；画像走 `GetUserProfile` 单独读取 |
| 数据组织维度 | 知识库（`index_id`）→ 类目/文档 → 切片；服务级用 `agent_id` 聚合多库 | 记忆库（`memory_library_id`）→ 项目/规则（`project_id`）→ 实体（`user_id`）→ 记忆节点 |
| 隔离粒度 | 按知识库、文档标签（`tags`）、Metadata 字段过滤 | 按 `user_id` 强隔离，可再叠加记忆库与 `project_id` |
| 支持模型 | Embedding：`qwen3.7-text-embedding`（默认）/ `text-embedding-v4`；Rerank：`qwen3.7-text-rerank`（默认）/ `qwen3-rerank` 系列 / `qwen3-rerank-hybrid` / `qwen3-vl-rerank`；生成：`qwen3.8-max`（默认）/ `qwen3.8-flash` / `qwen4-max` / `qwen3.7-plus` / `qwen3.6-plus` | 抽取与生成模型由服务端托管，不可自选；排序模型当前仅 `gte-rerank-v2`，通过 Pro / Lite 决定是否启用 |
| 主要 API 端点 | `POST /api/v1/indices/knowledge/search`、`POST /api/v2/apps/knowledge/chat`、`POST /api/v1/indices/rag/index/retrieve` | `POST /api/v2/apps/memory/add`、`/add-async`、`/memory_nodes/search` 等一组记忆与画像接口 |
| 服务地址 | `https://{workspaceId}.cn-beijing.maas.aliyuncs.com` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/` |
| 鉴权 | `Authorization: Bearer <API-Key>` | `Authorization: Bearer $DASHSCOPE_API_KEY`（Key 须属同一业务空间） |
| 计费方式 | 资源型：标准版 0.03 元/小时；旗舰版 0.2 元/RCU/小时；模型调用（Embedding / Rerank / 生成 / 知识库路由）另计 | 调用型：按抽取次数计价。事实记忆 Pro ¥0.03/次、Lite ¥0.018/次；用户画像 Pro ¥0.03/次、Lite ¥0.025/次 |
| 召回数量 | 初步向量/关键词 TopK 1–200（默认 100）；精排后最大召回 1–20 | `top_k` 1–100 |
| 相关性阈值 | 相似度阈值 0.01–1.0 | `min_score` 默认 0.3，**仅 Pro 生效** |
| 生命周期控制 | 文档级增删改；切片方式与向量模型创建后不可更改 | 记忆过期时间 7/30/180 天/永不过期；自动更新（ADD/UPDATE/DELETE）；支持软删除与恢复 |
| 可观测性 | Playground 调试（知识检索 / 知识问答双视图） | 观测（会话 ↔ 记忆变更对照）+ 审计（新增/更新/软删/恢复/删除及前后快照） |
| 典型场景 | 产品手册问答、企业制度检索、报表 NL2SQL、以图搜图、培训视频定位 | 个性化助理、客服记住偏好、CRM 画像沉淀、Agent 技能复用 |

---

## 二、输入与输出：形态差异决定了接入位置

### 知识库：面向"资料"的批处理 + 面向"问题"的检索

写入是**离线批处理**：上传文件 → 等待知识库状态"已就绪"、文档"解析完成" → 才可检索。切片策略需按资料形态预先规划：

| 资料形态 | 建议切片 |
| --- | --- |
| FAQ | 按长度 256 token |
| 产品手册 | 智能切分 600 token |
| 长篇报告 | 智能切分 2048 token |
| 法律合同 | 按标题 512 token |

读取是**无状态查询**：一次 `query` 进，一组切片或一段带引用的回答出。问答服务支持文件预解析、拒答话术、防泄漏、引用标注，模型侧可调 `temperature` 与 `enable_thinking`。

### 记忆库：面向"对话流"的持续写入 + 面向"实体"的召回

写入是**在线增量**，且推荐异步：

```bash
# 异步写入，立即拿到 event_id，随后轮询 GetEvent
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/add-async \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"每天上午9点提醒我喝水"}]}'
```

几个容易踩坑的输入约定：

- `messages` 与 `custom_content` 二选一；传 `custom_content` 则**直接保存，不再抽取**。
- `profile_schema` **不传就不抽画像**；画像结果不出现在 `memory_nodes` 中，只能用 `GetUserProfile` 读。
- `role=tool` 的消息**仅用于 skill 抽取**，其他抽取类型会过滤；`function.arguments` 必须是 JSON 字符串而非对象。
- `project_ids` 最多 5 个，且不能与 `custom_content` 同传。

读取是**有实体上下文的检索**：`SearchMemory` 传 `user_id` + `messages`，默认只检索 `observation`，可开启意图判别召回（判断本轮是否需要召回）、改写与排序。

---

## 三、API 端点对照

| 能力 | 知识库 | 记忆库 |
| --- | --- | --- |
| 写入 | 控制台导入 / 数据连接（文档、类目、文件） | `POST /add`、`POST /add-async` |
| 任务状态 | 知识库与文档状态（已就绪 / 解析完成） | `GET /events/{event_id}`（PENDING / RUNNING / SUCCEEDED / FAILED / UNRECORDED） |
| 检索 | `POST /api/v1/indices/knowledge/search`（`agent_id` 多库联合）<br>`POST /api/v1/indices/rag/index/retrieve`（`index_id` 单库底层） | `POST /memory_nodes/search` |
| 生成问答 | `POST /api/v2/apps/knowledge/chat`（SSE 流式，带引用） | 不提供生成，召回结果由调用方注入自己的 Prompt |
| 列表/详情 | 控制台知识管理 | `GET /memory_nodes`、`GET /memory_nodes/{id}` |
| 更新/删除 | 文档级管理 | `PATCH /memory_nodes/{id}`、`DELETE /memory_nodes/{id}` |
| 结构化属性 | Metadata 抽取（≤5 字段，字段名仅英文与下划线） | `profile_schemas` 系列 + `GET /profile_schemas/{id}/user_profile` |
| 特殊导出 | 旗舰版 Wiki Page 与本体知识图谱 | `GET /skill/export/{memory_node_id}` |
| SDK | REST 为主 | Python SDK `agentscope-runtime`（需设 `MEMORY_SERVICE_ENDPOINT`，末尾不带 `/`） |

**关键差别**：知识库自带"检索 + 生成"闭环，可以零业务代码上线一个带引用的问答服务；记忆库只做"抽取 + 召回"，**生成环节始终在你自己的应用里**。

---

## 四、计费模型：资源型 vs 调用型

| 对比项 | 知识库 | 记忆库 |
| --- | --- | --- |
| 计费主轴 | 实例运行时长（与调用量弱相关） | 抽取调用次数（与用户活跃度强相关） |
| 空转成本 | 有：标准版约 0.03 × 720 ≈ 21.6 元/月/实例；旗舰版 1 RCU 约 144 元/月 | 无调用即无抽取费用 |
| 高峰成本 | 旗舰版靠加 RCU 提升 QPS，成本随算力线性上升 | 随对话轮次线性上升，可用 Lite 降本 |
| 降本手段 | 用标准版承载低频库；极速模式减少多轮规划开销 | 高频场景切 Lite（事实记忆单价降至 60%）；关闭不必要的画像抽取 |
| 隐性成本 | 知识库路由、Query 改写、Rerank、问答生成均产生模型调用费 | Pro 的 Rerank 已含在策略单价内 |

**估算示例（仅作参考量级）**：日活 1000 用户、人均 10 轮对话、每轮触发一次事实记忆抽取 → 10000 次/日，Pro 约 300 元/日、Lite 约 180 元/日。同样规模下若资料只有几十份手册，知识库标准版的资源费几乎可忽略，主要成本落在生成模型 Token 上。

结论：**资料多、问答少 → 知识库更划算；用户多、对话密 → 记忆库要提前做 Lite/Pro 分层与抽取节流。**

---

## 五、适用场景建议

### 优先选知识库

- 答案必须**可溯源**：制度、合同、产品规格，需要引用标注与拒答/防泄漏控制。
- 资料是**共享的、非个性化的**：全员看到同一份手册。
- 数据形态非纯文本：CSV/Excel/RDS 走**数据查询（NL2SQL）**，商品图走**图片问答**（多模态库需选 `qwen3-vl-rerank`），录屏培训走**音视频搜索**。
- 需要**多库联合路由**：一个 `agent_id` 绑定最多 15 个同业务空间知识库，由大模型判定路由。
- 旗舰版还可开启 Wiki 与本体知识图谱，把资料沉淀为可复用的 Wiki Page 参与召回（图谱本身只做关系展示，不参与检索）。

### 优先选记忆库

- 信息**在对话中产生**、且**属于某个个体**：偏好、习惯、历史事件、约定。
- 需要**跨会话、跨应用**延续：多个应用可共享同一记忆库，按 `user_id` 天然隔离。
- 需要**结构化用户属性**：用画像模板定义字段（年龄、职业、爱好等），走 `GetUserProfile` 直读，比检索更稳定。
- 需要**任务方法复用**：把成功轨迹沉淀为技能记忆，`GetSkillExport` 导出名称/描述/标签供相似任务复用。
- 需要**合规可审计**：记忆的新增、更新、软删除、恢复、删除均有前后快照。

### 两者都要（大多数生产 Agent 的真实形态）

典型分工：**知识库管"客观正确"，记忆库管"个体贴切"**。

```
用户提问
  ├─ SearchMemory(user_id, messages)   → 偏好/历史/画像（个性化约束）
  ├─ knowledge/search(agent_id, query) → 手册/制度切片（事实依据）
  └─ 组装 Prompt：系统人设 + 记忆摘要 + 知识切片（带来源）→ 业务侧 LLM 生成
```

例如"帮我按公司差旅标准订下周去上海的行程"：差旅标准来自知识库，"下周去上海""偏好靠窗、常住静安"来自记忆库。缺任一方，答案要么不合规，要么不贴心。

---

## 六、面向开发者的选型决策路径

按顺序自问，命中即可定方案：

1. **信息从哪来？** 上传的文件 → 知识库；对话里长出来的 → 记忆库。
2. **答案是否因人而异？** 否 → 知识库；是 → 记忆库（或组合）。
3. **是否需要引用溯源与拒答控制？** 需要 → 知识库问答服务（自带引用标注、拒答、防泄漏）。
4. **是否要平台直接产出回答？** 要 → 知识库 `/api/v2/apps/knowledge/chat`；不要、自己控生成 → 记忆库 + 知识库检索接口。
5. **数据规模与更新频率？** 大批量静态资料 → 知识库（注意切片与向量模型**创建后不可更改**，务必先用 Playground 验证）；高频增量个体信息 → 记忆库（规则版本可改，新写入生效，旧记忆不受影响）。
6. **延迟预算？** 知识库选**极速模式**（单轮直检）而非多轮智能检索；记忆库 Search 选 **Lite** 并谨慎开启改写/排序。
7. **成本结构？** 长期空转的库避免上旗舰版；高并发写入用 `add-async` + Lite 规则。

### 落地 Checklist

- [ ] 知识库：先建库导入 → Playground 对比"知识检索/知识问答" → 调 TopK 与相似度阈值 → **发布服务**（未发布不可 API 调用）。
- [ ] 知识库：Metadata 字段名只用英文与下划线，最多 5 个；用 `tags` 做检索范围收敛。
- [ ] 记忆库：控制台先点"立即开通"；确认 API Key 属于该业务空间（RAM 子账号需授权）。
- [ ] 记忆库：写入与检索的 `user_id` 必须一致；`project_id` 与 `project_ids` 互斥。
- [ ] 记忆库：调试期 `min_score` 设 0.5–0.7，召回为空时先调低阈值排查（Lite 下该参数不生效）。
- [ ] 记忆库：优先异步写入并轮询 `GetEvent`；排障时保留 `request_id`。
- [ ] 组合方案：明确"记忆只作偏好约束、知识只作事实依据"的 Prompt 优先级，避免记忆里的旧事实覆盖知识库权威内容。

---

## 七、已知文档差异与注意事项

选型时请留意以下几处文档不一致，以 API 参考与控制台实际为准：

| 事项 | 说明 |
| --- | --- |
| 记忆类型数量 | 核心概念页仅写"事实记忆 + 用户画像"，但记忆库、管理记忆、控制台统计与 `GetSkillExport` 均已支持**技能记忆**，以三类型为准 |
| `plan_version` 大小写 | 概念页写 `Pro`/`Lite`，管理记忆 cURL 示例用 `"pro"`，调用前确认 API 参考枚举 |
| 图文并茂回复 | 控制台已下线该场景入口，API `knowledgeScene` 仍接受 `visual_document_qa`，**不建议新建库使用** |
| 问答服务模型 | 知识问答服务仅支持多模态模型，实际可选列表以控制台下拉框为准 |
| 默认记忆库 | 账号自带、不可删除；预置"默认项目"事实记忆规则有效期 180 天，可编辑不可删除 |
| 规则容量 | 每个记忆库最多 50 条事实记忆规则 + 50 条用户画像规则 |

---

## 八、一句话总结

**知识库是"图书馆"，记忆库是"档案袋"。** 前者按主题组织共享资料、提供带引用的检索与问答，按实例时长计费；后者按用户组织个体历史、提供抽取与语义召回，按调用次数计费。绝大多数生产级 Agent 不是二选一，而是用知识库守住事实底线、用记忆库做出个性化体验——先按"信息来源"和"是否因人而异"两条判据划清边界，再按延迟与成本预算分别选择极速/多轮、Lite/Pro 档位即可。

## 被对比主题页

- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [agent context memory library overview](../guides/agent-context-memory-library-overview.md)
- [long term memory new](../api/long-term-memory-new.md)


