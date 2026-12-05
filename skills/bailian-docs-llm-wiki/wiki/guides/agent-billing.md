# agent billing

百炼平台的 Agent 费用由**运行时、模型调用和组件调用**三部分独立构成，各服务分别出账，免费额度只抵扣其指定的计费项。本页汇总 Managed Agents、Flow Agent、Harness Agent、RAG（知识库）、Memory、ParseX、Security 的计费口径、单价与关键参数，便于在集成前估算成本、在运行后核对账单。所有价格均为目录价，实际应付金额以控制台账单及适用折扣为准。

## 费用总览

| 服务 | 计费对象 | 详情 |
| --- | --- | --- |
| Managed Agents | 会话运行时、模型调用、工具/MCP 调用、沙箱持久化 | [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) |
| Flow Agent | 编排本身不收费；按调用的模型与组件计费 | [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) |
| Harness Agent | 会话运行费 + 数据保留费 | [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) |
| RAG（知识库） | 规格费用（运行时长）+ 模型调用费用 | [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) |
| Memory（记忆库） | 写入次数、检索次数、存储条数×时长 | [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) |
| ParseX | 解析与抽取分项计量（图文按页、音视频按秒） | [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) |
| Security | 防御席位费 + 超额 Credits（当前限时免费） | [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) |

整体框架见 [Agent 计费](../../raw/application-user-guide/agent-billing.md)。

## 各服务计费明细

### Managed Agents

自 **2026-08-17 09:00（UTC+8）** 起正式商业化计费，四项独立计费：

