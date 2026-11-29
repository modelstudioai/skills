# RAG 与[长期记忆](../concepts/long-term-memory.md)能力对比

本页旨在为百炼平台开发者提供 **RAG（[检索增强生成](../concepts/rag.md)）能力** 与 **[长期记忆](../concepts/long-term-memory.md)（Long Term Memory, LTM）能力** 的系统性对比分析，帮助技术团队在构建智能体（Agent）、知识服务、个性化应用等场景中，准确理解二者的设计定位、能力边界与协作关系，避免功能误用或架构冗余。RAG 侧重于**外部结构化/非结构化知识的实时、精准、可解释性检索与问答**；而[长期记忆](../concepts/long-term-memory.md)则聚焦于**用户、会话、技能等动态行为数据的持久化建模、语义沉淀与跨会话复用**。二者并非替代关系，而是互补协同的核心基础设施。

## 关键维度对比

| 维度 | RAG API | 长期记忆（New） |
|------|---------|----------------|
| **核心定位** | 外部知识库的全生命周期管理与语义检索问答服务，面向“已知事实”的高效调用 | 用户/会话/技能等动态行为数据的结构化记忆存储与语义检索，面向“经验沉淀”的持续演化 |
| **输入格式** | 支持多模态：纯文本（`query`）、文档文件（PDF/DOCX/TXT 等）、图片（`images` 数组）、音视频（URL + 元信息）；需显式指定知识库 `agent_id` 或 `index_id` | 文本为主：`messages`（含可选 `image_url`）、`content` 字段；支持结构化元信息（`user_id`, `project_id`, `profile_schema`, `memory_types`）；无需预定义知识库 ID |
| **输出格式** | 检索结果：JSON 数组（含 `chunks`、`documents`、`score`、`source`）；问答结果：SSE 流式响应（含 `answer`、`references`、`citations`） | 同步写入（`AddMemory`）返回抽取结果（如 `observation_id`, `skill_id`, `profile_extraction_result`）；检索（`SearchMemory`）返回带 `score` 和 `metadata` 的记忆节点列表；异步接口返回 `event_id` 供轮询 |
| **支持模型/能力** | • 嵌入模型：`text-embedding-v3/v4`、`qwen3.7-text-embedding`<br>• 重排序模型：`qwen3-rerank`<br>• 多模态检索：`unstructured`/`structured`/`image`/`multimedia` 四类知识库<br>• Agent 策略：`turbo`/`agentic` 模式、防泄漏、知识路由 | • 记忆类型：`observation`（事实）、`skill`（流程）、`user_profile`（画像）<br>• 抽取模式：`efficient`（低延迟）、`intelligent`（高精度）、`profile_only`<br>• 计费版本：`lite`（基础检索）、`pro`（支持 `min_score` 过滤、Rerank）<br>• 画像模板：通过 `CreateProfileSchema` 定义结构化 schema |
| **API 端点（典型）** | • 知识库管理：`/api/v1/indices/rag/index/create_v2`<br>• 联合检索：`/api/v1/indices/knowledge/search`<br>• 流式问答：`/api/v2/apps/knowledge/chat`<br>• Agent 管理：`/api/v1/indices/rag/app/create` | • 写入：`POST /api/v2/apps/memory/add`（同步）、`/api/v2/apps/memory/add_async`（异步）<br>• 检索：`POST /api/v2/apps/memory/search`<br>• 管理：`GET /api/v2/apps/memory/list`、`GET /api/v2/apps/memory/{node_id}`<br>• 画像：`POST /api/v2/apps/profile/schema/create`、`GET /api/v2/apps/profile/user/{user_id}` |
| **认证与标识** | • 鉴权：`Authorization: Bearer <API-Key>`<br>• 业务空间：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`<br>• 核心标识：`pipelineId`/`indexId`（知识库）、`agent_id`（运行时） | • 鉴权：`Authorization: Bearer <API-Key>`<br>• 业务空间：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory`<br>• 核心标识：`user_id`（必填）、`project_id`（可选）、`memory_library_id`（可选） |
| **计费方式** | 按调用量计费：<br>• 知识库创建/更新/删除：按次<br>• 文档切片/嵌入：按 token 数（输入+输出）<br>• 检索/问答：按请求次数 + 返回 chunk 数量 + 模型调用（如重排序）<br>• Agent 运行：按 `agent_id` 实例活跃时长 + 调用频次 | 按调用量与版本分层计费：<br>• `lite` 版本：基础写入与检索（无 `min_score`、无 Rerank）<br>• `pro` 版本：支持高级过滤、Rerank、画像联合抽取<br>• 所有操作均按 API 调用次数 + 数据处理量（如画像字段数、技能标签数）计费<br>• 商业化起始时间：2026 年 8 月 20 日 10:00（北京时间） |
| **典型场景** | • 企业知识库问答（产品文档、内部 SOP）<br>• 客服工单辅助（历史案例检索）<br>• 多模态内容搜索（PPT 图表识别+文字检索）<br>• 法律/医疗领域专业问答（高可信引用需求） | • 智能体个性化：记住用户偏好（“我常看技术类文章”）、会议习惯（“默认开启字幕”）<br>• 技能沉淀：自动归纳用户高频操作（“用户 A 总是先查库存再下单” → 抽取为 `skill`）<br>• 用户画像构建：从对话中提取年龄、行业、兴趣标签，驱动推荐与风控<br>• 跨会话上下文延续（“上次说要买笔记本，这次直接推荐型号”） |

