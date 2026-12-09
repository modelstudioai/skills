# get started with models model list decision

百炼平台的决策模型（decision-model）面向高频业务判断场景，可对文本、图片或业务状态并行完成分类、是非判断与评分，并返回概率分布和置信度。典型应用包括工单分流、内容审核、智能体路由与结果校验。本文汇总当前可用的决策模型版本、关键参数与调用限制，帮助开发者快速选型接入。

## 支持的模型

决策模型类目下目前包含两个版本，详见 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md)：

| 模型名称 | 状态 | 输入模态 | 说明 |
| --- | --- | --- | --- |
| `decision-model` | 稳定版，推荐使用 | 文本、图片、业务状态 | 正式版，支持多地域部署 |
| `decision-model-preview` | 预览版，即将下线 | 文本、业务状态 | 不支持图片输入，计划于 **2026 年 12 月 14 日**下线 |

> **注意**：`decision-model-preview` 已公告将于 2026 年 12 月 14 日下线，且不支持图片输入。新项目请直接使用 `decision-model`；存量项目建议尽快迁移。两者的上下文长度、限流额度差异较大，迁移时需重新评估容量。

两个模型的推理服务供应商均为阿里云百炼。

## 关键参数

### 上下文限制

| 参数 | decision-model | decision-model-preview |
| --- | --- | --- |
| 最大输入长度 | 268,288 | 65,536 |
| 最大输出长度 | —（未公布） | 0 |
| 上下文长度 | 268,288 | 65,536 |

> **注意**：[decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) 的最大输出长度标注为 0，而 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 未给出该值。决策模型返回的是结构化判断结果（类别、概率分布、置信度），而非自由文本生成，实际输出格式请以决策模型 API 文档为准。

### 限流

| 参数 | decision-model（全地域一致） | decision-model-preview（北京/新加坡） |
| --- | --- | --- |
| RPM（每分钟请求数） | 5,000 | 1,200 |
| TPM（每分钟 tokens） | 5,000,000 | 2,000,000 |

### 价格

以下为调用原价，不含限时优惠，活动信息请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

**decision-model**（按输入 Token 计费）：

| 地域 | 输入价格 |
| --- | --- |
| 华北2（北京）、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港 | 0.3 元 / 百万 Token |
| 新加坡 | 0.306 元 / 百万 Token |

**decision-model-preview**：华北2（北京）与新加坡地域限时免费。

> **注意**：preview 版的"限时免费"仅覆盖北京和新加坡两个地域，且随下线日期临近可能调整；不要基于免费策略做长期成本规划。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key。
2. 根据业务需求选择模型：需要图片输入或更大上下文时使用 `decision-model`。
3. 按决策模型 API 的协议构造请求，传入待判断的文本/图片/业务状态及判断任务定义（分类标签、判断条件或评分维度）。
4. 解析响应中的类别结果、概率分布与置信度，用于下游路由或校验逻辑。

调用协议、完整的请求/响应参数与代码示例请参见决策模型 API 参考文档（`model-api-reference/decision-model/decision-model-api`）。

## 限制和注意事项

- **地域覆盖**：`decision-model` 支持北京、新加坡、弗吉尼亚、法兰克福、东京、中国香港六个地域；`decision-model-preview` 仅支持北京和新加坡。
- **版本迁移**：preview 版下线后调用将失败，请在 2026 年 12 月 14 日前完成向稳定版的切换，并注意两者输入模态和上下文长度的差异。
- **容量规划**：稳定版上下文约为 preview 版的 4 倍，RPM/TPM 也显著提升，迁移后可相应放宽批量判断的并发设计。
- **计费口径**：稳定版仅列出输入计费项，输出侧计费规则以控制台和 API 文档为准。

## 来源文档

- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)
- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)


