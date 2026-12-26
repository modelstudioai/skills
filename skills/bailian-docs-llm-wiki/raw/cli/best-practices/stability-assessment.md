---
source_url: https://help.aliyun.com/zh/model-studio/cli/best-practices/stability-assessment
---

# 模型稳定性巡检与故障定位

用百炼 CLI 在 30 天窗口内定位失败模型、分析错误码、核对限流与告警，并给出可执行的处理建议。

> **说明**
>
> **适用版本**：`bailian-cli ≥ 2.16.0`

<a id="最终效果"></a>

## 最终效果

用百炼 CLI 查询多个业务空间近 30 天的调用数据，回答三个问题：哪些模型在失败、失败原因、接下来如何处理，并生成一份巡检报告。

示例结论（示例值，以实际返回为准）：

> 近 30 天失败集中在 example-model-a（失败率 95.00%，集中在 09-14 至 09-15，峰值时段 09-15 11:00），判断为请求频率超限（瞬时过载）。429 类错误占 99.37%，其中可归类的请求频率类错误 185,000 次，额度类错误 97,000 次，以限流为主，不是欠费；该模型不在任何告警规则覆盖内。

<a id="准备工作"></a>

## 准备工作

**登录与权限**

-   安装步骤见[安装与鉴权](../getting-started/installation.md)。
-   监控、日志、告警和配额命令需要控制台登录（`bl auth login --console`）；API Key 登录只覆盖模型调用，不能替代控制台登录。
-   执行前用 `bl auth status --output json` 确认登录态；当前登录态对目标业务空间需具备模型监控、审计或推理日志、配额和告警规则的读取权限。

**时间与费用**

-   耗时：第一轮四条命令每条 2–4 秒，合计约 15 秒；包含明细查询时约 2–3 分钟。
-   费用：整个流程为只读查询，不消耗模型推理 token，不产生额外费用；agent 会话费用按其产品计费规则计算。

**日志开关**

-   执行 `bl log status` 确认推理日志和审计日志的开关状态；开关为 On 且失败请求在日志保留期内时，才能取得错误明细。
-   CLI 查询窗口受日志保留期限制，本文示例取最近 168 小时；审计日志在百炼平台默认保留 30 天。

> **说明**
>
> 失败请求通常只保留错误码和错误文本，不保证保留请求正文；取不到正文时，只能确认到错误码层面，并在报告中注明。

**确认点**

-   开始前列出待扫描的业务空间与模型清单，确认后再执行。
-   全程只读；提额、创建告警、开启日志或投递等写操作只写入建议，不执行。
-   完成后确认是否归档报告、是否设置定时巡检。

<a id="快速开始"></a>

## 快速开始

