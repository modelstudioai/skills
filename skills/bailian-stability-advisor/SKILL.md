---
name: bailian-stability-advisor
description: 百炼稳定性全局研判：单一入口脚本按 bl 命令取监控/日志/配额数据，产出带证据、可读失败采样、业务视角执行步骤的稳定性诊断建议并汇总 todos 待办；研判完成后一键生成 PDF 全面分析报告产出物。用于稳定性研判、调用失败/429/限流诊断、告警覆盖检查与定时巡检。
version: 1.3.0
---

# 百炼稳定性全局研判

本技能有两个脚本：**取数入口只有一个**——`scripts/stability_insight.py`，它按 `bl` 命令取数，输出 `StabilityInsightData`，重点是**能落地**：每条建议都带证据、可读的失败采样、按业务视角编号的执行步骤，并汇总成 `todos[]` 待办；**报告产出**——`scripts/report_pdf.py`，把研判结果渲染成一份 PDF 全面分析报告（产出物，见「PDF 研判报告」一节），本地渲染、不取数、不联网。

只读：不修改任何云资源、不申请提额、不开关日志与告警、不读取成本 AK/SK。提额、建告警、开日志等写操作只写进建议，由用户执行。

路径约定：下文命令全部是相对路径，先进入本 SKILL.md 所在目录再执行（`cd <本技能目录>`）。脚本自包含，不依赖外部目录。

适用版本：bailian-cli ≥ 2.6.2（脚本显式传 `--output json`，不依赖版本默认输出格式）。脚本内部模块：`scripts/insight/{fetch,normalize,classify,param_rules,schema,data}.py`；**规则与阈值的单一事实源是 `scripts/insight/data.py`**（LINKS 白名单、阈值、CAUSE_META、PARAM_RULES、模态→URL 字段表），本文散文表只是人类可读镜像，两者不一致时以脚本为准；LLM 不得增删重排脚本产出的候选与待办。

## 百炼 CLI 依赖

- **时序**：触发本 skill 后、追问业务输入之前，先静默确认命令面：`bl --version`。
- 找不到 `bl` 或版本不满足：请阅读官方安装指引 https://bailian.aliyun.com/cli/install.md ，
  按当前操作系统与 Node.js 环境安装/升级阿里云百炼 CLI；此时**不要继续追问业务输入**，
  把安装指引回传给用户，装完后请用户重新触发本 skill，再跑 `bl --version` 确认。
- 本案例要求 bailian-cli ≥ 2.6.2。已安装且版本满足就继续。
- 鉴权：完成 `bl auth status` 确认已鉴权即可（脚本只读取 `access_token`，不登录、不碰 AK/SK）。
- 未安装或鉴权失败时停手把原文回传，不要改用其他服务兜底。

## 内部模块

以下模块为 `scripts/stability_insight.py` 入口脚本的库依赖，均为被导入的库模块（非独立可执行脚本），由入口统一调度：

| 模块 | 职责 |
| --- | --- |
| [`scripts/insight/fetch.py`](scripts/insight/fetch.py) | 通过 bl CLI 取监控/日志/配额原始数据，含自动重试与 fetch_errors 收集 |
| [`scripts/insight/normalize.py`](scripts/insight/normalize.py) | bl 原始 JSON 键名兼容层，统一归一化为上层消费的结构 |
| [`scripts/insight/classify.py`](scripts/insight/classify.py) | CAUSE_META 执行体：按 9 条优先级对每个模型定性 + URL 报错分流 |
| [`scripts/insight/param_rules.py`](scripts/insight/param_rules.py) | PARAM_RULES 执行体：从失败采样解析 parameter/value/issue/fix |
| [`scripts/insight/schema.py`](scripts/insight/schema.py) | StabilityInsightData 组装与硬约束校验（条数/排序/链接白名单等） |
| [`scripts/insight/__init__.py`](scripts/insight/__init__.py) | 包初始化，导出内部子模块的公共接口 |
| [`scripts/insight/data.py`](scripts/insight/data.py) | **单一事实源**：链接表、阈值常量、CAUSE_META、PARAM_RULES、模态→URL 字段表 |

## 执行

宿主若提供 `stability_insight` 应用工具（AI Ops Cockpit 首页就是这条链路），直接用工具跑，等价于执行本脚本，**不要两边各跑一次**。没有该工具时按下面命令执行：

```bash
python3 scripts/stability_insight.py [--config-file ~/.bailian/config.json] [--workspace-id <id>] [--days 1] [--fast]
```

