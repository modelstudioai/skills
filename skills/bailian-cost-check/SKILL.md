---
name: bailian-cost-check
description: 百炼费用诊断。用于排查账单上涨、费用归属、余额消耗及降本机会；对比相邻完整自然日的费用，定位异常模型或 API Key 的高峰时段，并结合日志追溯业务空间、来源 IP 与任务，输出有证据的原因判断和分级优化建议。
metadata:
  version: "1.0.0"
---

# 百炼费用诊断

## 一句话说明

定位百炼费用异常的业务来源，并给出可执行的成本优化建议：比较相邻完整自然日的账单，识别费用涨幅超过 100% 的对象，定位高峰时段，再通过日志追溯模型、业务空间、API Key、来源 IP 与具体任务。输出费用变化、业务归属、余额消耗情况及分级处置建议。应用内优先通过 `cost_insight` 工具完成取数和分析；具体执行方式及凭证要求见下文。

## 百炼 CLI 依赖

仅在运行本地脚本时检查。若宿主已提供 CLI，按「前置条件」中的实际路径执行以下命令。

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 何时使用

用户提到以下意图时触发：

- 百炼成本分析 / 费用研判
- 费用为什么涨 / 日环比异动
- 余额还能用几天
- 模型 / 业务空间 / API Key 费用占比
- 成本优化建议

## 边界（不做什么）

本 Skill 只回答「钱花在哪、为什么涨、怎么省」。**失败率、429 限流、错误码、告警与 SLA 属于 `bailian-api-health`，不在本 Skill 出条目**；模型选型/档位是否偏重属于 `bailian-model-fit`。这些技能已在同一份巡检报告里产出对应结论（模型选型在成本运营域），这里重复写只会得到一堆「预计节省 ¥0/月」的噪声。

## 前置条件

