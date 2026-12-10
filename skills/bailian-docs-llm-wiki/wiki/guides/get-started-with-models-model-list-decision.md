# get started with models model list decision

决策模型（decision-model）是百炼提供的结构化判断类模型，可对文本、图片或业务状态并行完成分类、是非判断与评分，并返回概率分布与置信度。它面向工单分流、内容审核、智能体路由、结果校验等高频、低延迟的业务判断场景，而非通用对话生成。本文汇总当前可用的模型版本、上下文与限流参数、计费与地域差异，以及选型建议。

## 支持的模型

模型列表入口见 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md)，当前正式收录的版本为 `decision-model`。

| 模型名称 | 状态 | 输入模态 | 说明 |
| --- | --- | --- | --- |
| `decision-model` | 稳定版，推荐使用 | 文本、图片、业务状态 | 详见 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) |
| `decision-model-preview` | 预览版，2026 年 12 月 14 日下线 | 文本、业务状态（不含图片） | 详见 [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) |

两个版本的推理服务供应商均为阿里云百炼，输出能力一致：并行返回分类结果、布尔判断、评分，以及对应的概率分布和置信度。

> **注意**：[决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) 列表页目前仅列出 `decision-model`，但 `decision-model-preview` 的文档与调用入口仍然存在。新项目请直接使用 `decision-model`；已接入 preview 的业务需在下线日期前完成迁移。

## 关键参数

### 上下文限制

| 参数 | `decision-model` | `decision-model-preview` |
| --- | --- | --- |
| 上下文长度 | 268,288 | 65,536 |
| 最大输入长度 | 268,288 | 65,536 |
| 最大输出长度 | —（文档未给出） | 0 |

> **注意**：preview 版文档中「最大输出长度」标为 `0`，稳定版标为 `—`，两者均非可直接用于截断计算的数值。决策模型的输出为结构化判断结果，实际输出上限请以「决策模型 API」参考文档为准，不要按通用文本模型的 `max_tokens` 语义理解。

### 限流（RPM / TPM）

| 模型 | RPM | TPM |
| --- | --- | --- |
| `decision-model` | 5,000 | 5,000,000 |
| `decision-model-preview` | 1,200 | 2,000,000 |

稳定版在全部开服地域的限流值一致；preview 版仅在北京与新加坡提供。高并发分流场景建议直接使用稳定版，避免 preview 的 1,200 RPM 成为瓶颈。

### 地域与计费

`decision-model` 按输入 Token 计费（下表为原价，不含限时优惠）：

| 地域 | 输入价格（元/百万 Token） |
| --- | --- |
| 华北2（北京） | 0.3 |
| 新加坡 | 0.306 |
| 美国（弗吉尼亚） | 0.3 |
| 德国（法兰克福） | 0.3 |
| 日本（东京） | 0.3 |
| 中国香港 | 0.3 |

`decision-model-preview` 在华北2（北京）与新加坡为**限时免费**。

> **注意**：preview 的「限时免费」是临时策略，且该版本已明确下线时间；不要基于免费额度做长期成本测算。稳定版新加坡单价（0.306）略高于其他地域（0.3），跨地域部署时需计入差异。实际活动优惠请以[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)为准。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key，确认目标地域已开服（稳定版覆盖北京、新加坡、弗吉尼亚、法兰克福、东京、中国香港）。
2. 在请求中指定 `model` 为 `decision-model`，按「决策模型 API」定义传入待判断的文本/图片/业务状态，以及分类标签集、判断项与评分维度。
3. 解析响应中的判断结果、概率分布与置信度，在业务侧设定置信度阈值：高于阈值直接执行分流/放行，低于阈值转人工或回退到大模型复核。
4. 批量场景下利用并行判断能力，在一次请求中提交多个判断任务，减少往返次数。

调用协议、完整请求/响应字段与代码示例统一参见「决策模型 API」参考文档（`model-api-reference/decision-model/decision-model-api`），[decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 与 [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) 共用同一份 API 说明。

## 限制和注意事项

- **模态差异**：只有 `decision-model` 支持图片输入；preview 版仅支持文本与业务状态。涉及图片审核的链路不能降级到 preview。
- **上下文差异**：稳定版 268,288 vs preview 65,536，长工单、长对话历史的判断请求在 preview 上会被截断或报错，迁移前需重新评估输入长度。
- **生命周期**：`decision-model-preview` 于 2026 年 12 月 14 日下线，请提前替换模型名并回归验证判断结果的一致性（标签边界与置信度分布可能变化）。
- **限流是账号级共享**：RPM/TPM 按地域生效，多业务共用同一账号时需自行做请求排队与退避重试。
- **计费只计输入**：稳定版价目表仅列出输入计费项，成本估算应以输入 Token 量为主，并结合控制台账单核对。
- **定位边界**：该模型输出的是结构化判断结论，不适合替代通用生成模型做长文本创作或多轮对话。

## 来源文档

- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)
- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)
- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)


