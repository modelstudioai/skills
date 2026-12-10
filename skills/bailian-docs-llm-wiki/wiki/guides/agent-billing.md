# agent billing

百炼 Agent 相关服务采用分项独立计费：运行时、模型调用、工具/MCP 调用、知识库规格、记忆读写与存储、文档解析、安全防护各自按自身标准出账，免费额度只抵扣其指定的计费项。本页汇总各服务的计费对象、单价、免费额度与用量核对入口，便于在组合多个组件时估算成本。实际金额一律以控制台账单为准。

## 费用构成总览

| 服务 | 计费对象 | 详情 |
| --- | --- | --- |
| Managed Agents | 会话运行时、模型调用、工具及 MCP 调用、沙箱持久化 | [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) |
| Flow Agent | 模型调用；所调用的知识库及工具按对应服务另计 | [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) |
| Harness Sandbox | 会话运行费、数据保留费 | [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) |
| RAG（知识库） | 规格费用 + 模型调用费用 | [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) |
| Memory（记忆库） | 写入 / 检索次数、存储时长 | [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) |
| ParseX | 解析与抽取分项；图文按页、音视频按秒 | [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) |
| Security | 防御席位费 + 超额 Credits | [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) |

总入口见 [Agent 计费](../../raw/application-user-guide/agent-billing.md)。

## Managed Agents

自 **2026-08-17 09:00（UTC+8）** 起商业化计费，四项独立计费：