- `--config-file`：bl 配置文件路径，脚本只读取其中的 `access_token`，不登录、不碰 AK/SK。
- `--workspace-id`：可选，限定业务空间；不传则按 bl 配置文件或默认空间统计。
- `--days`：统计近 N 天，默认 1，最大 30。
- `--fast`：跳过多花时间的下钻（约 5 秒出结果）。默认不下钻是错误用法：**只有用户明确要求快速看一眼时才加**。

耗时：默认下钻约 40–60 秒（`--days 7` 窗口；`--days 30` 约 2–3 分钟）。若命令超时，先加 `--fast` 保底出结论，再说明哪些下钻没跑。

## 两层取数

**第一层（必跑）**：`monitor overview` / `monitor errors` / `monitor metrics --metric model_call_count`（`--metric` 必填，缺省报错）/ `monitor models` / `usage summary`，得到总量、成功率、错误码构成、调用趋势。

**第二层（深挖，默认执行）**：把能查的先用 CLI 查完，不再留给用户跑。下表 `CLIENT_ERROR/SERVER_ERROR` 是"两值各跑一次"的简写，**字面传斜杠会报错**（合法枚举 SUCCESS/CLIENT_ERROR/SERVER_ERROR/CANCEL）。脚本统一显式传 `--output json`；网络类错误（ECONNRESET 等）原样自动重试一次，其余错误记入 `analysis.fetch_errors` 不中断。

| 数据 | 命令 | 用在哪 |
| --- | --- | --- |
| 429 峰值时段 | 先 `monitor metrics --metric model_call_failed_count --model <m> --step 86400` 锁峰值日，再对该日显式窗口跑 `monitor metrics --metric model_call_429_count --model <m> --step 3600 --start-time <峰值日>T00:00:00+08:00 --end-time <次日>T00:00:00+08:00` | 定位到具体小时与峰值 RPM；`--days` 直查小时序列的时间戳不对齐全小时，会与显式窗口口径冲突 |
| 真实报错文本 | `log audit list --model <m> --status-code CLIENT_ERROR/SERVER_ERROR --hours 24` | 拿到 `error_message`、来源 API Key、客户端 IP、requestId |
| 失败请求采样 | `log inference list --model <m> --status-code CLIENT_ERROR/SERVER_ERROR --max-results 3`，对 `supportedInferenceLog=true` 的行再跑 `log inference get --request-id <id>` | 命中时直接拿到失败请求的 `request` / `response` 正文；未开启或模型不支持时只有错误码 |
| 参数级诊断 | 由采样结果在本地解析（`PARAM_RULES` + 错误码定性 + 模型模态） | 从请求体、错误码与模型目录反推出错的参数、当前值、问题与改法 |
| 模型定性 | 汇总该模型全部错误码与报错原文，按 `CAUSE_META` 归类 | 区分未开通 / 参数不符 / 音频内容 / 格式 / 权限 / 欠费 / 模型名 / 平台无明细 |
| 限流余量 | `quota check --period 5` | 对照 RPM/TPM 限额判断是超频还是额度触顶 |
| 配额变更史 | `quota history` | 判断是否近期被下调 |
| 告警覆盖 | `alert list` / `alert history` / `alert template list` | 现有规则是否覆盖 429/5xx/失败率 |
| 可观测性 | `log status` / `monitor delivery status` | 判断推理/审计日志与监控投递开关是否开启（决定能否拿到请求正文） |
| 免费额度 | `usage free` / `usage token-plan` | 免费额度是否即将耗尽、token-plan 余量 |

## 研判口径

- 429 `Throttling.ResourceExhausted` / `insufficient_quota` / `Allocated quota exceeded` = 额度或 TPM 用尽 → 提额或 PTU。
- 429 `Throttling.ServiceOverloaded` / `Requests rate limit exceeded` = 瞬时过载或超频 → 退避重试、削峰。
- 偶发（占比 <1% 且绝对次数 <100）只作提示，不建议提额；写进 `todos` 时要求该模型占 429 总量 ≥5%。
- `Arrearage` (400) 才是欠费，429 不是欠费。
- `InvalidParameter` 只是错误类型，不等于参数错：报错原文若是 `The product is not activated`，结论是未开通。
- `ASR_RESPONSE_HAVE_NO_WORDS` / `UNSUPPORTED_FORMAT` 属于素材问题（音频无人声、格式不支持），不要建议改请求参数。
- 成功率是平台口径（含状态 0 用户中断），用于运行观察，不是合同 SLA。
- 数据缺失不补零；分位数不跨空间平均。
- `bl monitor metrics` 原始 JSON 用 `metricName` / `aggMethod` / `points[].value|timestamp`，脚本对原始与归一化两种键名都兼容。