## 各方案的适用场景建议

### ✅ 推荐使用 RAG API 的场景：
- **知识源明确且相对静态**：如企业规章制度、产品手册、技术白皮书、FAQ 库等。
- **对答案可追溯性要求高**：需清晰标注引用来源（`citations`）、支持人工审核与纠错。
- **需多模态混合检索**：同时处理文本、图片、表格、音视频片段并统一语义对齐。
- **已有结构化数据需快速接入**：如数据库导出 CSV、MySQL 表结构映射为 `structured` 知识库。
- **需要细粒度权限与路由控制**：通过 Agent 配置实现不同角色访问不同知识子集。

### ✅ 推荐使用长期记忆（LTM）的场景：
- **用户状态/偏好需跨会话保持**：如语言设置、通知偏好、常用联系人、历史筛选条件。
- **行为模式需自动化提炼**：如从多次会议记录中抽象出“周报生成流程”，形成可复用 `skill`。
- **需构建动态用户画像**：结合对话、点击、停留等多源信号，实时更新结构化画像字段。
- **轻量级上下文扩展**：在单次对话中补充用户历史行为（如“您上月咨询过 XX 产品”），而非检索外部知识。
- **需软删除与审计追踪**：记忆节点支持 `status=delete` 而非物理删除，满足合规要求。

### ⚠️ 不建议单独使用的场景（需组合）：
- **仅靠 RAG 无法实现个性化**：RAG 不感知 `user_id`，无法区分不同用户的提问意图（如同样问“我的订单”，需 LTM 提供 `user_id` 上下文）。
- **仅靠 LTM 无法回答领域问题**：LTM 不内置百科或行业知识，无法回答“量子计算原理是什么”，需 RAG 提供权威知识源。
- **复杂 Agent 工作流**：典型生产级 Agent（如销售助手）需 **RAG 提供产品知识 + LTM 记住客户画像 + LTM 抽取销售话术技能**，三者协同。

## 面向开发者的技术选型参考

作为百炼平台开发者，请按以下决策树进行技术选型：

```mermaid
graph TD
A[需求目标] --> B{是否需要访问外部知识？}
B -->|是| C[RAG API]
B -->|否| D{是否需记忆用户/会话/技能等动态行为？}
D -->|是| E[长期记忆]
D -->|否| F[无需二者：使用基础大模型 API 即可]

C --> G{是否需关联用户身份？}
G -->|是| H[必须配合 LTM 传 user_id，用于会话级知识过滤或个性化重排]
G -->|否| I[独立使用 RAG 即可]

E --> J{是否需结构化画像或技能？}
J -->|是| K[使用 CreateProfileSchema + AddMemory with profile_schema]
J -->|否| L[使用 observation/skill 类型基础写入]

H & K & L --> M[生产环境强烈建议：RAG + LTM 联动]
```

**关键实践建议：**
- **命名与隔离**：RAG 使用 `agent_id` 隔离知识域，LTM 使用 `user_id` + `project_id` 隔离用户与业务线，二者命名体系正交，可安全共存。
- **错误处理差异**：RAG 删除操作不可逆（`404 Not Found` 后无法恢复），LTM 删除为软删（`status=delete`），设计时需据此选择容错策略。
- **限流策略协同**：RAG 检索接口限流较严（10 次/10 秒），LTM `search` 接口为 300 QPM，高并发场景建议将 LTM 检索前置（获取用户画像），再驱动 RAG 精准查询。
- **调试技巧**：RAG 问答可通过 `stream=false` 获取完整 JSON 响应；LTM 异步写入务必轮询 `GetEvent` 确认 `status=success`，避免画像提取失败未感知。

二者共同构成百炼平台“知识 + 记忆”双引擎架构。合理分工、明确边界、协同调用，是构建高可用、可演进、强个性化的 AI 应用的关键基础。

## 被对比主题页

- [rag api](../api/rag-api.md)
- [long term memory new](../api/long-term-memory-new.md)


