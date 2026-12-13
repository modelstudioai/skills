# get started with models model list decision

百炼平台的决策模型（Decision Model）用于高频业务判断场景，可对文本、图片或业务状态并行完成分类、是非判断与评分，并返回概率分布与置信度。当前该系列包含稳定版 `decision-model` 与预览版 `decision-model-preview` 两个模型，典型用途包括工单分流、内容审核、智能体路由与结果校验。本文汇总两个版本的能力差异、上下文与限流参数、计费与调用入口，便于快速选型。

## 支持的模型

模型列表入口见 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md)，目前收录以下条目：

| 模型名称 | 状态 | 输入模态 | 说明 |
| --- | --- | --- | --- |
| `decision-model` | 稳定版，推荐使用 | 文本、图片、业务状态 | 支持并行分类、是非判断、评分，返回概率分布与置信度 |
| `decision-model-preview` | 预览版，将于 2026-12-14 下线 | 文本、业务状态 | 能力同上，但不支持图片输入 |

两个模型的推理服务供应商均为阿里云百炼。

> **注意**：`decision-model-preview` 已公告于 **2026 年 12 月 14 日下线**，新项目请直接使用 `decision-model`；已有集成应尽早迁移。此外，两版能力描述存在差异——[decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 明确支持图片输入，而 [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) 仅描述文本与业务状态，涉及图像审核的场景不要依赖预览版。

## 关键参数

### 上下文限制

| 参数 | `decision-model` | `decision-model-preview` |
| --- | --- | --- |
| 上下文长度 | 268,288 | 65,536 |
| 最大输入长度 | 268,288 | 65,536 |
| 最大输出长度 | —（未标注） | 0 |

> **注意**：稳定版的「最大输出长度」在原文中为空（—），预览版标注为 `0`。决策模型返回的是结构化判定结果而非自由文本生成，该字段不应按生成式模型的方式理解；实际输出结构以决策模型 API 文档为准。

### 限流（各地域一致）

| 参数 | `decision-model` | `decision-model-preview` |
| --- | --- | --- |
| RPM（每分钟请求数） | 5,000 | 1,200 |
| TPM（每分钟 tokens） | 5,000,000 | 2,000,000 |

稳定版限流覆盖华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港；预览版仅在华北2（北京）与新加坡提供。

### 计费

以下为调用原价，不含限时优惠，实际优惠请在[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

| 模型 | 地域 | 输入价格 |
| --- | --- | --- |
| `decision-model` | 华北2（北京）、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港 | 0.3 元 / 百万 Token |
| `decision-model` | 新加坡 | 0.306 元 / 百万 Token |
| `decision-model-preview` | 华北2（北京）、新加坡 | 限时免费 |

> **注意**：预览版「限时免费」与其下线公告需一并考虑，免费期不构成长期使用依据；成本估算请以稳定版单价为基准。原文未列出输出计费项。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key，确认目标地域已提供所选模型（预览版地域覆盖较少）。
2. 按业务判断类型组织输入：待判定文本 / 图片、候选类别或评分维度、以及可选的业务状态上下文。
3. 调用决策模型 API，解析返回的分类结果、是非判断、评分及其概率分布与置信度。
4. 在业务侧设置置信度阈值：高置信度直接自动流转（如工单分流、路由），低置信度转人工或走兜底策略。

调用协议、完整请求/响应参数与代码示例统一参见「决策模型 API」文档（`model-api-reference/decision-model/decision-model-api.md`），两个模型共用同一份 API 参考。

## 限制和注意事项

- **版本选择**：优先 `decision-model`；`decision-model-preview` 为过渡版本，存在明确下线时间。
- **上下文预算**：稳定版上下文约为预览版的 4 倍（268,288 vs 65,536），长文本审核或批量判定需注意预览版的截断风险。
- **地域可用性**：跨境部署时先确认地域支持，预览版不支持美国、德国、日本、中国香港等地域。
- **限流规划**：高并发场景按 RPM 5,000 / TPM 5,000,000（稳定版）设计客户端限速与重试退避，避免触发限流。
- **输出语义**：决策模型面向结构化判定，不要按通用对话模型的方式期待长文本输出；置信度应作为业务阈值决策依据而非绝对正确性保证。
- **价格时效**：文中价格与限流为文档快照值，上线前请以控制台与最新官方文档核对。

## 来源文档

- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)
- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)