| 依赖 | 要求 |
| --- | --- |
| Node | 22.13 及以上，脚本仅用内置模块，无需 `npm install`（宿主自带 Node 直接运行） |
| `bl`（bailian-cli） | 已在 PATH 中，或用环境变量 `BAILIAN_BIN` 指向它；指向 `bailian.mjs` 这类 node 脚本时用 `BAILIAN_NODE`（默认 PATH 里的 `node`）启动 |
| 凭证 | 由应用 App Tool 注入 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET` / `ALIBABA_CLOUD_REGION_ID`，脚本不读文件、不读取宿主环境 |

## 执行方式（Skill 自包含流程）

本 Skill 把“取数 → 判定异常 → 定位高峰 → 抽样日志识别业务 → 写结论与建议”全部编排在自身流程。

1. Skill 识别到成本相关意图后，调用应用工具 `cost_insight`（可传 `{ workspaceId?: string }` 限定业务空间）。
2. `cost_insight` 在应用内部按下面「固定执行步骤」跑完，返回结构化 JSON；任何一步失败都只记录缺口，不跳过后续结论。
3. Skill 直接展示给用户。

## 固定执行步骤

### 第 1 步：判定费用异常（阈值 100%）

- 使用 App Tool 调用时捕获的云账号，由 Service 注入本次子进程私有环境中的阿里云 AK/SK 与地域，调用 `GetBillingOverview` / `GetBillingTrend` / `QueryAccountBalance`。
- 按 全局 / 模型 / 业务空间 / API Key 四个切面比较昨日 vs 前日完整自然日。
- **只有涨幅超过 100%（费用翻倍）或前一日零消费且新增 ≥¥100 才算异常**；50%~100% 属于正常波动，不写成优化条目。
- 脚本只在事实里标注是否超阈值（`thresholdExceeded`）并附高峰/抽样线索；是否成条、优先级（红/橙/黄）由模型判断。增量 ≥¥1,000 且达到 3 倍或前一日零消费的情况通常应为红色。
- 同时本地计算余额可用天数、九维占比等硬性指标。

### 第 2 步：定位异常对象自己的高峰时段（查费用突增的那一天）

- **先确定异动日**：第 1 步账单对比里判定为异常的那一天（工具返回的 `day`，通常是昨日，例如 `2026-11-02`）。下面所有时间参数都用这个日期，**不要用今天**——今天的数据不完整，查出来的高峰与这次费用上涨无关。
- 对每个判定为异常的模型，执行 `bl monitor metrics --metric model_call_count --step 3600 --model <模型> --start-time "<异动日> 00:00:00" --end-time "<异动日> 23:59:59"`，只取该模型在异动日的小时序列。
- 点位时间戳是**小时桶的结束时间**，标签按 `[ts-1h, ts)` 生成（`ts=18:00` → `17:00–18:00`，跨天显示 `24:00`）。
- 取调用量最高的桶，记录时段、调用量、占该模型异动日调用的比例。**不要用账号整体高峰代替模型自己的高峰**，整体高峰常被别的业务带偏。
- 小时趋势接口失败，或该模型异动日的小时序列全为 0（离线 Batch、非实时调用、日期取错）时，退回 `bl log audit list --model <模型> --start-time "<异动日> 00:00:00" --end-time "<异动日> 23:59:59" --max-results 50` 按调用开始时间分小时统计，并在结果里标明来源为审计日志。
- 抽样对象 = **异常模型 + 本月金额 Top 模型补足，最多 3 个**：大额模型即使日环比平稳也要有自己的高峰与抽样，否则只能借用账号整体样本，场景与工具就会失真。
- **API Key 维度命中阈值时，Key 也有自己的高峰**：执行 `bl monitor metrics --metric model_call_count --step 3600 --api-key-id <Key> --start-time "<异动日> 00:00:00" --end-time "<异动日> 23:59:59"`，最多深挖 2 个 Key；接口失败时退回 `bl log audit list --api-key-id <Key>` 分小时统计。
- 只有全局 / 空间 / 整体维度的异动才使用账号整体高峰，并必须写明“账号整体”，不得把它冒充成某个模型或 Key 的高峰。

### 第 3 步：在高峰时段抽样日志，识别“谁在调用、在做什么”

- 若已知该模型 `supportedInferenceLog:false`（视频 / 图片等能力上不投递正文），跳过推理日志抽样，直接用审计日志元数据兜底；能力标记取自本次运行已抽到的推理日志行，或按审计日志的计费用量类型（视频时长 / 图片规格）判断，同一模型只判定一次。
- 否则执行 `bl log inference list --model <模型> --start-time <高峰起点毫秒> --end-time <高峰终点毫秒> --max-results 12`。
- 在本地解析（不把原始日志整段交给模型）：
  - 最后一条 user 消息的前 60 字 → 任务内容，按相似度归并取 Top 3；
  - `response.body.choices[].message.tool_calls[].function.name` → 工具调用；
  - `usage` → 输入 / 输出 / 缓存 / 推理 tokens，并算单次输入均值与缓存命中率；
  - `apikeyId`、`workspaceId` → 调用方归属。
- 视频 / 图片等 `supportedInferenceLog:false` 的模型拿不到正文，一律用 `bl log audit list --model <模型> --start-time <起点> --end-time <终点> --max-results 20` 兜底，取业务空间、API Key、来源 IP 与计费用量（视频时长 / 分辨率 / 比例、图片规格），并在结论里写明“该模型能力上不投递推理日志正文（supportedInferenceLog=false），只能从调用元数据还原规格与归属”。
- **Key 维度另走一条链**：`bl log audit list --api-key-id <Key>` 拿模型构成、业务空间、来源 IP、计费用量与状态码，`bl log inference list --api-key-id <Key>` 拿任务内容与工具调用；Key 下可能混有视频/图片模型，推理正文缺失时用审计日志兜底，不影响归属结论。
- 用 `bl workspace list` 把 `llm-xxx` 还原成可读的业务空间名。

### 第 4 步：把高峰与抽样结论写进“问题描述”

**一条建议只讲一个异常对象**：一个模型或一个 API Key 各成一条，不同模型、不同 Key 的异常不得合并（本地 `--finalize` 会拒绝同时引用两个命中阈值事实的条目）。只有一种例外：`model-N` 事实的 `workload` 写明该模型高峰调用来自某个 Key、且该 Key 也命中阈值时，才允许合并为一条，`evidenceIds` 只放这一个 `model-*` 和一个 `key-*`，并在标题或 `problem` 写明“由 Key xxx 引起”。

每条异动建议的 `problem` 必须依次包含三部分，缺一不可（**只写本条对象自己的数据，不得掺入其他模型/Key/空间的月度金额、占比、“环比平稳”等背景数字**；其他对象只能作为调用方归属出现，并说明与本条异常的关系）：

1. 费用变化：`单日费用由 ¥A 增至 ¥B（+¥C，涨幅 D%）。`
2. 高峰时段：模型用 `peak-N`、Key 用 `kpeak-N`，写成 `该模型/该 Key 调用量最高的时段是 MM-DD HH:00–HH:00（N 次，占其异动日 X%）。`；只有全局/空间维度才引用 `peak-hour` 并写明“账号整体”。
3. 日志抽样：模型用 `trace-N`、Key 用 `ktrace-N`，写成 `抽样 N 条推理/审计日志，<模型构成>，<单次输入均值或视频规格>，N 条带工具调用（…），任务内容集中在「…」，调用来自业务空间「…」、API Key …、来源 IP …。`；文本类模型必须点名抽样里出现的工具名与具体任务内容。

取证失败时如实写明“未取到小时级调用趋势 / 该时段无匹配记录”，不得省略这一部分。

### 第 5 步：按识别出的业务写执行建议

- `action` 从客户业务视角写，用 `1、2、3、4、` 分步骤。
- 第 1 步必须直接点名第 3 步识别出的对象：业务空间名称 / ID、API Key、来源 IP、任务内容或 skill，让客户知道去哪个业务、找谁；合并的同源条目必须写明“由 Key xxx 引起”。
- **问题描述里已明确的业务信息要在执行建议里重复出现**：模型名、业务空间、API Key、来源 IP、任务内容 / skill、视频图片规格、错误码与状态分布，都要写进 1、2 步，使用者才能直接据此定位是哪里的使用或问题，不必回头翻问题描述；只给编号或“确认调用来源”这类泛化表述视为不合格。
- 第 2 步引用抽样里的量化事实（调用次数、单次输入 tokens、缓存命中率、工具调用、视频规格、成功/失败条数、Key 数量等），判断是业务放量、重复提交还是失败重试在放大；抽样确实没有量化事实时，改为让业务方提供该时段的任务清单与预期调用量，不写“对比前一日同时段”这类空泛步骤。
- 第 3 步给出与抽样内容对应的具体动作（分批 / 复用缓存 / 换模型；合并重复视频任务 / 降分辨率试拍等）。
- **禁止出现任何 `bl` 命令、命令行或内部工具名**：这些只是应用内部取数手段，不是给客户的操作步骤；报告里的 `commands` 一律输出空数组。

### 第 6 步：模型归纳与兜底

- 调用 `bl text chat --model qwen-plus` 归纳证据生成结论；`problem` / `action` / `process` 全部由模型撰写，脚本只做事实计算、去命令与百分比校验，不补写也不改写建议。
- 模型失败、超时、输出非法、引用不存在的证据或百分比时，返回本地算出的 headline / summary 概览（`degraded:true`），`recommendations` 为空；建议只由模型产出，脚本不再按规则拼装任何条目。
  > 为什么不用旗舰思考模型：同一份约 2.6 万 token 的证据，`qwen3.8-max` 光生成就要 4 分钟以上，会超过应用 300 秒的超时；`qwen-plus` 约 45 秒完成，且本步骤只做归纳、不需要推理。

## 深度取数（把能自动化的排查先做完）

在账单/趋势之外，脚本会一次性执行下列命令（全部只读，约 30–60 秒；异动模型越多越久），把结果算成结构化事实（`facts`）交给模型：

| 命令 | 拿到什么 | 用在哪 |
| --- | --- | --- |
| `bl workspace list` | 业务空间 ID → 名称 | 把账单里的 `llm-xxx` 还原成可读空间名 |
| `bl monitor overview --days 7` | 近 7 天调用总量、平均耗时 | 汇总事实，供模型引用 |
| `bl monitor metrics --metric model_usage`（Top 2 模型，本月） | input / output / cached tokens | 算缓存命中率，未命中部分按输入价估算可省金额 |
| `bl usage free --all` | 免费额度剩余与到期日（全部模型） | 作为 `free-tier` 事实（剩余量、到期日、按单价折算的等价金额）交给模型判断是否值得成条 |
| `bl monitor metrics --metric model_call_count --step 3600 --model <抽样对象>`（异动日，不是今天） | 该模型按小时的调用量，取最高桶得到模型自己的高峰时段 | 抽样对象 = 异常模型 + 本月金额 Top 模型补足，最多 3 个；问题描述写明“该模型调用量最高的时段（N 次，占该模型异动日 X%）”；接口失败或全为 0 时退回 `bl log audit list` 分小时统计 |
| `bl monitor metrics --metric model_call_count --step 3600 --api-key-id <异常 Key>`（异动日） | 该 Key 按小时的调用量，取最高桶得到 Key 自己的高峰时段 | 最多深挖 2 个异常 Key；问题描述引用 `kpeak-N`，不得用模型或账号整体高峰代替 |
| `bl log inference list --model <抽样对象> --start-time/--end-time`（高峰时段 12 条） | 任务提示词、工具调用、单次输入 tokens、缓存命中 | 归纳“在做什么”，并据 `apikeyId` / `workspaceId` 识别调用方；已知 `supportedInferenceLog:false` 时跳过本行 |
| `bl log audit list --model <抽样对象> --start-time/--end-time`（高峰时段 20 条） | 业务空间、API Key、来源 IP、httpStatus、视频/图片计费用量 | 推理正文未投递（视频/图片模型能力所限）时的归属兜底，写进问题描述与建议 |
| `bl log audit list --api-key-id <异常 Key>` + `bl log inference list --api-key-id <异常 Key>`（高峰时段） | 该 Key 下的模型构成、任务内容、工具调用、业务空间、来源 IP、计费用量 | Key 维度异常的深挖：证明这个 Key 在跑哪些模型、什么业务（`ktrace-N`），并据此写执行建议 |
| `bl log audit list --hours 24 --max-results 50` | 每次调用的 Key、来源 IP、模型、usage（含 cached/reasoning tokens） | 来源 IP、平均输入长度、推理 token 占比；Key 只用于定位调用方，不做集中度结论 |
| `bl model search --keyword <模型>` | 目录价、能力（cache/batch）、文档地址 | 缓存价差、Batch 五折、同系列更便宜模型的场景测算 |

> 推理日志需先开启投递（`log inference enable`，账号级开关）；未开启时该步只记录缺口，其余结论照常产出。开关只是前置条件：是否真的带正文由模型能力 `supportedInferenceLog` 决定，视频 / 图片等模型即使已开启也只有元数据。

派生测算（都带计算式与假设，作为 `cache-*` / `batch-*` / `route-*` / `long-context` / `reasoning-share` 事实交给模型；是否成条、怎么写由模型决定）：

- **上下文缓存**：命中率 <80% 时，按“提到 90%”估算未命中 token × 价差；标明是理论上限。
- **Batch**：模型支持 batch 时，按“20% 离线流量迁移”估算五折价差。
- **模型路由**：同系列存在输入/输出价都低于 70% 的候选时，按“30% 流量迁移”估算，并要求先做 A/B。
- **长上下文**：审计抽样的平均输入 ≥32k 时，按“裁剪 30%”估算输入侧节省。
- **推理 token**：抽样输出中 reasoning token ≥40% 时，提示对简单任务关闭深度思考。

失败率、429 限流、错误码构成与告警覆盖不在这里成条，统一由 `bailian-api-health` 产出；本 Skill 只保留它们与费用相关的部分（如重试放大用量带来的账单变化）作为背景，不单独出建议。

审计抽样里的单 Key 占比、样本量本身、统计覆盖与账单延迟同样不成条：Key / IP 只用于在建议里定位调用方，覆盖缺口只在 `summary` 说明，避免把“无价值提醒”混进待优化列表。

`bl deploy list` 等需要模型 API Key 的命令不可用时，脚本只在 `gaps` 里记录缺口，不影响其余结论。

## 登录方式（命令行，免浏览器）

`bl` 登录只使用 OpenAPI AK/SK，**不打开浏览器、不要求人工点击**：

```bash
bl auth login --open-api --access-key-id <AccessKeyId> --access-key-secret <AccessKeySecret>
```

脚本先读 `bl auth status --output json`，仅在未登录或 AK 不匹配时自动执行上面的命令。该登录同时创建 CLI 访问令牌，因此 `bl monitor` / `bl log audit` / `bl usage free` / `bl quota check` 这些 Console 命令也能直接跑，无需浏览器。

## 凭证来源（调用私有环境，不是 fallback）

只调用应用的 App Tool `cost_insight`。应用在调用时捕获所选云账号，Service 按该账号构建本次脚本子进程的私有环境，**不要读取宿主环境或其他账号凭证来补缺**：

- 脚本唯一来源为 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`、`ALIBABA_CLOUD_REGION_ID`；三项必须由本次调用注入，地域也不从 CLI 参数或其他配置补齐。
- 应用自有数据库使用 `node:sqlite`，SK 加密保存并且只由 Service 内部解密；Agent 与脚本均不得读取数据库、`master.key` 或旧 JSON（包括 `ai-ops-cockpit.json`、`setup.json`），不得自行解密或扫描宿主存储。
- 不接受凭证文件参数，不读取 `BAILIAN_CREDENTIALS_FILE`；即使它指向有效旧文件，也必须忽略，不读取、不回退。
- 缺少任一必需环境项时返回 `state:unconfigured`，仅提示缺失的环境项名称及到应用云账号管理配置账号后重试；不得索要用户在对话中提供 AK/SK，也不得输出环境值、文件路径或建议扩大磁盘权限。
- 私有环境是正常调用的唯一输入，不是数据库、文件、宿主环境不可用时的 fallback；Agent 不得把凭证放入 Tool 参数、命令文本、日志或输出。脚本对 `bl` 的内部授权仍遵循上面的已有调用契约。