## 回报（必须照做）

不要只回一句「有 N 条建议」。按下面结构回报，全部用中文：

1. **结论**：一句话说清等级和根因方向（例：429 集中在 qwen3.6-max 的服务端过载，不是额度触顶）。
2. **执行建议**：取 `todos[]` 里 P0/P1 的前 3–5 条，每条原样给出对应 `actionSteps`（3–6 步、一句一步，最后一步附参考文档）。**不要出现任何 `bl` 命令**。
3. **证据缺口**：如果 `analysis.deepDiveMissing` 非空，或 `diagnostics` 里 `contentAvailable=false`，明确说"这条只到错误码/错误文本粒度，要定位到具体请求需要开启推理日志与审计日志，或补充权限后重跑"，不要假装查过。
4. **PDF 产出物**：聊天回报后按下节生成 PDF 全面分析报告，把文件路径交付给用户；PDF 内容与聊天回报必须一致，不得新增聊天里没有的结论。

## PDF 研判报告（产出物）

研判完成后**默认生成一份 PDF 全面分析报告**作为产出物（用户明确说不要文件时才跳过）。生成是本地渲染，不取数、不联网、不碰云资源，属于只读链路的一部分。

**三步走**：

```bash
# 1. 取数（stdout 存为 JSON）
python3 scripts/stability_insight.py --days 30 > /tmp/insight.json

# 2. 按「回报」结构把研判综述写成 Markdown（结论/过程摘要/证据粒度声明，可含表格）
#    保存为 /tmp/report.md —— 内容必须与聊天回报一致，不新增结论、不编造数据

# 3. 渲染 PDF（--report-md 可选，缺省时报告只含结构化数据节）
python3 scripts/report_pdf.py --insight-json /tmp/insight.json \
    --report-md /tmp/report.md --output <交付目录>/stability-report-<日期>.pdf
```

- **依赖**：`reportlab`。缺失时脚本会给出安装命令（Python 3.10+ 装 `reportlab`；3.9 装 `'reportlab<5'`），装完重跑即可；不要因为缺依赖改用其他服务兜底。
- **中文字体**：自动注册系统 CJK 字体（PingFang/STHeiti/雅黑/Noto 等），找不到时回退 reportlab 内置 CID 字体 STSong-Light，无需字体文件。
- **报告结构**（脚本固定，LLM 不得增删重排）：标题与元信息（空间/窗口/模式/报告日期/时区）→ 一、核心结论（headline/summary）→ 二、研判综述（`--report-md`，可选）→ 覆盖与数据口径 → 分模型定性与可执行建议（等级/证据/actionSteps/失败采样表/参数级诊断）→ 待办清单（P0/P1/P2 + owner）→ 证据缺口与校验（deepDiveMissing/fetch_errors/validation）→ 参考文档（白名单）。
- **版式**：对齐《模型调用失败率异常分析报告》客户版样式——白底、顶部短藏青色条 + 黑色加粗大标题、两行灰色元信息、藏青小节标题、无竖线浅灰表头表格（纯数字列右对齐）、结论关键数值加粗、页脚「报告名 ｜ 日期」+「n / N」页码。产出的 PDF 可直接作为附件挂到案例/最佳实践文档文末。
- **口径继承**：`contentAvailable=false`、fast 模式、日志保留期等证据缺口在 PDF 中如实呈现；提额/建告警/开日志等写操作只出现在待办，不代为执行。
- **交付**：把 PDF 绝对路径回传用户；定时巡检场景按日期命名归档（如 `stability-report-20261223-1500.pdf`）。
- **样板**：`examples/sample_insight.json` + `examples/sample_report.md` 是配套最佳实践的演示数据，运行 `python3 scripts/report_pdf.py --insight-json examples/sample_insight.json --report-md examples/sample_report.md --demo --output sample.pdf` 可复现样板 PDF（`--demo` 会在报告中标注「演示数据」）；`examples/百炼CLI稳定性全局研判报告-样板.pdf` 是生成好的样板。**真实研判禁止加 `--demo`，也禁止把样板数据混入真实报告。**

## 输出字段

