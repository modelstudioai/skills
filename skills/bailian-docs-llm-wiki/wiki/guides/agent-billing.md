# agent billing

百炼 Agent 相关能力按服务独立计费，一次 Agent 调用的总费用通常是「运行时/规格费 + 模型调用费 + 组件（工具、MCP、知识库、记忆、解析、安全）费」之和。各服务的免费额度只抵扣其指定的计费项，不能跨项通用。本文汇总各服务的计费对象、单价、免费额度与用量核对方式，实际金额以控制台账单为准。

## 费用构成总览

| 服务 | 计费对象 | 详情 |
| --- | --- | --- |
| Managed Agents | 会话运行时、模型调用、工具及 MCP 调用、沙箱持久化 | [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) |
| Flow Agent | 模型调用；知识库、MCP 等组件按各自标准另计 | [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) |
| Harness Sandbox | 会话运行费、数据保留费 | [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) |
| RAG 知识库 | 规格费用（运行时长）+ 模型调用费用 | [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) |
| Memory 记忆库 | 写入次数、检索次数、存储条数×时长 | [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) |
| ParseX | 解析/抽取分项，图文按页、音视频按秒 | [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) |
| Security | 防御席位费 + 超额 Credits | [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) |

整体入口见 [Agent 计费](../../raw/application-user-guide/agent-billing.md)。

## 各服务计费明细

### Managed Agents

自 2026-08-17 09:00（UTC+8）起商业化计费，四项独立计费：

