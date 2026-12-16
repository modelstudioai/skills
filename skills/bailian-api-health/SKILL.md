---
name: bailian-api-health
description: 百炼稳定性诊断。用于排查调用失败、429 限流、错误码异常、延迟升高和容量不足，或执行稳定性巡检；结合调用指标、失败请求采样、参数诊断及配额余量，定位受影响模型和调用方，输出带证据的处置步骤、验证方法与优先级待办。
---

# 百炼稳定性诊断

定位百炼 API 调用失败、限流和延迟异常的原因，并给出可验证的处置建议。先分析调用总量、成功率与错误码分布，再下钻异常时段、失败请求、问题参数、API Key 来源和 QPM/TPM 余量，输出“排查范围 → 调用方 → 具体问题 → 改法 → 验证 → 参考文档”的执行步骤及优先级待办。本技能只有一个入口：`scripts/stability_insight.mjs`，通过 `bl` 取数并输出 `StabilityInsightData`；每条建议附真实证据，失败采样可用时同时展示采样信息。

只读：不修改任何云资源、不申请提额、不开关日志与告警、不读取成本 AK/SK。提额、建告警、开日志等写操作只写进建议，由用户执行。

**路径约定**：下文命令全部是相对路径，先进入本 SKILL.md 所在目录再执行（`cd <本技能目录>`）。脚本自包含，不依赖外部目录。

## 百炼 CLI 依赖

仅在运行本地脚本时检查。若宿主已提供 CLI，按「前置条件」中的实际路径执行以下命令。

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 前置条件

| 依赖 | 要求 |
| --- | --- |
| Node | 22.13 及以上，仅用内置模块，无需 npm install（宿主自带 Node 直接运行） |
| `bl`（bailian-cli） | 已在 PATH 中，或用环境变量 `BAILIAN_BIN` 指向它。指向 `bailian.mjs` 这类 node 脚本时脚本会用 `BAILIAN_NODE`（默认 PATH 里的 `node`）启动 |
| bl 登录态 | `BAILIAN_CONFIG_DIR` 下的 `config.json` 里有有效的 `access_token`，脚本不登录、不读 AK/SK |

## 执行

宿主若提供 `stability_insight` 应用工具（AI Ops Cockpit 首页就是这条链路），直接用工具跑，等价于执行本脚本，**不要两边各跑一次**。没有该工具时按下面命令执行：

```bash
node scripts/stability_insight.mjs [--config-file ~/.bailian/config.json] [--workspace-id <id>] [--days 1] [--fast]
```

旧的 `stability_insight.py` 保留一个版本作应急兜底，新环境不再需要 Python。

- `--config-file`：bl 配置文件路径，脚本只读取其中的 `access_token`，不登录、不碰 AK/SK。
- `--workspace-id`：可选，限定业务空间；不传则按 bl 配置文件或默认空间统计。
- `--days`：统计近 N 天，默认 1，最大 30。
- `--fast`：跳过多花时间的下钻（约 5 秒出结果）。默认不下钻是错误用法：**只有用户明确要求快速看一眼时才加**。快模式没有逐模型窗口取数，所以**不产出逐模型巡检项**，只留总量与容量计划结论。

耗时：默认下钻通常 30–60 秒（模型多的大空间会更长）；逐模型取数 4 路并发，当期与基线合并成一次查询，已结算的小时桶会落本地缓存复用。若命令超时，先加 `--fast` 保底出结论，再说明哪些下钻没跑。

## 两层取数

**第一层（必跑）**：`monitor overview` / `monitor errors` / `monitor metrics` / `monitor models` / `usage summary`，得到总量、成功率、错误码构成、调用趋势。

**第二层（深挖，默认执行）**：把能查的先用 CLI 查完，不再留给用户跑。

