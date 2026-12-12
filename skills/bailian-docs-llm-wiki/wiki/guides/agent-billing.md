# agent billing

百炼 Agent 相关能力按服务独立计费，一次 Agent 调用的总费用是运行时、模型 Token、工具/MCP、知识库、记忆、解析、安全防护等各计费项之和。各服务的免费额度只抵扣其指定的计费项，不跨服务、不跨计费项通用。本文汇总各服务的计费对象、单价、关键计费参数与用量核对方式，实际应付金额以控制台账单为准。

## 费用构成总览

参见 [Agent 计费](../../raw/application-user-guide/agent-billing.md)。

| 服务 | 计费对象 | 计量方式 |
| --- | --- | --- |
| Managed Agents | 会话运行时、模型调用、工具及 MCP 调用、沙箱持久化 | 小时 / Token / 次 / 快照·小时 |
| Flow Agent | 编排本身不收费；模型调用 + 所调用组件 | Token / 节点调用量 |
| Harness Sandbox | 会话运行费、数据保留费 | 秒级计量，小时单价 / GiB·小时 |
| RAG 知识库 | 规格费用（运行时长）+ 模型调用 | 知识库·小时 或 RCU·小时 / Token |
| Memory 记忆库 | 写入（Add）、检索（Search）、存储 | 次 / 万条·小时 |
| ParseX | 解析（Parse）与抽取（Extract）分项 | 页 / 秒 |
| Security | 默认防护免费；高级防护席位费 + 超额 Credits | 席位·小时 / Credit |

> **注意**：总览文档 [Agent 计费](../../raw/application-user-guide/agent-billing.md) 中 Managed Agents 的计费对象仅列出「会话运行时、模型调用、工具及 MCP 调用」，遗漏了 [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) 中明确的第四项「沙箱持久化（0.003 元/个/小时）」。以明细文档为准。

## 各服务计费明细

### Managed Agents

自 2026-08-17 09:00（UTC+8）起商业化计费，四项独立计费（详见 [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)）：