| 计费项 | 单价 | 规则 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 仅"运行中"状态计费，空闲不计；不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按所调用模型公开按量标准 | token 消耗不含在运行时费内 |
| 工具及 MCP 调用费 | 按工具/MCP 标准 | 如 `web_search` 0.03 元/次；`web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 按快照实际存在时长计费，未开启不收费 |

**免费额度**：赠送 10 小时运行时，不限会话数，生效日起 30 天有效；**仅抵扣运行时费**，不抵扣模型、工具/MCP 和沙箱持久化。

**快照生命周期**：再次运行会话时从上一快照恢复，旧快照不会立即释放；本次运行成功生成新快照后才释放旧快照。因此累计保留时长可能大于两次运行的间隔（示例：旧快照 2 天 + 新快照 3 天 = 120 小时 × 0.003 = 0.36 元）。

**成本控制**：及时终止不再使用的会话；不需要跨会话恢复时不开启持久化。

## Flow Agent

编排能力本身不收费，费用来自实际调用的模型和组件。

- **智能体应用**：模型 Token 费 + 知识库费 + MCP 费。选用智能模式时 AUTO 按统一刊例价计费，与实际路由到的模型无关；直接选性能/均衡/经济档按档位价计费。部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的部分由第三方收取。
- **工作流应用**：按执行路径上各**计费节点**的调用量求和，未进入执行路径的节点不产生费用。图片解析选 Qwen VL 会产生 Qwen-VL 调用费；文档/音频/视频解析使用内置大模型暂不计费；模型内置联网搜索同时产生模型费和搜索策略费。
- **上下文缓存**：隐式缓存对支持的模型自动生效、无法关闭；智能体应用暂不支持显式缓存配置。
- **不计费项**：文件上传、Prompt 自动优化、UI 设计器功能本身（AI 对话仍产生模型费，存储/数据库超配额后按量计费）。
- **免费额度**：模型调用可用新人免费额度抵扣；知识库、ParseX 等按各自规则。
- **分享链接产生的费用由应用创建者 UID 承担。**

> **注意**：高代码应用不属于 Flow Agent 的应用形态，其部署与资源费用需按 Sandbox / 高代码应用的规则单独核对，不要套用 Flow Agent 的"编排不收费"结论。

## Harness Sandbox

按秒计量，分两部分：

| 计费项 | 规格 | 单价 |
| --- | --- | --- |
| 会话运行费 | 基础款 / 进阶款 / 旗舰款 | 0.156 / 0.312 / 0.624 元/小时 |
| 数据保留费 | 暂停数据、Snapshot | 0.0021 元/GiB·小时 |

每个运行中的沙箱默认含 15 GiB 系统盘，不另行收费；暂停保存的内存与磁盘数据、独立创建的 Snapshot 按平台统计的实际占用量计费。示例：进阶款运行 60 分钟 + 暂停 8 GiB×2h + Snapshot 6 GiB×3h = 0.3834 元。

> **注意**：Managed Agents 的沙箱持久化按 **0.003 元/个/小时**（按快照个数）计费，Harness Sandbox 的数据保留按 **0.0021 元/GiB·小时**（按容量）计费，两者口径不同，不可互相换算或混用。

## RAG 知识库

自 **2026-01-04** 起计费。总费用 = **规格费用** + **模型调用费用**。

**规格费用**（按小时出账）：

| 规格 | 最高并发 | 存储 | 价格 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

1 RCU ≈ 50 QPS，所需 RCU = ⌈峰值 QPS ÷ 50⌉。变配按发生时间分段计费，同一知识库每自然日最多变配 1 次。使用自购 ADB-PG 需额外支付其费用。

**扣费顺序**：免费额度 > 资源包 > 按量付费。一次性 720 小时免费额度**仅抵扣标准版规格费用**，多个知识库按数量倍数扣减（4 个并行 = 每小时扣 4 小时）。资源包购买后一年内有效，标准版按"个×小时"、旗舰版按"RCU×小时"抵扣。

**模型调用费用**（独立于规格费用）：向量模型（text-embedding-v4 / qwen3-vl-embedding）、排序模型（qwen3-rerank / qwen3-vl-rerank）、路由模型（qwen-plus）、问答模型。关键规则：

- Rerank 费用取决于**初步召回的总切片数**（初步向量 TopK + 初步关键词 TopK，默认各 50），而非最终召回数量。
- 挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗 **× N**。
- 命中测试、删除以外的更新操作均产生模型调用费；删除文件不产生模型费。
- 降本手段：关闭重排、下调初步召回 TopK（取值 10–100）。向量/排序模型属 A 类模型，可用 AI 通用型节省计划或向量及排序模型节省计划抵扣，但**节省计划不能抵扣规格费用**。

> **注意**：免费额度有效期区分用户类型——老用户（2026-01-04 前已开通）统一截至 **2026-02-03 23:59**；新用户自开通起 **30 天**。此外，2026-01-04 前创建但未开通服务的知识库数据仅保留至 **2026-06-30**，逾期永久删除。

## Memory 记忆库

自 **2026-08-20 10:00（北京时间）** 起商业化计费。

| 计费项 | Pro | Lite |
| --- | --- | --- |
| 写入 - 事实记忆 | ¥0.03/次 | ¥0.018/次 |
| 写入 - 事实记忆多模态 | ¥0.1/次 | — |
| 写入 - 画像记忆 | ¥0.03/次 | ¥0.025/次 |
| 写入 - 技能记忆 | ¥0.3/次 | — |
| 检索 | ¥0.001/次 | ¥0.00002/次 |
| 存储 | ¥0.002/万条/小时（≈¥1.44/万条/月） | 同左 |

写入单价已含推理与向量化；检索 Pro 含向量化 + Rerank，Lite 仅含向量化。

**关键参数 `plan_version`**：

- Add 的版本由事实记忆规则（project）的 `plan_version` 决定，不传默认 Pro。
- Search 的版本由**请求参数** `plan_version` 独立控制，与 project 版本无关，不传默认 Pro。
- 更新规则的 `plan_version` 只影响新写入的记忆；商业化前已存在的规则默认 Pro。

**免费额度**：Add 6 个规格 × 250 次 = 1,500 次；Search 2 个规格 × 2,500 次 = 5,000 次（均 3 个月有效）；存储 10,000 条长期有效。

> **注意**：检索结果注入 Prompt 后会增加大模型输入 Token，这部分费用不在记忆库计费项内，需按实际模型用量另算。

## ParseX

Parse 与 Extract 分项计量：PDF/PPT/图片按实际页数（超长图片会切割）；Word、表格、Markdown、HTML 等文本容器按文本量 ÷ 2000 折算页数；音视频按秒。

| 能力 | 在线单价 | 离线单价 |
| --- | --- | --- |
| 图文解析 | ¥0.02/页 | ¥0.01/页 |
| 视频解析 | ¥0.002/秒 | ¥0.001/秒 |
| 音频解析 | ¥0.00035/秒 | ¥0.000175/秒 |
| 新图文文档抽取 | ¥0.06/页 | ¥0.03/页 |
| 复用解析结果抽取 | ¥0.04/页 | ¥0.02/页 |

- 离线业务通过 `batch_job_url` 提交批量任务，**每个子任务独立计费**。
- 新文档直接抽取的单价**已包含解析**，不再叠加一次解析费；且只抵扣抽取赠送额度，不占用解析额度。
- "已解析"仅指复用 ParseX 自身的解析结果，在其他工具中处理过的文件不适用该价格。
- 首次开通一次性赠送：图文解析 3,000 页、字段抽取 3,000 页、视频解析 100 小时、音频解析 100 小时；不按日/月重发，用尽自动按量收费。

## Security

默认防护（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 自动生效且免费。高级防护需在 **Security > 高级防护 > 安全策略** 完成服务授权后开通，系统会自动创建 `AliyunServiceRoleForSFMSecurity` 等服务关联角色。

正式计费后为后付费：

| 计费项 | 单价 | 说明 |
| --- | --- | --- |
| Agent 防御席位费 | 0.42 元/席位·小时 | 仅运行中且使用高级防护的 Agent 计费 |
| 超额 Credits | 0.0015 元/Credit | 超出每日默认额度部分 |

每席位每日默认 300 Credits，按自然日 24 小时有效、**不结转**、Agent 之间**不可共享**；消耗量按被检测内容的 Token 数换算。示例：3 席位运行 24 小时、消耗 10,000 Credits → 30.24 + (10,000−900)×0.0015 = 43.89 元。

> **注意**：截至 2026 年 9 月高级防护仍处于**限时免费**阶段，上述价格为正式收费后的规则，平台承诺至少提前一个月通知。另：开通时默认启用 6 项安全策略，而高级防护共含 7 项策略——内容安全策略需开通后手动开启。

## 用量核对与成本管理

| 目的 | 入口 |
| --- | --- |
| Managed Agents 运行时长、轮数、Token、工具明细 | 控制台"用量"页；或 Usage API：`POST /usage/summary`（工作空间/Agent/Session 汇总）、`POST /usage/trend`（按小时、UTC+8 自然日或自然月） |
| 知识库剩余免费时长与有效期 | 知识库页面右上角"查看账单" |
| 资源包余量与预警 | 费用中心"资源包"页，建议设置预算预警（短信/邮件/站内信） |
| ParseX 单次任务能力与处理量 / 区间处理量 | 任务记录 / 用量页 |
| 应用整体账单 | 账单与成本管理；工作流可按执行路径逐节点核对 |

## 通用注意事项

- **免费额度不跨项抵扣**：Managed Agents 的 10 小时只抵运行时费，知识库 720 小时只抵标准版规格费，Memory 赠送次数只抵对应规格的 Add/Search。组合使用时需逐项核对。
- **停止计费的方式不同**：会话需终止、知识库需删除（数据永久清除不可恢复）、沙箱快照需释放；仅"暂停"仍可能产生数据保留费。
- **隐性 Token 放大**：知识库召回切片、记忆注入 Prompt、多知识库并行检索都会推高模型输入 Token，这部分不在组件自身计费项内。
- 所有示例均按目录价计算，实际应付以费用与成本账单及适用折扣为准。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)