| 数据 | 命令 | 用在哪 |
| --- | --- | --- |
| 逐模型窗口指标 | `monitor metrics --metric <m>[,<m>] --agg <agg> --model <m> --start-time <ms> --end-time <ms> --step 3600` | 巡检项的现值与基线：调用量/失败/4xx/5xx/429/token 用 `sum`，耗时与命中率用 `avg`/`p50`/`p99`；同一批 metric 共用一个 `--agg`，所以要分组调用 |
| 错误码窗口分布 | `monitor errors --model <m> --start-time <ms> --end-time <ms>` | 新增错误码、存量错误码激增与异动占比 |
| 429 峰值时段 | `monitor metrics --metric model_call_429_count --model <m> --step 3600` | 定位到具体小时与峰值 RPM |
| 真实报错文本 | `log audit list --model <m> --status-code CLIENT_ERROR/SERVER_ERROR --hours 24` | 拿到 `error_message`、来源 API Key、客户端 IP、requestId |
| **失败请求采样** | `log inference list --model <m> --status-code CLIENT_ERROR/SERVER_ERROR --max-results 3`，对 `supportedInferenceLog=true` 的行再跑 `log inference get --request-id <id>` | 命中时直接拿到失败请求的 `request` / `response` 正文；未开启或模型不支持时只有错误码 |
| **参数级诊断** | 由采样结果在本地解析（`PARAM_RULES` + 错误码定性 + 模型模态） | 从请求体、错误码与模型目录反推出错的参数、当前值、问题与改法 |
| **模型定性** | 汇总该模型全部错误码与报错原文，按 `CAUSE_META` 归类 | 区分未开通 / 参数不符 / 音频内容 / 格式 / 权限 / 欠费 / 模型名 / 平台无明细 |
| 限流余量 | `quota check --period 5` | 对照 QPM/TPM 限额判断是超频还是额度触顶 |
| 配额变更史 | `quota history` | 判断是否近期被下调 |
| 免费额度 | `usage free` / `usage token-plan` | 额度耗尽会被误判成模型故障 |
| 空间清单 | `workspace list` | 明确结论只覆盖哪个空间 |
| 模型目录 | `model search --include-deprecated` | 判断模型名写错/已下线，并取官方文档链接 |

任何一条深挖命令失败都只降级为缺失项（写进 `analysis.deepDiveMissing`），不影响主结论。

## 输出字段

- `headline` / `summary`：一到两句话的总量结论。
- `recommendations[]`：
  - `level`(alert/warning/info)、`title`、`problem`（问题描述）、`tags`、`caution`、`evidence[]`（真实数值/报错原文/API Key/requestId）、`links[]`（文档与控制台链接）。
  - `process[]`：执行记录（查了什么、拿到什么），仅供追溯，不要原样回报。
  - `actionSteps[]`：**面向客户的执行建议，3–6 条，一条一句话**。只保留：排查范围 → 调用方 → 具体问题 → 改法 → 验证 → 参考文档（文档写在最后一步，不单独成节）。不要写方法论铺陈；每个失败模型都要带定性结论，具体规则见下节。
  - `diagnostics[]`：失败请求采样，最多 2 条（空壳样本会合并成一句说明，不重复渲染）。字段：`model`、`requestId`、`httpStatus`、`errorCode`、`errorMessage`、`caller`、`contentAvailable`、`request`、`response`、`parameter`、`value`、`issue`、`fix`。`contentAvailable=false` 表示这次没有请求/返回正文（调用当时未开启推理日志，或该模型不支持投递正文；部分模型即使开了也没有正文），只能给到状态码、错误码、错误文本、请求 ID 与调用方。审计日志不含正文。`caller` 只在 429 等限流场景有值，取自审计日志的 API Key 与来源 IP。HTTP 429 即使没有错误码也按限流定性（额度用尽/瞬时过载/无法区分），不会退化成「按错误码文档核对参数」。
- `todos[]`：`priority`(P0/P1/P2)、`title`、`action`、`owner`（该找谁：业务研发/平台运维/采购财务/阿里云技术支持）、`evidence`、`links[]`。最多 8 条，按优先级排序。
- `coverage`：覆盖的空间（空间数、是否只覆盖默认空间）。
- `analysis`：下钻了哪些模型、哪些深挖成功/缺失。

## 执行建议的写法（硬性要求）

写 `actionSteps` / 回报给用户时，必须**站在客户业务视角**，一条一句话，只保留能直接执行的信息：

