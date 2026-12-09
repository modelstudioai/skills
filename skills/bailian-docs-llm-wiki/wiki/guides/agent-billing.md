# agent billing

百炼 Agent 相关服务采用「运行时 + 模型调用 + 组件」分项独立计费的模式，各服务的免费额度只抵扣其指定的计费项，不能跨项通用。本文汇总 Managed Agents、Flow Agent、Harness Agent（沙箱）、RAG 知识库、Memory、ParseX、Security 七类服务的计费口径、关键单价与用量核对方式，便于开发者在集成前估算成本。总览与入口见 [Agent 计费](../../raw/application-user-guide/agent-billing.md)。

## 费用构成总览

| 服务 | 计费对象 | 计量粒度 |
| --- | --- | --- |
| Managed Agents | 会话运行时、模型调用、工具/MCP 调用、沙箱持久化 | 小时 / Token / 次 |
| Flow Agent | 仅模型调用与所调组件（编排本身不收费） | Token / 节点调用量 |
| Harness Agent（Sandbox） | 会话运行费、数据保留费 | 秒级计量，按小时单价折算 |
| RAG 知识库 | 规格费用（运行时长）+ 模型调用费用 | 知识库·小时 / RCU·小时 / Token |
| Memory | 记忆写入、记忆检索、记忆存储 | 次 / 万条·小时 |
| ParseX | 解析与抽取分项 | 页 / 秒 |
| Security | 高级防护席位费 + 超额 Credits | 席位·小时 / Credit |

组合多个组件时，需分别核对实际调用量与规格费用；模型调用价格统一遵循模型广场的公开按量标准。

## 各服务计费明细

### Managed Agents

自 2026-08-17 09:00（UTC+8）起商业化计费，四项独立计费：

