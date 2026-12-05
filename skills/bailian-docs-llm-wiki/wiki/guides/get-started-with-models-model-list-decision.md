# get started with models model list decision

百炼平台的决策模型（Decision Model）面向高频业务判断场景，可对文本、图片或业务状态并行完成分类、是非判断与评分，并返回概率分布和置信度。典型用途包括工单分流、内容审核、智能体路由与结果校验。当前提供稳定版 `decision-model` 与预览版 `decision-model-preview` 两个模型 ID，新项目应直接使用稳定版。

## 支持的模型

根据 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) 的模型列表，正式收录的仅有 `decision-model`：

| 模型 ID | 定位 | 输入模态 | 状态 |
| --- | --- | --- | --- |
| `decision-model` | 稳定版，推荐生产使用 | 文本、图片、业务状态 | 在售 |
| `decision-model-preview` | 预览版 | 文本、业务状态 | 2026 年 12 月 14 日下线 |

> **注意**：[decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) 已公告于 **2026 年 12 月 14 日下线**，且未出现在决策模型的正式列表中。存量调用请尽早迁移到 `decision-model`；预览版不支持图片输入，迁移时若涉及多模态请求需同步调整入参结构。

两个模型的推理服务供应商均为阿里云百炼。

## 关键参数

### 上下文限制

| 参数 | `decision-model` | `decision-model-preview` |
| --- | --- | --- |
| 最大输入长度 | 268,288 | 65,536 |
| 上下文长度 | 268,288 | 65,536 |
| 最大输出长度 | —（文档未给出） | 0 |

> **注意**：预览版文档中「最大输出长度」标注为 `0`，稳定版标注为 `—`。决策模型返回的是结构化判定结果（类别、布尔值、分数及置信度），而非自由文本生成，因此该字段不适用常规的输出 Token 计量方式。实际可返回的结果规模请以决策模型 API 文档为准，不要按生成式模型的 `max_tokens` 语义理解。

### 限流

| 模型 | RPM（每分钟请求数） | TPM（每分钟 tokens） |
| --- | --- | --- |
| `decision-model` | 5,000 | 5,000,000 |
| `decision-model-preview` | 1,200 | 2,000,000 |

稳定版的配额约为预览版的 4 倍（RPM）与 2.5 倍（TPM），高并发分流类业务应优先选择稳定版。

### 价格与地域

`decision-model` 按输入 Token 计费，覆盖 6 个地域：

| 地域 | 输入价格（元 / 百万 Token） |
| --- | --- |
| 华北 2（北京） | 0.3 |
| 新加坡 | 0.306 |
| 美国（弗吉尼亚） | 0.3 |
| 德国（法兰克福） | 0.3 |
| 日本（东京） | 0.3 |
| 中国香港 | 0.3 |

`decision-model-preview` 仅在华北 2（北京）与新加坡提供，且为**限时免费**。

> **注意**：预览版的「限时免费」是活动价而非长期定价，不能作为成本测算依据；下线后免费策略随之失效。上表为调用原价，不含限时优惠，实际活动价请在[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)确认。

## 使用方式

1. 在百炼控制台开通模型服务并获取 API Key。
2. 选择接入地域：跨境业务可选新加坡、弗吉尼亚、法兰克福、东京或中国香港；仅使用预览版时只能选北京或新加坡。
3. 在请求中将 `model` 指定为 `decision-model`，按决策模型 API 的协议组织分类标签、判断条件或评分维度。
4. 解析响应中的判定结果、概率分布与置信度，建议对低置信度样本设置人工兜底或二次校验分支。

调用协议、完整请求/响应参数与代码示例参见 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 中指向的「决策模型 API」参考文档。

## 限制和注意事项

- **不是通用生成模型**：决策模型输出结构化判定，不适合对话、写作、代码生成等任务，这类需求请选择通义千问系列。
- **地域能力不对齐**：预览版只覆盖 2 个地域，稳定版覆盖 6 个。多地域部署方案必须基于稳定版设计。
- **模态差异**：只有 `decision-model` 支持图片输入，预览版仅支持文本与业务状态。
- **计费口径**：文档仅列出输入侧单价，未列出输出侧计费项，成本估算请以控制台账单口径为准。
- **限流是账号级共享配额**：RPM/TPM 达到上限会触发限流错误，批量离线判定任务建议做客户端限速与重试退避。
- **下线时间硬约束**：任何仍引用 `decision-model-preview` 的代码、配置与评测基线，都需在 2026 年 12 月 14 日前完成替换。

## 来源文档

- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)
- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)