- `headline` / `summary`：一到两句话的总量结论。
- `recommendations[]`：
  - `level` (alert/warning/info)、`title`、`problem`（问题描述）、`tags`、`caution`、`evidence[]`（真实数值/报错原文/API Key/requestId）、`links[]`（文档与控制台链接）。
  - `process[]`：执行记录（查了什么、拿到什么），仅供追溯，不要原样回报。
  - `actionSteps[]`：**面向客户的执行建议，3–6 条，一条一句话**。只保留：排查范围 → 调用方 → 具体问题 → 改法 → 验证 → 参考文档（文档写在最后一步，不单独成节）。不要写方法论铺陈；每个失败模型都要带定性结论，具体规则见下节。
  - `diagnostics[]`：失败请求采样。字段：`model`、`requestId`、`httpStatus`、`errorCode`、`errorMessage`、`contentAvailable`、`request`、`response`、`parameter`、`value`、`issue`、`fix`。`contentAvailable=false` 表示平台没保留正文（该次调用的 `supportedInferenceLog` 为 false），只能给到错误码与错误文本。
- `todos[]`：`priority` (P0/P1/P2)、`title`、`action`、`owner`（该找谁：业务研发/平台运维/采购财务/阿里云技术支持）、`evidence`、`links[]`。最多 8 条，按优先级排序。
- `coverage`：覆盖的空间、告警规则数、日志与监控投递开关。
- `analysis`：下钻了哪些模型、哪些深挖成功/缺失（`deepDiveMissing`）、`fetch_errors`、`validation`（硬约束校验结果，空数组 = 通过）。

输出样例（节选，示例值以实际返回为准）：

```json
{
  "headline": "近 30 天失败集中在 deepseek-v4-pro-0813-c80b93bf3c1c（失败率 94.84%），定性 = 额度或 TPM 用尽（限流）",
  "summary": "总调用 3,137,139，失败 946,992，失败率 30.19%；下钻模型 5 个；待办 8 条。",
  "recommendations": [
    {
      "level": "alert",
      "title": "deepseek-v4-pro-0813-c80b93bf3c1c（94.84%）→ 额度或 TPM 用尽（限流）",
      "problem": "近 30 天该模型失败 932,843 次，定性：额度或 TPM 用尽（限流）。",
      "tags": ["429", "no-error-code", "quota_exhausted"],
      "caution": "提额或 PTU 是写操作，只写进建议由人执行",
      "evidence": ["失败率 94.84%（932,843/983,563 次）", "峰值时段 10-27 11:00，6,566 次 429",
                   "最高频错误码 429(无错误码)（376,689 次，占失败 40.38%）"],
      "links": ["https://help.aliyun.com/zh/model-studio/rate-limit"],
      "process": ["monitor models --days 30", "monitor errors --model <m> --days 30"],
      "actionSteps": ["排查范围：…", "调用方：…", "具体问题：…", "改法：…", "验证：…", "参考文档：…"],
      "diagnostics": [
        {"model": "<m>", "requestId": "<requestId>", "httpStatus": 429, "errorCode": "limit_requests",
         "errorMessage": "…", "contentAvailable": false, "request": null, "response": null,
         "parameter": null, "value": null, "issue": null, "fix": null}
      ]
    }
  ],
  "todos": [
    {"priority": "P0", "title": "定位 <m> 峰值调用方并确认业务性质", "action": "…",
     "owner": "业务研发", "evidence": "…", "links": []}
  ],
  "coverage": {"workspaces": ["ws-<workspace-id>"], "alert_rules": 4,
               "log_switches": {"audit": "On", "inference": "On"}, "delivery_switch": "Off",
               "audit_sampling": "默认 20 行 / 最多 168 小时，非全量"},
  "analysis": {"days": 30, "fast_mode": false, "models_drilled": ["<m>"],
               "deepDiveMissing": [], "fetch_errors": {}, "validation": []}
}
```

## 执行建议的写法（硬性要求）

写 `actionSteps` / 回报给用户时，必须**站在客户业务视角**，一条一句话，只保留能直接执行的信息：

1. **排查范围**：一句话给出时间窗与失败对象（如「近 7 天失败集中在 A、B、C 等 5 个模型」）。
2. **调用方**：一句话给出 API Key / 客户端 IP，并指出找对应业务负责人确认是否仍在使用。
3. **具体问题**：引用 `diagnostics` 里的关键事实——成功率、错误码、requestId、问题参数与当前值；最多 2 条，每行一条。
4. **改法**：一条直接能做的动作（改名/迁移、开通权限、改参数、退避重试、削峰、提额、切备用模型）。
5. **验证**：一句话说明回到多少算修好。
6. **参考文档**：只放 `links[]` 里的 1–2 个地址，写在最后一步。