| 计费项 | 单价 | 规则 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 按运行中会话时长，不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按模型公开按量标准 | Token 消耗，不含在运行时费中 |
| 工具及 MCP 调用费 | 按工具标准 | `web_search` 0.03 元/次；`web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 按快照实际存在时长；未开启不收费 |

- 免费额度：10 小时运行时，不限会话数，自生效日起 30 天有效；**仅抵扣运行时费**。
- 快照生命周期：再次运行会话时从上一快照恢复，旧快照不会立即释放，本次运行成功生成新快照后才释放旧快照，两段保留时长都计费。
- 示例：2 个会话各运行 5 小时 + qwen-plus 100 万 Input / 20 万 Output Token = 5.0 + 6.4 = 11.4 元（未开启持久化、未计工具费）。

> **注意**：文档一处表述为「按创建并启用（运行中）的会话运行时长计费」，另一处补充「空闲状态不收取」。计费触发条件以会话状态为准，长时间挂起的会话请及时终止，并在用量页核对实际计费时长。

### Flow Agent

编排能力不单独收费，费用来自实际调用的模型与组件（详见 [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)）。

- **智能体应用**：模型 Token + 知识库 + MCP。智能模式下 AUTO 按统一刊例价计费，与实际路由到的模型无关；直接选择性能/均衡/经济档按所选档位计费。部分官方 MCP（文生图、文生视频、语音合成等）按模型调用计费；涉及第三方 API 的部分由第三方收费。
- **工作流应用**：按执行路径上**计费节点**的调用量求和，未进入执行路径的节点不产生费用。
- **不计费项**：文件上传操作、Prompt 自动优化、UI 设计器功能本身（AI 对话仍产生模型费用；存储/数据库超配额按量计费；发布生产需团队版及以上套餐）。
- **免费额度**：模型调用可用新人免费额度抵扣，知识库、ParseX 等按各自规则。

> **注意**：Flow Agent 文档中「文档解析、音频解析、视频解析使用内置大模型解析暂不计费」「图片解析选择大模型文档解析暂不计费」仅适用于工作流内置解析节点；直接调用 ParseX 服务按页/秒正常计费（见下文），两者不要混用。「暂不计费」为阶段性策略，可能随商业化调整。

### Harness Sandbox

按秒计量，分运行与保留两部分（详见 [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)）：

| 计费项 | 规格 | 单价 |
| --- | --- | --- |
| 会话运行费 | 基础款 / 进阶款 / 旗舰款 | 0.156 / 0.312 / 0.624 元/小时 |
| 数据保留费 | 暂停数据、独立 Snapshot | 0.0021 元/GiB·小时 |

- 每个运行中沙箱默认含 15 GiB 系统盘，不另收费；暂停保存的内存/磁盘数据与 Snapshot 按平台统计的实际占用量计费。
- 示例：进阶款运行 40+20 分钟、暂停 2 小时占 8 GiB、Snapshot 6 GiB 保留 3 小时 = 0.3120 + 0.0336 + 0.0378 = 0.3834 元（目录价）。

> **注意**：Harness Sandbox 的数据保留费按 **GiB·小时**（0.0021）计量，Managed Agents 的沙箱持久化按 **快照个数·小时**（0.003）计量，二者是不同服务的不同计费口径，不可互相换算。

### RAG 知识库

自 2026-01-04 起计费，总费用 = 规格费用 + 模型调用费用（详见 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)）。

**规格费用**

| 规格 | 最高检索并发 | 平台存储 | 价格 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定，不可调） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

- 所需 RCU = 向上取整（检索峰值 QPS ÷ 50）；使用自购 ADB-PG 作向量存储需额外付费。
- 扣费顺序：**免费额度 > 资源包 > 按量付费**，按小时出账；删除知识库才停止计费。
- 免费额度：一次性 720 小时，**仅抵扣标准版规格费用**，多知识库按数量倍扣（4 个并行 = 每小时扣 4 小时）。老用户有效期统一截至 2026-02-03 23:59，新用户自开通起 30 天。
- 资源包：标准版按「个×小时」、旗舰版按「RCU×小时」抵扣，购买后一年内有效，多个同类资源包优先抵扣先到期者。

**模型调用费用**（独立于规格费用）

| 环节 | 模型 | 计费要点 |
| --- | --- | --- |
| 入库向量化 | text-embedding-v4 / qwen3-vl-embedding | 按新增内容 Token；删除文件不计费 |
| Metadata 抽取 | qwen3.8-flash | 输入 0.8 元/百万 Token、输出 2.7 元/百万 Token；仅上传文档时产生 |
| Query 向量化 | 向量模型 | 按用户输入 Token |
| 知识库路由（可选） | qwen-plus | 按 Token |
| Rerank（可关闭） | qwen3-rerank / qwen3-vl-rerank | **按初步召回总切片的 Token**，非最终返回数量 |
| 问答生成 | 应用中所选模型 | 按该模型 Token |

- 挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗按 **×N** 计算。
- 命中测试同样产生向量/排序模型调用费用。

> **注意**：文档「模型调用费用」小节称费用「根据实际使用的**输入 Token 量**计算」，并给出公式 `模型费用 = 输入 Token / 1000 × 单价`；但同文 Metadata 抽取（qwen3.8-flash 输出 2.7 元/百万 Token）与问答生成模型均按输入+输出计费。该公式仅适用于向量/排序类模型，生成类模型需按各自输入输出价目核算。

> **注意**：Metadata 抽取自 2026-12-12 10:00（UTC+8）起由免费转为计费，此前「抽取免费」的描述已过时；已开启该功能的存量知识库在生效后继续上传文档将自动计费，无需二次确认。

### Memory 记忆库

自 2026-08-20 10:00（UTC+8）起商业化计费（详见 [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)）。

| 计费项 | Pro | Lite |
| --- | --- | --- |
| 写入 - 事实记忆 | 0.03 元/次 | 0.018 元/次 |
| 写入 - 事实记忆多模态 | 0.1 元/次 | 仅 Pro |
| 写入 - 画像记忆 | 0.03 元/次 | 0.025 元/次 |
| 写入 - 技能记忆 | 0.3 元/次 | 仅 Pro |
| 检索 | 0.001 元/次 | 0.00002 元/次 |
| 存储 | 0.002 元/万条/小时（约 1.44 元/万条/月） | 同 |

- 写入单价已含推理与向量化；检索 Pro 含向量化 + Rerank，Lite 仅含向量化。
- 免费额度：Add 6 个规格 × 250 次 = 1,500 次；Search 2 个规格 × 2,500 次 = 5,000 次（均 3 个月内有效）；存储 10,000 条长期有效。
- 检索结果注入 Prompt 会增加大模型 Token 消耗，该部分按模型标准另计。

### ParseX

Parse 与 Extract 分项计量（详见 [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)）。图文按页（超长图片会切割），文本容器按「文本量/2000」折算页数，音视频按秒。

| 能力 | 在线单价 | 离线单价 |
| --- | --- | --- |
| 图文解析 | 0.02 元/页 | 0.01 元/页 |
| 视频解析 | 0.002 元/秒 | 0.001 元/秒 |
| 音频解析 | 0.00035 元/秒 | 0.000175 元/秒 |
| 新图文文档抽取（含解析） | 0.06 元/页 | 0.03 元/页 |
| 复用解析结果抽取 | 0.04 元/页 | 0.02 元/页 |

- 一次性免费额度（首次开通发放，不按月/日重置）：图文解析 3,000 页、字段抽取 3,000 页、视频 100 小时、音频 100 小时。
- 新文档直接抽取的单价已含解析，不再叠加解析费；只抵扣抽取额度，不占用解析额度。
- 「已解析」优惠价仅适用于本次抽取实际复用 ParseX 解析结果的场景，在其他工具中处理过不算。

### Security

默认防护（Agent 身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 自动生效且免费。高级防护需完成服务授权后开通（详见 [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)）。

| 计费项 | 单价 | 说明 |
| --- | --- | --- |
| Agent 防御席位费 | 0.42 元/席位·小时 | 仅运行中且使用高级防护的 Agent 计费 |
| 超额 Credits | 0.0015 元/Credit | 超出每日默认额度部分 |

- 每席位每日默认 300 Credits，按 Agent 独立隔离、不共享，按自然日 24 小时到期不结转；消耗量与被检测内容 Token 量相关。
- 示例：3 席位运行 24 小时、消耗 10,000 Credits = 30.24 + (10,000−900)×0.0015 = 43.89 元。

> **注意**：截至 2026 年 9 月高级防护仍处于**限时免费**阶段，上述价格为正式计费后的规则（平台承诺至少提前一个月通知），当前不产生实际扣费；而 Managed Agents、Memory 已分别于 2026-08-17、2026-08-20 商业化。做成本预估时需区分生效状态。

> **注意**：该文档「服务授权」表中角色名称与说明存在错位（如 `AliyunServiceRoleForSasCspm` 被描述为多账号管理 sas-rd、`AliyunServiceRoleForEiam` 被描述为云安全中心 sas），且「开通时默认开通 6 项安全策略」与「高级防护包含 7 项安全策略」表述不一致（内容安全策略需开通后手动开启）。授权前请以控制台开通弹窗中的实际角色与策略列表为准。

## 关键参数与计费控制点

| 参数 / 开关 | 所属服务 | 对费用的影响 |
| --- | --- | --- |
| `plan_version`（Pro / Lite） | Memory | Add 由事实记忆规则（project）的 `plan_version` 决定；Search 由请求参数独立控制，与 project 无关；均默认 Pro。更新规则后仅影响新写入记忆 |
| 初步向量检索 TopK / 初步关键词检索 TopK（默认各 50） | RAG | 决定送入 Rerank 的切片总量，是检索费用主要来源；「最终召回数量」不影响 Rerank 费用 |
| Rerank 开关 | RAG | 可关闭以消除排序模型费用（检索精度下降） |
| 知识库规格与 RCU | RAG | 标准版 1 QPS 固定；旗舰版按 RCU 线性计费，变配按发生时间分段计费 |
| Metadata 抽取（取值方法=大模型） | RAG | 仅创建知识库时可设置，已创建的不支持开启/关闭；开启后每次上传文档产生 qwen3.8-flash 费用 |
| 智能模式 AUTO / 性能 / 均衡 / 经济档 | Flow Agent | AUTO 按统一刊例价，与实际路由模型无关；直选档位按档位价 |
| 隐式 / 显式上下文缓存 | Flow Agent | 隐式缓存自动生效、无法关闭；智能体应用暂不支持配置显式缓存 |
| 沙箱持久化开关 | Managed Agents | 开启后按快照存在时长计费，未开启不收费 |
| 沙箱规格（基础/进阶/旗舰） | Harness Sandbox | 运行单价 2 倍递增；暂停与 Snapshot 均产生数据保留费 |
| `batch_job_url` | ParseX | 走离线业务单价（约为在线一半），每个子任务独立计费 |
| 高级防护开通与策略启用 | Security | 决定席位费是否产生及 Credit 消耗量 |

## 使用方式：用量查询与成本核对

- **Managed Agents**：控制台「用量」页查看运行时长、交互轮数、Token、模型与工具调用明细；或调用 Usage API —— `POST /usage/summary` 获取工作空间/Agent/Session 汇总，`POST /usage/trend` 按小时、UTC+8 自然日或自然月查看趋势。快照累计保留时长在会话详情页「用量」标签页查看。
- **RAG**：知识库页右上角「查看账单」查看剩余免费时长与有效期；资源包余量在费用中心「资源包」页查看并设置预算预警；Metadata 抽取用量在「费用用量 → 模型用量」或账单详情中按 qwen3.8-flash 核对。
- **ParseX**：单次任务的能力与处理量看「任务记录」，区间处理量看「用量」。
- **Flow Agent / 通用**：通过「账单与成本管理」核对；工作流应用按执行路径逐节点核对调用量。

## 限制与注意事项

- **免费额度不通用**：各服务额度只抵扣其指定计费项。Managed Agents 的 10 小时不抵扣模型/工具/持久化；知识库 720 小时只抵扣标准版规格费，不抵扣旗舰版与模型调用。
- **停止计费的方式**：会话需终止、知识库需删除、快照需释放。删除知识库会**永久清除数据且不可恢复**。
- **存量数据期限**：2026-01-04 前创建但未开通知识库服务的数据保留至 2026-06-30，逾期未开通将被永久删除。
- **变配限制**：同一知识库 1 个自然日内最多变配 1 次，变配操作本身不收费。
- **多组件放大效应**：挂载 N 个知识库使检索侧 Token ×N；知识库召回切片、记忆注入 Prompt 都会推高模型输入 Token。
- **归属与形态**：通过分享链接产生的费用由应用创建者 UID 承担；高代码应用不属于 Flow Agent 的两种应用形态，按 Sandbox / 高代码应用对应规则核对。
- **价格口径**：本文单价均为目录价/刊例价，实际应付金额以费用与成本账单及适用优惠折扣为准；标注「暂不计费」「限时免费」的项目为阶段性策略，需关注后续通知。

## 来源文档

- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)