配套 Skill：[bailian-bpc-stability-triage](https://github.com/modelstudioai/skills/blob/main/skills/bailian-bpc-stability-triage/SKILL.md)（[下载 Skill 包](https://bailian-wiki.oss-cn-hangzhou.aliyuncs.com/skills/bailian-bpc-stability-triage/sha256-00f2c6469a3cdfc1ef6b79742a73c8eb93b0482f9a2dfe667e0c7da08d9e18c3.tar.br)）。将下面的 prompt 复制给运行 Skill 的 agent（如 Claude Code、Qoder），仅凭 prompt 即可完成主流程；本指南可补充日志保留期、`quota check` 瞬时值等注意事项。

<a id="accordion-给-agent-的提示词"></a>

给 agent 的提示词

<a id="code-block"></a>

```text
请使用百炼 CLI（bailian-cli）对近 30 天做一次稳定性巡检：
1、第一轮查询：
bl monitor overview --days 30
bl monitor models --days 30 --max-results 50
bl monitor metrics --metric model_call_count --days 30
bl usage summary
拿总量、分模型成功率与调用趋势。
2、对失败模型定位峰值：
bl monitor metrics --metric model_call_failed_count --model <model> --step 86400 --days 30
bl monitor metrics --metric model_call_429_count --model <model> --step 3600
  --start-time <峰值日>T00:00:00+08:00 --end-time <次日>T00:00:00+08:00
3、分析错误码并采样日志：
bl monitor errors --model <model> --days 30
bl log audit list --model <model> --status-code CLIENT_ERROR --hours 168 --max-results 3
bl log inference list --model <model> --status-code CLIENT_ERROR --hours 168 --max-results 3
对 supportedInferenceLog=true 的行：
bl log inference get --request-id <requestId> --hours 168
4、交叉核对：
bl quota check --period 5
bl quota history
bl alert list
bl monitor delivery status
bl log status
5、按模型逐一判断（模型名或地域不对、未开通、欠费、权限、音频内容、格式、
限流或额度、百炼平台异常、参数不符、无错误明细），产出结论、3–5 条可执行建议
与按优先级排列的待办清单。
（若同一条消息里附有《模型稳定性巡检与故障定位》最佳实践，请按其中的分步操作执行并
遵守其注意事项；未附则以 CLI 帮助为准。）

执行要求：
1、全程只读；提额、建告警、开日志或投递等写操作只写进建议，不执行。
2、开始前确认已用 bl auth login --console 登录控制台；未登录时先提示我，不要用 API Key 代替。
3、动手前列出要扫描的空间与模型清单给我确认。
4、每步把涉及的模型名和 requestId 发给我。
5、拿不到请求正文（supportedInferenceLog=false 或超出日志保留期）时如实说明
   能确认到的信息范围，不编造请求内容。
6、判断只看该模型最高频错误码，不要用“多半是未开通、参数不符或额度问题”这类并列猜测。
7、本流程为只读查询，不产生模型调用费用；若后续建议涉及计费变更，执行前提醒我一次。
8、任何一步报错：原样发给我并停下，不自行改参数重跑。
9、全部完成后问我是否归档报告、是否设置定时巡检。

我的业务空间（workspace-id）：______（请填，留空用默认空间）
```

<a id="详细步骤"></a>

## 详细步骤

<a id="第-1-步-第一轮查询"></a>

### 第 1 步：第一轮查询

查看总量、分模型失败分布、调用趋势和免费额度余量。四条命令各负责一个方面：`monitor overview` 提供总量与成功率，`monitor models` 提供分模型失败分布，`monitor metrics` 提供调用趋势，`usage summary` 提供免费额度余量。30 天窗口可一次执行：

<a id="code-block-2"></a>

```bash
bl monitor overview --days 30 --output json --timeout 45
bl monitor models --days 30 --max-results 50 --output json --timeout 45
bl monitor metrics --metric model_call_count --days 30 --output json --timeout 45
bl usage summary --output json --timeout 45
```

返回结果（`monitor models` 节选，示例值）：

| 模型 | 调用量 | 失败数 | 失败率 | 错误类型 |
| --- | --- | --- | --- | --- |
| example-model-a | 500,000 | 475,000 | 95.00% | 全部 4xx，5xx 为 0 |
| example-model-b | 1,000,000 | 900 | 0.09% | 893 次 4xx，7 次 5xx |
| 其余模型 | — | 合计 5,600 | — | 其中 example-model-c 4,200 次、example-model-d 900 次等 |

记录失败模型的完整名称。`monitor models` 默认每页 10 行，此处用 `--max-results 50` 一次取全；超过 50 个模型时用 `--skip` 翻页。模型名可能带账号专属哈希后缀（如 `example-model-a-<12位hex>`），直接从返回值复制完整名称。

失败率是该模型自身调用的失败占比，不是全局失败率。全部为 4xx、没有 5xx 时，基本可以排除百炼平台异常，排查重心放在调用侧与配额。

<a id="第-2-步-定位峰值日与峰值时段"></a>

### 第 2 步：定位峰值日与峰值时段

先按天拆分失败序列（`--step 86400`）确定峰值日，再查询峰值日的小时级 429（`--step 3600`）确定峰值时段。

<a id="code-block-3"></a>

```bash
bl monitor metrics --metric model_call_failed_count --model <model> --step 86400 --days 30 --output json --timeout 45
bl monitor metrics --metric model_call_429_count --model <model> --step 3600 --start-time 2026-09-15T00:00:00+08:00 --end-time 2026-09-16T00:00:00+08:00 --output json --timeout 45
```

返回结果（日级失败序列，仅非零桶，示例值）：

| 桶起点（UTC+8，按查询时刻对齐） | 失败数 |
| --- | --- |
| 09-14 14:30 | 243,000 |
| 09-15 14:30 | 230,000 |
| 09-16 14:30 | 2,000 |

前两个相邻的 24 小时桶合计 473,000，第三个桶仅 2,000，峰值落在 09-14 14:30 开始的桶。桶按查询窗口起点对齐（14:30），不是自然日；需按自然日统计时改用显式 `--start-time` 和 `--end-time` 分日查询。峰值时段为 09-15 11:00，共 3,200 次 429。

失败集中在一两天，通常是批量任务、重试或当日额度用尽；均匀分布在整个窗口，通常是长期容量不足。两类问题的处理方式不同。

> **警告**
>
> **桶对齐与时区**
>
> -   使用 `--days` 查询时，桶按查询窗口起点对齐（本例为 14:30），不是自然日或整点。需按日历日或自然小时统计时，改用显式 `--start-time` 和 `--end-time`（ISO 格式，建议带 `+08:00`）。
> -   小时级 429 序列可能大幅欠采样，只用于定位相对峰值，不对数量对账。跨粒度结果不一致时，以日级值确定峰值日，并在报告中注明。
> -   不带时区的时间按运行机器的本地时区解释；在非东八区机器上执行会与 UTC+8 产生偏移，建议始终带 `+08:00`。

<a id="第-3-步-分析错误码并采样失败日志"></a>

### 第 3 步：分析错误码并采样失败日志

先查看错误码构成，再用日志补充信息：`monitor errors` 给出错误码构成，`log audit list` 采样报错原文及来源 API Key 或 IP，`log inference list` 配合 `log inference get` 查询失败请求明细。

<a id="code-block-4"></a>

```bash
bl monitor errors --model <model> --days 30 --output json --timeout 45
bl log audit list --model <model> --status-code CLIENT_ERROR --hours 168 --max-results 3 --output json --timeout 45
bl log inference list --model <model> --status-code CLIENT_ERROR --hours 168 --max-results 3 --output json --timeout 45
bl log inference get --request-id <requestId> --hours 168 --output json --timeout 45
```

返回结果（错误码构成，占该模型失败请求，示例值）：

| HTTP 状态码 | 错误码 | 次数 | 占比 |
| --- | --- | --- | --- |
| 429 | 未返回错误码 | 190,000 | 40.00% |
| 429 | `Throttling.RateQuota` | 120,000 | 25.26% |
| 429 | `Throttling.AllocationQuota` | 85,000 | 17.89% |
| 429 | `limit_requests` | 65,000 | 13.68% |
| 429 | `insufficient_quota` | 12,000 | 2.53% |
| 400 | `InvalidParameter` | 3,000 | 0.63% |

`<requestId>` 从 `log inference list` 的返回结果中复制。示例命令采样最近 168 小时；更早的失败请到控制台审计日志查看（百炼平台默认保留 30 天），CLI 可查询范围以日志保留期和实际返回为准。只有该行返回 `supportedInferenceLog=true` 时，`log inference get` 才可能返回请求或响应正文。

> **警告**
>
> **没有日志时先确认窗口**
>
> -   `No logs found in this range.`：窗口内无该状态码请求，或失败不在当前采样窗口内。先回到 `monitor errors` 确认错误码类别；更早的失败到控制台审计日志核对，确认后再调整 `--status-code`。
> -   失败已超过 30 天：如实写明只能确认到错误码层面，不推测报错原文或来源 API Key。需要进一步确认时，先开启推理日志再重新执行；开启日志属于写操作，需另行确认。

<a id="第-4-步-核对限流-配额-告警和监控投递"></a>

### 第 4 步：核对限流、配额、告警和监控投递

核对以下四项：

-   当下是否触及限流（`quota check`）？
-   配额近期是否被下调（`quota history`）？
-   本次失败在当时是否会触发告警（`alert list`）？
-   监控指标是否已投递云监控以做长期留存（`monitor delivery status`）？

<a id="code-block-5"></a>

```bash
bl quota check --period 5 --output json --timeout 45
bl quota history --output json --timeout 45
bl alert list --output json --timeout 45
bl monitor delivery status --output json --timeout 45
```

返回结果（示例）：

| 核对项 | 结果 |
| --- | --- |
| 限流余量（当下 5 分钟） | 各模型 RPM 与 TPM 用量、限额均为 0（当下无调用属正常；余量看用量与限额列） |
| 配额变更史 | 共若干条；失败模型无变更记录 |
| 告警规则 | 共若干条；失败模型不在任何规则内 |
| 监控投递 | Off（指标未投递云监控，长期留存与团队告警缺少数据源） |

`quota check` 返回当下 5 分钟的瞬时用量，不代表历史峰值；历史峰值需按第 2 步的小时值折算。如果告警规则没有覆盖失败模型的 429、5xx 或失败率，即可定位“高失败率却无告警”的原因。补建告警属于写操作，本指南只给出建议。

> **说明**
>
> 使用多个业务空间时，需逐个确认监控数据范围，只汇总能独立查询的空间，其余写入未覆盖范围说明，不混用不同空间的数据。

<a id="第-5-步-判断原因"></a>

### 第 5 步：判断原因

逐模型判断原因，统一写成“模型名（失败率）：原因判断”。按下表优先级判断，只看该模型最高频的错误码，避免个别错误码掩盖整体。

| 优先级 | 原因判断 | 判据 |
| --- | --- | --- |
| 1 | 模型名或地域不对 | 模型目录查不到（给出最接近的在售模型名） |
| 2 | 欠费或服务停用 | `Arrearage` / `OUT_OF_SERVICE`（429 不是欠费） |
| 3 | 未开通 | 报错原文含 `The product is not activated` / `please confirm that you have activated`，改参数无效 |
| 4 | 权限或 API Key 不对 | `InvalidApiKey` / `AccessDenied` / 权限类错误码 |
| 5 | 音频内容不合格 | `ASR_RESPONSE_HAVE_NO_WORDS` / `have no audio`（无人声或空音频） |
| 6 | 文件格式不支持 | `UNSUPPORTED_FORMAT` |
| 7 | 限流、额度不足或百炼平台异常 | 429 类错误：`Throttling.RateQuota` / `limit_requests` / `Throttling.ResourceExhausted` 表示请求频率或资源瞬时超限，退避重试、削峰；`Throttling.AllocationQuota` / `insufficient_quota` 表示额度或 TPM 用尽，提额或改用 PTU；`Throttling.ServiceOverloaded` 表示服务瞬时过载，退避重试。未返回错误码时按 429 子码构成再分。5xx 为百炼平台异常 |
| 8 | 请求参数不符 | `InvalidParameter` / `BadRequest` 且无上述语义 |
| 9 | 无错误明细 | 只有 400 且无错误码：WebSocket 场景建议重连并抓取建连响应头与首个 error；异步任务场景建议查任务详情 |

URL 类报错先按报错原文分流（常挂 `InvalidParameter` 或 400，先于表中第 8 级判断）：

-   `url error, please check url`：模型类型与调用端点不匹配（多模态走 `multimodal-generation`，纯文本走 `text-generation`），不是文件地址错误。
-   `The provided URL does not appear to be valid` / `Wrong Content-Type of multimodal url`：文件 URL 问题，再按模型输入模态锁定字段（实时语音用 `base_url`；音频或文件用 `audio_url` / `file_urls`；视频用 `video_url`；图片用 `image_url`；纯文本用 `base_url`）。

确认每个失败模型都有原因判断，并对应到报告中的建议和待办。写报告前核对失败模型全名、峰值日与峰值时段、错误码与日志采样、限流/配额/告警/投递结果。报告包含三部分：

-   **结论**：一句话说清严重程度和主要原因。
-   **可执行建议**：3–5 条，每条 3–6 步，依次写排查范围、调用方、具体问题、改进措施、验证和参考文档。
-   **待办清单**：高/中/低优先级，标负责人：业务团队、运维团队、采购或财务、阿里云技术支持。

写建议时可参考[限流](../../model-user-guide/get-started-with-models/rate-limit.md)、[错误码](../../model-api-reference/preparations/error-code.md)、[模型监控](../../model-user-guide/model-monitoring/model-telemetry.md)和[模型部署](../../model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)。

<a id="严重程度与待办"></a>

#### 严重程度与待办

-   失败率 ≥ 5% 或失败次数 ≥ 10,000：高优先级。
-   失败率 ≥ 1% 或失败次数 ≥ 100：中优先级。
-   其余：低优先级。
-   偶发失败（占比低于 1% 且绝对次数低于 100）只在报告中提示，不给提额建议。
-   写入待办清单时，还需该模型 429 次数占窗口 429 总量 ≥ 5%。

<a id="能力边界"></a>

## 能力边界

1.  **全程只读**：只查询监控、日志、配额和告警数据，不修改配置、不提额、不创建告警、不开启日志或投递；这些写操作只写入建议。
2.  **依赖控制台登录**：监控、日志、告警和配额命令需要 `bl auth login --console`，API Key 登录不能替代。
3.  **受日志保留期限制**：CLI 查询窗口受日志保留期约束，审计日志默认保留 30 天；更早的数据需到控制台查看。
4.  **不保证请求正文**：失败请求通常只保留错误码和错误文本；`supportedInferenceLog=false` 或超出保留期时只能确认到错误码层面。
5.  **桶对齐与时区限制**：`--days` 的桶按查询窗口起点对齐，不是自然日；小时级 429 序列可能欠采样，只用于相对峰值定位。
6.  **瞬时值不代表历史峰值**：`quota check` 只返回当下 5 分钟的用量，历史峰值需按第 2 步的小时值折算。
7.  **多业务空间需逐个确认范围**：只汇总能独立查询的空间，其余列入未覆盖范围，不混用不同空间的数据。
8.  **只输出判断和建议**：原因判断按最高频错误码和优先级表进行，不并列猜测；脚本和 agent 不自动执行修复。

<a id="清理"></a>

## 清理

本流程只生成报告，不创建云资源，归档报告即可。如设置了定时巡检，需要停止时在 agent 中关闭对应任务。

<a id="下一步"></a>

## 下一步

1.  **让巡检周期化运行**：把 prompt 挂到 agent 的定时任务，每小时或每 4 小时执行一次，报告自动归档。
2.  **接入云监控 Prometheus/SLS**：为长期留存与团队告警补齐数据源，入口见[百炼接入云监控](https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor)。
3.  **做成本分析**：`bl usage stats --model <model> --days 30` 查看指定模型的用量趋势；费用分布和 API Key 维度到控制台账单查看。
4.  **评估 PTU**：对额度长期吃紧的模型，可评估 PTU 部署，见[模型部署](../../model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)。

<a id="常见问题"></a>

## 常见问题

<a id="accordion-提示-error-missing-required-flag-metric"></a>

提示 Error: Missing required flag: --metric

`monitor metrics` 缺少指标名。第一轮趋势使用 `model_call_count`。

<a id="accordion-提示-no-failures-found-in-this-range"></a>

提示 No failures found in this range.

窗口内没有失败请求，属于正常返回，不是命令失败。

<a id="accordion-提示-no-logs-found-in-this-range"></a>

提示 No logs found in this range.

窗口内没有该状态码请求，或失败不在当前采样窗口内。回到 `monitor errors` 确认错误码类别；更早的日志到控制台查看。

<a id="accordion-quota-check-全为-0-0"></a>

quota check 全为 0/0

当下 5 分钟没有调用，属于正常现象，不代表配额健康；历史峰值看第 2 步的小时值。

<a id="accordion-多业务空间数据混在一起"></a>

多业务空间数据混在一起

未逐空间确认监控范围。只汇总可独立查询的空间，其余注明未覆盖。