| 计费项 | 单价 | 说明 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 仅「运行中」状态计费，空闲不计费；不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按模型公开标准 | 不含在运行时费内 |
| 工具及 MCP 调用费 | 按工具标准 | 如 `web_search` 0.03 元/次，`web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 未开启不收费；按快照实际存在时长计费 |

免费额度：赠送 **10 小时**运行时，不限会话数，有效期 30 天，**仅抵扣运行时费**。

沙箱持久化的一个易错点：再次运行会话时旧快照不会立即释放，只有本次运行成功生成新快照后才释放旧快照，因此累计保留时长可能大于预期。详见 [Managed Agents 计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。

### Flow Agent（智能体应用 / 工作流应用）

编排能力本身不单独收费，费用来自实际调用的模型和组件：

- **智能体应用**：模型调用（输入/输出 Token）+ 知识库 + MCP。选用智能模式时 AUTO 按统一刊例价计费，与实际路由到的模型无关；直接选性能/均衡/经济档时按档位价目计费。
- **工作流应用**：按执行路径上各**计费节点**的调用量求和，未进入执行路径的节点不产生费用。
- **上下文缓存**：支持隐式缓存的模型自动生效，无需配置且无法关闭；智能体应用暂不支持显式缓存。
- **不计费项**：文件上传操作、Prompt 自动优化、UI 设计器功能本身（AI 对话仍产生模型费用）。
- 部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的部分由第三方收取。

完整规则见 [Flow Agent 计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。高代码应用不属于 Flow Agent 形态，按 Sandbox / 高代码应用的规则核对。

### Harness Agent（Sandbox）

按秒计量，分两类费用：

| 计费项 | 规格 | 单价 |
| --- | --- | --- |
| 会话运行费 | 基础款 / 进阶款 / 旗舰款 | 0.156 / 0.312 / 0.624 元/小时 |
| 数据保留费 | 沙箱暂停、Snapshot | 0.0021 元/GiB·小时 |

每个运行中的沙箱默认含 15 GiB 系统盘，不另行收费；暂停后保存的内存与磁盘数据、独立创建的 Snapshot 按平台统计的实际占用量计费。示例：进阶款运行 60 分钟 + 暂停 2 小时（8 GiB）+ Snapshot 6 GiB 保留 3 小时 = 0.3120 + 0.0336 + 0.0378 = **0.3834 元**。

### RAG 知识库

自 2026-01-04 起正式计费，总费用 = **规格费用 + 模型调用费用**。

| 规格 | 最高并发 | 存储 | 单价 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

- **RCU 估算**：所需 RCU = ⌈峰值 QPS ÷ 50⌉。变配按发生时间分段计费，同一知识库每自然日最多变配 1 次。
- **扣费顺序**：免费额度 > 资源包 > 按量付费；按小时出账。删除知识库才停止规格计费（数据不可恢复）。
- **免费额度**：一次性 720 小时，**仅抵扣标准版规格费用**，多个知识库按数量倍减（4 个并行则每小时扣 4 小时）。新用户自开通起 30 天有效；老用户统一截至 2026-02-03 23:59。
- **模型调用**：向量模型（`text-embedding-v4`、`qwen3-vl-embedding`）、排序模型（`qwen3-rerank`、`qwen3-vl-rerank`）、路由模型（`qwen-plus`）、问答模型分别按 Token 计费。挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗按 ×N 计算。
- **成本关键点**：Rerank 费用取决于**初步召回总切片数**（初步向量 TopK + 初步关键词 TopK，默认各 50），而非最终召回数量。降本手段为关闭重排或下调两个 TopK（取值 10–100）。
- 向量/排序模型属 A 类模型，可用 AI 通用型节省计划或向量及排序模型节省计划抵扣；**节省计划不能抵扣规格费用**。

详见 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。

### Memory（记忆库）

将于 **2026-08-20 10:00**（北京时间）开始商业化计费，按调用次数与存储时长计费，单价已含推理与向量化（Pro 检索含 Rerank）：

| 计费项 | Pro | Lite |
| --- | --- | --- |
| 事实记忆写入 | ¥0.03/次 | ¥0.018/次 |
| 事实记忆多模态写入 | ¥0.1/次 | — |
| 画像记忆写入 | ¥0.03/次 | ¥0.025/次 |
| 技能记忆写入 | ¥0.3/次 | — |
| 记忆检索 | ¥0.001/次 | ¥0.00002/次 |
| 记忆存储 | ¥0.002/万条/小时（约 ¥1.44/万条/月） | 同 |

关键参数 `plan_version`：

- Add 的版本由事实记忆规则（project）的 `plan_version` 决定，不传默认 Pro；更新后仅影响新写入的记忆。
- Search 的版本由请求参数 `plan_version` **独立控制**，与 project 版本无关，不传默认 Pro。
- 商业化前已存在的规则默认 Pro。

免费额度：Add 6 个规格 × 250 次 = 1,500 次；Search 2 个规格 × 2,500 次 = 5,000 次（均 3 个月内有效）；存储 10,000 条长期有效。注意检索结果注入 Prompt 会额外增加大模型 Token 消耗，该部分按模型标准另计。

### ParseX

Parse 与 Extract 分项计量：图文按页（超长图片切割），文本容器按文本量 ÷ 2000 折算页数，音视频按秒。离线业务通过 `batch_job_url` 提交，每个子任务独立计费，单价约为在线的一半。

| 能力 | 在线 | 离线 |
| --- | --- | --- |
| 图文解析 | ¥0.02/页 | ¥0.01/页 |
| 视频解析 | ¥0.002/秒 | ¥0.001/秒 |
| 音频解析 | ¥0.00035/秒 | ¥0.000175/秒 |
| 新文档直接抽取 | ¥0.06/页 | ¥0.03/页 |
| 复用解析结果抽取 | ¥0.04/页 | ¥0.02/页 |

新文档直接抽取的单价**已包含解析**，不再叠加一次解析费用；「已解析」仅指复用 ParseX 自身的解析结果。首次开通一次性赠送图文解析 3,000 页、字段抽取 3,000 页、视频 100 小时、音频 100 小时，不按日/月重发。详见 [ParseX 计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)。

### Security

- **默认防护**（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 使用自动生效，免费。
- **高级防护**需在控制台完成服务授权后开通，正式计费后为后付费：席位费 **0.42 元/席位·小时**（仅运行中且启用高级防护的 Agent 计费）+ 超额 Credits **0.0015 元/Credit**。
- 每席位每日默认 300 Credits，按自然日 24 小时有效、不结转、Agent 之间不共享；Credit 消耗与被检测内容的 Token 量正相关。

> **注意**：截至 2026 年 9 月高级防护仍处于**限时免费**阶段，上述价格为正式收费后的规则，平台承诺至少提前一个月通知。以控制台当前状态为准，不要按目录价直接预算。

## 用量核对与账单

| 目标 | 入口 |
| --- | --- |
| Managed Agents 运行时长、轮数、Token、工具明细 | 控制台「用量」页；或 Usage API：`POST /usage/summary`（工作空间/Agent/Session 汇总）、`POST /usage/trend`（小时 / UTC+8 自然日 / 自然月） |
| 知识库剩余免费时长与有效期 | 知识库页面右上角「查看账单」 |
| 资源包余量与预警 | 费用中心「资源包」→ 统计；建议设置预算预警（短信/邮件/站内信） |
| ParseX 单次任务与区间用量 | 「任务记录」与「用量」页面 |
| 工作流各节点调用量 | 按执行路径逐节点核对 |

所有示例均按目录价计算，实际应付金额以费用与成本账单及适用折扣为准。

## 限制与注意事项

- **免费额度不可跨项**：Managed Agents 的 10 小时只抵运行时费；知识库 720 小时只抵标准版规格费；ParseX 抽取额度与解析额度互不占用。
- **及时清理资源**：知识库需删除才停止规格计费；Managed Agents 会话需终止才停止运行时费；沙箱暂停期间仍产生数据保留费。
- **命中测试也计费**：知识库「命中测试」会真实调用向量与排序模型。
- **分享链接费用由创建者承担**：通过分享链接产生的调用计入应用创建者 UID 账号。
- **自购 ADB-PG 另计**：知识库使用自购 ADB-PG 作向量存储时，其费用不在规格价内。

> **注意**：工作流应用中「文档解析 / 音频解析 / 视频解析」节点使用内置大模型解析**暂不计费**，而独立调用 ParseX 同类能力按页/秒收费；图片解析节点选择 Qwen VL 解析则产生 Qwen-VL 模型费用。两条路径口径不同，迁移或替换实现时需重新核算。

> **注意**：知识库正式计费日（2026-01-04）前创建但未开通服务的数据仅保留至 2026-06-30，逾期永久删除；同时老用户免费额度已于 2026-02-03 到期。较早的资料中「知识库免费」的说法已过时。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)


