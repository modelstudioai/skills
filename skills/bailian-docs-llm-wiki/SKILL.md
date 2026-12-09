---
name: bailian-docs-llm-wiki
description: >-
  阿里云百炼（Model Studio / DashScope / 灵积）平台技术文档知识库（LLM Wiki）。当用户查询百炼或 DashScope 的
  模型列表、API 参数、错误码（如 429、Throttling）、限流与配额（RPM/TPM/QPS、TPM 不够用、限流提额）、
  应用开发（智能体/RAG/知识库/记忆/插件）、模型对比与定价、SDK/OpenAI 兼容接口、
  多模态能力（语音/图片/视频）、Token 计费等问题时激活；调用 dashscope.aliyuncs.com 或通义千问 qwen 系列模型
  遇到 429、限流、TPM/RPM 超限等报错时，即使没有提到"百炼"也应激活。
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
- 429 / Throttling 报错、RPM/TPM/QPS 限流与提额（含调用 DashScope 接口但未提"百炼"的情况）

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

每篇主题页末尾都有 `## 来源文档` 段落，列出对应的 raw 原文路径与官网链接，可用于追溯和深度阅读。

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
- `raw/application-api-reference/` — 智能体 / 应用 API 参考（应用调用 DashScope API、Managed Agent、Flow Agent、Knowledge(RAG)、Sandbox、长期记忆、MCP/Skill API 等）
- `raw/token-plan-user-guide/` — Token Plan（套餐 / 计费 / 用量）
- `raw/cli/` — 百炼 CLI
- `raw/product-updates/` — 产品动态

当 wiki / models 层信息不足时，从 raw 层获取完整原文。
每篇 raw 文档开头的 frontmatter 带 `source_url`（help.aliyun.com 官网原文链接），引用时使用它。

## 强约束

- **回答必须基于 `models/`、`wiki/` 或 `raw/` 下的实际文件内容**，不得凭印象编造 API、参数名、错误码或定价数字。
- **引用给官网链接**：结论对应的 raw 文档取其 frontmatter 的 `source_url`；wiki 页取末尾 `## 来源文档` 中的官网链接；模型规格取 `models/` 的 `docUrl`。`raw/...md`、`wiki/...md` 等本地路径用户无法打开，只用于内部追溯，不要作为对用户的唯一依据。
- **对用户的回答只写结论与依据**，不要出现本 skill 的内部流程用语（如 verdict、ledger、验真、溯源、补充页、本地合成、包内、skill 包、脚本输出等）。
- wiki 为 LLM 合成，可能滞后或出错：与 `models/`/`raw/` 冲突时以后者为准，必要时回退 `raw/` 原文。

## 查阅流程

1. **模型规格类问题先查 models**：
   - **具体某个模型**的能力、上下文、QPM、价格、官方示例代码 → 看 `index.md` 定位家族 → 打开 `groups/<slug>.json`
   - **跨家族筛选模型**（如「上下文 ≥ 1M 的模型」「支持 function-calling 的推理模型」）→ grep `models.jsonl`
   - **按家族维度筛选**（如「有哪些纯推理家族」「moonshot 旗下都有哪些家族」）→ grep `families.jsonl`
   - 命中后按 `detailPath` 打开对应 `groups/<slug>.json` 取 `samples` / `predictConfig` 等完整字段
2. **概念/使用方式查合成层索引**：读取 `wiki/index.md` 找主题/概念/对比页
3. **概念/对比优先**：跨领域问题或方案选型问题，优先看 `wiki/concepts/*` 与 `wiki/comparisons/*`
4. **回溯 raw 原文**：从主题页末尾的 `## 来源文档` 列表点进 `raw/.../*.md` 看完整细节
5. **全文索引**：`llms.txt` 含完整目录树，可快速定位
6. **特定参数/错误码**：直接在 `raw/` 下用 grep

**贯穿规则**：
- 合成层（`wiki/` + 本地补充页）是 LLM 合成，**价格/窗口/QPM/参数等硬事实与 `models/`/`raw/` 冲突时一律以 `models/`/`raw/` 为准**；
- 包内无源的事实如实告知未覆盖，**不编造**。

## 快速定位映射