账单、余额、Token 监控都只需这套 OpenAPI AK/SK。模型生成（`bl text chat`）另需模型 API Key：读 `DASHSCOPE_API_KEY`（兼容 `BAILIAN_API_KEY` / `BL_API_KEY`），没有时返回 `degraded:true` 规则研判，不中断流程、不触发浏览器登录。

> 任何情况下都不得在本 Skill 或代码里硬编码 AK/SK，也不得把凭证写进日志或输出。

## 输出

```json
{
  "ok": true,
  "state": "ready",
  "headline": "一句话结论（≤180 字）",
  "summary": "简短解释（≤1500 字）",
  "recommendations": [
    {
      "priority": "red",
      "title": "具体建议（带真实模型名 / Key ID / 金额 / 百分比）",
      "action": "业务排查步骤：1、… 2、… 3、…（分步、面向客户，不含命令行）",
      "tags": ["MaaS"],
      "saving": "预计节省 ¥8,600/月（无明确收益时写 预计节省 ¥0/月）",
      "process": ["步骤一", "步骤二"],
      "problem": "问题描述：哪个指标异常、影响多少成本；费用异动时附调用最高时段与高峰日志抽样结论",
      "caution": "注意事项/风险提示",
      "links": [{ "title": "上下文缓存", "url": "https://help.aliyun.com/zh/model-studio/context-cache" }],
      "commands": [],
      "evidenceIds": ["..."]
    }
  ],
  "usage": { "inputTokens": 1234, "outputTokens": 567 },
  "generatedAt": "2026-10-28T12:00:00+08:00"
}
```

