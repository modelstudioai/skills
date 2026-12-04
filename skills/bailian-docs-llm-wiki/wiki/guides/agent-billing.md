# agent billing

百炼平台的 Agent 相关能力按服务独立计费，不存在统一的"Agent 套餐价"。费用由运行时/席位费、模型 Token 调用费、组件（知识库、记忆库、ParseX、工具/MCP）用量费三类构成，各服务有各自的免费额度与抵扣范围。本文汇总 Managed Agents、Flow Agent、Harness Agent（Sandbox）、知识库、记忆库、ParseX 与 Agent 安全高级防护的计费口径，便于开发者估算成本和控制支出。所有价格均为目录价，实际应付金额以控制台账单及适用折扣为准。

## 计费总览

| 服务 | 主要计费项 | 计量方式 |
| --- | --- | --- |
| Managed Agents | 会话运行时费、模型调用费、工具/MCP 调用费、沙箱持久化 | 小时 + Token + 次 |
| Flow Agent（智能体/工作流应用） | 编排本身不收费，仅收模型、知识库、MCP 等组件费用 | Token / 节点调用量 |
| Harness Agent（Sandbox） | 会话运行费、数据保留费 | 秒级计量，按小时单价折算 |
| 知识库 | 规格费用（运行时长）+ 模型调用费用 | 知识库·小时 / RCU·小时 + Token |
| 记忆库 | 写入次数、检索次数、存储条数时长 | 次 / 万条·小时 |
| ParseX | 图文解析、字段抽取、音视频解析 | 页 / 秒 |
| Agent 安全高级防护 | 防御席位费 + 超额 Credits | 席位·小时 / Credit |

## Managed Agents

