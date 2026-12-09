# agent billing

百炼 Agent 的费用由运行时、模型调用和各类组件（知识库、记忆库、解析、沙箱、安全防护）叠加而成，各服务独立计费、独立赠送免费额度。本页汇总各服务的计费项、单价与关键参数，便于在选型和上线前估算成本；实际金额一律以控制台账单为准。

## 费用构成总览

| 服务 | 计费对象 | 是否含运行时费 |
| --- | --- | --- |
| Managed Agents | 会话运行时 + 模型调用 + 工具/MCP + 沙箱持久化 | 是 |
| Flow Agent | 仅模型调用及所调用的组件（编排本身不收费） | 否 |
| Harness Sandbox | 会话运行费 + 数据保留费 | 是 |
| RAG（知识库） | 规格费用（运行时长）+ 模型调用费用 | 是 |
| Memory（记忆库） | 写入/检索按次 + 存储按时长 | 存储按时长 |
| ParseX | 解析与抽取分项计量 | 否 |
| Security | 防御席位费 + 超额 Credits | 是（高级防护） |

服务清单与入口见 [Agent 计费](../../raw/application-user-guide/agent-billing.md)。组合多个组件时，需分别核对各自的调用量与规格费用，免费额度只抵扣其指定的计费项。

## 各服务计费明细

### Managed Agents

自 2026-08-17 09:00（UTC+8）起商业化计费，四项独立计费：

| 计费项 | 单价 | 说明 |
| --- | --- | --- |
| 会话运行时费 | 0.5 元/小时 | 仅"运行中"状态计费，空闲不计费；不足 1 小时按实际时长精确计算 |
| 模型调用费 | 按模型公开按量标准 | 不含在运行时费内 |
| 工具及 MCP 调用费 | 按工具标准 | 如 `web_search` 0.03 元/次，`web_fetch` 限时免费 |
| 沙箱持久化 | 0.003 元/个/小时 | 按快照实际存在时长计费，未开启不收费 |

免费额度：10 小时运行时，不限会话数，**仅抵扣运行时费**，自生效日起 30 天有效。

快照生命周期需注意：再次运行会话时从上一快照恢复，旧快照不会立即释放，直到本次运行成功生成新快照后才释放，因此存在新旧快照重叠计费的时段。详见 [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md)。

用量查询：控制台"用量"页，或 Usage API —— `POST /usage/summary`（工作空间/Agent/Session 汇总）、`POST /usage/trend`（按小时、UTC+8 自然日或自然月）。

### Flow Agent

编排能力本身不收费，费用来自实际调用的模型和组件：

- **智能体应用**：模型 Token 费 + 知识库 + MCP。选用智能模式时 AUTO 按统一刊例价计费，与实际路由到的模型无关；直接选性能/均衡/经济档按所选档位计费。支持隐式上下文缓存（自动生效、无法关闭），暂不支持配置显式缓存。
- **工作流应用**：按执行路径上各**计费节点**的调用量求和，未进入执行路径的节点不产生费用。文档/音频/视频解析节点使用内置大模型解析暂不计费；图片解析选择 Qwen-VL 会产生模型调用费；模型内置联网搜索同时产生模型费和搜索策略费。
- **不计费项**：文件上传操作、Prompt 自动优化、UI 设计器功能本身（AI 对话仍产生模型费）。
- 通过分享链接产生的费用由**应用创建者 UID** 承担。

高代码应用不属于 Flow Agent 形态，按 Sandbox 等服务规则核对。详见 [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md)。

### Harness Sandbox

按秒计量，分基础款 0.156、进阶款 0.312、旗舰款 0.624 元/小时的会话运行费，以及 0.0021 元/GiB·小时的数据保留费（沙箱暂停数据、独立 Snapshot）。每个运行中的沙箱默认含 15 GiB 系统盘，不另行收费。

示例：进阶款运行 60 分钟 + 暂停 2 小时（8 GiB）+ Snapshot 6 GiB 保留 3 小时 = 0.3120 + 0.0336 + 0.0378 = **0.3834 元**。详见 [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md)。

> **注意**：Managed Agents 的沙箱持久化按"个/小时"（0.003 元）计价，Harness Sandbox 的数据保留按"GiB·小时"（0.0021 元）计价，两者口径不同，不可互相套用估算。

### RAG 知识库

自 2026-01-04 起计费，费用 = **规格费用 + 模型调用费用**。

| 规格 | 最高并发 | 平台存储 | 单价 |
| --- | --- | --- | --- |
| 标准版 | 1 QPS（固定） | ≤ 100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤ 9,999 GB | 0.2 元/RCU/小时 |

- RCU 估算：`ceil(峰值 QPS ÷ 50)`。变配按发生时间分段计费，同一知识库每自然日最多变配 1 次。
- 扣费顺序：**免费额度 > 资源包 > 按量付费**，按小时出账。删除知识库才停止规格计费（数据永久清除，不可恢复）。
- 免费额度：一次性 720 小时，**仅抵扣标准版规格费用**，多个知识库按数量倍数扣减。
- 模型费用独立计算：向量模型（text-embedding-v4 / qwen3-vl-embedding）、排序模型（qwen3-rerank / qwen3-vl-rerank）、路由模型（qwen-plus）、问答模型。**挂载 N 个知识库时，Query 向量化与 Rerank 的 Token 消耗按 N 倍增加。**
- 成本关键点：Rerank 费用取决于**初步召回总切片数**（初步向量 TopK + 初步关键词 TopK，默认各 50），而非最终召回数量。降本手段为关闭重排或下调两个 TopK（取值 10–100）。命中测试同样产生模型调用费。
- 节省计划（AI 通用型 / 向量及排序模型）只抵扣模型调用费，不抵扣规格费用。

