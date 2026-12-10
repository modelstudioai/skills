# agent billing

百炼 Agent 相关能力采用「按服务独立计费」的模型：编排/框架本身大多不单独收费，实际费用来自会话运行时、模型 Token 消耗、工具与 MCP 调用，以及知识库、记忆库、解析、安全等组件的规格或调用量。各服务的免费额度只抵扣其指定的计费项，不能跨计费项通用。本文汇总各服务的计费项、单价、关键计费参数与用量核对方式，便于开发者做成本估算与控制。

## 费用构成总览

参见 [Agent 计费](../../raw/application-user-guide/agent-billing.md)，费用按服务拆分核对：

| 服务 | 计费对象 | 计费方式 |
| --- | --- | --- |
| Managed Agents | 会话运行时、模型调用、工具/MCP 调用、沙箱持久化 | 时长 + Token + 次数 |
| Flow Agent | 模型调用；知识库、MCP 等组件另计 | Token + 组件标准 |
| Harness Sandbox | 会话运行费、数据保留费 | 按秒计量、按 GiB·小时 |
| RAG（知识库） | 规格费用 + 模型调用费用 | 按知识库/RCU·小时 + Token |
| Memory（记忆库） | 写入、检索、存储 | 按次数 + 万条·小时 |
| ParseX | 解析、抽取分项 | 图文按页、音视频按秒 |
| Security | 防御席位 + 超额 Credits | 席位·小时 + Credit |

## 各服务计费明细

### Managed Agents

自 2026-08-17 09:00（UTC+8）起商业化计费，四个计费项独立结算（[计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)）：

