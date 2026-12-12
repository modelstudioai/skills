# Agent 上下文方案对比：知识库、记忆库与长期记忆 API

## 为什么需要这次对比

在百炼平台上为 Agent 补充上下文时，开发者最常遇到的三个入口是 **Knowledge（知识库，原 RAG）**、**Memory（记忆库）** 和 **长期记忆 API**。三者的文档都涉及"检索""召回""TopK""相似度阈值"等相似术语，很容易被误认为是三种可互相替代的 RAG 方案，从而导致选型错误：例如把用户偏好写进知识库、或把产品手册塞进记忆库。

本页的目的是澄清三者的**职责边界与真实关系**，并从输入输出、模型、端点、计费、容量等维度给出可直接用于技术选型的对照表。

> **先明确一个关键结论**：知识库与记忆库是**两类不同的上下文服务**；而**记忆库与长期记忆 API 并不是两个并列方案**——长期记忆 API 就是记忆库的开放 REST 接口层。前者是产品与控制台视角（记忆类型、记忆规则、策略版本、观测审计），后者是同一能力的编程视角（接口目录、请求参数、异步任务、隔离字段）。因此真正的选型分叉只有一个：**静态外部知识 → 知识库；动态用户记忆 → 记忆库（通过长期记忆 API 接入）**。

---

## 一、定位与关系总览

| 维度 | 知识库（Knowledge） | 记忆库（Memory，产品视角） | 长期记忆 API（接口视角） |
| --- | --- | --- | --- |
| 本质 | 企业级文档检索与问答服务 | 跨会话长期记忆服务 | 记忆库的开放 REST API |
| 上下文性质 | 外部静态知识（世界知识） | 交互产生的动态记忆（用户知识） | 同记忆库 |
| 数据生产者 | 运营/知识管理员上传文档 | 终端用户与 Agent 的对话 | 同记忆库，由调用方写入 |
| 与其他两者关系 | 独立服务，可与记忆库并行使用 | 与长期记忆 API 为同一服务 | 记忆库的编程入口 |
| 主要使用者 | 知识运营 + 后端开发 | 应用设计者（规则/画像设计） | 后端/Agent 框架开发者 |

---

## 二、关键维度对比

