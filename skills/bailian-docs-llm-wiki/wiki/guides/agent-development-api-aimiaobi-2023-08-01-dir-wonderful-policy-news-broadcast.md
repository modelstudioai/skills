# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策（AiMiaoBi）新闻播报 API 提供热点新闻的查询与自定义播报单生成能力，属于百炼平台全妙解决方案产品的一部分。该 API 组包含三个接口：热榜播报单查询、自定义播报任务提交和任务结果获取，支持按频道、地域、话题等维度筛选热点，并可配置摘要模型和输出风格。API 版本为 `2023-08-01`，通过阿里云 OpenAPI 标准签名方式调用。

## 接口总览

本模块包含以下三个接口，详见 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md)：

| 接口 | 用途 | RAM Action |
|------|------|------------|
| `GetHotTopicBroadcast` | 查询完整播报单（热榜），同步返回 | `aimiaobi:GetHotTopicBroadcast` |
| `SubmitCustomHotTopicBroadcastJob` | 提交自定义播报单生成任务，异步执行 | `aimiaobi:SubmitCustomHotTopicBroadcastJob` |
| `GetCustomHotTopicBroadcastJob` | 轮询获取自定义播报任务的执行状态与结果 | `aimiaobi:GetCustomHotTopicBroadcastJob` |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 使用流程

### 场景一：直接查询热榜播报单

调用 `GetHotTopicBroadcast` 即可同步获取当前热点新闻播报单，适用于展示默认热榜内容。

### 场景二：自定义播报单生成（异步）

1. **提交任务** — 调用 `SubmitCustomHotTopicBroadcastJob`，传入播报配置，返回 `TaskId`。
2. **轮询结果** — 使用 `TaskId` 调用 `GetCustomHotTopicBroadcastJob`，检查 `Status` 字段直到任务完成。
3. **获取播报单** — 任务成功后，通过返回的 `HotTopicVersion` 调用 `GetHotTopicBroadcast` 获取生成的播报内容。

任务状态枚举值：

| Status | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELED` | 取消 |

> **注意**：成功状态的拼写为 `SUCCESSED`（非标准英语 `SUCCEEDED`），开发时请以实际返回值为准。

## 关键参数说明

### 公共必填参数

- **WorkspaceId**（string）：百炼业务空间唯一标识，所有接口均需传入。

### GetHotTopicBroadcast 核心参数

详细参数定义见 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `HotTopicVersion` | string | 否 | 指定热点版本号，如 `2024-10-11_13` |
| `Topics` | array\<string\> | 否 | 按话题名称筛选 |
| `Category` | string | 否 | 分类筛选 |
| `Locations` | array\<string\> | 否 | 按地域关键词过滤，如 `["重庆"]` |
| `LocationQuery` | string | 否 | 地域全文检索（存在时分页 `Current` 不生效） |
| `Query` | string | 否 | 标题/摘要/地域全文检索（存在时分页 `Current` 不生效） |
| `Size` / `Current` | integer | 否 | 分页参数，每页大小和当前页码 |
| `CalcTotalToken` | boolean | 否 | 是否计算总 Token 消耗预估 |
| `StepForNewsBroadcastContentConfig` | object | 否 | 播报内容配置（频道列表、话题数量等） |
| `StepForCustomSummaryStyleConfig` | object | 否 | 输出风格配置（摘要模型、Prompt、配图数量） |

### SubmitCustomHotTopicBroadcastJob 核心参数

详细参数定义见 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md)。

请求体核心结构为 `HotTopicBroadcastConfig`（必填），包含两个子配置：

```json
{
  "WorkspaceId": "your-workspace-id",
  "HotTopicBroadcastConfig": {
    "StepForNewsBroadcastContentConfig": {
      "Categories": ["科技", "经济"],
      "TopicCount": 10,
      "CustomHotValueWeights": [
        { "Dimension": "views", "DimensionName": "浏览量", "Weight": 1 }
      ]
    },
    "StepForCustomSummaryStyleConfig": {
      "SummaryModel": "qwen-max",
      "SummaryPrompt": "请用简洁的语言总结...",
      "SummaryImageCount": 3
    }
  },
  "HotTopicVersion": "2024-10-11_13",
  "Topics": ["主题1"]
}
```

- **SummaryModel**：摘要生成使用的模型，示例值为 `qwen-max`。
- **SummaryPrompt**：自定义摘要 Prompt，可控制输出风格。
- **TopicCount**：播报单中包含的话题数量。
- **CustomHotValueWeights**：自定义热度权重，按维度（如 `views`）设置权重值。

### GetCustomHotTopicBroadcastJob 参数

仅需 `WorkspaceId` 和 `TaskId` 两个必填参数。返回中的 `HotTopicVersion` 可用于后续查询播报单内容。详见 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)。

## 返回数据结构要点

`GetHotTopicBroadcast` 返回的每条热点数据包含：

- **HotTopic** / **Category**：话题名称与分类
- **HotValue** / **CustomHotValue**：系统热度值与自定义热度值
- **TextSummary** / **CustomTextSummary**：系统摘要与自定义摘要
- **Summary.Summaries**：结构化摘要列表（含标题和正文）
- **News**：关联新闻文章列表，每篇包含标题、内容、来源、发布时间、评论等
- **Images**：话题配图列表
- **Locations**：地域标签
- **InputToken** / **OutputToken**：单条热点的 Token 消耗

启用 `CalcTotalToken=true` 时，返回 `TotalTokenInfo` 对象，包含预估的总输入/输出 Token 数和总字数。

## 限制与注意事项

1. **分页失效条件**：当 `Query` 或 `LocationQuery` 参数存在时，`Current`（页码）参数不生效，返回结果由全文检索决定。
2. **废弃参数**：`GetHotTopicBroadcast` 中的 `CustomHotValueWeights` 已标记为 `deprecated`，自定义热度权重应在 `SubmitCustomHotTopicBroadcastJob` 中配置。

> **注意**：`GetHotTopicBroadcast` 的 `CustomHotValueWeights` 参数已废弃（deprecated），而 `SubmitCustomHotTopicBroadcastJob` 中同名参数仍有效且新增了 `DimensionName` 字段。如需自定义热度权重，请通过提交自定义任务接口配置。

3. **TaskId 复用**：`GetCustomHotTopicBroadcastJob` 文档说明相同 `TaskId` 表示同一组对话，但通常由 `SubmitCustomHotTopicBroadcastJob` 自动生成，无需手动指定。
4. **调试工具**：所有接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 在线调试，自动生成 SDK 代码示例。
5. **错误处理**：统一通过 `Success`（boolean）判断请求是否成功，`Code` 和 `Message` 提供错误详情。完整错误码参考[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)