| 计费项 | 单价 | 规则 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 仅「运行中」状态计费，空闲不计费；不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按所调用模型公开按量标准 | 不含在运行时费中 |
| 工具及 MCP 调用费 | 按工具标准，如 `web_search` 0.03 元/次 | `web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 按快照实际存在时长计费，未开启不收费 |

- 免费额度：赠送 10 小时运行时，不限会话数，**仅抵扣运行时费**，自生效日起 30 天有效。
- 快照生命周期：再次运行会话时从上一快照恢复，旧快照不会立即释放；本次运行成功生成新快照后才释放旧快照，因此保留时长会叠加计费。
- 示例：2 个会话各运行 5 小时 + qwen-plus 100 万 Input / 20 万 Output Token = 5.0 + 6.4 = 11.4 元（未开启持久化、未含工具费）。

### Harness Sandbox

按秒计量，分运行与保留两部分：

| 计费项 | 规格 | 单价 |
| --- | --- | --- |
| 会话运行费 | 基础款 / 进阶款 / 旗舰款 | 0.156 / 0.312 / 0.624 元/小时 |
| 数据保留费 | 沙箱暂停、Snapshot | 0.0021 元/GiB·小时 |

运行中沙箱默认包含 15 GiB 系统盘，不另收费；暂停保存的内存与磁盘数据、独立创建的 Snapshot 按平台统计的实际占用量计费。

> **注意**：Managed Agents 的「沙箱持久化」按 **快照个数×小时**（0.003 元/个/小时）计费，Harness Sandbox 的数据保留费按 **GiB×小时**（0.0021 元/GiB·小时）计费，两者计量口径不同，不要混用估算。

### Flow Agent（智能体应用 / 工作流应用）

编排能力本身不收费，费用来自实际调用的模型与组件。

**智能体应用**
- 模型调用：按输入/输出 Token 计费。智能模式下 **AUTO 按统一刊例价计费，与实际路由到的模型无关**；直接选择性能/均衡/经济档时按所选档位价格计费。
- 知识库：按量付费；召回的文本切片会增加模型输入 Token，间接抬高模型费用。
- MCP：部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的部分由第三方收费。
- 上下文缓存：支持隐式缓存的模型自动生效、无法关闭；智能体应用暂不支持配置显式缓存。

**工作流应用**：按执行路径上实际执行的**计费节点**调用量求和，未进入执行路径的节点不产生费用。

| 节点 | 计费说明 |
| --- | --- |
| 图片解析 | 大模型文档解析暂不计费；Qwen VL 解析产生 Qwen-VL 系列调用费 |
| 文档/音频/视频解析 | 使用内置大模型解析，暂不计费 |
| 模型内置联网搜索 | 模型调用费 + 搜索策略费 |
| 知识库 | 按知识库按量付费标准 |

**不计费项**：文件上传操作、Prompt 自动优化、UI 设计器功能本身（AI 对话产生模型费；存储/数据库超配额按量计费；发布生产环境需团队版及以上套餐）。

> **注意**：工作流内置的文档/音视频解析「暂不计费」仅指该节点，与独立调用 ParseX 的按页/按秒计费是两套规则；高代码应用不属于 Flow Agent 形态，需按 Sandbox / 高代码应用的规则核对。

### RAG 知识库

自 2026-01-04 起计费。费用 = **规格费用 + 模型调用费用**。

| 规格 | 最高并发 | 存储 | 价格 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

- RCU 估算：`ceil(峰值 QPS ÷ 50)`；1 RCU ≈ 50 QPS。
- 变配按发生时间分段计费，操作本身不收费，同一知识库每自然日最多变配 1 次。
- 自购 ADB-PG 作为向量存储时，其费用另计。
- 计费从**成功创建知识库**开始，按小时出账；不再使用需删除才能停止计费（删除会永久清除数据）。

**模型调用费用**（独立于规格费）：

| 场景 | 涉及模型 | 计费口径 |
| --- | --- | --- |
| 入库向量化 | text-embedding-v4 / v3、qwen3-vl-embedding | 按新增内容 Token；删除文件不计费 |
| Metadata 抽取 | qwen3.8-flash | 输入 0.8 元/百万 Token、输出 2.7 元/百万 Token |
| Query 向量化 | 向量模型 | 按用户输入 Token |
| 知识库路由（可选） | qwen-plus | 按 Token |
| Rerank（可关闭） | qwen3-rerank / qwen3-vl-rerank | **按初步召回总切片的 Token**，非最终返回数量 |
| 问答生成 | 应用中选择的模型 | 按该模型 Token |

关键成本控制点：初步向量检索 TopK 与初步关键词检索 TopK 默认各 50，Rerank 费用 ≈ 初步召回总切片数 × 平均切片 Token × 单价；挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗按 N 倍增加。「命中测试」同样产生模型调用费用。

> **注意**：[知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) 中「模型费用 =（输入 Token / 1000）× 单价」的通用公式并不适用于所有场景——Metadata 抽取与问答生成模型均按输入 + 输出 Token 计费，估算时以模型广场对应模型的实际价目为准。

> **注意**：Metadata 抽取自 2026-12-12 10:00（北京时间）起由免费转为计费，晚于知识库整体商业化时间；此前已开启该功能的知识库在此之后上传文档会自动计费，无需二次确认，且已创建的知识库不支持开关该功能。

### Memory 记忆库

自 2026-08-20 10:00（北京时间）起商业化计费，按调用次数与存储时长计费，单价已含推理、向量化（Pro 检索含 Rerank）费用。

| 计费项 | 策略版本 | 单价 |
| --- | --- | --- |
| 写入 - 事实记忆 | Pro / Lite | ¥0.03 / ¥0.018 每次 |
| 写入 - 事实记忆多模态 | Pro | ¥0.1 每次 |
| 写入 - 画像记忆 | Pro / Lite | ¥0.03 / ¥0.025 每次 |
| 写入 - 技能记忆 | Pro | ¥0.3 每次 |
| 检索 | Pro / Lite | ¥0.001 / ¥0.00002 每次 |
| 存储 | — | ¥0.002/万条/小时（约 ¥1.44/万条/月），按小时出账 |

关键参数 `plan_version`：
- **Add** 的版本由事实记忆规则（project）的 `plan_version` 决定，不传默认 Pro；更新规则后仅影响新写入的记忆。
- **Search** 的版本由请求参数 `plan_version` 独立控制，与 project 无关，不传默认 Pro。
- Pro 开启 Rerank，Lite 关闭；高频、成本敏感场景可用 Lite 检索（单价相差 50 倍）。
- 检索结果注入 Prompt 会增加大模型 Token 消耗，该部分按模型标准另计。

### ParseX

Parse 与 Extract 分项计量：PDF/PPT/图片按实际页数（超长图片会切割）；Word、表格、Markdown、HTML 等文本容器按 `文本量 ÷ 2000` 折算页数；音视频按秒。

| 能力 | 在线单价 | 离线单价（`batch_job_url`） |
| --- | --- | --- |
| 图文解析 | ¥0.02/页 | ¥0.01/页 |
| 视频解析 | ¥0.002/秒 | ¥0.001/秒 |
| 音频解析 | ¥0.00035/秒 | ¥0.000175/秒 |
| 新图文文档抽取（含解析） | ¥0.06/页 | ¥0.03/页 |
| 复用 ParseX 解析结果抽取 | ¥0.04/页 | ¥0.02/页 |

- 新文档直接抽取的单价已含解析，不再叠加解析费；免费额度上也只抵扣抽取额度。
- 「已解析」仅指复用 ParseX 自身的解析结果，文件在其他工具中处理过不适用该价格。
- 离线批量任务按每个子任务独立计费。

### Security

默认防护（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 自动生效且免费。高级防护需完成服务授权后开通。

| 计费项 | 单价 |
| --- | --- |
| Agent 防御席位费 | 0.42 元/席位·小时（仅运行中且使用高级防护的 Agent 计费） |
| 超额 Credits | 0.0015 元/Credit |

- 每席位每日默认 300 Credits，按 Agent 独立隔离、不可共享，有效期 24 小时（自然日），不结转。
- Credit 消耗按被检测内容的 Token 量换算，内容越长消耗越多。
- 示例：3 个 Agent 运行 24 小时、消耗 10,000 Credits → 30.24 + (10,000 − 900) × 0.0015 = 43.89 元。

> **注意**：截至 2026 年 9 月高级防护仍处于**限时免费**阶段，上表为正式收费后的规则（平台至少提前一个月通知）。另外原文的服务关联角色表中角色名与说明存在错位（如 `AliyunServiceRoleForSasAI` 对应 CSPM 描述），实际授权范围以控制台开通确认页为准。

## 免费额度与抵扣顺序

| 服务 | 额度 | 抵扣范围 | 有效期 |
| --- | --- | --- | --- |
| Managed Agents | 10 小时运行时 | 仅会话运行时费 | 生效日起 30 天 |
| RAG 知识库 | 一次性 720 小时 | 仅标准版规格费，不含旗舰版与模型费 | 新用户开通起 30 天；老用户统一截至 2026-02-03 23:59 |
| Memory | Add 1,500 次 / Search 5,000 次 / 存储 10,000 条 | 对应计费项，按规格分发 | 调用类 3 个月；存储额度长期有效 |
| ParseX | 图文解析 3,000 页、抽取 3,000 页、视频 100 小时、音频 100 小时 | 首次开通一次性赠送，不按月/日重发 | 用尽自动按量收费 |
| 模型调用 | 新人免费额度 | 仅模型 Token 费用 | 见模型侧规则 |

- 知识库扣费顺序：**免费额度 > 资源包 > 按量付费**；多个知识库按数量并行扣减（4 个标准版同时运行，每小时扣 4 小时额度）。
- 知识库资源包购买后一年有效，多个同类资源包优先抵扣先到期者（到期时间相同则先购买者优先）；未使用部分可按阿里云退订规则申请退款。
- 额度耗尽或过期后自动转按量付费，不会中断服务，需自行做预算预警。

## 用量查询与成本核对

- **Managed Agents**：控制台「用量」页查看运行时长、交互轮数、Token 与工具调用明细；也可用 Usage API 获取同口径数据——`POST /usage/summary`（工作空间 / Agent / Session 汇总）、`POST /usage/trend`（按小时、UTC+8 自然日或自然月）。
- **ParseX**：单次任务的能力与处理量看「任务记录」，区间处理量看「用量」。
- **知识库**：知识库页右上角「查看账单」看剩余免费时长与有效期；Metadata 抽取用量在「费用用量 → 模型用量」或账单详情中按 qwen3.8-flash 核对。
- **Memory / 模型 / 整体账单**：通过费用与成本的账单详情按计费项拆分核对。
- **工作流应用**：按执行路径逐节点核对调用量。

## 限制与注意事项

1. **停止计费的方式不同**：Managed Agents 需终止会话（空闲状态不计运行时费，但快照仍计持久化费）；知识库需删除知识库；Harness Sandbox 需释放暂停数据与 Snapshot。
2. **删除知识库不可恢复**；2026-01-04 前创建但未开通服务的知识库数据保留至 2026-06-30，逾期未开通将被永久删除。
3. **分享链接产生的费用由应用创建者 UID 承担**，对外开放分享前需评估调用量。
4. **组件费用会放大模型费用**：知识库召回切片、记忆注入 Prompt 都会增加输入 Token；Rerank 按初步召回量而非最终返回量计费。
5. **智能模式 AUTO 按统一刊例价计费**，不能通过期望路由到低价模型来降本；对成本敏感时直接指定档位或模型。
6. **第三方 MCP 的 API 费用不由百炼收取**，需单独在第三方侧核对。
7. 文中价格均为目录价，实际应付金额以账单及适用优惠折扣为准；商业化时间点不同的服务（RAG 2026-01-04、Managed Agents 2026-08-17、Memory 2026-08-20、Metadata 抽取 2026-12-12）需按各自生效版本核对。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)