| 对比维度 | 知识库（Knowledge） | 记忆库 / 长期记忆 API |
| --- | --- | --- |
| **输入格式** | 文件上传：PDF / Word / Markdown / HTML / Excel；CSV / RDS 表格；图片；音视频 | JSON 请求体：`messages`（对话消息数组）或 `custom_content`（直存文本），二选一至少传一个 |
| **多模态输入** | 原生支持（图片问答、音视频搜索、视觉理解场景） | `messages[].content` 可为字符串或数组（`text` / `image_url`）；**仅具备多模态能力的项目会解析图片**，其他项目忽略 |
| **工具调用消息** | 不涉及 | `tool_calls`（OpenAI 格式，`function.arguments` 必须为 JSON 字符串）与 `role=tool` + `tool_call_id` **仅用于 skill 抽取**，其他抽取类型会过滤 |
| **输出格式** | 检索：切片列表 + 分数 + 来源引用；问答：基于大模型的**流式**回答（可带多模态内容与引用标注） | 写入：`memory_nodes[]`（含 `memory_node_id`、`content`、`event` = ADD/UPDATE/DELETE、`old_content`）；检索：记忆节点列表；画像：结构化字段（GetUserProfile） |
| **是否自带生成** | 是，可选问答生成模型，支持拒答/防泄漏/多轮 Agentic 检索 | 否，仅返回记忆内容，由调用方自行注入 Prompt 后交给业务模型 |
| **支持模型（可配置）** | Embedding：`qwen3.7-text-embedding`（默认）、`text-embedding-v4`；Rerank：`qwen3.7-text-rerank`（默认）、`qwen3-rerank`、`qwen3-rerank-hybrid`、`qwen3-vl-rerank`、不使用模型；生成：`qwen3.8-max`（默认）、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus` | Rerank **仅** `gte-rerank-v2`；抽取模型由平台托管，不开放选型 |
| **策略/版本开关** | 标准版 / 旗舰版；文档搜索场景：基础文档问答 / 视觉理解 / 极速问答 | `plan_version`：Pro（开 Rerank）/ Lite（关 Rerank）。Add 由记忆规则决定，Search 由请求参数独立控制，不传默认 Pro |
| **API 端点** | 通过控制台或 API 提供检索/问答；关键标识 `index_id`、`workspace_id`；创建时 `knowledgeScene` 仍接受 `visual_document_qa`（不建议新建使用）。具体端点以 Knowledge 原始 API 参考为准 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory/`，仅 HTTPS，方法约定 POST（写入/检索）/ GET（列表）/ PATCH（更新）/ DELETE（删除） |
| **鉴权** | 业务空间 + API Key | `Authorization: Bearer $DASHSCOPE_API_KEY`（`sk-` 开头），API Key 必须属于该专属域名对应业务空间；RAM 子账号需先授权 |
| **隔离维度** | 知识库（`index_id`）+ 文档标签过滤 + 知识库权重/优先级 | 记忆库（容器）→ 记忆规则 → 记忆实体（`user_id`）；`project_id` 二级隔离，异步可用 `project_ids`（≤5，并行抽取） |
| **数据组织** | 文档 → 切片 → 向量/关键词索引；旗舰版可额外生成 Wiki Page 独立索引与本体知识图谱 | 记忆节点：`observation`（事实）/ `skill`（技能）；用户画像独立于节点列表，按 `profile_schema` 抽取 |
| **生命周期管理** | 文档级增删改；切片方式与最大分段长度**创建后不可更改** | 节点级 CRUD；记忆过期时间 7 / 30 / 180 天 / 永不过期（默认规则预置 180 天）；自动更新默认开启 |
| **异步能力** | 文档解析/索引构建为异步过程（需等待"已就绪 / 解析完成"） | `AddMemoryAsync` 返回 `event_id`，通过 `GetEvent` 轮询；首次响应 `result` 为空 |
| **计费方式** | 实例小时费：标准版 0.03 元/小时（共享算力）、旗舰版 0.2 元/RCU/小时；Wiki 生成按实际输入/输出 Token 计费；开启知识库路由会产生模型调用费用；问答生成消耗 Token | 源文档未给出明确单价，以控制台开通页与账单为准。成本可控点在 **Pro/Lite**：Lite 关闭 Rerank，成本敏感场景优先；抽取本身消耗模型算力 |
| **容量/取值限制** | 最大分段长度 10–6000 token（默认 600）；Metadata ≤5 字段（字段名仅英文与下划线）；初步向量/关键词 TopK 1–200（默认 100）；最大召回 1–20（单库默认 5）；相似度阈值 0.01–1.0；知识库权重 0.5–2 | `top_k` 1–100（默认 10）；`min_score` 0.0–1.0（默认 0.3，**仅 Pro 生效**）；每记忆库 ≤50 条事实规则 + ≤50 条画像规则；账号自带一个不可删除的默认记忆库 |
| **典型场景** | 产品手册问答、合同条款核对、报表 NL2SQL、以图搜图、培训视频片段定位 | 个性化助理、长期偏好记忆、定时提醒类事实、结构化用户画像、可复用任务技能 |

---

## 三、检索链路对比（同名参数，不同语义）

| 环节 | 知识库 | 记忆库 / 长期记忆 API |
| --- | --- | --- |
| 查询预处理 | Query 改写（单库开关）；多轮智能检索可自动意图识别、改写、路由 | 改写（口语化提问时开启）、意图判别召回（判断本轮是否需要召回） |
| 召回 | 向量 + 关键词**双路**召回，各 TopK 1–200 | 语义检索，默认 `memory_types=["observation"]`，需显式指定才召回 skill |
| 精排 | Rerank 模型 + 相似度阈值过滤；多库可混排或独立排序 | Pro 开启 `gte-rerank-v2`；Lite 无精排 |
| 阈值 | 0.01–1.0，无统一默认 | `min_score` 默认 0.3，**Lite 下不生效** |
| 最终返回 | 混排后加权分数倒序，最大召回 1–20 | `top_k` 上限 100 |
| 时间信息 | 依赖文档 Metadata（常量/变量/大模型/正则抽取） | 每节点返回 `timestamp`（服务端接收该轮对话的 Unix 秒，**调用方不可指定**）与 `created_at`（写入时间）；回填历史对话需把原始日期写进记忆正文 |