完整规则与资源包价目见 [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md)。

> **注意**：免费额度有效期按用户类型区分——老用户（2026-01-04 前已开通）统一截至 2026-02-03 23:59；新用户自开通起 30 天。此外，2026-01-04 前创建但未开通服务的知识库数据仅保留至 2026-06-30，逾期永久删除。

### Memory 记忆库

2026-08-20 10:00（北京时间）起商业化计费，按调用次数与存储时长计费，单价已含推理/向量化/Rerank 费用。

| 计费项 | Pro | Lite |
| --- | --- | --- |
| 事实记忆写入 | ¥0.03/次 | ¥0.018/次 |
| 事实记忆多模态写入 | ¥0.1/次 | — |
| 画像记忆写入 | ¥0.03/次 | ¥0.025/次 |
| 技能记忆写入 | ¥0.3/次 | — |
| 记忆检索 | ¥0.001/次 | ¥0.00002/次 |

存储：¥0.002/万条/小时（约 ¥1.44/万条/月），按小时出账。

关键参数 `plan_version`：
- Add 的版本由事实记忆规则（project）的 `plan_version` 决定，不传默认 Pro；更新后仅影响新写入的记忆。
- Search 的版本由请求参数 `plan_version` **独立控制**，与 project 版本无关，不传默认 Pro。
- Pro 开启 Rerank，Lite 关闭；高频、成本敏感场景可用 Lite 检索。

免费额度：写入 6 规格 × 250 次 = 1,500 次，检索 2 规格 × 2,500 次 = 5,000 次（均 3 个月有效）；存储 10,000 条长期有效。另需注意检索结果注入 Prompt 会增加下游大模型的 Token 消耗。详见 [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md)。

### ParseX

Parse 与 Extract 分项计量：图文按页（文本容器按文本量/2000 折算页数，超长图片切割），音视频按秒。离线业务通过 `batch_job_url` 提交，每个子任务独立计费，单价约为在线的一半。

| 能力 | 在线 | 离线 |
| --- | --- | --- |
| 图文解析 | ¥0.02/页 | ¥0.01/页 |
| 视频解析 | ¥0.002/秒 | ¥0.001/秒 |
| 音频解析 | ¥0.00035/秒 | ¥0.000175/秒 |
| 新文档直接抽取 | ¥0.06/页 | ¥0.03/页 |
| 复用解析结果抽取 | ¥0.04/页 | ¥0.02/页 |

新文档直接抽取的单价**已包含解析**，不再叠加一次解析费；"已解析"仅指复用 ParseX 自身的解析结果。首次开通一次性赠送图文解析 3,000 页、字段抽取 3,000 页、视频 100 小时、音频 100 小时，不按日/月重发。详见 [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md)。

### Security 安全防护

- **默认防护**（身份签发、内容安全、供应链静态扫描、凭证隔离、Session 生命周期治理）随 Agent 自动生效，免费。
- **高级防护**需完成服务授权后开通，正式计费后为后付费：席位费 0.42 元/席位·小时（仅运行中且启用高级防护的 Agent 计费）+ 超额 Credits 0.0015 元/Credit。每席位每日默认 300 Credits，按自然日 24 小时有效、不结转、Agent 间不共享，消耗量与被检测内容的 Token 数相关。

示例：3 席位运行 24 小时、消耗 10,000 Credits → 30.24 + (10,000−900)×0.0015 = **43.89 元**。开通流程与角色授权见 [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md)。

> **注意**：截至 2026 年 9 月高级防护仍处于**限时免费**阶段，上述价格为正式收费后的规则，平台承诺至少提前一个月通知。另，该文档中服务关联角色的名称与说明存在错位（如 `AliyunServiceRoleForSasCspm` 被描述为"多账号管理 sas-rd"、`AliyunServiceRoleForEiam` 被描述为"云安全中心 sas"），以控制台授权页面实际展示为准。

## 成本控制要点

1. **及时终止闲置资源**：Managed Agents 会话仅在运行中计费，知识库需删除才停止规格计费，沙箱暂停期间仍产生数据保留费。
2. **免费额度不可跨项抵扣**：Managed Agents 的 10 小时只抵运行时费；知识库 720 小时只抵标准版规格费；ParseX 抽取额度不占用解析额度。
3. **控制放大系数**：多知识库检索按数量倍增 Token；Rerank 按初步召回总量计费；记忆注入 Prompt 会推高模型输入 Token。
4. **选择合适的档位**：Flow Agent 智能模式档位、Sandbox 款式、Memory Pro/Lite、ParseX 在线/离线，均直接影响单价。
5. **预付与折扣**：知识库资源包（一年内有效，过期作废）、模型节省计划（不抵规格费用）可用于长期稳定负载。
6. **对账入口**：控制台"用量"页 / Usage API 核对调用量，费用与成本账单核对金额；工作流可按执行路径逐节点核对。

## 来源文档

- [计费说明](../../raw/application-user-guide/agent-billing/managed-agents-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/flow-agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-billing)
- [计费说明](../../raw/application-user-guide/agent-billing/sandbox-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-billing)
- [知识库计费说明](../../raw/application-user-guide/agent-billing/billing-for-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base)
- [计量与计费](../../raw/application-user-guide/agent-billing/pricing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/pricing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-a923eaad372554c6.md) · [官网](https://help.aliyun.com/zh/model-studio/security/billing)
- [计费说明](../../raw/application-user-guide/agent-billing/billing-f23f20af1adb6c6b.md) · [官网](https://help.aliyun.com/zh/model-studio/memory/billing)
- [Agent 计费](../../raw/application-user-guide/agent-billing.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-billing)