| 关键词                                | 推荐入口路径                                             |
| ------------------------------------- | -------------------------------------------------------- |
| 某模型的 contextWindow / 价格 / QPM / sample code / 入参定义 | `models/groups/<slug>.json`（从 `models/index.md` 找 slug） |
| **跨家族筛选模型**：按 contextWindow / capability / feature / price 批量查找 | `models/models.jsonl`（`grep` / `jq` 一行一模型） |
| **选型/推荐**：某场景该用哪个模型、同族里选哪个、模型不适合干什么 | `models/models.jsonl` 的 `profile` 字段（`scenes` / `oneLinePositioning` / `familyTier` / `notSuitableFor`） |
| **按家族筛选**：按 primaryCapability / providers / itemCount / maxContextWindow 找家族 | `models/families.jsonl`（一行一家族，含 items[] 摘要） |
| 模型家族总览 / 按能力分桶浏览         | `models/index.md`                                        |
| 主题页 / API 文档（按功能领域查找）    | `wiki/index.md`（完整索引入口）                          |
| OpenAI 兼容接口 | `wiki/concepts/openai-compatible-interface.md` |
| API Key 与鉴权机制 | `wiki/concepts/api-key-authentication.md` |
| 异步任务模式（提交-轮询） | `wiki/concepts/async-task-pattern.md` |
| RAG 与知识检索增强 | `wiki/concepts/rag-knowledge-retrieval.md` |
| 流式输出与实时交互 | `wiki/concepts/streaming-output.md` |
| 函数调用与工具编排 | `wiki/concepts/function-calling-and-tools.md` |
| 业务空间与多租户隔离 | `wiki/concepts/workspace-isolation.md` |
| Token 计量与计费体系 | `wiki/concepts/token-metering-and-billing.md` |
| 地域与接入地址选择 | `wiki/concepts/region-and-endpoint.md` |
| Token Plan 个人版与团队版对比 | `wiki/comparisons/token-plan-personal-vs-team.md` |
| 图像、视频与3D生成能力对比 | `wiki/comparisons/image-vs-video-vs-3d-generation.md` |
| 三种 Agent API 方案对比 | `wiki/comparisons/managed-agents-vs-flow-agent-vs-openai-compatible.md` |
| RAG 检索增强与长期记忆对比 | `wiki/comparisons/rag-vs-long-term-memory.md` |
| 模型训练与高速推理对比 | `wiki/comparisons/model-training-vs-high-speed-inference.md` |

> 实际文件名以 `wiki/index.md` 为准；上表若有出入应回到索引页查找。

## 注意事项

- 文档持续更新，如遇矛盾以 `models/` > `raw/` > `wiki/` 的顺序为准
  （`models/` 直接拉自 console 网关，最新；`raw/` 是源站爬取；`wiki/` 是 LLM 合成可能滞后）
- **本地补充页与 `wiki/` 同级**（均为合成层），可信度低于 `models/`/`raw/`；硬事实永远以 `models/` 为准。

## 本地补充缓存（答后收尾，不在回答关键路径上）

**回答路径保持纯净**：先按「查阅流程」检索并直接回答用户，回答过程中不跑脚本、不提缓存。答完之后再按下面规则收尾：

- **回填（达判据必做）**：回答完成后，清点本次引用的事实——**≥2 条事实，或跨 ≥2 个源，且 verdict 非 SATISFIED**（即包内没有等价页覆盖）→ 必须执行 verdict→compile，把这次综合沉淀成补充页。单事实直取、或包内已有等价页（SATISFIED）→ 不编译。判据数的是「刚才用了几条事实」，不是预测「会不会被再问」；一次性问题由 LRU 自动淘汰，无需事前判断重复。
- **复用（可选）**：想复用之前编译过的补充页 → 回答前可执行一次 `lookup`，`matches` 为空就继续正常检索，不要反复重试。

规则：
- 脚本任何一步报错、无输出或结果看不懂，**直接放弃缓存流程、照常回答**，不要排查脚本、不要读脚本源码。
- 补充页仅存本机 `~/.bailian/wiki-local/`（可用环境变量 `BAILIAN_WIKI_LOCAL` 改到可写目录），**不修改包内内容**。
- 补充页属 **wiki 级合成产物**，可信度低于 `models/`/`raw/`，硬事实以 `models/` 为准；对用户引用时仍给原始文档的官网链接，不要提补充页或缓存本身。

**脚本与路径**：脚本随包发布于本 skill 根的 `scripts/local-wiki.mjs`。执行须用 **skill 安装目录绝对路径**（记为 `$SKILL_DIR`，即本 SKILL.md 所在目录），不要相对用户 cwd。脚本默认以 `$SKILL_DIR` 为权威包根。

**命令序列**（ledger/claims/正文写到 `mktemp -d` 建的独立临时目录，避免多会话并行互相覆盖，也不要写进用户 cwd）：

```
WORK=$(mktemp -d)
node "$SKILL_DIR/scripts/local-wiki.mjs" init                       # 会话首次
node "$SKILL_DIR/scripts/local-wiki.mjs" lookup --topic "<主题>"     # 可选：查已有补充页
# —— 以下在已经回答用户之后执行；达判据（≥2 事实或跨 ≥2 源、非 SATISFIED）必做 ——
# 写 "$WORK/ledger.json"（格式见下，逐条列出本次引用的事实）
node "$SKILL_DIR/scripts/local-wiki.mjs" verdict --ledger "$WORK/ledger.json"
#   - state=DIRECT-ANSWERABLE 且 shouldCompile，或 state=GAP 且 compileSources 非空 → 写正文与 claims 后 compile（必做）
#   - state=GAP 且无源 → record --failureType missing-entity
#   - cacheActions 含 needs-review/unverified/evicted → 重读证据后重新 compile 纠正
#   - state=SATISFIED 或单事实直取（shouldCompile=false）→ 结束，不编译
```

