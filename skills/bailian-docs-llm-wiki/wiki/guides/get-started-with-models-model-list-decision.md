# get started with models model list decision

百炼平台的决策模型（Decision Model）面向高频业务判断场景，可对文本、图片或业务状态并行完成分类、是非判断与评分，并返回概率分布和置信度。典型应用包括工单分流、内容审核、智能体路由与结果校验。本页汇总当前可用的决策模型版本及其关键参数，帮助开发者快速选型接入。

## 支持的模型

根据 [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) 目录，当前提供以下两个版本：

| 模型名称 | 状态 | 输入模态 | 说明 |
| --- | --- | --- | --- |
| `decision-model` | **稳定版（推荐）** | 文本、图片、业务状态 | 正式商用版本，支持多地域部署 |
| `decision-model-preview` | 预览版（即将下线） | 文本、业务状态 | 限时免费，**2026 年 12 月 14 日下线** |

> **注意**：`decision-model-preview` 不支持图片输入，而稳定版 `decision-model` 已新增图片模态支持。如果你的业务涉及图片审核等场景，请直接使用稳定版。详见 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 与 [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) 的能力描述差异。

## 关键参数对比

### 上下文限制

| 参数 | `decision-model` | `decision-model-preview` |
| --- | --- | --- |
| 最大输入长度 | 268,288 tokens | 65,536 tokens |
| 最大输出长度 | — | 0 |
| 上下文长度 | 268,288 tokens | 65,536 tokens |

> **注意**：预览版的最大输出长度标注为 `0`，这与稳定版的 `—` 含义不同。决策模型的输出为结构化 JSON（分类标签、概率分布、置信度），并非传统文本生成，因此"最大输出长度"字段的语义需结合 API 文档理解。

### 限流配额

| 参数 | `decision-model` | `decision-model-preview` |
| --- | --- | --- |
| RPM（每分钟请求数） | 5,000 | 1,200 |
| TPM（每分钟 tokens） | 5,000,000 | 2,000,000 |

稳定版的吞吐量约为预览版的 **4 倍**（RPM）和 **2.5 倍**（TPM），更适合生产环境的高并发需求。

### 计费

| 地域 | `decision-model`（元/百万 Token） | `decision-model-preview` |
| --- | --- | --- |
| 华北2（北京） | 0.3 | 限时免费 |
| 新加坡 | 0.306 | 限时免费 |
| 美国（弗吉尼亚） | 0.3 | — |
| 德国（法兰克福） | 0.3 | — |
| 日本（东京） | 0.3 | — |
| 中国香港 | 0.3 | — |

- 以上为调用原价，实际可能存在活动优惠，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)确认。
- 预览版仅在华北2（北京）和新加坡两个地域可用；稳定版覆盖 6 个地域。

## 使用方式

两个版本的推理服务供应商均为**阿里云百炼**。调用协议、请求/响应参数与代码示例统一参见**决策模型 API** 文档（路径：`model-api-reference/decision-model/decision-model-api`）。

基本接入步骤：

1. 在百炼控制台开通模型服务并获取 API Key。
2. 选择模型名称（推荐 `decision-model`）。
3. 按照决策模型 API 规范构造请求，传入待判断的文本/图片及业务规则。
4. 解析返回的结构化结果（分类标签、概率分布、置信度分数）。

## 限制和注意事项

- **预览版下线计划**：`decision-model-preview` 将于 **2026 年 12 月 14 日**正式下线。已接入预览版的开发者应尽早迁移至 `decision-model` 稳定版，避免服务中断。
- **上下文容量差异**：稳定版上下文窗口（268K tokens）是预览版（65K tokens）的约 4 倍，长文本或复杂业务状态的判断任务应优先使用稳定版。
- **地域可用性**：预览版仅支持北京和新加坡，如需其他地域部署，必须使用稳定版。
- **输出格式**：决策模型返回结构化决策结果而非自由文本，不适用于通用对话或文本生成场景。

## 来源文档

- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)