> **选型提示**：知识库的召回上限（20）远小于记忆库（100），但知识库单条切片可达数千 token，记忆节点通常是短事实句。做上下文预算时应按 **token 总量**而非条数估算。

---

## 四、各方案适用场景建议

### 4.1 优先选知识库（Knowledge）

- **答案存在于文档中**：产品手册、API 文档、规章制度、FAQ、法律合同。
- **需要引用与逐字核对**：合同条款、错误码、精确数值——必须使用切片检索并查看来源文档。
- **非文本资料**：商品图/设计稿（图片问答）、录屏/培训视频（音视频搜索）。
- **结构化表格问答**：CSV / Excel / RDS，走数据查询类型的 NL2SQL。
- **需要开箱即用的流式问答**：不想自己拼 Prompt、需要拒答话术与防原文泄漏能力。
- **需要主题化知识沉淀**：旗舰版开启 Wiki，把散乱资料整理成可复用的 Wiki Page 参与召回。

**切片选型速查**：FAQ 按长度 256 token；产品手册智能切分 600；长篇报告智能切分 2048；法律合同按标题 512。

### 4.2 优先选记忆库（通过长期记忆 API 接入）

- **答案来自用户本人**：偏好、习惯、历史决定、身份属性。
- **跨会话连续性**：用户下次进来不用重复自我介绍。
- **动态事件类事实**：如"每天上午 9 点提醒喝水"。
- **固定属性结构化**：年龄、职业、爱好 → 用 `profile_schema` 抽画像，而非事实记忆。
- **任务方法复用**：把成功轨迹归纳为 skill，供相似任务复用（`GetSkillExport` 导出名称/描述/标签）。
- **多应用共享用户记忆**：同一记忆库可被多个应用接入，按 `user_id` / `project_id` 隔离。

### 4.3 何时"直接用长期记忆 API"而不依赖控制台

- 自行编排记忆链路（自研 Agent / AgentScope / MCP 客户端 / 第三方 Agent 平台）。
- 需要**异步写入**避免阻塞对话主链路（`AddMemoryAsync` + `GetEvent`）。
- 需要**多项目并行抽取**（`project_ids` ≤5）或**仅抽画像**（`extract_mode=profile_only`）。
- 需要程序化管理画像模板与节点 CRUD、做数据迁移与审计导出。

> 控制台仍不可替代的部分：**首次开通**（记忆库页面点击"立即开通"）、**记忆规则与画像字段设计**、**Add 侧策略版本设置**。API 无法绕过规则配置——写入时抽取 observation 还是 skill，由 `project_id` 对应的记忆规则决定。

---

## 五、面向开发者的技术选型参考

### 5.1 决策路径

```text
上下文从哪来？
├─ 来自企业文档/表格/图片/音视频
│   └─ 知识库
│       ├─ 只要召回片段，自己拼 Prompt → 知识检索（可单库或多库检索服务）
│       ├─ 要现成流式答案 + 引用 + 拒答 → 知识问答
│       └─ 要主题化知识资产 → 旗舰版 + Wiki（仍保留切片检索）
└─ 来自用户与 Agent 的交互
    └─ 记忆库（长期记忆 API）
        ├─ 动态事件/偏好 → observation（事实记忆）
        ├─ 固定属性 → profile_schema + GetUserProfile
        ├─ 可复用方法 → skill（写入需 tool_calls / custom_content + 三件套）
        └─ 成本敏感 → Search 用 Lite；高相关性 → Pro + min_score 0.5~0.7
```

### 5.2 推荐组合架构

绝大多数生产级 Agent 需要**两者并用**，而不是二选一：

| 上下文层 | 承载服务 | 注入内容 |
| --- | --- | --- |
| 世界知识层 | 知识库检索服务 | 与当前问题相关的手册/制度切片 + 来源 |
| 用户知识层 | 长期记忆 API SearchMemory + GetUserProfile | 事实记忆片段 + 结构化画像字段 |
| 方法复用层 | 长期记忆 API skill 节点 | 相似任务的成功方法 |
| 会话短期上下文 | 调用方自行维护 | 当前会话 messages |

