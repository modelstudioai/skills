# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策「新闻播报」是 AiMiaoBi（2023-08-01）OpenAPI 下的一组接口，用于按频道、话题、地域等维度获取热点播报单，并支持通过异步任务生成自定义风格的播报内容。整组接口共 3 个：一个同步查询接口 + 一对「提交任务 / 查询任务」的异步接口，均以百炼业务空间 `WorkspaceId` 为必填上下文。接口清单见 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md)。

## 接口总览

| 接口 | 作用 | 调用方式 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| GetHotTopicBroadcast | 查询完整播报单（热榜），支持分页与全文检索 | 同步 | `aimiaobi:GetHotTopicBroadcast`（get） |
| SubmitCustomHotTopicBroadcastJob | 提交自定义播报单生成任务，返回 `TaskId` | 异步提交 | `aimiaobi:SubmitCustomHotTopicBroadcastJob`（create） |
| GetCustomHotTopicBroadcastJob | 查询任务状态，成功后返回 `HotTopicVersion` | 轮询 | `aimiaobi:GetCustomHotTopicBroadcastJob`（get） |

三个接口均不支持资源级授权（资源类型为「全部资源」`*`），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，无需自行计算签名。

## 使用方式

### 方式一：直接查询已有热榜播报单

调用 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md)，传入 `WorkspaceId`，可选传入 `HotTopicVersion`（如 `2024-10-11_13`）指定热点版本；不传则按默认版本返回。适合直接消费系统已生成的热点聚合结果。

### 方式二：自定义生成（异步三步）

