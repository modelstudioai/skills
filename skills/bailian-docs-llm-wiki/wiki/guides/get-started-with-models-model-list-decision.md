# get started with models model list decision

百炼平台的决策模型（decision-model）面向高频业务判断场景，支持对文本、图片或业务状态进行结构化分类、是非判断与评分，并返回概率分布和置信度。本文汇总当前可用的决策模型版本及其关键参数，帮助开发者快速完成选型与接入。

## 支持的模型

百炼平台在[决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md)目录下提供以下两个版本：

| 模型名称 | 状态 | 输入模态 | 上下文长度 |
|---|---|---|---|
| `decision-model` | **稳定版（推荐）** | 文本、图片、业务状态 | 268,288 tokens |
| `decision-model-preview` | 预览版（即将下线） | 文本、业务状态 | 65,536 tokens |

> **注意**：根据 [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) 文档，预览版将于 **2026 年 12 月 14 日下线**。此外，稳定版支持图片输入而预览版不支持，且两者上下文长度差异显著（268K vs 65K）。建议新项目直接使用 `decision-model` 稳定版。

## 典型应用场景

- **工单分流**：根据工单内容自动分类并路由至对应处理队列
- **内容审核**：对文本或图片进行合规性判断与评分
- **智能体路由**：在多 Agent 架构中决定请求分发目标
- **结果校验**：对上游模型输出进行置信度评估与是非判断

## 关键参数对比

### 上下文限制

| 参数 | decision-model | decision-model-preview |
|---|---|---|
| 最大输入长度 | 268,288 tokens | 65,536 tokens |
| 最大输出长度 | — | 0 |
| 上下文长度 | 268,288 tokens | 65,536 tokens |

### 限流配额

| 参数 | decision-model | decision-model-preview |
|---|---|---|
| RPM（每分钟请求数） | 5,000 | 1,200 |
| TPM（每分钟 tokens） | 5,000,000 | 2,000,000 |

稳定版的限流配额约为预览版的 4 倍（RPM）和 2.5 倍（TPM），更适合生产环境的高并发需求。

### 计费

根据 [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) 文档，稳定版按输入 token 计费：

| 地域 | 输入价格（元/百万 Token） |
|---|---|
| 华北2（北京） | 0.3 |
| 新加坡 | 0.306 |
| 美国（弗吉尼亚） | 0.3 |
| 德国（法兰克福） | 0.3 |
| 日本（东京） | 0.3 |
| 中国香港 | 0.3 |

预览版目前限时免费，但仅限华北2（北京）和新加坡两个地域。实际价格可能包含活动优惠，请以[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)为准。

## 使用方式

两个版本的推理服务供应商均为阿里云百炼。调用协议、请求/响应参数与代码示例请参见决策模型 API 参考文档。

基本接入步骤：

1. 在百炼控制台开通模型服务并获取 API Key
2. 选择目标地域的 endpoint（稳定版支持 6 个地域，预览版仅支持北京和新加坡）
3. 构造请求，传入待判断的文本/图片及决策任务描述
4. 解析返回的分类标签、概率分布和置信度字段

## 限制和注意事项

- **地域覆盖差异**：稳定版覆盖 6 个地域，预览版仅覆盖北京和新加坡。如有海外部署需求，请使用稳定版。
- **输出长度**：预览版的最大输出长度标注为 0，表明其输出为固定结构化格式而非自由文本生成；稳定版未明确标注输出上限。
- **迁移建议**：已使用 `decision-model-preview` 的项目应尽早迁移至 `decision-model`，避免下线后服务中断。迁移时注意上下文长度和图片输入能力的变化。
- **计费模式**：决策模型仅按输入 token 计费，无输出 token 费用，适合高频短输出的判断类任务。

## 来源文档

- [决策模型](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-decision)
- [decision-model](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-stable)
- [decision-model-preview](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-preview.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-preview)


