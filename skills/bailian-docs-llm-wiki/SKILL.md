---
name: bailian-docs-llm-wiki
description: >-
  阿里云百炼平台技术文档知识库（LLM Wiki）。当用户查询百炼模型列表、API 参数、错误码、
  应用开发（智能体/RAG/知识库/记忆/插件）、模型对比与定价、SDK/OpenAI 兼容接口、
  多模态能力（语音/图片/视频）、Token 计费等百炼相关问题时激活。
  包含 models 结构化模型市场数据（含 contextWindow/QPM/价格/sample code）、
  wiki 合成层（主题页/概念页/对比页）和 raw 原始文档层；
  模型规格类问题先查 models/index.md，文档类问题先查 wiki/index.md。
---

# 百炼文档知识库

> 阿里云百炼平台的完整技术文档知识库，涵盖模型使用、应用开发、API 参考等内容。

## 何时使用

当用户涉及以下场景时激活此 Skill：

- 查询百炼平台的模型列表、模型参数、调用方式（含具体模型的 contextWindow、QPM、定价、sample code 等结构化字段 → 查 `models/`）
- 查阅百炼 API 参数、请求/响应格式、错误码
- 了解百炼应用开发（智能体、RAG、知识库、记忆、插件等）
- 选择模型、比较模型能力、了解模型定价与限流
- 使用百炼 SDK / OpenAI 兼容接口
- 语音识别、语音合成、图片生成、视频生成等多模态能力
- Token Plan、计费、免费额度等商务问题

## 何时**不要**使用

下面这些场景与百炼文档无关，**不要激活**本 Skill：

- 询问 OpenAI / Anthropic / Google 等其他厂商的 API、模型或定价
- 通用编程问题、框架问题（React、Vue、Spring 等）
- `bl` CLI 命令本身的用法（那是 `bailian-cli` skill 的职责）
- 与百炼无关的阿里云产品（OSS、ECS、RDS 等）

## 文档层级

### 1. Wiki 层（合成层） — `wiki/`

由 LLM 自动合成的结构化 Wiki，包含三类页面：

- **主题页**：按功能领域聚合的综合文档（`wiki/guides/*.md`、`wiki/api/*.md`）
- **概念页**：跨主题的横切概念（`wiki/concepts/*.md`，如 RAG、流式输出、Function Calling 等）
- **对比页**：同类方案的结构化对比分析（`wiki/comparisons/*.md`，含对比表格）

**优先查阅 `wiki/index.md`，它是全部 wiki 页面的索引入口。**

每篇主题页末尾都有 `## 来源文档` 段落，列出对应的 raw 原文路径，可用于追溯和深度阅读。

### 2. Models 层（模型市场结构化数据） — `models/`

直接从百炼 console 网关 `listFoundationModels` 抓取的**结构化模型元数据**，
对应「模型广场」页面。涉及具体模型的能力、上下文长度、QPM 限流、定价、
官方 sample code 等问题时，优先查这里，比 wiki 更新更准。

**三层产物，单一数据源**（`families.jsonl` / `models.jsonl` 是机器查询入口，`index.md` 是 `families.jsonl` 的人类可读视图）：

- `models/index.md` — 按主能力分桶的家族索引（中文标签 + 模型代码 + 链接到明细 JSON），适合「概览扫一眼」
- `models/families.jsonl` — **每行一个家族**，含 `slug` / `name` / `description` / `primaryCapability` /
  `capabilities`（家族下所有 item 的并集）/ `providers` / `itemCount` / `maxContextWindow` / 轻量 `items[]`
  摘要（每个 item 只含 `model` / `name` / `contextWindow` / `capabilities` / `openSource`）/ `detailPath`。
  适合按家族筛选，例如：
  - 列出推理类家族：`jq -c 'select(.primaryCapability=="Reasoning") | {slug,name,itemCount}' families.jsonl`
  - 找包含某个 provider 的家族：`grep '"moonshot-ai"' families.jsonl | jq -c .slug`
- `models/models.jsonl` — **每行一个主干模型**（跨家族扁平），含 `model` / `family` / `capabilities` /
  `features` / `contextWindow` / `maxInputTokens` / `maxOutputTokens` / `prices`（精简）/ `qpmInfo`（精简）/
  `docUrl` / `detailPath` / **`profile`**（选型画像，见下）。适合跨家族批量查询，例如：
  - 列出所有 contextWindow ≥ 1M 的模型：`jq -c 'select(.contextWindow>=1000000)' models.jsonl`
  - 找支持 function-calling 的文本模型：`grep '"function-calling"' models.jsonl | jq -c '{model,family,contextWindow}'`
  - 按场景选模型：`jq -c 'select(.profile.scenes // [] | index("代码生成")) | {model, pos: .profile.oneLinePositioning}' models.jsonl`
  - 同族里挑旗舰：`jq -c 'select(.profile.familyTier=="flagship") | {model,family}' models.jsonl`