| 字段 | 说明 |
| --- | --- |
| `ok` | 是否成功生成可用结论 |
| `state` | `ready` / `error` / `unconfigured` |
| `degraded` | `true` 表示模型生成不可用：只返回本地算出的 headline / summary（金额、占比、余额天数为真实计算值），`recommendations` 为空 |
| `modelError` | 仅在 `degraded:true` 时出现，说明模型未参与的原因 |
| `headline` | 一句话结论，≤180 字 |
| `summary` | 简短解释，≤1500 字 |
| `recommendations` | 按实际命中输出、不足不凑数（最多 8 条），全部由模型生成，priority 仅 `red` / `orange` / `yellow`；`degraded:true` 时为空数组 |
| `tags` | 建议标签数组，如 `["MaaS"]`、`["基础资源"]`、`["风险提示"]` |
| `saving` | 预计月度节省金额，格式固定为 `预计节省 ¥X/月`；无明确收益时写 `预计节省 ¥0/月`。场景型节省会把假设比例写在同一句或 `caution` 里 |
| `process` | 分析过程，最多 3 个步骤，由模型撰写；含内部命令的分句会被剔除 |
| `problem` | 问题描述：哪个指标异常、影响多少成本；费用异动时必须写明调用量最高时段及高峰日志抽样反映的任务内容 |
| `action` | 执行建议：面向客户的**业务视角**排查步骤，用 `1、2、3、4、` 分步骤（找哪个业务团队、核对哪个时段、查什么任务），**不得出现任何命令行或内部工具名** |
| `caution` | 注意事项 / 风险提示 |
| `links` | `[{title,url}]`，只允许百炼官方文档地址，模型自造的 URL 会被丢弃 |
| `commands` | 内部取数命令，**不面向客户**：输出固定为空数组（命令只保留在证据里供复核） |
| `evidenceIds` | 每条建议必须引用真实存在的证据 ID |