| 计费项 | 单价 | 规则 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 仅"运行中"状态计费，空闲不计费；不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按所调用模型公开标准 | Token 消耗不含在运行时费内 |
| 工具 / MCP 调用费 | 按工具标准 | 如 `web_search` 0.03 元/次；`web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 按快照实际存在时长计费，未开启不收费 |

沙箱持久化的时长会叠加：再次运行会话时从上一快照恢复，旧快照不会立即释放，直到本次运行成功生成新快照后才释放。因此一次"保留 2 天 + 新快照保留 3 天"的场景累计 120 小时，费用 0.36 元。

**免费额度**：赠送 10 小时运行时，不限会话数，生效日起 30 天内有效，**仅抵扣运行时费**。

### Flow Agent（智能体应用 / 工作流应用）

编排能力本身不单独收费，费用来自实际调用的模型和组件。

- **智能体应用**：模型调用（输入/输出 Token）+ 知识库 + MCP 调用。
  - 选用**智能模式**时，AUTO 按统一刊例价计费，与实际路由到的模型无关；直接选择性能/均衡/经济档时按所选档位计费。
  - 部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的部分由第三方收取。
  - **上下文缓存**：支持隐式缓存的模型自动生效，无需配置且无法关闭；智能体应用暂不支持显式缓存。
- **工作流应用**：按执行路径上各**计费节点**的调用量求和，未进入执行路径的节点不产生费用。
  - 图片解析：选"大模型文档解析"暂不计费，选 Qwen VL 解析产生 Qwen-VL 系列调用费。
  - 文档/音频/视频解析：使用内置大模型解析，暂不计费。
  - 模型内置联网搜索：产生模型调用费 + 搜索策略费。
- **不计费项**：文件上传操作、Prompt 自动优化、UI 设计器功能本身（AI 对话仍产生模型费用；发布到生产环境需团队版及以上套餐）。
- **分享链接产生的费用由应用创建者 UID 账号承担。**

> **注意**：高代码应用不属于 Flow Agent 的两种应用形态，其部署与资源费用需按 Sandbox / 高代码应用的规则单独核对，不要套用 Flow Agent 的"编排免费"结论。

### Harness Agent（沙箱）

按秒计量，分运行费与数据保留费：

| 计费项 | 规格 | 单价 |
| --- | --- | --- |
| 会话运行费 | 基础款 | 0.156 元/小时 |
| 会话运行费 | 进阶款 | 0.312 元/小时 |
| 会话运行费 | 旗舰款 | 0.624 元/小时 |
| 数据保留费 | 暂停数据 / Snapshot | 0.0021 元/GiB·小时 |

每个运行中的沙箱默认含 15 GiB 系统盘，不另行收费；暂停后保存的内存与磁盘数据、独立创建的 Snapshot 按平台统计的实际占用量计费。

> **注意**：Managed Agents 的沙箱持久化按 **0.003 元/个/小时**（按快照个数）计费，Harness Agent 的数据保留按 **0.0021 元/GiB·小时**（按容量）计费。两者计量维度不同，不可互相换算或套用。

### RAG（知识库）

自 **2026-01-04** 起正式计费。总费用 = **规格费用 + 模型调用费用**。

**规格费用**（按运行时长，按小时出账）：

| 规格 | 最高并发 | 存储 | 单价 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

- 1 RCU ≈ 50 QPS；所需 RCU = ⌈峰值 QPS ÷ 50⌉。
- 变配按发生时间分段计费，操作本身不收费，同一知识库每自然日最多变配 1 次。
- 使用自购 ADB-PG 作为向量存储时，其费用另计。

**模型调用费用**（独立于规格费用，按输入 Token 计）：

| 环节 | 模型 | 说明 |
| --- | --- | --- |
| 向量化 | text-embedding-v4 / v3、qwen3-vl-embedding | 创建、更新、Query 向量化 |
| 排序（可选） | qwen3-rerank、qwen3-vl-rerank | 按**初步召回总切片**的 Token 计费 |
| 路由（可选） | qwen-plus | 多知识库路由判断 |
| 问答生成 | 用户选择的模型 | 按该模型 Token 用量 |

**关键参数与成本杠杆**：

- `初步向量检索 TopK`（默认 50）、`初步关键词检索 TopK`（默认 50），取值范围 10–100。二者之和决定送入 Rerank 的切片总量，是检索费用的主要来源。
- **最终召回数量**不影响 Rerank 费用——费用取决于初步召回量，而非返回量。
- 挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗按 **N 倍**增加。
- 精度要求不高时可关闭重排（新版智能体：命中测试 → 选择"不使用模型"）。
- 命中测试、预文件解析同样产生模型调用费用。

**扣费顺序**：免费额度 > 资源包 > 按量付费。免费额度为一次性 720 小时，**仅抵扣标准版规格费用**，多个知识库按数量并行扣减（4 个同时运行则每小时扣 4 小时）。资源包购买后一年内有效，同类型优先抵扣先到期者。向量与排序模型属 A 类模型，可用 AI 通用型节省计划或向量及排序模型节省计划抵扣，但**节省计划不能抵扣规格费用**。

> **注意**：免费额度有效期对新老用户不同——老用户（2026-01-04 前已开通）统一截至 **2026-02-03 23:59**；新用户自开通起 **30 天**，过期作废。此外，2026-01-04 前创建但未开通服务的知识库数据仅保留至 **2026-06-30**，逾期永久删除。

### Memory（记忆库）

自 **2026-08-20 10:00（北京时间）** 起商业化计费，按调用次数与存储时长计费，单价已含推理与向量化费用。

| 计费项 | Pro | Lite |
| --- | --- | --- |
| 事实记忆写入 | ¥0.03/次 | ¥0.018/次 |
| 事实记忆多模态写入 | ¥0.1/次 | — |
| 画像记忆写入 | ¥0.03/次 | ¥0.025/次 |
| 技能记忆写入 | ¥0.3/次 | — |
| 记忆检索 | ¥0.001/次 | ¥0.00002/次 |
| 记忆存储 | ¥0.002/万条/小时（约 ¥1.44/万条/月） | 同左 |

**关键参数 `plan_version`**：

- Add 调用的版本由事实记忆规则（project）的 `plan_version` 决定，不传默认 Pro。
- Search 调用的版本由**请求参数** `plan_version` 独立控制，与 project 版本无关，不传默认 Pro。
- 更新规则版本只影响新写入的记忆；商业化前已存在的规则默认 Pro。
- Pro 与 Lite 的核心差异是检索是否开启 Rerank：高频、成本敏感场景选 Lite。

**免费额度**：Add 6 个规格 × 250 次 = 1,500 次；Search 2 个规格 × 2,500 次 = 5,000 次（均 3 个月内有效）；存储 10,000 条长期有效。

> **注意**：检索到的记忆注入 Prompt 后会增加大模型的输入 Token，这部分费用不在记忆库单价内，需按实际模型调用另行核算。

### ParseX

Parse 与 Extract 分项计量：PDF/PPT/图片按实际处理页数（超长图片会切割）；Word、表格、Markdown、HTML 等文本容器按 **文本量 ÷ 2000** 折算页数；音视频按秒。

| 能力 | 在线单价 | 离线单价 |
| --- | --- | --- |
| 图文解析 | ¥0.02/页 | ¥0.01/页 |
| 视频解析 | ¥0.002/秒 | ¥0.001/秒 |
| 音频解析 | ¥0.00035/秒 | ¥0.000175/秒 |
| 新图文文档抽取（含解析） | ¥0.06/页 | ¥0.03/页 |
| 复用解析结果抽取 | ¥0.04/页 | ¥0.02/页 |

- 离线业务通过 `batch_job_url` 提交批量任务，**每个子任务独立计费**。
- 新文档直接抽取的单价已包含解析，不再叠加一次解析费用；"已解析"仅指复用 ParseX 自身的解析结果，在其他工具中处理过不算。
- **一次性免费额度**（首次开通赠送一次，不按日/月重发）：图文解析 3,000 页、字段抽取 3,000 页、视频解析 100 小时、音频解析 100 小时。新文档直接抽取只抵扣抽取额度，不占用解析额度。

### Security

- **默认防护**（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 使用自动生效，免费。
- **高级防护**需完成服务授权后开通，正式计费后采用后付费：

| 计费项 | 单价 |
| --- | --- |
| Agent 防御席位费 | 0.42 元/席位·小时 |
| 超额 Credits | 0.0015 元/Credit |

一个"席位"即一个处于运行状态且使用高级防护的 Agent，未运行不计费。每席位每日默认 300 Credits，**按 Agent 隔离、不可共享、24 小时（自然日）到期不结转**；Credit 消耗与被检测内容的 Token 量正相关。

开通时系统自动创建 `AliyunServiceRoleForSFMSecurity`、`AliyunServiceRoleForSas` 等服务关联角色，默认开启 6 项安全策略，内容安全策略需手动开启。

> **注意**：截至 2026 年 9 月，高级防护仍处于**限时免费**阶段，上表为正式计费后的规则，平台承诺至少提前一个月通知。做预算时应区分"当前实付 0 元"与"未来目录价"。

## 用量查询与账单核对

| 目的 | 入口 |
| --- | --- |
| Managed Agents 运行时长、轮数、Token、工具明细 | 控制台"用量"页；或 Usage API：`POST /usage/summary`（工作空间/Agent/Session 汇总）、`POST /usage/trend`（按小时、UTC+8 自然日或自然月） |
| 知识库剩余免费时长与有效期 | 知识库页面右上角"查看账单" |
| 资源包余量与预警 | 费用中心"资源包"页，建议设置预算预警 |
| ParseX 单次任务处理量 / 区间用量 | 任务记录 / 用量页 |
| 工作流各节点调用量 | 按执行路径逐节点核对 |
| 总账单 | 费用与成本 → 账单与成本管理 |

## 成本控制要点

1. **及时终止会话与删除资源**：Managed Agents 运行中即计运行时费，空闲不计费；知识库删除后才停止规格计费（删除会永久清除数据，不可恢复）。
2. **免费额度不可跨项抵扣**：Managed Agents 的 10 小时只抵运行时费；知识库 720 小时只抵标准版规格费；模型新人额度只抵模型调用。组合多组件时须逐项核对。
3. **检索类费用看"召回量"而非"返回量"**：知识库调低初步 TopK 或关闭 Rerank，记忆库改用 Lite，是最直接的成本杠杆。
4. **多实例线性放大**：N 个知识库使检索 Token ×N；N 个标准版知识库使免费额度按 N 倍消耗。
5. **批处理走离线**：ParseX 离线单价约为在线的一半，适合非实时场景。
6. **长期稳定负载用资源包/节省计划**：规格费用用资源包，模型费用用节省计划，二者互不覆盖。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)