1. 调用 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md)，在 `HotTopicBroadcastConfig` 中同时配置内容维度（`StepForNewsBroadcastContentConfig`）与输出风格（`StepForCustomSummaryStyleConfig`），拿到 `Data.TaskId`。
2. 用 `TaskId` 轮询 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)，直到 `Status` 进入终态。
3. 任务成功后取返回的 `HotTopicVersion`，再调用 `GetHotTopicBroadcast` 拉取该版本的完整播报单内容。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELED`（取消）。失败时读取 `Data.ErrorMessage`。

> **注意**：`GetCustomHotTopicBroadcastJob` 的返回体只包含 `Status`、`HotTopicVersion`、`ErrorMessage`，**不包含播报单正文**。不要期望从该接口直接拿到摘要内容，必须回到 `GetHotTopicBroadcast` 按版本号查询。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，三个接口均必填。
- `HotTopicVersion`（string）：热点版本号。在 `GetHotTopicBroadcast` 中作为查询条件；在 Submit 中为可选入参；在 Get 任务结果中为输出。

### 内容配置 StepForNewsBroadcastContentConfig

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `Categories` | array\<string\> | 频道列表，如 `["科技","经济","时政","娱乐"]` |
| `TopicCount` | integer | 播报单包含的话题数量，示例 `10` |
| `CustomHotValueWeights` | array\<object\> | 自定义热度权重，元素含 `Dimension`（维度 KEY，如 `views`）、`DimensionName`、`Weight` |

> **注意**：`CustomHotValueWeights` 在 `GetHotTopicBroadcast` 中已标记 `deprecated`，且其元素不含 `DimensionName`；而在 `SubmitCustomHotTopicBroadcastJob` 中仍为可用参数并支持 `DimensionName`。新代码请只在提交任务时使用自定义热度权重，查询接口不要再依赖该字段。

### 输出风格配置 StepForCustomSummaryStyleConfig

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `SummaryModel` | string | 摘要模型，Submit 接口示例值为 `qwen-max` |
| `SummaryPrompt` | string | 自定义摘要 Prompt |
| `SummaryImageCount` | integer | 摘要配图数量 |

> **注意**：`SummaryImageCount` 在 `GetHotTopicBroadcast` 文档中的示例值为 `90`，在 Submit 文档中为 `3`，前者疑为文档示例笔误。实际取值请以业务需要与线上校验为准，不要照抄 `90`。此外该配置对象在 Submit 中为**必填**，在 Get 中为可选。

### 检索与分页（仅 GetHotTopicBroadcast）

- `Topics`：按热点主题筛选。
- `Category`：分类筛选。
- `Locations`：地域关键词过滤列表，如 `["重庆"]`。
- `LocationQuery`：地域全文检索，如 `重庆 成都 浙江 杭州`。
- `Query`：针对标题、热点摘要、地域的全文检索。
- `Size` / `Current`：每页大小与当前页码。
- `CalcTotalToken`（boolean）：是否计算全量生成预计消耗的 Token。

> **注意**：当传入 `LocationQuery` 或 `Query` 时，`Current` **不生效**，即全文检索模式下无法按页码翻页。需要分页时请改用 `Topics` / `Category` / `Locations` 等结构化筛选条件。

## 返回结构要点

`GetHotTopicBroadcast` 的业务数据位于 `Data.Data`（热点列表），每条热点包含：

- 标识与元信息：`Id`、`HotTopic`、`HotTopicVersion`、`Category`、`CreateTime`、`PubTime`、`Url`、`Locations`。
- 热度：`HotValue`（系统热度）、`CustomHotValue`（自定义权重热度）。
- 摘要：`TextSummary`（文本摘要）、`CustomTextSummary`（自定义风格摘要）、`Summary.Summaries[]`（结构化 `Title` + `Summary`）。
- 原文素材：`News[]`，含 `Title`、`Content`、`Summary`、`Author`、`Website`、`Domain`、`Url`、`PubTime`、`ImgList`、`Comments[]`、`AnalysisTopic` / `AnalysisCategory`（模型聚合与分类结果）。
- 配图：`Images[].Url`。
- 计量：单条 `InputToken` / `OutputToken`，摘要级 `Summary.InputToken` / `OutputToken`。

分页与成本预估：`Data.TotalCount` 为总数；开启 `CalcTotalToken` 后 `Data.TotalTokenInfo` 返回 `HotTopicCount`、`InputTokens`、`OutputTokens`、`WordCount`，可用于生成前的成本预估。

外层统一为 `Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`。

> **注意**：官方示例中 `Code` 为 `NoData` 而 `Success` 为 `true`、`HttpStatusCode` 为 `200`，二者语义不一致。判断调用是否成功请以 `Success` 与 `HttpStatusCode` 为准，并对 `Data.Data` 为空的情况单独做「无数据」处理，不要把 `Code` 当作唯一判据。

## 限制和注意事项

- **鉴权**：需为 RAM 用户/角色授予对应 `aimiaobi:*` Action；三个接口都不支持资源级授权，只能授权到全部资源。
- **TaskId 语义**：`GetCustomHotTopicBroadcastJob` 的 `TaskId` 在参数表中标为「必填」，但描述写明「默认无需填写，系统将自动生成；后续任务填写相同 TaskId 表示属于同一组对话」。查询任务结果时必须使用 Submit 返回的 `TaskId`。

  > **注意**：上述「必填」与「默认无需填写」的表述相互矛盾，且「同一组对话」的说明更像是从对话类接口复制而来。实践中请以 Submit 返回的 `TaskId` 作为查询入参，不要自行构造。
- **异步终态处理**：`SUSPENDED`、`FAILED`、`CANCELED` 均应视为不可继续等待的状态，需退出轮询并读取 `ErrorMessage`；建议设置轮询间隔与最大等待时间，避免无限轮询。
- **字段类型不一致**：`News[].Dt` 在参数表中为 string（示例 `2024111110`），但 JSON 示例中为数字。反序列化时建议按宽松类型（字符串/数字兼容）处理。
- **版本一致性**：自定义任务生成的内容绑定在特定 `HotTopicVersion` 上，查询时务必带上任务返回的版本号，否则可能读到默认版本的旧数据。
- **错误码**：统一查阅 AiMiaoBi 2023-08-01 的错误中心；`GetHotTopicBroadcast` 当前「暂无变更历史」。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