> `degraded:true` 时字段结构与 `ready` 一致，调用方无需分支处理；但向用户展示时应说明“模型研判未完成，以下仅为账单概览，暂无优化建议”。

## 约束

- **建议只由模型生成**：脚本只算事实、测算与归属线索，从不按规则拼装 title / action / problem / process，也不在模型输出后补写或改写条目；模型不可用时 `recommendations` 为空，宁可没有建议也不给模板文案。
- **只读**：不修改云资源，不发起充值。
- **面向客户**：`action` / `problem` / `process` 里不得出现 `bl` 命令、命令行或内部工具名，这些只是应用取数用的手段；含命令的分句会被程序剔除。
- **金额 ≠ Token**：Token 数据必须标明时间与空间覆盖，覆盖不足不得称全局用量。
- **余额可用天数** = `账号可用余额 ÷ 账号全量七日日均费用`，仅作参考，不是保证停服时间。余额是账号级共享的，即使限定 `workspaceId`，分母也必须用账号全量趋势，否则会高估天数。
- **口径标注**：限定 `workspaceId` 时，月度金额与各切面都只代表该空间，证据里必须标“本业务空间”，不得说成账号全量。
- **日环比**：用昨日 vs 前日完整自然日；**只有涨幅超过 100%（费用翻倍）或前一日零消费新增，且增量 ≥¥100 才算异常**，50%~100% 视为正常波动不报警；达到 3 倍且增量 ≥¥1000 标红。
- **问题描述三段式**：命中异常时，`problem` 必须依次写清 ① 两日金额、增量与涨幅；② **该异常模型自己**在异动日的调用高峰时段、调用量与占其异动日调用比例；③ 高峰时段日志抽样结论（任务内容、业务空间、API Key、来源 IP、视频/图片规格或单次输入规模）。整体高峰不能替代模型自己的高峰；日志正文不可得时要写明审计兜底拿到的事实，并按能力标记写“该模型能力上不投递推理日志正文（supportedInferenceLog=false）”。
- **执行建议要落到业务**：第 1 步必须点名抽样识别出的业务空间 / Key / 来源 IP / 任务内容；用“对比前一日同时段”“确认调用来源”这类无数据支撑的泛化步骤视为不合格。
- **平稳不成条**：只是金额占比高、日环比平稳的模型 / 业务空间 / Key 不列成优化条目，只放在 `summary` 里交代；自述“环比平稳 / 无明显异常”且拿不出正数节省的条目会被 `--finalize` 丢弃并计入 `omittedUnsupportedRecommendations`。
- **一个对象一条**：不同模型、不同 API Key 的异常各自成条；仅当 Key 就是该模型高峰调用来源时合并，并写明“由 Key xxx 引起”。
- **九维分组**：BASE_MODEL、WORKSPACE_ID、API_KEY_ID、MAAS_TYPE、FEE_TYPE、CHARGE_TYPE、BUSINESS_REGION、SERVICE_SITE、ARTICLE_CODE 是同一账单的不同切面，禁止跨维度求和。
- **切面只做归因背景**：九维切面以 `facet-*` 证据（Top 分组、金额、占比、日环比、分母口径）交给模型；切面本身不构成问题，只有命中 `thresholdExceeded` 或能给出带测算的具体节省动作时才成条，主要用途是给异常条目定位业务空间、Key 与来源 IP。脚本不拼装「<维度>成本重点：X」这类模板建议，模型不可用时也不回退输出切面条目。
- **Key 费用暴涨**：只提示疑似风险，不停用、不轮换、不改配额，必须人工确认。
- **不虚构**：建议里出现证据中不存在的百分比时，该条直接丢弃。