详见 [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。四项费用独立计算：

- **会话运行时费**：0.5 元/小时，按处于「运行中」状态的会话时长计费，不足 1 小时按实际时长精确计算；空闲状态不计费。及时终止闲置会话是最直接的降本手段。
- **模型调用费**：不含在运行时费中，按所调用模型（如 Qwen 系列）的公开按量标准收取。
- **工具及 MCP 调用费**：单独计费，例如内置 `web_search` 为 0.03 元/次，`web_fetch` 限时免费。
- **沙箱持久化**：0.003 元/个/小时，按快照实际存在时长计费，未开启不收费。再次运行会话时从上一快照恢复，旧快照不会立即释放，直到本次运行成功生成新快照后才释放——因此快照保留时长会跨运行累加。

免费额度为一次性 10 小时运行时，不限会话数，**仅抵扣运行时费**，自生效日起 30 天有效。

计费示例（未开启持久化）：2 个会话各运行 5 小时 = 5.0 元；期间共消耗 qwen-plus 100 万 Input Token（0.004 元/千）+ 20 万 Output Token（0.012 元/千）= 6.4 元，合计 11.4 元。

用量核对：控制台「用量」页面，或 Usage API 的 `POST /usage/summary`（工作空间/Agent/Session 汇总）与 `POST /usage/trend`（按小时、UTC+8 自然日或自然月）。

> **注意**：Managed Agents 的商业化起始时间在原文中标注为 2026-08-17 09:00:00（UTC+8），而记忆库标注为 2026-08-20、Agent 安全高级防护截至 2026-09 仍限时免费。各服务的商业化节奏不一致，请勿假设"Agent 全线已开始计费"，以对应文档与控制台公告为准。

## Flow Agent（智能体应用与工作流应用）

详见 [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。编排能力本身不收费，费用完全来自实际调用的模型和组件。

**智能体应用**的费用来源为模型调用、知识库、MCP：

- 直接选择模型时按该模型的输入/输出 Token 标准计费。
- 选用智能模式时，AUTO 按统一刊例价计费，与实际路由到的模型无关；直接选择性能/均衡/经济档时按所选档位计费。
- 知识库召回的文本切片会计入模型输入 Token，可能显著抬高模型费用。
- 部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的部分由第三方收费。
- 上下文缓存：支持隐式缓存的模型自动生效，无需配置且无法关闭；智能体应用暂不支持显式缓存。

**工作流应用**按执行路径上实际执行的计费节点求和，未进入执行路径的节点不产生费用。需留意的节点：图片解析选择 Qwen VL 会产生 Qwen-VL 调用费（选择大模型文档解析暂不计费）；文档/音频/视频解析使用内置大模型暂不计费；模型内置联网搜索同时产生模型调用费和搜索策略费。

不计费项：文件上传操作、Prompt 自动优化、UI 设计器功能本身（但 AI 对话产生模型费用，存储/数据库超配额后按量计费，发布生产环境需团队版及以上套餐）。

通过分享链接产生的费用由**应用创建者的 UID 账号**承担。

> **注意**：高代码应用不属于 Flow Agent 的两种应用形态，其部署与资源费用按 Sandbox / 高代码应用的规则核算，不要套用本页 Flow Agent 的口径。

## Harness Agent（Sandbox）

详见 [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。按实际使用量、按秒计量，分两部分：

| 计费项 | 对象 | 单价 |
| --- | --- | --- |
| 会话运行费 | 基础款 | 0.156 元/小时 |
| 会话运行费 | 进阶款 | 0.312 元/小时 |
| 会话运行费 | 旗舰款 | 0.624 元/小时 |
| 数据保留费 | 沙箱暂停、Snapshot | 0.0021 元/GiB·小时 |

每个运行中的沙箱默认含 15 GiB 系统盘，不另行收费；暂停后保存的内存与磁盘数据、独立创建的 Snapshot 按平台统计的实际占用量计费。

示例：进阶款运行 40 分钟 + 暂停 2 小时（占用 8 GiB）+ 恢复运行 20 分钟，期间创建 6 GiB Snapshot 保留 3 小时 → 0.3120 + 0.0336 + 0.0378 = 0.3834 元。

> **注意**：Managed Agents 的沙箱持久化按「快照个数 × 时长」（0.003 元/个/小时）计费，Harness Agent 的数据保留费按「GiB × 时长」（0.0021 元/GiB·小时）计费。两者计量维度不同，不可互相换算或混用。

## 知识库

详见 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。总费用 = 规格费用 + 模型调用费用，二者独立。

**规格费用**（按运行时长，按小时出账）：

| 规格 | 最高并发 | 存储 | 价格 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

1 RCU ≈ 50 QPS，所需 RCU = ⌈峰值 QPS ÷ 50⌉。变配按发生时间分段计费，操作本身不收费，同一知识库每自然日最多变配 1 次。使用自购 ADB-PG 作向量存储需额外支付其费用。

**扣费顺序**：免费额度 > 资源包 > 按量付费。一次性 720 小时免费额度**仅抵扣标准版规格费用**，多个知识库按数量倍数扣减（4 个并跑则每小时扣 4 小时）。资源包购买后一年内有效，标准版按「个×小时」、旗舰版按「RCU×小时」抵扣。

**模型调用费用**是开发者最容易低估的部分：

- 创建/更新：按新增内容 Token 调用向量模型（`text-embedding-v4`、`qwen3-vl-embedding` 等），删除文件不产生费用。
- 检索：Query 向量化 + 可选路由（`qwen-plus`）+ 可选 Rerank（`qwen3-rerank` / `qwen3-vl-rerank`）。**Rerank 费用取决于初步召回的总切片数，而非最终返回数量**，公式为「初步召回切片数 × 平均切片 Token × 单价」。初步向量检索 TopK 与初步关键词检索 TopK 默认各 50（可调范围 10–100）。
- 挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗按 N 倍增加，且每个知识库默认各执行一次检索，无法更改。
- 问答阶段另有问答生成模型费用，开启预文件解析时还会调用 Rerank。

降本手段：关闭重排策略（新版智能体在命中测试中选择「不使用模型」），或调低两个初步召回 TopK。向量与排序模型属 A 类模型，可用 AI 通用型节省计划或向量及排序模型节省计划抵扣，但**节省计划不能抵扣规格费用**。

> **注意**：知识库免费额度有效期对新老用户不同——老用户（2026-01-04 前开通）统一截至 2026-02-03 23:59，新用户自开通起 30 天。此外，2026-01-04 前创建但未开通服务的知识库数据仅保留至 2026-06-30，逾期永久删除。命中测试同样会产生向量/排序模型调用费用。

## 记忆库

详见 [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) 之外的记忆库专页 [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。按调用次数与存储时长计费，单价已含推理与向量化（Pro 检索含 Rerank）费用。

| 计费项 | Pro | Lite |
| --- | --- | --- |
| 事实记忆写入 | 0.03 元/次 | 0.018 元/次 |
| 事实记忆多模态写入 | 0.1 元/次 | — |
| 画像记忆写入 | 0.03 元/次 | 0.025 元/次 |
| 技能记忆写入 | 0.3 元/次 | — |
| 记忆检索 | 0.001 元/次 | 0.00002 元/次 |

存储：0.002 元/万条/小时（约 1.44 元/万条/月），按小时出账。

关键参数 `plan_version`：

- Add 调用的版本由事实记忆规则（project）的 `plan_version` 决定，不传默认 Pro；更新后仅影响新写入的记忆。
- Search 调用的版本由请求参数 `plan_version` **独立控制**，与 project 版本无关，不传默认 Pro。
- Pro 与 Lite 的核心差异是检索是否开启 Rerank；高频、成本敏感场景可用 Lite（检索单价相差 50 倍）。

免费额度：Add 6 个规格各 250 次（合计 1,500 次）、Search 2 个规格各 2,500 次（合计 5,000 次），均 3 个月有效；存储 10,000 条长期有效。

另需注意：检索到的记忆注入 Prompt 后会增加大模型 Token 消耗，该部分按模型标准另行计费。

## ParseX

详见 [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)。Parse 与 Extract 分项记录用量：PDF/PPT/图片按实际页数（超长图片会切割），Word/表格/Markdown/HTML 等文本容器按「文本量 ÷ 2000」折算页数，音视频按秒。

| 能力 | 在线单价 | 离线单价 |
| --- | --- | --- |
| 图文解析 | 0.02 元/页 | 0.01 元/页 |
| 视频解析 | 0.002 元/秒 | 0.001 元/秒 |
| 音频解析 | 0.00035 元/秒 | 0.000175 元/秒 |
| 新图文文档抽取 | 0.06 元/页 | 0.03 元/页 |
| 复用解析结果抽取 | 0.04 元/页 | 0.02 元/页 |

- 新文档直接抽取的单价**已包含解析**，不再叠加一次解析费用，且只抵扣抽取赠送额度。
- 「已解析」仅指本次抽取实际复用 ParseX 的解析结果；文件在其他工具中处理过不适用该价格。
- 离线业务通过 `batch_job_url` 提交批量任务，每个子任务独立计费，单价约为在线的一半。

一次性免费额度（首次开通赠送，不按日月重发）：图文解析 3,000 页、字段抽取 3,000 页、视频解析 100 小时、音频解析 100 小时。用量核对见控制台「任务记录」与「用量」页面。

## Agent 安全高级防护

详见 [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。默认防护（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 使用自动生效且免费；高级防护需完成服务授权后开通。

正式计费后采用后付费：

- **防御席位费**：0.42 元/席位·小时。一个「席位」= 一个处于运行状态且使用高级防护的 Agent，未运行不计费。
- **超额 Credits**：0.0015 元/Credit。每席位每日默认 300 Credits，各 Agent 额度隔离不共享，按自然日 24 小时到期不结转。Credit 消耗与被检测内容的 Token 量正相关。

示例：3 个 Agent 全天运行、当日消耗 10,000 Credits → 席位费 30.24 元 + 超额 (10,000 − 900) × 0.0015 = 13.65 元，合计 43.89 元。

开通流程：控制台 **Security > 高级防护 > 安全策略 > 立即开通**，确认价格与服务授权、勾选协议后确认开通，系统自动创建 `AliyunServiceRoleForSFMSecurity`、`AliyunServiceRoleForSas` 等服务关联角色。开通时默认启用 6 项策略，内容安全策略需手动开启。

> **注意**：截至 2026 年 9 月高级防护仍处于限时免费阶段，上述价格为正式计费后的规则，平台承诺至少提前一个月通知。做预算时请以控制台当前状态为准，不要直接按目录价计入当期成本。

## 成本控制要点

1. **区分「运行时长费」与「Token 费」**：Managed Agents、Sandbox、知识库规格费、安全席位费都随时长持续累积，与是否有请求无关；模型/检索/抽取类费用才随调用量变化。空闲资源应及时终止或删除。
2. **免费额度不可跨项抵扣**：Managed Agents 的 10 小时只抵运行时费；知识库 720 小时只抵标准版规格费；节省计划只抵模型调用费。规划时逐项核对抵扣范围。
3. **警惕倍数放大**：挂载 N 个知识库使检索 Token × N；Rerank 按初步召回总量而非最终返回量计费；记忆注入 Prompt 会额外增加模型输入 Token。
4. **选择合适的档位/模式**：Sandbox 三档价差 4 倍；记忆库 Lite 检索比 Pro 便宜 50 倍；ParseX 离线单价约为在线一半；智能模式 AUTO 按统一刊例价而非实际路由模型计费。
5. **统一核对入口**：Managed Agents 用「用量」页或 Usage API，ParseX 用「任务记录」「用量」，知识库用「查看账单」与资源包余量页，整体费用与折扣以费用中心账单为准，建议配置预算预警。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)