禁止：

- 不要写「让业务方调出曲线核对定时任务/运营活动/重试风暴」这类通用方法论，也不要复述问题背景。
- 不能出现 `bl` 命令、CLI 参数、「执行 xxx 命令」这类内部取数动作——`bl` 是应用内部取数用的，客户侧不感知。
- 不能把 `process[]` 里的执行记录原样倒给用户。
- 不能给出「建议关注」「持续观察」这类没有动作的建议。
- 不能编造文档链接，只能用 `links[]` 返回的地址。
- 拿不到请求体时不要假装看过：按「证据缺口」口径说明。

## 必须具体到「哪个模型、哪个参数」

每个失败模型单独定性，写成「模型名（成功率）→ 定性」。禁止用「模型在售，失败多半是未开通、参数不符或额度问题」这类并列猜测。定性按下列优先级取，且只看该模型的最高频错误码，避免个别错误码盖过整体：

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

- `url error, please check url`（文档 `error-code#error-url`）= **模型类型与调用端点不匹配**，不是文件地址错。多模态模型要用 `MultiModalConversation.call()` / `multimodal-generation`，纯文本模型用 `Generation.call()` / `text-generation`；同时检查 DashScope SDK 版本。此时结论写「base_url / 调用端点」。
- `The provided URL does not appear to be valid`、`Wrong Content-Type of multimodal url` 才是文件 URL 问题，再按模型输入模态锁定：实时语音（WebSocket）→ `base_url`；音频/文件输入 → `audio_url` / `file_urls`；只支持视频 → `video_url`；只支持图片 → `image_url`；纯文本 → `base_url`；请求体里已出现 URL 字段 → 直接指名字段与当前值。
- 模型同时支持图片和视频、又没拿到请求体时，列出 `image_url` / `video_url` 并说明「平台未保留请求体，无法判断本次带的是哪个」，不要只挑一个写死。

**拿不到请求体**：说明「该次调用 `supportedInferenceLog=false`，平台未保留请求正文」，再给具体补证动作（抓客户端建连/请求日志、开启推理日志后重跑），不要用泛化的参数名替代。

## 文档参考

脚本内的 `links[]` 取自下表，回报时写进执行建议的最后一步：

- 限流与配额：https://help.aliyun.com/zh/model-studio/rate-limit
- 错误码总览：https://help.aliyun.com/zh/model-studio/error-code
- 监控告警：https://help.aliyun.com/zh/model-studio/model-telemetry
- 用量统计与性能监控：https://help.aliyun.com/zh/model-studio/model-monitoring
- 免费额度：https://help.aliyun.com/zh/model-studio/new-free-quota
- PTU 部署：https://help.aliyun.com/zh/model-studio/model-deployment-introduction
- 上下文缓存：https://help.aliyun.com/zh/model-studio/context-cache
- 模型下线机制：https://help.aliyun.com/zh/model-studio/model-deprecation
- 百炼接入云监控 Prometheus/SLS：https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor

## 口径与限制（回答用户追问时使用）

- 当前 `bl` 登录态下，非默认业务空间的监控请求会被平台固定返回默认空间数据。脚本先探测，只汇总能独立查询的空间，其余写进 `coverage` 与空间建议。
- 审计日志只抽样（CLI 默认每页 20 行 / 最多回溯 168 小时），用于判断分布与取报错原文，不当成全量统计。
- 推理日志只有模型支持且已开启时才有请求/返回正文；脚本先看列表行的 `supportedInferenceLog`，为 true 才用 `log inference get` 回捞正文。多数失败调用该字段为 false，此时只能给到错误码、错误文本、来源 Key/IP 与 requestId，脚本会把这类情况标成 `contentAvailable=false`，不要据此编造请求内容。
- `quota check` 是当下 5 分钟的瞬时用量，不代表历史峰值；历史峰值用 `monitor metrics` 的小时值折算。
- `usage free` 返回全部模型的免费额度，脚本只挑剩余 ≤20% 的展示。

## 定时执行

用 Qoder 定时任务调用本技能，提示词示例："运行 bailian-stability-advisor 技能，研判近 7 天稳定性，按 SKILL.md 的回报结构归档，并生成 PDF 研判报告按日期命名存档、不要出现命令行。" 建议频率每小时或每 4 小时；本机执行（需要本机的 `bl` 登录态）。Windows 上若没有 `python3`，改用 `python`。
