---
name: bailian-bpc-stability-triage
description: 用百炼 CLI 对整个账号做一次只读稳定性研判：几分钟内不翻控制台，回答近期哪些模型在失败、因何失败、接下来怎么处理。当运维、TAM 或兼任运维的研发需要为多业务空间多 API Key 的账号做稳定性巡检、定位 429/5xx 集中失败、排查限流与额度吃紧并核对告警覆盖时使用。覆盖可复用的五步取数链路（总量、峰值定位、错误码拆解、交叉核对、逐模型定性）与 9 级定性判据表，产出一份研判报告（结论、3–5 条可执行建议、P0/P1/P2 待办清单）。不用于：执行提额、创建告警、开启日志或投递等写操作（本案例只产出建议，执行交给人）；非默认业务空间的监控研判（平台限制）；费用分布下钻。
metadata:
  short-description: 全账号稳定性研判：只读五步链产出报告与待办
---

# 用百炼 CLI 完成稳定性全局研判并产出可执行建议

> 适用版本：bailian-cli ≥ 2.6.2（源案例 2026-11-16 端到端实测于 2.6.2；本包 2026-12-02 在 2.15.0 复核正文全部命令与 flag 仍存在并通过 `--dry-run` 参数面探活；同日修正 `monitor models` 分页口径——默认单页 10 条 vs totalCount=111，新增按失败数倒序 + `--skip` 翻页链，dry-run 达档，全量翻页待 Console 登录后复跑）
> 鉴权分面：本链路 monitor / log / quota / alert / usage 命令在 2.15.0 help 中统一声明 **Console 鉴权**（逐命令核对，见「三」）
> 数据窗口：研判窗口约定 ≤30 天；审计与推理日志保留期最多 168 小时；文中模型名与数值均为示例值、仅演示输出结构；时间统一北京时间（UTC+8）
> 验证状态：蒸馏自《百炼CLI稳定性全局研判最佳实践》；本轮复核与未复跑项见「七、验证状态」

## 一、场景与结果

**为谁**：同时管理多个百炼业务空间、持有多个 API Key 的运维、TAM，或两者兼任的研发。线上出现失败与限流时，不依赖控制台逐页翻查，用本链路在几分钟内回答运维最核心的三个问题——**近期哪些模型在失败、因何失败、接下来怎么处理**。

整条链路执行完毕，你会获得：

1. **一份研判报告**：结论（哪个模型在失败 + 根因定性）+ 3–5 条可执行建议 + P0/P1/P2 待办清单；
2. **一套可复用的取数顺序**：同样五步，更换窗口（`--days`）或收敛到单一模型（`--model`）均可复用，命令结构不变。

一份合格报告的结论块终态大致如下（示例值，实际内容以你的返回为准；`<model>` 一类占位符保留真实结构，取值位置见 [references/parameters.md](references/parameters.md)）：

```text
结论：近 30 天失败集中在 example-model-a（失败率 95.00%，集中在 09-15~09-16，
峰值时段 09-15 11:00），定性 = 额度或 TPM 用尽（限流）（429 族占 99.37%，
其中额度/token 族 217,000 次 > 超频族 65,000 次），不是欠费；该模型不在任何告警规则覆盖内。
建议 1：找 09-15 11:00 峰值时段的调用业务与 Key 负责人，确认是批量任务还是重试风暴，
错峰或改批量推理。
待办 P0：定位 09-15 峰值调用方并确认业务性质｜owner：业务研发
```

**本案例不覆盖**：提额申请、告警规则创建、日志/监控投递开启等写操作——本案例只把这些写进建议，执行交给人；费用分布下钻看板（另案）；非默认业务空间的监控研判（平台限制：对非默认空间的监控请求会返回默认空间数据，见步骤 4）。

## 二、这篇案例怎么用

- **路径 A · 终端逐步执行**：先过「三、百炼 CLI 依赖」确认登录态，再按「五、分步操作」顺序执行。首层四条命令每条 2–4 秒、合计约 15 秒；带默认下钻（30 天窗口）合计约 2–3 分钟。全链路为管理侧只读查询，不消耗模型推理 token、不产生额外费用；宿主 agent 自身的分析会消耗会话 credits，具体数额以下单时的服务端提示为准。
- **路径 B · 交由宿主 agent 执行**：把下方 prompt 原样复制，粘贴给 Claude Code / Qoder 等宿主 agent 即可执行。prompt 负责任务与护栏；本包正文提供场景注意事项（日志保留期、`quota check` 是瞬时值、定性只看最高频错误码）——agent 已装百炼 CLI skill 时仅凭 prompt 也能走通主流程，但建议随附正文，否则这些注意事项要等实际碰撞后才能获知。