1. **排查范围**：一句话给出时间窗与失败对象（如「近 7 天失败集中在 A、B、C 等 5 个模型」）。
2. **调用方**：一句话给出 API Key / 客户端 IP，并指出找对应业务负责人确认是否仍在使用。
3. **具体问题**：引用 `diagnostics` 里的关键事实——成功率、错误码、requestId、问题参数与当前值；最多 2 条，每行一条。
4. **改法**：一条直接能做的动作（改名/迁移、开通权限、改参数、退避重试、削峰、提额、切备用模型）。
5. **验证**：一句话说明回到多少算修好。
6. **参考文档**：只放 `links[]` 里的 1–2 个地址，写在最后一步。

**禁止**：
- 不要写「让业务方调出曲线核对定时任务/运营活动/重试风暴」这类通用方法论，也不要复述问题背景。
- 不能出现 `bl` 命令、CLI 参数、「执行 xxx 命令」这类内部取数动作——`bl` 是应用内部取数用的，客户侧不感知。
- 不能把 `process[]` 里的执行记录原样倒给用户。
- 不能给出「建议关注」「持续观察」这类没有动作的建议。
- 不能编造文档链接，只能用 `links[]` 返回的地址。
- 拿不到请求体时不要假装看过：说明这次没有请求/返回正文，以及什么情况下才会有，不要写成平台一律不留正文。

### 必须具体到「哪个模型、哪个参数」

**每个失败模型单独定性**，写成「模型名（成功率）→ 定性」，禁止用「模型在售，失败多半是未开通、参数不符或额度问题」这类并列猜测。定性按下列优先级取，且只看该模型的**最高频错误码**，避免个别错误码盖过整体：

1. 模型目录查不到 → 模型名/地域不对（给最接近的在售模型名）。
2. `Arrearage` / `OUT_OF_SERVICE` → 欠费/服务停用。
3. 报错原文含 `The product is not activated` / `please confirm that you have activated` → **未开通**，改参数无效。
4. `InvalidApiKey` / `AccessDenied` / 权限类错误码 → 权限或 API Key 不对。
5. `ASR_RESPONSE_HAVE_NO_WORDS` / `have no audio` → 音频内容不合格（无人声/空音频），不是调用参数问题。
6. `UNSUPPORTED_FORMAT` → 文件格式/编码不支持。
7. 429 → 限流或额度不足；5xx → 平台侧异常。
8. `InvalidParameter` / `BadRequest` 且无上述语义 → 请求参数不符。
9. 只有 400 且无错误码 → 平台无错误明细：WebSocket 场景给「重连并抓建连响应头与首个 error，核对 URL 里的 model 与鉴权头」，异步任务场景给「查任务详情」。

**URL 类报错必须先按报错原文分流**：

- `url error, please check url！`（文档 `error-code#error-url`）= **模型类型与调用端点不匹配**，不是文件地址错。多模态模型要用 `MultiModalConversation.call()` / `multimodal-generation`，纯文本模型用 `Generation.call()` / `text-generation`；同时检查 DashScope SDK 版本。此时结论写「base_url / 调用端点」。
- `The provided URL does not appear to be valid`、`Wrong Content-Type of multimodal url` 才是文件 URL 问题，再按模型输入模态锁定：实时语音（WebSocket）→ `base_url`；音频/文件输入 → `audio_url` / `file_urls`；只支持视频 → `video_url`；只支持图片 → `image_url`；纯文本 → `base_url`；请求体里已出现 URL 字段 → 直接指名字段与当前值。
- 模型同时支持图片和视频、又没拿到请求体时，列出 `image_url / video_url` 并说明「这次没有请求正文，无法判断本次带的是哪个」，不要只挑一个写死。

**拿不到请求体**：说明这次没有请求/返回正文——只有调用当时已开启推理日志、且该模型支持投递正文时才能回看；部分模型即使开了也没有正文；审计日志不含正文。再给具体补证动作（抓客户端建连/请求日志、在调用发生时开启推理日志后重跑），不要用泛化的参数名替代，也不要把内部字段名或命令说给用户。