| 计费项 | 单价 | 说明 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 仅「运行中」状态计费，空闲不计费；不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按模型公开按量标准 | 不含在运行时费中 |
| 工具及 MCP 调用费 | 按工具标准 | 如 `web_search` 0.03 元/次，`web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 按快照实际存在时长计费，未开启不收费 |

- 免费额度：商业化后赠送 **10 小时会话运行时**，不限会话数，**仅抵扣运行时费**，自生效日起 30 天有效。
- 快照生命周期：再次运行会话时从上一快照恢复，旧快照不会立即释放；本次运行成功生成新快照后系统才释放旧快照，因此会出现新旧快照重叠计费的时段。
- 示例：2 个会话各运行 5 小时 + qwen-plus 100 万 Input（0.004 元/千 Token）/ 20 万 Output（0.012 元/千 Token）= 5.0 + 6.4 = **11.4 元**（未开沙箱持久化、未含工具费）。

### Flow Agent

编排能力本身不收费，费用来自实际调用的模型与组件（[计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)）：

- **智能体应用**：模型 Token 费 + 知识库 + MCP。智能模式下选择 AUTO 按统一刊例价计费，与实际路由到的模型无关；直接选性能/均衡/经济档按档位价计费。
- **工作流应用**：按执行路径上**实际执行的计费节点**求和，未进入执行路径的节点不产生费用。
- **上下文缓存**：支持隐式缓存的模型自动生效、无法关闭；智能体应用暂不支持显式缓存。
- **不计费项**：文件上传操作、Prompt 自动优化、UI 设计器功能本身（其 AI 对话仍产生模型费）。
- **MCP**：部分官方 MCP 按模型调用计费（文生图、文生视频、语音合成等）；涉及第三方 API 的部分由第三方收费。
- 分享链接产生的费用由**应用创建者 UID** 承担。

### Harness Sandbox

按秒计量，分运行与保留两部分（[计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)）：

| 计费项 | 规格 | 单价 |
| --- | --- | --- |
| 会话运行费 | 基础款 / 进阶款 / 旗舰款 | 0.156 / 0.312 / 0.624 元/小时 |
| 数据保留费 | 暂停数据、Snapshot | 0.0021 元/GiB·小时 |

每个运行中沙箱默认含 15 GiB 系统盘，不另收费；暂停后保存的内存/磁盘数据与独立 Snapshot 按平台统计的实际占用量计费。

> **注意**：Managed Agents 的「沙箱持久化」按**快照个数×时长**（0.003 元/个/小时）计费，Harness Sandbox 的「数据保留费」按**实际占用容量×时长**（0.0021 元/GiB·小时）计费。两者口径不同，估算成本时不要混用。

### RAG 知识库

自 2026-01-04 起计费，总费用 = 规格费用 + 模型调用费用（[知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)）。

**规格费用**

| 规格 | 最高并发 | 存储 | 单价 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

- RCU 估算：`ceil(峰值 QPS ÷ 50)`，1 RCU ≈ 50 QPS。
- 变配按发生时间分段计费，变配本身不收费，同一知识库每自然日最多变配 1 次。
- 自购 ADB-PG 作向量存储时，其费用另计。
- 免费额度：一次性 720 小时，**仅抵扣标准版规格费**；多个知识库按数量倍数扣减（4 个并行 = 每小时扣 4 小时）。
- 扣费顺序：**免费额度 > 资源包 > 按量付费**；资源包购买后一年有效，多个同类资源包优先抵扣先到期者。

**模型调用费用**（独立于规格费）

| 环节 | 模型 | 计费口径 |
| --- | --- | --- |
| 入库向量化 | text-embedding-v4 / v3、qwen3-vl-embedding | 新增内容 Token；删除文件不计费 |
| Metadata 抽取 | qwen3.8-flash | 输入 0.8 元/百万 Token、输出 2.7 元/百万 Token |
| Query 向量化 | 向量模型 | 用户输入 Token |
| 知识库路由（可选） | qwen-plus | Token |
| Rerank（可关闭） | qwen3-rerank / qwen3-vl-rerank | **初步召回总切片** Token |
| 问答生成 | 应用中所选模型 | Token |

关键计费参数：`初步向量检索 TopK`（默认 50）+ `初步关键词检索 TopK`（默认 50）决定送入 Rerank 的切片量，**Rerank 费用与最终召回数量无关**。挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗按 N 倍增加。「命中测试」同样产生模型调用费用。

> **注意**：原文一处表述为「模型调用费用根据实际使用的**输入 Token 量**计算」，但 Metadata 抽取明确按 qwen3.8-flash 的**输入与输出 Token**双向计费，问答生成模型同样按输入输出计费。以各模型公开价目为准，不要按「仅输入」估算。

> **注意**：知识库整体自 2026-01-04 起计费，但 Metadata 抽取自 **2026-12-12 10:00** 才由免费转计费；生效前已开启该功能的知识库，生效后继续上传文档将自动计费，无需二次确认。

### Memory 记忆库

自 2026-08-20 10:00（北京时间）起商业化计费（[计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)）。

| 计费项 | Pro | Lite |
| --- | --- | --- |
| 写入 - 事实记忆 | 0.03 元/次 | 0.018 元/次 |
| 写入 - 事实记忆多模态 | 0.1 元/次 | — |
| 写入 - 画像记忆 | 0.03 元/次 | 0.025 元/次 |
| 写入 - 技能记忆 | 0.3 元/次 | — |
| 检索 | 0.001 元/次 | 0.00002 元/次 |
| 存储 | 0.002 元/万条/小时（≈1.44 元/万条/月） | 同左 |

写入单价已含推理与向量化费用；检索单价已含向量化（Pro 另含 Rerank）。

关键参数 `plan_version`：
- **Add** 的版本由事实记忆规则（project）的 `plan_version` 决定，不传默认 Pro；更新规则后仅影响新写入的记忆。
- **Search** 的版本由请求参数 `plan_version` 独立控制，与 project 版本无关，不传默认 Pro。
- 商业化前已存在的规则默认 Pro。

免费额度：Add 6 个规格 × 250 次 = 1,500 次；Search 2 个规格 × 2,500 次 = 5,000 次（均 3 个月有效）；存储 10,000 条长期有效。

### ParseX

Parse 与 Extract 分项计量（[计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)）。图文按页（超长图片会切割），文本容器按 `文本量 ÷ 2000` 折算页数，音视频按秒。

| 能力 | 在线单价 | 离线单价（`batch_job_url`） |
| --- | --- | --- |
| 图文解析 | 0.02 元/页 | 0.01 元/页 |
| 视频解析 | 0.002 元/秒 | 0.001 元/秒 |
| 音频解析 | 0.00035 元/秒 | 0.000175 元/秒 |
| 新文档直接抽取（含解析） | 0.06 元/页 | 0.03 元/页 |
| 复用解析结果抽取 | 0.04 元/页 | 0.02 元/页 |

- 新文档直接抽取的单价**已含解析**，不再叠加解析费；免费额度上也只扣抽取额度。
- 「已解析」仅指复用 ParseX 自身的解析结果，在其他工具中处理过不适用该价格。
- 离线批量任务按**每个子任务独立计费**。
- 首次开通一次性赠送：图文解析 3,000 页、字段抽取 3,000 页、视频 100 小时、音频 100 小时；不按日/月重发，用尽自动按量收费。

> **注意**：Flow Agent 工作流中的「文档解析、音频解析、视频解析」节点标注为「使用内置大模型解析，暂不计费」，而 ParseX 作为独立服务按页/按秒收费。两者是不同链路，调用 ParseX API 或在应用中使用 ParseX 能力时不能套用工作流节点的免费结论。

### Security

默认防护（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 自动生效且免费；高级防护需完成服务授权后开通（[计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)）。

| 计费项 | 单价 |
| --- | --- |
| Agent 防御席位费 | 0.42 元/席位·小时（仅运行中且使用高级防护时计费） |
| 超额 Credits | 0.0015 元/Credit |

- 每席位每日默认 300 Credits，按自然日 24 小时有效，**不结转、不跨 Agent 共享**。
- Credit 消耗与被检测内容的 Token 量正相关。
- 示例：3 席位运行 24 小时、消耗 10,000 Credits → 30.24 + (10,000−900)×0.0015 = **43.89 元**。

> **注意**：截至 2026 年 9 月高级防护仍为**限时免费**，上表为正式收费后的规则（平台承诺至少提前一个月通知）。当前预算测算应以控制台实际账单为准。

## 用量查询与成本核对

| 目的 | 入口 |
| --- | --- |
| Managed Agents 运行时长/轮数/Token/工具明细 | 控制台「用量」页；或 Usage API：`POST /usage/summary`（工作空间/Agent/Session 汇总）、`POST /usage/trend`（按小时、UTC+8 自然日或自然月） |
| 沙箱快照累计保留时长 | 会话详情页「用量」标签页 |
| 知识库剩余免费时长与有效期 | 知识库页右上角「查看账单」 |
| 资源包余量与预警 | 费用中心「资源包」→ 统计；建议设置预算预警（短信/邮件/站内信） |
| Metadata 抽取用量 | 控制台「费用用量 → 模型用量」或账单详情 |
| ParseX 单次任务与区间用量 | 「任务记录」与「用量」页 |
| 工作流费用 | 按执行路径逐节点核对调用量 |

## 限制与注意事项

- **及时停止计费**：Managed Agents 会话处于运行中即计费，用完请终止；知识库不再使用请删除（删除会**永久清除数据且不可恢复**）。
- **知识库数据保留期限**：2026-01-04 前创建但未开通服务的知识库，数据保留至 **2026-06-30**，逾期未开通将被永久删除。
- **免费额度有效期差异**：知识库老用户（2026-01-04 前已开通）额度统一截至 **2026-02-03 23:59**；新用户自开通起 **30 天**。Managed Agents 为 30 天，Memory 调用额度为 3 个月，ParseX 为一次性不重发。
- **免费额度不可跨项抵扣**：知识库 720 小时不抵扣旗舰版与模型费；Managed Agents 10 小时不抵扣模型、工具与沙箱持久化。
- **隐性 Token 放大**：知识库召回切片、记忆注入 Prompt 都会增加模型输入 Token；多知识库挂载会按数量倍数放大向量化与 Rerank 消耗。
- **降本手段**：关闭 Rerank 或调低初步召回 TopK（知识库）、Search 使用 `plan_version=Lite`（记忆库）、使用离线 `batch_job_url` 与复用解析结果（ParseX）、及时释放快照与暂停沙箱。
- **金额口径**：以上均为目录价，实际应付以费用与成本账单及适用折扣为准；后付费按小时出账，请保证账户余额充足。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)


