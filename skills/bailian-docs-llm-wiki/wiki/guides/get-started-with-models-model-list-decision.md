# get started with models model list decision

百炼平台的决策模型（Decision Model）面向高频业务判断场景，可对文本、图片或业务状态并行完成分类、是非判断与评分，并返回概率分布与置信度。当前模型系列包含稳定版 `decision-model` 与预览版 `decision-model-preview`，典型用途为工单分流、内容审核、智能体路由与结果校验。本文汇总两个版本的能力差异、上下文与限流参数、计费与调用入口，便于选型。

## 支持的模型

| 模型名称 | 状态 | 输入模态 | 说明 |
| --- | --- | --- | --- |
| `decision-model` | 稳定版，推荐使用 | 文本、图片、业务状态 | 详见 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) |
| `decision-model-preview` | 预览版，2026 年 12 月 14 日下线 | 文本、业务状态 | 详见 [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) |

两个模型的推理服务供应商均为阿里云百炼。模型系列的入口页为 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md)。

> **注意**：[决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) 列表页当前仅收录 `decision-model`，未列出 `decision-model-preview`；预览版信息以其独立文档为准，且已进入下线周期，新项目请直接使用 `decision-model`。

> **注意**：稳定版描述支持「文本、图片或业务状态」，预览版仅支持「文本或业务状态」。若业务依赖图片输入，必须使用 `decision-model`。

## 关键参数

### 上下文限制

| 参数 | decision-model | decision-model-preview |
| --- | --- | --- |
| 最大输入长度 | 268,288 | 65,536 |
| 最大输出长度 | —（未标注） | 0 |
| 上下文长度 | 268,288 | 65,536 |

> **注意**：预览版的「最大输出长度」标注为 `0`，稳定版标注为 `—`。决策模型返回的是结构化判定结果（类别、概率分布、置信度）而非自由文本生成，因此该字段不应按通用生成模型的输出 Token 上限理解；实际输出结构以决策模型 API 文档为准。

### 限流

| 地域 | decision-model（RPM / TPM） | decision-model-preview（RPM / TPM） |
| --- | --- | --- |
| 华北2（北京） | 5,000 / 5,000,000 | 1,200 / 2,000,000 |
| 新加坡 | 5,000 / 5,000,000 | 1,200 / 2,000,000 |
| 美国（弗吉尼亚） | 5,000 / 5,000,000 | 不支持 |
| 德国（法兰克福） | 5,000 / 5,000,000 | 不支持 |
| 日本（东京） | 5,000 / 5,000,000 | 不支持 |
| 中国香港 | 5,000 / 5,000,000 | 不支持 |

RPM 为每分钟请求数，TPM 为每分钟 Token 数。高并发分流/审核链路建议按稳定版配额做容量规划。

### 价格（原价，不含活动优惠）

| 地域 | decision-model（输入） | decision-model-preview |
| --- | --- | --- |
| 华北2（北京） | 0.3 元 / 百万 Token | 限时免费 |
| 新加坡 | 0.306 元 / 百万 Token | 限时免费 |
| 美国（弗吉尼亚） | 0.3 元 / 百万 Token | — |
| 德国（法兰克福） | 0.3 元 / 百万 Token | — |
| 日本（东京） | 0.3 元 / 百万 Token | — |
| 中国香港 | 0.3 元 / 百万 Token | — |

文档仅列出输入计费项，未列出输出计费项。实时价格与限时优惠请在[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)确认。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key，确认目标地域已支持所选模型（预览版仅北京、新加坡）。
2. 按决策模型 API 的协议构造请求：传入待判定的文本/图片/业务状态，以及分类标签集、判定项或评分维度等任务定义。
3. 解析响应中的类别、概率分布与置信度，在业务侧设置阈值完成分流、拦截或路由。
4. 调用协议、完整请求/响应参数与代码示例参见决策模型 API 参考文档（`model-api-reference/decision-model/decision-model-api`），两版模型共用同一入口。

选型建议：

- 需要图片输入、长上下文（>65K）、海外多地域部署或更高配额 → `decision-model`。
- 仅做短期验证且部署在北京/新加坡 → 可用 `decision-model-preview`，但需预留迁移窗口。

## 限制和注意事项

- **预览版下线**：`decision-model-preview` 将于 2026 年 12 月 14 日下线，请在下线前完成向 `decision-model` 的迁移，并回归验证阈值与判定结果的一致性。
- **上下文差异**：从预览版迁移到稳定版时，输入上限由 65,536 提升至 268,288，但请求结构与模态支持存在差异，需按 API 文档核对字段。
- **地域覆盖**：稳定版覆盖 6 个地域，预览版仅 2 个；跨地域调用需使用对应地域的 Endpoint 与 API Key。
- **配额约束**：RPM 与 TPM 同时生效，批量审核场景需同时评估请求数与 Token 吞吐，必要时做客户端限速与重试退避。
- **计费口径**：价格表为原价，新加坡稳定版单价（0.306 元）略高于其他地域（0.3 元）；预览版「限时免费」为阶段性策略，不可作为长期成本假设。

## 来源文档

- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)
- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)