## 风险巡检项（逐模型，文档口径）

等级只有两档：预警 → `warning`（上层映射为「风险警告」/P2），严重 → `alert`（「重要警告」/P1）。每条巡检项都拿「当期窗口」和「紧邻的前一等长窗口」比对（`--days 1` 就是近 1 天 vs 前 1 天）。

| 分类 | 巡检项（预警 / 严重） |
| --- | --- |
| 异常风险 | 成功率 <95% / <85%；5xx 错误率 >0.2% / >1%；4xx 错误率 >2% 且错误率与错误次数均较基线恶化 ≥1.5 倍；新增错误码或存量错误码较基线激增 ≥3 倍；异动错误码占比 >1% 或 5xx 类错误码激增 ≥10 倍（严重） |
| 容量风险 | TPM 峰值余量 <20% / <10%；RPM 峰值余量 <20% / <10%；限流率 >2% / >5%；配额耗尽类 429 累计 >100 次且限流率 ≤2% |
| 缓存命中 | 缓存命中率较基线下降 >10 个百分点（只在输入 Token ≥10 亿/天时评估） |
| 延迟性能 | P50 >1s 且较基线涨 ≥50% / ≥100%；P99 >10s 且涨 ≥30% / ≥100%；TTFT 均值 >2s 且涨 ≥30%（封顶预警）；TTFT-P99 >5s 且涨 ≥30% / ≥100%；TPOT >20ms 且涨 ≥30% / ≥100% |
| 安全合规 | 内容拦截率 >0.5% / >2% |
| 流量风险 | 请求量较基线 ≥1.8 倍或 ≤0.5 倍、≥3 倍或 ≤0.2 倍（基线 ≥1000 次才评估）；Token 量 ≥2 倍或 ≤0.5 倍（基线 ≥10 亿才评估） |

- 当期请求 <100 次的小流量模型只评估流量风险，避免小样本把成功率与延迟判成故障。
- 限额为 0（AutoTPM / 未设固定限额）时 TPM/RPM 余量不判定：`bl quota check` 对这类模型返回 `rpmLimit`/`tpmLimit` = 0，不能当成余量 0%。
- P90 两条巡检项未纳入：`bl monitor metrics` 的分位聚合只有 `p50/p95/p99`，没有 P90 数据源。
- 同一模型同一分类只保留等级最高的一条，其余命中项降级成证据（`evidence[]` 里的「同类同时命中：…」），不重复占报告条目；同一指标的多档命中只列最高一档（如 P99 严重档已作标题，P99 预警档不再进证据）。
- 标题固定写成「单模型<指标> <实测现值> <阈值>（<模型名>）」：看板从标题取现值，所以现值必须在阈值前面；延迟类写「涨到 1.5 倍 / 2 倍」而不是百分比，避免和阈值混在一起。
- 取数成本：逐模型把当期与基线合并成一次 `monitor metrics` 查询（窗口按整点小时桶对齐），4 路并发；延迟分位只在模型平均耗时 ≥800ms 时懒加载，错误码分布只在当期确有失败时拉；模型数上限 20（按调用量取前 20，其余写进 `notes`）。
- 历史复用：已结算的小时桶落在 bl 配置目录旁的 `stability-metrics-cache.json`（保留 7 天），同一账号下一轮只补缺口，基线窗口基本整段命中；当前未结束的小时桶不写缓存，避免半截数据被当成终值。
- 峰值按小时桶（`--step 3600`）取，再折算成每分钟；换成日桶会把日内峰值平均掉，RPM/TPM 余量就永远看不出告警。

## 研判口径

