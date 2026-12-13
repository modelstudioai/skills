# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

本页汇总百炼「妙策」解决方案中**新闻播报（热点播报单）**相关的 AiMiaoBi 2023-08-01 版 API。该组接口提供两条使用路径：直接查询系统已生成的热榜播报单，或提交自定义配置任务异步生成新的播报单版本。所有接口均以 `WorkspaceId`（百炼业务空间 ID）为必填参数，通过 RAM Action 授权。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GetHotTopicBroadcast | 查询完整播报单（热榜），支持分页与筛选 | `aimiaobi:GetHotTopicBroadcast` | get |
| SubmitCustomHotTopicBroadcastJob | 提交自定义播报单生成任务，返回 TaskId | `aimiaobi:SubmitCustomHotTopicBroadcastJob` | create |
| GetCustomHotTopicBroadcastJob | 轮询任务状态，获取生成的 HotTopicVersion | `aimiaobi:GetCustomHotTopicBroadcastJob` | get |

三个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无关联操作与条件关键字。目录索引见 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md)。

## 使用方式

### 路径 A：直接读取热榜播报单

调用 `GetHotTopicBroadcast`，不传 `HotTopicVersion` 时读取默认/最新热榜版本；传入版本号可读取历史版本或自定义任务产出的版本。返回 `Data.Data[]` 为热点列表，每个热点包含话题名称、热度值、文本摘要、结构化摘要、配图、地域信息及聚合的原始新闻列表。

### 路径 B：自定义生成播报单（异步）

1. 调用 `SubmitCustomHotTopicBroadcastJob`，在 `HotTopicBroadcastConfig` 中同时传入 `StepForNewsBroadcastContentConfig`（内容配置）与 `StepForCustomSummaryStyleConfig`（输出风格配置），二者均为必填对象。
2. 从响应 `Data.TaskId` 取得任务 ID。
3. 轮询 `GetCustomHotTopicBroadcastJob`（传 `WorkspaceId` + `TaskId`），直到 `Data.Status` 进入终态。
4. `Status = SUCCESSED` 时，用返回的 `Data.HotTopicVersion` 调用 `GetHotTopicBroadcast` 拉取完整播报单内容。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELED`（取消）。失败原因见 `Data.ErrorMessage`。

## 关键参数

### 内容配置 StepForNewsBroadcastContentConfig

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `Categories` | array\<string\> | 频道筛选，如 `["科技","经济","时政","娱乐"]` |
| `TopicCount` | integer | 播报单包含的话题数量，示例 10 |
| `CustomHotValueWeights` | array\<object\> | 自定义热度权重，元素含 `Dimension`（维度 KEY，如 `views`）、`DimensionName`、`Weight` |

### 输出风格配置 StepForCustomSummaryStyleConfig

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `SummaryModel` | string | 摘要生成模型，示例 `qwen-max` |
| `SummaryPrompt` | string | 自定义摘要 Prompt |
| `SummaryImageCount` | integer | 摘要配图数量，示例 3 |

### 查询侧筛选与分页（GetHotTopicBroadcast）

- `HotTopicVersion`：热点版本，示例 `2024-10-11_13`。
- `Topics`：按热点主题筛选。
- `Category`：分类筛选。
- `Locations`：地域 keyword 过滤列表，如 `["重庆"]`。
- `LocationQuery`：地域全文检索，如 `重庆 成都 浙江 杭州`。
- `Query`：针对标题、热点摘要、地域的全文检索。
- `Current` / `Size`：页码与每页大小。
- `CalcTotalToken`：是否计算全量生成所需 Token，为 true 时返回 `Data.TotalTokenInfo`（`HotTopicCount`、`InputTokens`、`OutputTokens`、`WordCount`），可用于成本预估。

完整字段定义见 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) 与 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md)。

## 返回结构要点

统一外层为 `PlainResult`：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`、`Data`。

`GetHotTopicBroadcast` 的热点对象主要字段：

- 话题层：`Id`、`HotTopic`、`Category`、`HotValue`、`CustomHotValue`、`TextSummary`、`CustomTextSummary`、`Locations`、`Url`、`PubTime`、`HotTopicVersion`。
- 摘要层：`Summary.Summaries[]`（`Title` + `Summary` 的结构化摘要），并带 `InputToken` / `OutputToken`。
- 素材层：`Images[].Url` 配图；`News[]` 原始新闻，含 `Title`、`Content`、`Summary`、`Url`、`Author`、`Website`、`Domain`、`PubTime`、`ImgList`、`Comments[]`、`AnalysisTopic`（聚合后热点名）与 `AnalysisCategory`（模型分类结果）。
- 分页与计量：`Data.TotalCount`、`Data.TotalTokenInfo`。

自定义任务链路仅返回状态与版本号，播报单正文需回到 `GetHotTopicBroadcast` 获取，详见 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)。

## 限制与注意事项

- **分页失效**：`GetHotTopicBroadcast` 中一旦传入 `LocationQuery` 或 `Query`，`Current` 不生效，需自行处理结果集。
- **废弃字段**：`GetHotTopicBroadcast` 的 `CustomHotValueWeights` 已标记 `deprecated`；自定义热度权重请在 `SubmitCustomHotTopicBroadcastJob` 中配置。

> **注意**：查询接口中的 `CustomHotValueWeights` 已废弃且不含 `DimensionName`，而提交接口中的同名字段仍有效并支持 `DimensionName`。两者语义不完全一致，迁移时不要直接复制查询请求体。

> **注意**：`GetCustomHotTopicBroadcastJob` 的参数表将 `TaskId` 标为「必填」，但描述文字称「TaskId 默认无需填写，系统将自动生成，相同 TaskId 表示同一组对话」。该描述疑似沿用其他接口模板；实际调用应传入 Submit 返回的 `TaskId`。

> **注意**：成功状态枚举拼写为 `SUCCESSED`（非 `SUCCESS`/`SUCCEEDED`），判断终态时请按原文拼写匹配。另外文档示例中成功响应的 `Code` 为 `NoData`、`Message` 为 `success`，示例值不代表真实业务码，请以 `Success` 与 `HttpStatusCode` 作为主要判定依据。

- **Token 计量**：热点对象上的 `InputToken`/`OutputToken` 与 `Summary` 内的计量字段含义不同（前者为话题级，后者为该摘要生成消耗），做账单核对时勿重复累加。
- **调试与错误码**：三个接口均可在 OpenAPI Explorer 直接运行并自动生成 SDK 示例；错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。
- **前置依赖**：调用前需获取百炼业务空间 ID（Workspace ID），并为 RAM 用户/角色授予对应 Action。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