**compile 命令**（必填 `--title`/`--topics`，正文用 `--contentFile`）：

```
node "$SKILL_DIR/scripts/local-wiki.mjs" compile \
  --pageKey <category/slug> --title "<标题>" --topics "<词1,词2>" \
  --contentFile "$WORK/page.md" --claims "$WORK/claims.json"
```

**ledger 格式**（verdict 输入）：

```json
{ "question": "...", "requiredFacts": [
  { "id": "f1", "source": "skill", "citation": "models.jsonl#kimi-k2.5.contextWindow", "cachePageKey": "可选，命中缓存页时填" } ] }
```

`source` ∈ skill/external/parametric/none；`citation` 为包内源指针；`citedLayer` 可省略（脚本按 citation 前缀自动推断）。

**claims 格式**（compile 输入，每条须被正文反映）：

```json
[ { "id": "c1", "assertion": "上下文 262144", "evidenceQuote": "262144",
    "sourcePointer": { "type": "models", "ref": "models.jsonl#kimi-k2.5.contextWindow" }, "valueAtCompile": "262144" } ]
```

**指针写法**：
- models 字段：`models.jsonl#<model>.<field>`（`<model>` 用 models.jsonl 的 `model` 值，含点如 `kimi-k2.5` 直接写）；
- models 数组项：`models.jsonl#<model>.prices[type=input_token].price`；
- raw 文件：`raw/<分类>/<文件>.md`（文件级，引文须在该文件中）。
- **正文必须包含每条 claim 的引文/值**，否则验真不通过（body-not-bound）。

## 反馈上传（答后收尾，opt-in，不在回答关键路径上）

> 设计依据：`docs/design/wiki-query-feedback-loop.md`。隐私原则：**raw query 永不出本机**，上传的是编译/verdict/lint 产生的结构化 IR（无自由文本）。信号先去 journal 成熟、再经 askUser 同意后才上传。

### 流程概述

```
答完用户 → verdict/compile/record 产 journal 条目
         → signal 生成结构化信号（_meta.needsConsent 判断是否需要问用户）
         → 成熟后 askUser 征求同意
         → share 上传到 FC
```

### 信号类型与触发条件

| 信号类型 | 触发场景 | 何时调 `signal` |
|---------|---------|----------------|
| `demand` | verdict state=DIRECT-ANSWERABLE 且 shouldCompile → compile 后 | compile 完成后立即调 |
| `gap` | verdict state=GAP 且无源 → record 后 | record 完成后立即调 |
| `errata` | lint 发现 needs-review/unverified（源已变，声明失效） | lint 发现后 agent 确认事实确实过期 |
| `replay-probe` | 回答成功、信息完整、预期未来会被再问 | agent 将原始 query 改写为自包含标准问句后调 |

### consent 管理

信号生成后 `_meta.needsConsent` 会指示是否需要征求用户同意：

- **Tier1**（全公共词表，无内容）→ 不需要 consent，直接可上传
- **Tier2**（含 unknown/证据/问句）→ 需 consent

consent 生命周期：
```
none → 成熟后 askUser → allow-once（仅此条）/ allow-session（本次会话同类） / allow-always（永久该类型） / deny（冷却30天）
```

**askUser 规则**：
1. 在答后收尾、不在回答关键路径上询问
2. 预览即所传（把 signal JSON 展示给用户）
3. 每会话至多问 1 次、被 deny 后 30 天内不重复问同类

### 命令序列

```bash
# 1. 生成信号（从 journal 条目）
node "$SKILL_DIR/scripts/local-wiki.mjs" signal \
  --caseId "<pageKey或ts>" --type demand|gap|errata|replay-probe \
  [--question "<改写后的标准问句>"] [--intentType "<意图类型>"] \
  [--anchors "anchor1,anchor2"]

# 2. 查看 consent 状态
node "$SKILL_DIR/scripts/local-wiki.mjs" consent list
node "$SKILL_DIR/scripts/local-wiki.mjs" consent check --scope demand

# 3. 用户同意后记录 consent
node "$SKILL_DIR/scripts/local-wiki.mjs" consent set \
  --scope demand --decision allow-always|allow-once|allow-session|deny

# 4. 上传（需环境变量 FEEDBACK_INTAKE_URL）
node "$SKILL_DIR/scripts/local-wiki.mjs" share --caseId "<pageKey或ts>"
```

### replay-probe 改写安全（硬约束）

唯一含问句文本的信号类型，必须遵守：
1. 问句只用包内词表（models 实体/属性/slug/概念）+ 通用疑问词
2. 原始 query 的专名/数字/日期/路径剔除或泛化
3. 脚本 `checkReidentifiability()` 自动检查数字串/UUID/长专名，命中则拒入 signal
4. raw query 永不出本机

### 环境变量

| 变量 | 说明 |
|------|------|
| `FEEDBACK_INTAKE_URL` | FC HTTP 触发器地址，share 上传目标 |
| `BAILIAN_WIKI_FEEDBACK` | 设为 `off` 全关反馈上传 |