```text
请使用百炼 CLI（bailian-cli）对近 30 天做一次稳定性全局研判：
先跑 bl monitor overview / monitor models / monitor metrics / usage summary
拿总量、分模型成功率与调用趋势；对失败模型跑 monitor metrics
--metric model_call_failed_count --step 86400 锁定峰值日、--metric
model_call_429_count --step 3600 锁定峰值时段，跑 monitor errors 拆错误码构成，
跑 log audit list / log inference list 采样报错原文与失败请求（对
supportedInferenceLog=true 的行再跑 log inference get 拿正文）；再跑
quota check / quota history / alert list / log status 交叉核对限流余量、
配额变更、告警覆盖与日志开关；最后按模型逐一定性（未开通/欠费/权限/音频内容/
格式/限流或额度/平台侧/参数不符/平台无明细），产出结论、3-5 条可执行建议
与 P0/P1/P2 待办清单。
（若同一条消息里附有《用百炼 CLI 完成稳定性全局研判并产出可执行建议》文档，
请按其中的分步操作执行并遵守其注意事项；未附文档则以 CLI 帮助为准。）

执行要求：
1. 全程只读；提额、建告警、开日志/投递等写操作只写进建议，不执行；
2. 动手前列出要扫描的空间与模型清单给我确认；
3. 每步把涉及的模型名、requestId 回传给我；
4. 拿不到请求正文（supportedInferenceLog=false 或超出日志保留期）时如实说明
   证据粒度，不编造请求内容；
5. 定性只看该模型最高频错误码，禁止"多半是未开通、参数不符或额度问题"式并列猜测；
6. 全部完成后问我是否归档报告、是否设置定时巡检。

我的业务空间（workspace-id）：______（请填，留空用默认空间）
```

## 三、百炼 CLI 依赖

- 起步先确认命令面：`bl --version`。
- 找不到 `bl`：请阅读官方安装指引 https://bailian.aliyun.com/cli/install.md ，
  按当前操作系统与 Node.js 环境安装阿里云百炼 CLI，装完重新运行 `bl --version` 确认。
- 本案例要求 bailian-cli ≥ 2.6.2（源案例端到端实测于 2.6.2；本包 2026-12-02 在 2.15.0
  复核引用命令与 flag 均存在且 dry-run 通过）。已安装且版本满足就继续；不满足先升级再执行；
  升级后主流程未复测的，如实写进「七、验证状态」。
- 鉴权：本链路全部命令在 help 中声明走 **Console 鉴权**（2.15.0 逐命令核对）。仅持 API Key
  的环境实测返回 `Console session is not logged in or has expired.`（exit 3），需先完成控制台
  浏览器登录 `bl auth login --console`（契约豁免：用户侧改状态的登录动作，本包不代为执行）。
  动手前用 `bl auth status --output json` 确认：`authenticated` 为 true 之外，**`console` 字段
  必须存在**（含 region/site）；纯 API Key 会话不满足本案例前提。安装与登录细节见官方
  《百炼 CLI 快速开始》，本文不重复。
- 权限仅需读：当前登录态对目标空间具备模型监控、审计/推理日志、配额、告警规则的读权限即可；
  不涉及写权限——本案例提及的写操作一律只进入建议，不由本案例执行。
- 先行检查日志开关：执行 `bl log status --output json --timeout 45`（并入步骤 1）。开关为 On、
  且失败落在保留期内（审计日志最多 168 小时），步骤 3 才能取得错误明细；请求正文不保证存在——
  失败请求往往仅保留错误码与错误文本，取不到正文时结论应止于错误码粒度，并在报告中注明。

## 四、方案概览

研判由五个步骤完成，按序执行：

- 步骤 1：首层查询拿总量、分模型成功率与调用趋势，圈定失败清单 → `bl monitor overview` / `monitor models` / `monitor metrics` / `usage summary`
- 步骤 2：锁定失败模型的峰值日与峰值时段 → `bl monitor metrics`（`model_call_failed_count` / `model_call_429_count`）
- 步骤 3：拆错误码构成并采样失败日志 → `bl monitor errors` / `log audit list` / `log inference list` / `log inference get`
- 步骤 4：交叉核对限流余量、配额变更史、告警覆盖、监控投递 → `bl quota check` / `quota history` / `alert list` / `monitor delivery status`
- 步骤 5：按模型定性并汇总结论、建议与待办 → 本地按 9 级优先级归类（判据表见 [references/qualification.md](references/qualification.md)）

## 五、分步操作