**`profile` —— LLM 合成的选型画像（判断层）**，用于回答「这个模型适合干什么、族里该选哪个」：

| 字段 | 含义 |
| --- | --- |
| `profileCompleteness` | `full`（判断字段齐备）/ `partial`（有定位和场景）/ `structured-only`（仅由结构化规格推导，未读过文档） |
| `oneLinePositioning` | 一句话定位（≤50 字） |
| `scenes` | 适用场景标签（受控词表，31 个值） |
| `notSuitableFor` | 不适用场景负面清单 |
| `styleKeywords` | 风格关键词（≤5 个） |
| `familyTier` | 族内选型档位：`flagship` 效果首选 / `balanced` 默认均衡 / `lightweight` 成本延迟优先或旧版 |
| `familyComparison` | 同族对比摘要（族内所有成员共享同一段文本） |
| `callModes` | 调用模式：`sync` / `async` / `streaming` / `realtime`（脚本从示例代码机械推导） |
| `pipelineRole` | 多模态流水线角色 `{from, to, role}` |
| `_meta` | `generatedAt` / `sourceHash` / `generatorVersion`，用于判断画像是否过期 |

**三态语义要读准**：字段**缺失** = 未知；`null` = 不适用（仅 `familyTier` / `familyComparison` 会出现，表示单模型家族）；有值 = 已知。
`notSuitableFor: []` 意为「无已知限制」，与字段缺失（未知）不同。
`profileCompleteness` 为 `structured-only` 时该画像**没读过文档**，只有机械推导字段可信；模型的硬规格（价格 / QPM / contextWindow / `openSource`）永远以宿主记录的顶层字段为准，不要从画像里找。
`index.json` 的 `profileCoverage` 给出三档分布，可一眼判断整体画像新鲜度。

两份 JSONL 的 **join 字段**：`models.jsonl[].family == families.jsonl[].slug`。命中后按 `detailPath` 打开 `groups/<slug>.json` 取完整字段（`samples`、`predictConfig`）。

- `models/groups/<slug>.json` — 单个模型家族（如 `qwen3-max`、`deepseek`、`wan-image-to-video`）的完整明细：
  - 家族层：`name`、`description`
  - `items[]`：该家族下所有**主干模型版本**（剔除了带日期后缀的快照），保留字段：
    `model`（API 调用名）、`modelAlias`、`contextWindow`、`maxInputTokens`、`maxOutputTokens`、
    `capabilities`、`features`、`provider`、`docUrl`、`prices`、`qpmInfo`、
    `samples`（**调用示例**，扁平化结构：`samples.<sdk>.<api>.{curl,python,nodejs,java,docUrl}`，
    例如 `samples.openai.completionsAPI.python` 直接是代码字符串）、
    `predictConfig`（**模型调用入参定义**，含 `system`/`temperature`/`top_p`/`enable_search`/`enable_thinking` 等参数的
    `name`/`key`/`default`/`tip`/`range`，与百炼 Playground 对齐）
- `models/meta.json` — 增量爬取的指纹缓存，**不要给用户引用**

#### 能力代码（capability）映射

`index.md` 的章节标题与 `items[].capabilities[]` 用的是英文短代码，
对应中文含义如下：

| 代码 | 中文标签 |
| --- | --- |
| `TG` | 文本生成 |
| `Reasoning` | 推理 |
| `VU` | 视觉理解 |
| `IG` | 图像生成 |
| `VG` | 视频生成 |
| `TTS` | 语音合成 |
| `ASR` | 语音识别 |
| `Realtime-ASR` | 实时语音识别 |
| `Realtime-Text-to-Speech` | 实时语音合成 |
| `Realtime-Audio-Translate` | 实时音频翻译 |
| `Realtime-Omni` | 实时全模态 |
| `Multimodal-Omni` | 全模态 |
| `ME` | 多模态嵌入 |
| `TR` | 翻译 |
| `3D-generation` | 3D 生成 |
| `World-Model` | World-Model |
| `Realtime-Chatting` | Realtime-Chatting |