## 错误处理

| 场景 | 行为 |
| --- | --- |
| 本次调用未注入完整的 AK/SK / 地域私有环境 | 返回 `state:unconfigured`，列出缺失环境项名称，提示在应用云账号管理中配置账号后重试；不向用户索要 AK/SK，不读取数据库、`master.key`、旧 JSON 或宿主凭证 |
| 设置了旧凭证文件环境或传入旧凭证文件 CLI 选项 | `BAILIAN_CREDENTIALS_FILE` 完全忽略，不读取、不回退；已删除的 `--credentials-file` 由参数解析直接拒绝 |
| `bl` 未登录或 AK 不匹配 | 自动执行 `bl auth login --open-api --access-key-id ... --access-key-secret ...`；失败则提示检查 AK/SK 权限与网络，**不打开浏览器** |
| 未配置模型 API Key | 账单/余额/Token 仍正常取数并计算；模型生成跳过，返回 `degraded:true` 概览且无建议，流程不中断 |
| 模型调用超时 / 限流 / 非 JSON / 输出截断 / 校验不通过 | 同上：返回 `degraded:true` 概览，`modelError` 说明原因，不冒称 AI 结论，也不补模板建议 |
| 未找到 `bl` / `node` | 返回 `ok:false` 并提示安装 bailian-cli 与 Node 22.13+；凭证不会写入任何文件 |
| 找到 `bl` 但执行报 `env: node: No such file or directory` | 说明拿到的是 node 脚本入口、而进程 PATH 里没有 node（打包应用从 Finder/宿主启动时常见）。应用会通过 `BAILIAN_BIN` 传随包 bl、`BAILIAN_NODE` 传运行它的 node，脚本用 `node <bl> …` 显式启动；独立运行时至少保证 `node` 在 PATH 里，否则按「未找到 node」给出可读原因 |
| Node 版本低于 22.13 | 返回 `ok:false` 并说明实际版本；旧版 `insight.py` 保留一版作应急兜底，需要 Python 3.10+ 才能运行 |
| 账单取数整体失败（非 200、凭证无效、网络不可达） | 返回 `ok:false` 并说明原因 |
| 建议引用不存在证据 / 异常百分比 | 该条建议丢弃，其余建议保留 |
| 一条建议同时引用两个命中阈值的模型/Key 事实 | `--finalize` 报错并返回拆分指引，由调用方重试；仅当 Key 是模型高峰调用来源（模型事实 `workload` 含该 Key）并写明“由 Key xxx 引起”时放行 |
| 建议自述“环比平稳 / 无明显异常 / 目前正常”且没有正数节省金额 | 该条丢弃，计入 `omittedUnsupportedRecommendations`，其余建议保留 |
| headline / summary 里出现证据外的百分比 | 只删除含该百分比的分句，不推翻整份模型结论；分句被删空时 headline 留空 |
| 模型输出的建议条数不足 | 保持模型给出的条数，不用本地模板补足；宁可少几条也不凑数 |
| 小时调用趋势接口失败，或该模型异动日的小时序列全为 0 | 退回 `bl log audit list` 按调用开始时间分小时统计高峰，问题描述标注来源为审计日志；两者都为空时写明“未取到 <异动日> 的小时级调用趋势”，不编造时段 |
| 推理日志未开启 / 该模型不投递正文（`supportedInferenceLog:false`） | 改用高峰时段审计日志，用业务空间、API Key、来源 IP、视频/图片规格说明调用方；能力所限时跳过该模型的推理日志抽样，并明确写“该模型能力上不投递推理日志正文（supportedInferenceLog=false）”；仅开关未开时保留“该模型未投递请求正文” |