### 步骤 1：首层查询获取总量与失败清单

四条命令各负责一个方面：`monitor overview` 给总量与成功率，`monitor models` 给分模型失败分布（失败清单即从该表圈定），`monitor metrics` 给调用趋势（粒度随窗口自动选择，30 天默认日级；要小时级显式加 `--step 3600`），`usage summary` 给免费额度余量。先查日志开关，再一次执行完毕。**注意 `monitor models` 走服务端排序与分页：默认按调用量倒序只回 10 条**（`--max-results` 默认 10、范围 1–50）——演练账号 `totalCount=111`，单页仅覆盖约 9%，低流量高失败率模型会整批漏掉；圈定失败清单必须按失败数倒序并翻页收满：

```bash
bl log status --output json --timeout 45

bl monitor overview --days 30 --output json --timeout 45

bl monitor models --days 30 --sort-by callFailedCount --order DESC --max-results 50 --skip 0 --output json --timeout 45

bl monitor metrics --metric model_call_count --days 30 --output json --timeout 45

bl usage summary --output json --timeout 45
```

翻页口径：实测返回顶层只有 `period / totalCount / list`（**不含 nextToken**，`--next-token` 无 token 可取），按 `--skip 50、100、…` 递增重复调用，直到累计行数 ≥ `totalCount`（演练账号 111 个模型需 3 页）。

**预期输出**（`monitor models` 首页节选，按 `callFailedCount` 倒序；示例值，以你的实际返回为准）：

| 模型 | 调用量 | 失败数 | 失败率 | 错误类型 |
|---|---|---|---|---|
| example-model-a | 500,000 | 475,000 | 95.00% | 全部 4xx，5xx 为 0 |
| example-model-b | 1,000,000 | 900 | 0.09% | 893 次 4xx / 7 次 5xx |
| …（继续 `--skip` 翻页至收满 totalCount=111） | … | … | … | … |

记下失败模型的**全名**——真实账号中模型名往往附带账号专属哈希后缀（形如 `example-model-a-<12位hex>`），统一从返回值复制，步骤 2、3 逐一使用；**所有**失败模型都要过步骤 5 定性，不宜只盯失败率最高的。三点口径：失败率是该模型自身调用的失败占比，不是全局失败率；全部 4xx、无 5xx 时基本可排除平台侧异常，排查重心放在调用侧与配额；报告必须写明**实际覆盖**——已收集 N/totalCount 个模型、时间窗，且监控统计仅覆盖实时（在线）推理调用（CLI help 原文），离线/批量不在本表。

### 步骤 2：锁定峰值日与峰值时段

峰值定位分两级、先粗后细：先按天拆失败序列（`--step 86400`）确定峰值日，再针对峰值日查小时级 429（`--step 3600`）确定峰值时段：

```bash
bl monitor metrics --metric model_call_failed_count --model <model> --step 86400 --days 30 --output json --timeout 45

bl monitor metrics --metric model_call_429_count --model <model> --step 3600 --start-time 2026-09-15T00:00:00+08:00 --end-time 2026-09-16T00:00:00+08:00 --output json --timeout 45
```

**预期输出**（日级失败序列，仅非零桶；示例值）：

| 桶起点（北京时间，按查询时刻对齐） | 失败数 |
|---|---|
| 09-14 14:30 | 230,000 |
| 09-15 14:30 | 243,000 |
| 09-16 14:30 | 2,000 |

相邻桶按日历日合并：09-15 ≈ 473,000、09-16 = 2,000，合计恰等于该模型总失败 475,000，故峰值日取 09-15。**失败集中于一两天属事件型**（批量任务、重试风暴、当日额度触顶）；**均匀铺满全窗属慢性问题**——两类对应的建议方向完全不同。

`--days` 直查的桶按查询窗口起点对齐（本例 14:30）而非自然日边界，要按日历日精确统计就改用显式 `--start-time` / `--end-time`；小时级 429 序列可能大幅欠采样，只用于相对峰值定位、不做量的对账——三个粒度坑的完整口径与报错处理见 [references/troubleshooting.md](references/troubleshooting.md) 第 2 节。

### 步骤 3：拆错误码构成并采样失败日志

定性以错误码构成为依据（`monitor errors`），补证以日志采样为手段（`log audit list` 给报错原文与来源 Key/IP，`log inference list` + `get` 回捞失败请求明细）：

```bash
bl monitor errors --model <model> --days 30 --output json --timeout 45

bl log audit list --model <model> --status-code CLIENT_ERROR --hours 168 --max-results 3 --output json --timeout 45

bl log inference list --model <model> --status-code CLIENT_ERROR --hours 168 --max-results 3 --output json --timeout 45

bl log inference get --request-id <requestId> --hours 168 --output json --timeout 45
```

