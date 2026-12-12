# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策（AiMiaoBi）2023-08-01 版本下的「新闻播报」接口组，用于按频道、话题、地域等条件获取热点播报单，并支持以自定义热度权重和摘要风格异步生成播报单。该接口组共 3 个 API：一个同步查询接口 + 一对「提交任务 / 查询任务」异步接口，详见目录页 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md)。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GetHotTopicBroadcast | 查询完整播报单（热榜），同步返回 | `aimiaobi:GetHotTopicBroadcast` | get |
| SubmitCustomHotTopicBroadcastJob | 提交自定义播报单任务，返回 TaskId | `aimiaobi:SubmitCustomHotTopicBroadcastJob` | create |
| GetCustomHotTopicBroadcastJob | 按 TaskId 查询任务状态与结果 | `aimiaobi:GetCustomHotTopicBroadcastJob` | get |

三个接口均不支持资源级授权（资源类型为「全部资源」`*`），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，三个接口均需传入。
- 返回体统一为 `PlainResult` 结构：`Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。判断成功应以 `Success` / `HttpStatusCode` 为准。

### 播报内容配置 StepForNewsBroadcastContentConfig

在 [GetHotTopicBroadcast](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) 中为可选，在 SubmitCustomHotTopicBroadcastJob 中为必填。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `Categories` | array\<string\> | 频道列表，如 `["科技","经济","时政","娱乐"]` |
| `TopicCount` | integer | 话题数量，示例 10 |
| `CustomHotValueWeights` | array\<object\> | 自定义热度权重，元素含 `Dimension`（维度 KEY，如 `views`）、`Weight`（整数权重）；Submit 接口额外支持 `DimensionName` |

> **注意**：`CustomHotValueWeights` 在 GetHotTopicBroadcast 中已标记 `deprecated`，但在 [SubmitCustomHotTopicBroadcastJob](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) 中仍为有效参数。新代码请只在异步提交接口中使用自定义热度权重。

### 输出风格配置 StepForCustomSummaryStyleConfig

- `SummaryModel`（string）：摘要模型，Submit 接口示例值为 `qwen-max`。
- `SummaryPrompt`（string）：自定义摘要 Prompt。
- `SummaryImageCount`（integer）：摘要配图数量。

> **注意**：`SummaryImageCount` 在 GetHotTopicBroadcast 文档中的示例值为 `90`，在 Submit 接口中为 `3`，前者疑为文档笔误；实际取值请以业务需要与线上校验为准。

### 检索与分页（仅 GetHotTopicBroadcast）

- `HotTopicVersion`：热点版本，形如 `2024-10-11_13`。
- `Topics` / `Topic`：按热点主题筛选。
- `Category`：分类筛选。
- `Locations`：地域 keyword 过滤列表，如 `["重庆"]`。
- `LocationQuery`：地域全文检索，如 `重庆 成都 浙江 杭州`。
- `Query`：针对标题、热点摘要、地域的全文检索。
- `Size` / `Current`：每页大小与当前页码。
- `CalcTotalToken`（boolean）：是否计算总 Token 数，开启后返回 `TotalTokenInfo`。

> **注意**：当传入 `Query` 或 `LocationQuery` 时，`Current` 不生效（全文检索模式下分页参数失效），需要分页时请改用 `Topics`、`Category`、`Locations` 等结构化筛选条件。

## 使用方式

### 方式一：同步查询已有热榜播报单

调用 GetHotTopicBroadcast，传入 `WorkspaceId` 与筛选条件，直接返回播报单列表。返回的 `Data.Data[]` 中每个热点包含：

- 基础信息：`Id`、`HotTopic`、`Category`、`HotValue`、`CustomHotValue`、`HotTopicVersion`、`CreateTime`、`PubTime`、`Url`、`Locations`。
- 摘要：`TextSummary`（文本摘要）、`CustomTextSummary`（自定义风格摘要）、`Summary.Summaries[]`（结构化摘要，含 `Title` / `Summary`）。
- 素材：`Images[].Url`、`News[]`（新闻原文，含 `Title`、`Content`、`Summary`、`Url`、`Website`、`Domain`、`Author`、`PubTime`、`ImgList`、`Comments` 等）。
- 计量：`InputToken`、`OutputToken`，以及 `Summary.InputToken` / `Summary.OutputToken`。

分页与统计字段：`Data.TotalCount`、`Data.TotalTokenInfo`（`HotTopicCount`、`InputTokens`、`OutputTokens`、`WordCount`）。

### 方式二：异步生成自定义播报单

1. 调用 SubmitCustomHotTopicBroadcastJob，传入 `WorkspaceId` 与 `HotTopicBroadcastConfig`（内含必填的 `StepForNewsBroadcastContentConfig`、`StepForCustomSummaryStyleConfig`，可选 `HotTopicVersion`、`Topics`），拿到 `Data.TaskId`。
2. 轮询 [GetCustomHotTopicBroadcastJob](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)，传入 `WorkspaceId` + `TaskId`，读取 `Data.Status`。
3. 状态为 `SUCCESSED` 后，使用返回的 `Data.HotTopicVersion` 调用 GetHotTopicBroadcast（`HotTopicVersion` 参数）拉取完整播报单内容。

任务状态枚举：

| Status | 含义 |
| --- | --- |
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功（注意拼写，非 SUCCEEDED） |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败，见 `Data.ErrorMessage` |
| `CANCELED` | 取消 |

## 限制和注意事项

- **TaskId 语义**：GetCustomHotTopicBroadcastJob 的 `TaskId` 标注为必填，但文档说明为「默认无需填写，系统将自动生成；后续任务填写相同 TaskId 表示属于同一组对话」。该说明与 Submit 接口返回 TaskId 的异步模型不一致，查询任务结果时请显式传入 Submit 返回的 TaskId。
- **成功判定**：示例返回中 `Code` 为 `NoData` 而 `Success` 为 `true`、`Message` 为 `success`，不要用 `Code` 字段判断业务成功，应以 `Success` 与 `HttpStatusCode` 为准。
- **字段类型不一致**：`News[].Dt`（入库日期）在参数表中标为 string，示例 JSON 中为数字 `2024111110`，反序列化时建议做兼容处理。
- **Token 预估**：`TotalTokenInfo` 为「全部生成预计所需 Token 数」，属于预估值，与单条热点实际返回的 `InputToken` / `OutputToken` 不一定相等；需显式设置 `CalcTotalToken=true`。
- **权限**：三个 Action 需在 RAM 策略中分别授权，资源为 `*`；异步链路至少需要 `SubmitCustomHotTopicBroadcastJob` + `GetCustomHotTopicBroadcastJob` + `GetHotTopicBroadcast` 三个权限。
- **错误码**：统一参见 AiMiaoBi 2023-08-01 的错误中心；GetHotTopicBroadcast 当前暂无变更历史记录。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


