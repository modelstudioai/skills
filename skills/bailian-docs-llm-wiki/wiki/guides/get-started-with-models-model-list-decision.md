# get started with models model list decision

百炼平台的决策模型（Decision Model）面向高频业务判断场景，支持对文本、图片或业务状态并行完成分类、是非判断与评分，并返回概率分布和置信度。当前提供稳定版 `decision-model` 和即将下线的预览版 `decision-model-preview` 两个版本，适用于工单分流、内容审核、智能体路由与结果校验等场景。本文汇总两个版本的能力差异、关键参数与使用限制，帮助开发者快速选型接入。

## 支持的模型与功能

根据 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) 目录，当前正式推荐的模型为 `decision-model`（稳定版）。

| 模型 | 状态 | 输入类型 | 核心能力 |
|------|------|----------|----------|
| `decision-model` | 稳定可用 | 文本、图片、业务状态 | 分类、是非判断、评分，返回概率分布与置信度 |
| `decision-model-preview` | **2026-12-14 下线** | 文本、业务状态 | 同上（不支持图片输入） |

> **注意**：[decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) 仅支持文本和业务状态输入，而 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 额外支持图片输入。新项目应直接使用稳定版 `decision-model`；已接入 preview 版本的项目需在 2026 年 12 月 14 日前完成迁移。

## 关键参数对比

### 上下文限制

| 参数 | `decision-model` | `decision-model-preview` |
|------|-------------------|--------------------------|
| 最大输入长度 | 268,288 tokens | 65,536 tokens |
| 最大输出长度 | — | 0 |
| 上下文长度 | 268,288 tokens | 65,536 tokens |

> **注意**：preview 版本的最大输出长度标注为 0，这与其"返回概率分布和置信度"的功能描述存在表述差异——决策模型的输出为结构化 JSON 而非自由文本生成，因此该字段含义与普通生成模型不同，实际使用时以 API 响应为准。

### 限流（各区域一致）

| 参数 | `decision-model` | `decision-model-preview` |
|------|-------------------|--------------------------|
| RPM（每分钟请求数） | 5,000 | 1,200 |
| TPM（每分钟 tokens） | 5,000,000 | 2,000,000 |

### 价格

| 区域 | `decision-model`（每百万 Token） | `decision-model-preview` |
|------|----------------------------------|--------------------------|
| 华北2（北京） | ¥0.3 | 限时免费 |
| 新加坡 | ¥0.306 | 限时免费 |
| 美国（弗吉尼亚） | ¥0.3 | — |
| 德国（法兰克福） | ¥0.3 | — |
| 日本（东京） | ¥0.3 | — |
| 中国香港 | ¥0.3 | — |

稳定版仅按输入 Token 计费，无输出费用。实际价格可能有限时优惠，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)确认。

## 使用方式

两个版本的调用协议相同，均通过决策模型专用 API 接入（非通用 Chat Completion 接口）。具体的请求/响应参数与代码示例请参见决策模型 API 文档。

推理服务供应商均为阿里云百炼。

**快速选型建议：**

- **新项目** → 直接使用 `decision-model`，上下文窗口更大、限流更高、支持图片输入。
- **已有 preview 项目** → 尽快迁移至 `decision-model`，API 协议兼容，主要变更为模型名称替换。

## 限制与注意事项

1. **Preview 下线时间**：`decision-model-preview` 将于 **2026 年 12 月 14 日**正式下线，届时调用将失败。
2. **区域覆盖差异**：稳定版覆盖 6 个区域（北京、新加坡、弗吉尼亚、法兰克福、东京、中国香港），preview 版仅覆盖北京和新加坡。
3. **输出格式**：决策模型返回结构化决策结果（分类标签、概率分布、置信度分数），而非自由文本，不适用于通用对话或文本生成场景。
4. **图片输入**：仅稳定版 `decision-model` 支持图片作为输入，preview 版不支持。

## 来源文档

- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)
- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)