**预期输出**（错误码构成，占该模型失败请求；示例值）：

| HTTP 状态码 | 错误码 | 次数 | 占比 |
|---|---|---|---|
| 429 | （平台未返回错误码） | 190,000 | 40.00% |
| 429 | Throttling.UserOutputToken | 120,000 | 25.26% |
| 429 | limit_requests | 65,000 | 13.68% |
| 429 | insufficient_quota | 12,000 | 2.53% |
| 400 | InvalidParameter | 3,000 | 0.63% |

`<requestId>` 从 `log inference list` 返回的 requestId 列复制。**仅当该行 `supportedInferenceLog=true`** 时 `log inference get` 才可能返回请求/响应正文；失败请求（如限流阶段即被拒者）往往仅保留错误码与错误文本，甚至仅有元数据。一切以实际返回为准——取不到正文，结论应止于错误码粒度并在报告中注明，不编造报错原文与来源 Key。`--status-code` 枚举 SUCCESS / CLIENT_ERROR（4xx）/ SERVER_ERROR（5xx）/ CANCEL，多值用逗号分隔（斜杠写法会报错）。`No failures found` / `No logs found` 属正常空返回而非命令失败，处置路径与超保留期案例见 [references/troubleshooting.md](references/troubleshooting.md) 第 3 节。

### 步骤 4：交叉核对限流余量、配额变更、告警覆盖

依次回答四个问题：当下是否触及限流？配额近期是否被下调？本次失败在当时是否会触发告警？指标是否已投递云监控做长期留存？

```bash
bl quota check --period 5 --output json --timeout 45

bl quota history --output json --timeout 45

bl alert list --output json --timeout 45

bl monitor delivery status --output json --timeout 45
```

**预期输出**（核对结果摘要；示例值）：

| 核对项 | 结果 | 解读 |
|---|---|---|
| 限流余量（当下 5 分钟） | 各模型 RPM/TPM 用量与限额均为 0 | 当下无调用属正常，**不代表配额健康**；`quota check` 是瞬时值，历史峰值以步骤 2 小时值折算 |
| 配额变更史 | 失败模型无窗口内变更记录 | 窗口外的变更不构成本次根因，如实注明 |
| 告警规则 | 共 xx 条，失败模型不在任何规则内 | 「高失败率却无告警」的原因即在此；补建告警写进建议（写操作，交人执行） |
| 监控投递 | Off | 长期留存与团队告警缺数据源；补开为写操作，写进建议 |

**非默认业务空间的监控请求会返回默认空间数据**（平台限制，源案例 2.6.2 实测观察）：只汇总能独立查询的空间，其余写进报告的覆盖说明，不要混口径。`quota check` 全 0 / 0 的完整判定见 [references/troubleshooting.md](references/troubleshooting.md) 第 4 节。

### 步骤 5：按模型定性并汇总报告

定性逐模型进行，统一写成「模型名（失败率）→ 定性」，**只看该模型最高频的错误码**（避免个别错误码掩盖整体）。9 级定性优先级：**模型名/地域不对 → 欠费/服务停用 → 未开通 → 权限或 API Key 不对 → 音频内容不合格 → 文件格式不支持 → 限流或额度不足 / 平台侧异常 → 请求参数不符 → 平台无错误明细**。每级判据（错误码与报错原文匹配、429 族按子码构成二次分流、URL 类报错先按原文分流）**定性前必读** [references/qualification.md](references/qualification.md)。

等级与待办口径（完整定义见同一文件）：失败率 ≥5% 或失败次数 ≥10,000 → 待办 P0；≥1% 或 ≥100 → P1；其余 P2。偶发失败（占比 <1% 且绝对次数 <100）只在报告中作提示、不给提额建议。

报告固定三件：**结论**（一句话说清等级与根因方向）→ **可执行建议**（3–5 条，每条 3–6 步：排查范围 → 调用方 → 具体问题 → 改法 → 验证 → 参考文档；「参考文档」一步只从判据表的链接白名单引用，不编造地址）→ **待办清单**（P0/P1/P2，标 owner：业务研发 / 平台运维 / 采购财务 / 阿里云技术支持）。

**三条禁止**：并列猜测（"多半是未开通、参数不符或额度问题"）；"建议关注""持续观察"这类无动作建议；把取数过程原样倒给用户。

## 六、成功判据与失败处理

**怎么算跑通**（逐项核对）：