## 编排说明

本 Skill 的流程由 SKILL.md 统一编排：识别意图 → 调用 `cost_insight` → 由应用在后台按「固定执行步骤」完成取数、异常判定、按模型高峰定位、高峰日志抽样与业务识别 → 生成结论 → 直接展示结果。

结论生成有两条链路（`resources/skills/bailian-cost-check/scripts/insight.mjs` 负责取数与证据构建；旧的 `insight.py` 保留一版作应急兜底，参数与输出一致）：

- **两段式（默认，应用运行时没有模型 Key）**：`insight.mjs --evidence-out` 只取数并构建证据，连同 `systemPrompt`（生成规范）返回给调用方；研判结论由调用方（宿主 Agent 运行时）基于证据生成，再带 `insightDraft` 回调，由 `insight.mjs --finalize` 纯本地校验清洗（schema、evidenceIds、数值核验、链接白名单）后写回。全程不需要 DASHSCOPE_API_KEY。费用复检走这条路：`inspection_report_cost_review` 工具第一步返回 `needInsightGeneration`，Agent 生成后带 `insightDraft` 再次调用同一工具。
- **一段式（进程内配置了 DASHSCOPE_API_KEY / BAILIAN_API_KEY / BL_API_KEY）**：脚本自行调用模型生成，一次完成；模型不可用时按上面「错误处理」返回 `degraded:true` 概览。
