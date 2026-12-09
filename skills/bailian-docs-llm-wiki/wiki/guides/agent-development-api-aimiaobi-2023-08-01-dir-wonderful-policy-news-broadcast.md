# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策（AiMiaoBi）新闻播报 API 提供热点新闻的查询与自定义播报单生成能力，属于百炼平台全妙解决方案产品的一部分。开发者可通过该组接口获取热榜数据、提交自定义播报任务并轮询结果，适用于新闻聚合、内容播报等场景。API 版本为 `2023-08-01`，所有接口均需传入 `WorkspaceId`。

## 接口总览

本模块包含三个接口，详见 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md)：

| 接口 | 用途 | RAM Action |
|------|------|------------|
| `GetHotTopicBroadcast` | 查询完整播报单（热榜），支持分页与检索 | `aimiaobi:GetHotTopicBroadcast` |
| `SubmitCustomHotTopicBroadcastJob` | 提交自定义播报单异步任务 | `aimiaobi:SubmitCustomHotTopicBroadcastJob` |
| `GetCustomHotTopicBroadcastJob` | 根据 TaskId 获取自定义播报任务状态与结果 | `aimiaobi:GetCustomHotTopicBroadcastJob` |

典型调用流程：先通过 `GetHotTopicBroadcast` 浏览热榜 → 使用 `SubmitCustomHotTopicBroadcastJob` 提交定制任务 → 用返回的 `TaskId` 调用 `GetCustomHotTopicBroadcastJob` 轮询直到状态为 `SUCCESSED`。

## 关键参数说明

### GetHotTopicBroadcast — 查询热榜

核心请求参数（详见 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md)）：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 是 | 业务空间 ID |
| `HotTopicVersion` | string | 否 | 热点版本号，如 `2024-10-11_13` |
| `Category` | string | 否 | 分类筛选 |
| `Query` | string | 否 | 全文检索（标题、摘要、地域），**存在时 `Current` 不生效** |
| `LocationQuery` | string | 否 | 地域全文检索，**存在时 `Current` 不生效** |
| `Size` / `Current` | integer | 否 | 分页参数 |
| `CalcTotalToken` | boolean | 否 | 是否计算总 Token 数 |
| `StepForNewsBroadcastContentConfig` | object | 否 | 播报内容配置（频道列表、话题数量等） |
| `StepForCustomSummaryStyleConfig` | object | 否 | 输出风格配置（摘要模型、配图数量、自定义 Prompt） |

> **注意**：`GetHotTopicBroadcast` 中的 `CustomHotValueWeights` 字段已标记为 `deprecated`，但在 `SubmitCustomHotTopicBroadcastJob` 中同名字段仍为有效参数。新开发建议仅在 Submit 接口中使用自定义热度权重。

返回数据包含热点话题列表，每条记录含 `HotTopic`（话题名）、`HotValue`（热度值）、`TextSummary`（文本摘要）、`Summary`（结构化摘要）、`News`（关联新闻列表）、`Images`、`Locations` 等字段。开启 `CalcTotalToken` 后还会返回 `TotalTokenInfo`（预估输入/输出 Token 及字数）。

### SubmitCustomHotTopicBroadcastJob — 提交自定义任务

核心请求参数（详见 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md)）：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 是 | 业务空间 ID |
| `HotTopicBroadcastConfig` | object | 是 | 播报单总配置 |
| ├─ `StepForNewsBroadcastContentConfig` | object | 是 | 内容配置：`Categories`（频道）、`TopicCount`（话题数）、`CustomHotValueWeights`（自定义权重） |
| └─ `StepForCustomSummaryStyleConfig` | object | 是 | 风格配置：`SummaryModel`（如 `qwen-max`）、`SummaryImageCount`、`SummaryPrompt` |
| `HotTopicVersion` | string | 否 | 指定热点版本 |
| `Topics` | array | 否 | 话题名称筛选 |

成功返回 `Data.TaskId`，用于后续查询。

### GetCustomHotTopicBroadcastJob — 获取任务结果

请求仅需 `WorkspaceId` + `TaskId`（详见 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)）。

返回的任务状态枚举：

| Status | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELED` | 取消 |

成功后返回 `HotTopicVersion`，可用该版本号调用 `GetHotTopicBroadcast` 获取生成的播报内容。

## 使用方式

1. **调试**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中直接运行，自动生成 SDK 代码示例。
2. **鉴权**：通过阿里云 AK/SK 签名调用，RAM 策略中配置对应 Action（均为全部资源级别授权，无条件关键字）。
3. **异步模式**：Submit 接口为异步，需轮询 Get 接口。建议轮询间隔 3-5 秒，关注 `FAILED` / `CANCELED` 状态做异常处理。

## 限制与注意事项

- `Query` 和 `LocationQuery` 参数会覆盖分页逻辑（`Current` 失效），使用时需注意返回量可能较大。
- `SummaryModel` 支持 `qwen-max` 等模型，具体可用模型列表以平台实际支持为准。
- `TaskId` 在 GetCustomHotTopicBroadcastJob 中标记为必填；文档说明"默认无需填写，系统自动生成"指的是 Submit 阶段的行为，查询时必须传入。
- 错误码统一参考 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