1. 五步全部执行完毕，只读命令均退出码 0 并返回预期字段（JSON 非空、`monitor models` 表可圈定失败清单）；
2. 失败清单里**每个**模型都有「模型名（失败率）→ 定性」结论，定性依据是该模型最高频错误码；
3. 报告三件齐全：结论一句话说清等级与根因方向；每条建议含明确动作与 owner，引用的参考文档来自白名单；待办按 P0/P1/P2 分级；
4. 每个结论能回指某一步的取数证据（模型名、错误码、峰值桶、requestId 或核对表行），证据不足处已按"止于错误码粒度"如实注明。

**报错处置分界**（改参重试 vs 停手问人）：

| 信号 | 处置 |
|---|---|
| 命令形态错误（缺 `--metric`、状态码写法、输出是 JSON 不是表格） | 按 [references/troubleshooting.md](references/troubleshooting.md) 对应条目改参重试，不算失败 |
| 正常空返回（`No failures found` / `No logs found`） | 先判窗口与保留期：收窄或放宽窗口、换 `--status-code` 枚举值重试；仍为空则降证据粒度如实写入报告 |
| 鉴权错误（exit 3 / `Console session is not logged in`） | **停手交人**：由用户完成 `bl auth login --console`（契约豁免：用户侧改状态的登录动作）；agent 不自行换 Key 重试 |
| 粒度冲突（小时值合计 ≪ 日级值；非默认空间返回默认空间数据） | 停手猜测：以日级定峰值并在报告注明；空间口径只汇总可独立查询者，其余写覆盖说明 |
| 同一命令改参两次仍失败 | 停手，把报错原文与上下文回传用户，不无限重试 |

## 七、验证状态

- **源案例**：2026-11-16 在 bailian-cli 2.6.2、工作区 cn-beijing 端到端跑通 30 天窗口全链路（含真实失败样本：example-model-a 峰值日 429 事件），正文命令、输出形态、报错文案均出自实测记录。
- **本包复核**（2026-12-02，bailian-cli 2.15.0，config `default`，region cn-beijing）：正文全部 14 条命令做 help 存在性 + flag 逐项复核，16 种正文命令形态全部以真值 `--dry-run` 参数面探活通过（exit 0，只读零计费）；`bl auth status --output json` 本轮真实执行。**鉴权分面有一处修正**——源文档写"API Key 或控制台浏览器登录均可"，2.15.0 help 逐命令声明本链路统一走 Console（浏览器登录），已写进「三」与「六」判界表。**分页修正（同日）**：演练实数据证实 `monitor models` 默认单页 10 条 vs totalCount=111（`03-monitor-models.json`），正文已改为按失败数倒序 + `--skip` 翻页收满并写明覆盖率口径；该形态 `--dry-run` 达档（sortField/sortOrder/maxResults/skip 进请求体，exit 0）。
- **本轮未复跑（待验证）**：端到端真实取数——本轮本地 Console 会话过期，业务命令报 `Console session is not logged in or has expired.`（exit 3，浏览器登录属用户侧动作未代为执行）；该报错原文恰好实证「六」的鉴权判界，已回写报错库 §0。真实失败样本的定性链路沿用源案例记录（示例数值为源案例值）；"非默认空间返回默认空间数据"的平台限制为 2.6.2 观察，2.15.0 未复测；`monitor models` 的 `--skip` 全量翻页形态本轮仅 dry-run 达档，待 Console 会话恢复后实跑复认。

## 八、下一步与延伸

五步跑完只是起点，沿这条链路还有三件事值得延伸：

1. **让研判周期化**：把「二」的 prompt 挂到宿主 agent 的定时任务，每小时或每 4 小时执行一次，报告自动归档；窗口滚动后重跑步骤 1–5，结论随窗口更新。慢性问题交给"定时任务 + 告警规则"组合持续盯，不依赖人工。
2. **把指标与日志接入云监控 Prometheus/SLS**：为长期留存与团队告警补齐数据源（https://help.aliyun.com/zh/cms/cloudmonitor-2-0/integrate-the-model-studio-metrics-and-logs-with-cloud-monitor ），告警规则此后可基于更长历史而非控制台近期窗口。开通投递是写操作，本案例不执行，交人评估后操作。
3. **稳定性闭环后回头做成本下钻**：`bl usage summary` 按模型 / API Key 看费用占比；对额度长期吃紧的模型评估 PTU 部署（https://help.aliyun.com/zh/model-studio/model-deployment-introduction ）。

> 本链路不绑定特定窗口或模型：调整 `--days` 或 `--model` 即可复用，命令结构保持不变；`--workspace-id` 受平台限制（见步骤 4），应只汇总能独立查询的空间。