编排要点：
1. **读路径并行**：知识检索与 SearchMemory 可并发发起，合并后统一做上下文预算裁剪。
2. **写路径异步**：对话结束后用 `AddMemoryAsync` 提交抽取，避免拖慢响应；用 `GetEvent` 做兜底核对。
3. **开启意图判别召回**：无关闲聊不触发记忆检索，直接省掉一次召回与 Rerank 成本。
4. **知识库路由按需开启**：多库场景开启路由会产生额外模型调用费用，库数量少时用固定绑定更划算。

### 5.3 最小接入示例（记忆侧）

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
export MEMORY_SERVICE_ENDPOINT="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/memory"

# 写入：自动提取事实记忆
curl -X POST "$MEMORY_SERVICE_ENDPOINT/add" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"每天上午9点提醒我喝水"}]}'

# 检索
curl -X POST "$MEMORY_SERVICE_ENDPOINT/memory_nodes/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user_001","messages":[{"role":"user","content":"我有什么提醒事项"}],"top_k":10}'
```

Python SDK（`agentscope-runtime`）通过 `MEMORY_SERVICE_ENDPOINT` 环境变量寻址，**末尾不带 `/`**。

---

## 六、选型与落地时的已知坑位

| 坑位 | 说明 | 规避方式 |
| --- | --- | --- |
| 把记忆库当成"另一个 RAG" | 记忆库不做文档解析/切片，输入是对话消息 | 文档走知识库，交互走记忆库 |
| 阈值口径不一致 | API `min_score` 为 0.0–1.0（默认 0.3，仅 Pro 生效）；OpenClaw 长期记忆插件 `minScore` 默认 0、范围标注 0–100 | 按各自口径配置，不要把 API 的 0.5~0.7 套到插件上 |
| `plan_version` 大小写 | 概念文档写 `Pro`/`Lite`，管理记忆示例用小写 `"pro"` | 以 API 参考枚举定义为准，避免混用 |
| Lite 下调阈值无效 | `min_score` 仅 Pro 生效 | 需要阈值过滤就用 Pro，或自行按分数二次过滤 |
| `extract_scene` 找不到 | 添加记忆正文提到 `efficient`/`intelligent` 模式，但请求体参数表无该字段；它实际定义在画像模板创建/更新接口 | 通过画像模板配置抽取场景，或改用异步接口 |
| skill 写入参数缺失 | 异步接口中项目为 skill 且传 `custom_content` 时，`skill_name`/`skill_description`/`skill_tags` 必须同时传 | 三件套一起给；`custom_content` 不能与 `project_ids` 同传 |
| 图片被静默忽略 | 仅多模态能力项目解析图片 | 确认项目能力，或改走知识库图片问答 |
| 回填历史对话时间错乱 | `timestamp` 由服务端记录，不可指定 | 把原始日期写入记忆正文 |
| 知识库切片不可改 | 切片方式与最大分段长度创建后不可更改 | 先用小样本在 Playground 验证召回，再批量导入 |
| 过度依赖 Wiki | Wiki 不替代切片与向量索引；本体知识图谱仅浏览展示、**不参与检索** | 精确数值/条款类问题必须并用切片检索并核对来源 |
| 类型命名新旧混用 | 核心概念用"文档/数据/图片/音视频知识库"，控制台用"文档搜索/数据查询/图片问答/音视频搜索" | 以控制台名称为准；记忆类型以事实/画像/技能三类型为准 |
| 已下线场景 | 控制台已下线"图文并茂回复"入口，API `knowledgeScene` 仍接受 `visual_document_qa` | 新建时不要使用 |

---

## 七、一句话总结

- **知识库**解决"Agent 不知道公司的事"——文档进、切片与流式答案出，按实例小时 + Token 计费。
- **记忆库**解决"Agent 不记得用户的事"——对话进、记忆节点与画像出，按 `user_id` 隔离，Pro/Lite 调节质量与成本。
- **长期记忆 API**不是第三种方案，而是把记忆库能力嵌进你自己 Agent 编排的那把接口钥匙。

细节以各原始文档为准：Knowledge 简介（原 RAG 简介）、知识检索 / 知识问答、切片与向量化、Wiki 与本体知识图谱；记忆库概览与核心概念、配置记忆规则、管理记忆、长期记忆 API 参考与认证。

## 被对比主题页

- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [agent context memory library overview](../guides/agent-context-memory-library-overview.md)
- [long term memory new](../api/long-term-memory-new.md)