- 429 `Throttling.ResourceExhausted` / `insufficient_quota` / `Allocated quota exceeded` = 额度或 TPM 用尽 → 提额或 PTU。
- 429 `Throttling.ServiceOverloaded` / `Requests rate limit exceeded` = 瞬时过载或超频 → 退避重试、削峰。
- 偶发（占比 <1% 且绝对次数 <100）只作提示，不建议提额；写进 `todos` 时要求该模型占 429 总量 ≥5%。
- `Arrearage`(400) 才是欠费，429 不是欠费。
- `InvalidParameter` 只是错误类型，不等于参数错：报错原文若是 `The product is not activated`，结论是未开通。
- `ASR_RESPONSE_HAVE_NO_WORDS` / `UNSUPPORTED_FORMAT` 属于素材问题（音频无人声、格式不支持），不要建议改请求参数。
- 成功率是平台口径（含状态 0 用户中断），用于运行观察，不是合同 SLA。
- 数据缺失不补零；分位数不跨空间平均。
- `bl monitor metrics` 原始 JSON 用 `metricName` / `aggMethod` / `points[].value|timestamp`，脚本对原始与归一化两种键名都兼容。

## 回报（必须照做）

不要只回一句「有 N 条建议」。按下面结构回报，全部用中文：

1. **结论**：一句话说清等级和根因方向（例：429 集中在 qwen3.8-max 的服务端过载，不是额度触顶）。
2. **执行建议**：取 `todos[]` 里 P0/P1 的前 3–5 条，每条原样给出对应 `actionSteps`（3–6 步、一句一步，最后一步附参考文档）。**不要出现任何 `bl` 命令。**
3. **证据缺口**：如果 `analysis.deepDiveMissing` 非空，或 `diagnostics` 里 `contentAvailable=false`，明确说"这条只到错误码/错误文本粒度。要看到请求/返回正文，需在调用当时已开启推理日志，且该模型支持投递正文；部分模型即使开了也没有正文。审计日志不含正文。"，不要假装查过。

## 文档参考

脚本内的 `links[]` 取自下表，回报时写进执行建议的最后一步：

- 限流与配额：https://help.aliyun.com/zh/model-studio/rate-limit
- 错误码总览：https://help.aliyun.com/zh/model-studio/error-code
- 监控告警：https://help.aliyun.com/zh/model-studio/model-telemetry
- 用量统计与性能监控：https://help.aliyun.com/zh/model-studio/model-monitoring
- PTU 部署：https://help.aliyun.com/zh/model-studio/model-deployment-introduction
- 上下文缓存：https://help.aliyun.com/zh/model-studio/context-cache
- 免费额度：https://help.aliyun.com/zh/model-studio/new-free-quota
- 模型下线机制：https://help.aliyun.com/zh/model-studio/model-depreciation
- 百炼接入云监控 Prometheus/SLS：https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor

## 口径与限制（回答用户追问时使用）

- 当前 `bl` 登录态下，非默认业务空间的监控请求会被平台固定返回默认空间数据。脚本先探测，只汇总能独立查询的空间，其余写进 `coverage` 与空间建议。
- 审计日志只抽样（默认 50 行 / 最多 168 小时），用于判断分布与取报错原文，不当成全量统计。
- 推理日志只有模型支持且已开启时才有请求/返回正文；脚本先看列表行的 `supportedInferenceLog`，为 true 才用 `log inference get` 回捞正文。多数失败调用该字段为 false，此时只能给到错误码、错误文本、来源 Key/IP 与 requestId，脚本会把这类情况标成 `contentAvailable=false`，不要据此编造请求内容。回答用户时不要提这些内部字段或命令，改说：要看到正文，需在调用当时已开启推理日志且该模型支持投递正文；部分模型即使开了也没有正文；审计日志不含正文。
- `quota check` 是**当下 5 分钟**的瞬时用量，不代表历史峰值；历史峰值用 `monitor metrics` 的小时值折算。
- 告警规则覆盖度与日志投递开关不再取数：它们属于配置建议，不是已经发生的故障。流量异动（请求量/Token 量较基线突变）与容量计划（免费额度、Token Plan 余量）保留，因为额度耗尽会直接变成调用失败。

## 定时执行

用 Qoder 定时任务调用本技能，提示词示例：“运行 bailian-api-health 技能，研判近 7 天稳定性，按 SKILL.md 的回报格式给出结论和 P0/P1 执行建议（分步骤、内嵌文档、不要出现命令行）。” 建议频率每小时或每 4 小时；本机执行（需要本机的 `bl` 登录态与 Node 22.13+）。