一个模型常常带多个 capability，`index.md` 中按 `capabilities[0]`（主能力）归类，
查找时按中文标签即可定位章节。

### 3. Raw 层（原始层） — `raw/`

从 help.aliyun.com 爬取的原始文档，按分类存放：

- `raw/model-user-guide/` — 模型使用指南
- `raw/application-user-guide/` — 应用使用指南
- `raw/model-api-reference/` — 模型 API 参考
- `raw/application-api-reference/` — 应用 API 参考

当 wiki / models 层信息不足时，从 raw 层获取完整原文。

## 强约束

- **回答必须基于 `wiki/` 或 `raw/` 下的实际文件内容**，不得凭印象编造 API、参数名、错误码或定价数字。
- **引用时附带相对路径**（如 `wiki/api/qwen-api.md`），方便用户验证。
- 如果在 `wiki-metadata.json` 中查到某页面 `qualityScore <= 2`，直接绕过 wiki 该页，回退到 `raw/` 原文回答。

## 查阅流程

1. **模型规格类问题先查 models**：
   - **具体某个模型**的能力、上下文、QPM、价格、官方示例代码 → 看 `index.md` 定位家族 → 打开 `groups/<slug>.json`
   - **跨家族筛选模型**（如「上下文 ≥ 1M 的模型」「支持 function-calling 的推理模型」）→ grep `models.jsonl`
   - **按家族维度筛选**（如「有哪些纯推理家族」「moonshot 旗下都有哪些家族」）→ grep `families.jsonl`
   - 命中后按 `detailPath` 打开对应 `groups/<slug>.json` 取 `samples` / `predictConfig` 等完整字段
2. **概念/使用方式查 wiki 索引**：读取 `wiki/index.md` 找到对应的主题页、概念页或对比页
3. **概念/对比优先**：跨领域问题或方案选型问题，优先看 `wiki/concepts/*` 与 `wiki/comparisons/*`
4. **回溯 raw 原文**：从主题页末尾的 `## 来源文档` 列表点进 `raw/.../*.md` 看完整细节
5. **全文索引**：`llms.txt` 含完整目录树，可快速定位
6. **特定参数/错误码**：直接在 `raw/` 下用 grep

## 快速定位映射

| 关键词                                | 推荐入口路径                                             |
| ------------------------------------- | -------------------------------------------------------- |
| 某模型的 contextWindow / 价格 / QPM / sample code / 入参定义 | `models/groups/<slug>.json`（从 `models/index.md` 找 slug） |
| **跨家族筛选模型**：按 contextWindow / capability / feature / price 批量查找 | `models/models.jsonl`（`grep` / `jq` 一行一模型） |
| **选型/推荐**：某场景该用哪个模型、同族里选哪个、模型不适合干什么 | `models/models.jsonl` 的 `profile` 字段（`scenes` / `oneLinePositioning` / `familyTier` / `notSuitableFor`） |
| **按家族筛选**：按 primaryCapability / providers / itemCount / maxContextWindow 找家族 | `models/families.jsonl`（一行一家族，含 items[] 摘要） |
| 模型家族总览 / 按能力分桶浏览         | `models/index.md`                                        |
| 主题页 / API 文档（按功能领域查找）    | `wiki/index.md`（完整索引入口）                          |

> 实际文件名以 `wiki/index.md` 为准；上表若有出入应回到索引页查找。

## 注意事项

- 文档持续更新，如遇矛盾以 `models/` > `raw/` > `wiki/` 的顺序为准
  （`models/` 直接拉自 console 网关，最新；`raw/` 是源站爬取；`wiki/` 是 LLM 合成可能滞后）

## 本地自愈缓存（内容环）

本 skill 支持**本地自愈缓存**：包内 wiki 没答上时，agent 用包内权威源（`models/`/`raw/`）本地编译补页，即时生效。
这是双环里的**内容环**（只改知识产物、不改生成机制；机制进化在中心外环）。产物是**持久缓存**，
**不修改包内 base wiki**。完整设计见 `docs/design/wiki-local-skill.md`。

**三时刻正确性**：编译时脚本验真授予 verified → 会话首次 init 增量 lint 定 lintState → 读取时一次哈希比对兜会话中途更新、按 lintState 分流。
缓存**不按版本作废**（键=源内容哈希）；skill 更新只换包，过期页被命中时由 agent 重读证据纠正。

### 隐私边界（默认不采集用户 query）

