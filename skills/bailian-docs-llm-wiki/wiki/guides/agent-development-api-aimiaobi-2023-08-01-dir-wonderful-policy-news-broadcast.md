# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策（AiMiaoBi）新闻播报 API 提供基于热榜的新闻播报单生成能力，属于百炼平台全妙解决方案产品的一部分。该 API 组包含三个接口：查询完整播报单、提交自定义播报任务、获取自定义任务结果，支持按频道/地域筛选热点话题并自定义摘要风格与模型。API 版本为 `2023-08-01`，所有接口均需通过 `WorkspaceId` 指定业务空间。

## 接口总览

根据 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) 目录，本模块包含以下三个接口：

| 接口 | 用途 | RAM Action | 访问级别 |
|------|------|------------|----------|
| `GetHotTopicBroadcast` | 查询完整播报单（热榜），同步返回 | `aimiaobi:GetHotTopicBroadcast` | get |
| `SubmitCustomHotTopicBroadcastJob` | 提交自定义播报单异步任务 | `aimiaobi:SubmitCustomHotTopicBroadcastJob` | create |
| `GetCustomHotTopicBroadcastJob` | 轮询自定义播报单任务状态与结果 | `aimiaobi:GetCustomHotTopicBroadcastJob` | get |

典型工作流：先调用 `SubmitCustomHotTopicBroadcastJob` 提交任务获取 `TaskId`，再通过 `GetCustomHotTopicBroadcastJob` 轮询直到状态为 `SUCCESSED`，最后用返回的 `HotTopicVersion` 调用 `GetHotTopicBroadcast` 获取完整播报内容。若无需自定义，可直接调用 `GetHotTopicBroadcast` 查询默认热榜播报单。

## GetHotTopicBroadcast — 查询完整播报单

详见 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md)。

### 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `HotTopicVersion` | string | 否 | 热点版本号，如 `2024-10-11_13`；不填则使用默认版本 |
| `Topics` | array\<string\> | 否 | 按热点主题名称筛选 |
| `Category` | string | 否 | 分类筛选 |
| `Size` / `Current` | integer | 否 | 分页参数（每页大小 / 当前页码） |
| `Locations` | array\<string\> | 否 | 按地域关键词过滤，如 `["重庆"]` |
| `LocationQuery` | string | 否 | 地域全文检索，如 `"重庆 成都 浙江 杭州"` |
| `Query` | string | 否 | 标题、摘要、地域的全文检索 |
| `CalcTotalToken` | boolean | 否 | 是否计算总 Token 数，默认 `false` |
| `StepForNewsBroadcastContentConfig` | object | 否 | 播报内容配置（频道列表、热度权重、话题数量） |
| `StepForCustomSummaryStyleConfig` | object | 否 | 输出风格配置（配图数量、摘要模型、自定义 Prompt） |

> **注意**：当 `LocationQuery` 或 `Query` 参数存在时，分页参数 `Current` 不生效。此外，`CustomHotValueWeights` 在此接口中已标记为 `deprecated`，但在 `SubmitCustomHotTopicBroadcastJob` 中仍为有效参数，新代码建议避免在查询接口中使用该字段。

### 返回数据结构

返回的 `Data.Data` 为热点播报单数组，每条记录包含：

- **热点元信息**：`HotTopic`（话题名称）、`Category`（分类）、`HotValue`（热度值）、`CustomHotValue`（自定义热度值）、`Locations`（地域列表）、`PubTime`（发布时间）
- **摘要内容**：`TextSummary`（文本摘要）、`CustomTextSummary`（自定义摘要）、`Summary.Summaries`（结构化摘要列表，含标题和正文）
- **关联新闻**：`News` 数组，每条包含 `Title`、`Content`、`Author`、`Domain`（来源）、`PubTime`、`ImgList`、`Comments` 等
- **Token 统计**：`InputToken`、`OutputToken`（单条热点级别），以及 `Summary.InputToken` / `Summary.OutputToken`（摘要级别）
- **汇总信息**：`TotalCount`（总数）、`TotalTokenInfo`（预计总输入/输出 Token 数和字数，需 `CalcTotalToken=true`）

## SubmitCustomHotTopicBroadcastJob — 提交自定义播报任务

详见 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md)。

### 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `HotTopicBroadcastConfig` | object | 是 | 播报单总配置，包含以下两个子对象 |
| ├─ `StepForNewsBroadcastContentConfig` | object | 是 | 内容配置 |
| │ ├─ `Categories` | array\<string\> | 否 | 频道列表，如 `["科技", "经济"]` |
| │ ├─ `CustomHotValueWeights` | array\<object\> | 否 | 自定义热度权重（`Dimension` + `Weight`） |
| │ └─ `TopicCount` | integer | 否 | 话题数量，如 `10` |
| └─ `StepForCustomSummaryStyleConfig` | object | 是 | 输出风格配置 |
|   ├─ `SummaryModel` | string | 否 | 摘要模型，如 `qwen-max` |
|   ├─ `SummaryImageCount` | integer | 否 | 配图数量 |
|   └─ `SummaryPrompt` | string | 否 | 自定义摘要 Prompt |
| `HotTopicVersion` | string | 否 | 指定热点版本 |
| `Topics` | array\<string\> | 否 | 话题筛选 |

### 返回值

成功时返回 `Data.TaskId`（任务唯一 ID），用于后续轮询。

```json
{
  "Code": "NoData",
  "Data": {
    "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21"
  },
  "HttpStatusCode": 200,
  "Success": true
}
```

## GetCustomHotTopicBroadcastJob — 获取任务结果

详见 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `TaskId` | string | 是 | 由 Submit 接口返回的任务 ID |

### 任务状态枚举

| Status | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELED` | 取消 |

任务成功后，返回 `Data.HotTopicVersion`，可将该版本号传入 `GetHotTopicBroadcast` 获取完整播报内容。失败时查看 `Data.ErrorMessage`。

> **注意**：`TaskId` 在 Submit 接口中由系统自动生成，无需手动填写。但文档说明"当后续任务填写的 TaskId 相同时，表示这些任务属于同一组对话"，这意味着可以通过复用 TaskId 实现多轮对话式播报单迭代。

## 限制与注意事项

1. **权限要求**：三个接口均需在 RAM 策略中授予对应的 `aimiaobi:*` Action，资源类型为全部资源（不支持资源级授权）。
2. **摘要模型选择**：`SummaryModel` 支持如 `qwen-max` 等通义千问系列模型，具体可用模型列表以平台实际支持为准。
3. **分页与检索互斥**：`GetHotTopicBroadcast` 中使用 `Query` 或 `LocationQuery` 进行全文检索时，`Current` 分页参数失效，需注意结果集可能较大。
4. **异步任务轮询**：自定义播报为异步流程，建议采用指数退避策略轮询 `GetCustomHotTopicBroadcastJob`，避免频繁调用。
5. **调试工具**：所有接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 在线调试并自动生成 SDK 代码示例。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