- **默认零外发**：缓存与 journal 只存 `~/.bailian/wiki-local/`，**不上传**。
- **不主动采集 query**：不上传用户问题原文 / 会话片段。本地缓存保存的证据引文来自包内公开源（非用户内容），默认不上传。
- **可选无内容元数据**（opt-out，可关）：仅 `failureType + pageKey + contractVersion + 假名计数`，无自由文本字段。
  **pageKey 只允许包内 wiki slug 派生**（公共词表，不编码用户主题）；新主题 key 与 missing-entity 实体名**只进 Tier2**。
- **可选逐案明示分享**（opt-in）：用户主动命令 + **预览完整 payload + 确认**才上传单条；不确认永留本地。
- **企业可全关**：管理员可禁一切出站。反馈走私有鉴权端点，**绝不走公开仓库**。

### 何时判定没答上、触发本地编译

检索后（`models/` → `wiki/index.md` → 本地 `lookup` → `raw/`）自检：

1. **拆需求**：所需事实 = 实体 × 属性 × 关系。
2. **来源归因**：每条事实标 `skill`/`external`/`parametric`/`none` + 引用。
3. **三态**：SATISFIED（全 skill grounding + **引用可定位**）直接答；DIRECT-ANSWERABLE（models/raw 已含）直接答、达判据则并编译回填；GAP 分类触发。
   verdict 必查引用存在性，定位不到不能判 SATISFIED。
4. **确定性编译判据**：所需事实 ≥2 条或跨 ≥2 源 → 编译；单字段直取 → 不编译。
5. **gap 触发**：
   | failureType | 包内有源？ | 动作 |
   | --- | --- | --- |
   | missing-attribute / needs-synthesis / stale-contradiction / ambiguous | 是 | 本地编译（补页/纠正页 + journal + index） |
   | missing-entity | 否 | 不编译、禁编造；记无内容元数据；告知未覆盖 |
   | needs-external（有证据） | — | 归档仅本机页，标 external，默认不分享 |
   | needs-external（无证据）/ ungrounded | — | 只记 gap 信号 |
6. **不触发**：超百炼范围；单字段已能直取；纯选型用 `profile`；同一 gap 本会话已编译。

> 准则：所需事实能否全部溯源到包内权威源——能则直接答；不能且达编译判据则本地编译；不能且无源则记无内容信号并如实告知。

### 缓存生命周期与命令序列

- 本地页**只增不改 base**；base 有错**记 errata，不生成覆盖页**。
- **持久缓存**（`~/.bailian/wiki-local/`，无版本键、无 spool）：页正文可 LRU 淘汰，元数据 + journal 永久；journal 带页快照 + `uploaded` 标记即发件箱。
- 本地缓存发现走 `lookup`（脚本读最新磁盘），不读 index 快照；index.md 只是可再生视图。
- **脚本位置与路径**：确定性脚本随包发布于本 skill 根的 `scripts/local-wiki.mjs`。执行时**必须用 skill 安装目录的绝对路径**（记为 `$SKILL_DIR`，即本 SKILL.md 所在目录），**不要相对用户 cwd**（否则解析不到）。脚本默认把 `$SKILL_DIR` 当作权威包根、缓存写到 `~/.bailian/wiki-local/`。

```
会话首次：node "$SKILL_DIR/scripts/local-wiki.mjs" init   # 版本变才全量 lint
每次查询：
  1. 检索包内 models/index.md → wiki/index.md
  2. node "$SKILL_DIR/scripts/local-wiki.mjs" lookup --topic "<主题>"   # 输出含 lintState；不足再 raw grep
  3. 填 ledger.json（事实 source tag + citation）
  4. node "$SKILL_DIR/scripts/local-wiki.mjs" verdict --ledger ledger.json
  5. 分流：SATISFIED/单字段→直接答；DIRECT-ANSWERABLE 达判据→直接答+compile 回填；
     needs-review/unverified→重读证据重编译；evicted→按元数据按需重编译；
     GAP 达判据→合成补页→ node "$SKILL_DIR/scripts/local-wiki.mjs" compile --pageKey --content --claims（验真授予）→用补页答；
     GAP 无源→ node "$SKILL_DIR/scripts/local-wiki.mjs" record --failureType missing-entity →告知未覆盖
  6. 可选 opt-in：node "$SKILL_DIR/scripts/local-wiki.mjs" share --caseId（预览→确认→上传）
```

**已知边界**：引文存在但不支持论断（散文综合）脚本查不出，靠 agent 纠正时重读证据或分享交中心 judge。
