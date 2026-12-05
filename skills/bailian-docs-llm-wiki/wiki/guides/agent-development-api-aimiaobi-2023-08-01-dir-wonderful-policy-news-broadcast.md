# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策-新闻播报是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组接口，用于获取热点新闻播报单，以及按自定义频道、热度权重和摘要风格生成播报内容。该目录包含三个接口：直接查询热榜播报单、提交自定义播报单异步任务、轮询任务结果。典型用法是先查询已有热榜数据，需要定制时再走"提交任务 → 轮询状态 → 按版本号取回结果"的异步链路。

## 接口清单与调用流程

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| GetHotTopicBroadcast | 同步查询完整播报单（热榜），支持分页与检索 | `aimiaobi:GetHotTopicBroadcast` / get |
| SubmitCustomHotTopicBroadcastJob | 提交自定义播报单生成任务，返回 TaskId | `aimiaobi:SubmitCustomHotTopicBroadcastJob` / create |
| GetCustomHotTopicBroadcastJob | 查询任务状态，成功后返回 HotTopicVersion | `aimiaobi:GetCustomHotTopicBroadcastJob` / get |

三者均不支持资源级授权（资源类型为"全部资源"），无条件关键字与关联操作。完整目录见 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md)。

推荐调用顺序：

1. 调用 `GetHotTopicBroadcast` 查看当前热榜话题、分类与地域分布，确定筛选条件。
2. 调用 `SubmitCustomHotTopicBroadcastJob` 传入播报配置，拿到 `Data.TaskId`。
3. 轮询 `GetCustomHotTopicBroadcastJob`，直到 `Status` 为终态。
4. 用返回的 `HotTopicVersion` 再次调用 `GetHotTopicBroadcast`，取回该版本的播报单内容。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，三个接口都需要。
- 返回体统一为 `PlainResult` 结构：`Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。判断成功请以 `Success` / `HttpStatusCode` 为准。

### GetHotTopicBroadcast

详见 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md)。

筛选与分页：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `HotTopicVersion` | string | 热点版本，如 `2024-10-11_13`；取自定义任务结果时填任务返回的版本号 |
| `Topics` | array\<string\> | 按热点主题筛选 |
| `Category` | string | 分类筛选 |
| `Locations` | array\<string\> | 地域 keyword 过滤，如 `重庆` |
| `LocationQuery` | string | 地域全文检索，如 `重庆 成都 浙江 杭州` |
| `Query` | string | 针对标题、热点摘要、地域的全文检索 |
| `Current` / `Size` | integer | 页码 / 每页大小 |
| `CalcTotalToken` | boolean | 是否计算总 Token 数，默认示例为 `false` |

内容配置（可选，用于在查询时即时定制输出）：

- `StepForNewsBroadcastContentConfig.Categories`：频道列表，如 `["科技","经济","时政","娱乐"]`。
- `StepForNewsBroadcastContentConfig.TopicCount`：话题数量。
- `StepForNewsBroadcastContentConfig.CustomHotValueWeights`：自定义热度权重，元素含 `Dimension`（维度 KEY，如 `views`）与 `Weight`。
- `StepForCustomSummaryStyleConfig`：`SummaryModel`（摘要模型）、`SummaryPrompt`（自定义 Prompt）、`SummaryImageCount`（配图数量）。

返回要点：`Data.Data[]` 为热点列表，每项含 `HotTopic`、`Category`、`HotValue` / `CustomHotValue`、`TextSummary` / `CustomTextSummary`、结构化 `Summary.Summaries[]`、`Images[]`、`Locations[]`、`Url`、`PubTime`，以及原始文章数组 `News[]`（标题、正文、来源 `Domain`、发布时间、评论等）。Token 统计分布在话题级 `InputToken` / `OutputToken`、摘要级 `Summary.InputToken` / `OutputToken`，以及全局 `Data.TotalTokenInfo`（`HotTopicCount`、`InputTokens`、`OutputTokens`、`WordCount`）。

### SubmitCustomHotTopicBroadcastJob

详见 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md)。

`HotTopicBroadcastConfig`（object，必填）下两个子配置均为必填：

- `StepForNewsBroadcastContentConfig`（必填）
  - `Categories`：频道列表，示例值 `科技`。
  - `CustomHotValueWeights`：`Dimension`、`DimensionName`、`Weight`。
  - `TopicCount`：话题数量，示例 `10`。
- `StepForCustomSummaryStyleConfig`（必填）
  - `SummaryModel`：摘要模型，文档示例为 `qwen-max`。
  - `SummaryPrompt`：自定义摘要 Prompt。
  - `SummaryImageCount`：配图数量，示例 `3`。

顶层可选参数：`HotTopicVersion`（基于指定热点版本生成）、`Topics`（话题筛选）。

返回仅含 `Data.TaskId`，不含播报内容。

### GetCustomHotTopicBroadcastJob

详见 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)。

请求参数：`WorkspaceId`（必填）、`TaskId`（必填，来自提交接口的返回值）。

返回 `Data`：

- `Status`：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELED`（取消）。
- `HotTopicVersion`：任务产出的热点版本号，用于回查播报单。
- `ErrorMessage`：失败原因。

## 使用方式

- 所有接口均可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例，无需手工计算签名，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetHotTopicBroadcast`。
- 生产环境建议使用阿里云 SDK（产品 `AiMiaoBi`，版本 `2023-08-01`），并为 RAM 用户/角色授予上表对应的 Action。
- 轮询实现建议：以固定间隔（如数秒）查询任务状态，命中 `SUCCESSED` 后读取 `HotTopicVersion`；命中 `FAILED` / `CANCELED` 时读取 `ErrorMessage` 并终止；对 `PENDING` / `RUNNING` / `SUSPENDED` 设置最大等待时间以避免无限轮询。

最小异步链路示意（伪代码）：

```text
taskId  = SubmitCustomHotTopicBroadcastJob(WorkspaceId, HotTopicBroadcastConfig).Data.TaskId
loop:
    r = GetCustomHotTopicBroadcastJob(WorkspaceId, taskId).Data
    if r.Status == "SUCCESSED": break
    if r.Status in ("FAILED", "CANCELED"): raise r.ErrorMessage
    sleep(interval)
result = GetHotTopicBroadcast(WorkspaceId, HotTopicVersion = r.HotTopicVersion, Size = 10)
```

## 限制与注意事项

- **分页失效**：`GetHotTopicBroadcast` 中传入 `Query` 或 `LocationQuery` 时，`Current` 不生效，需自行处理结果集截断逻辑。
- **废弃字段**：`GetHotTopicBroadcast` 的 `CustomHotValueWeights` 已标记 `deprecated`；自定义热度权重请通过 `SubmitCustomHotTopicBroadcastJob` 配置（该接口额外支持 `DimensionName`）。
- **Token 开销**：自定义摘要会消耗模型 Token。开启 `CalcTotalToken` 可通过 `TotalTokenInfo` 预估输入/输出 Token 与总字数，便于成本评估。
- **必填差异**：`StepForNewsBroadcastContentConfig` 与 `StepForCustomSummaryStyleConfig` 在查询接口中为可选，在提交任务接口中为必填，复用同一份配置对象时需注意校验。
- **错误码**：统一参见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。示例响应中的 `"Code": "NoData"` 仅为占位示例，不代表成功语义。

> **注意**：`GetCustomHotTopicBroadcastJob` 文档将 `TaskId` 标为必填，但描述中又写"TaskId 默认无需填写，系统将自动生成……相同 TaskId 表示同一组对话"，该说明疑为其他对话类接口的模板残留。实际调用请使用 `SubmitCustomHotTopicBroadcastJob` 返回的 `TaskId`。

> **注意**：任务成功状态在文档中拼写为 `SUCCESSED`（非 `SUCCESS` / `SUCCEEDED`），枚举匹配时请按原文字符串处理，避免硬编码常见拼写导致判断失败。

> **注意**：`GetCustomHotTopicBroadcastJob` 名为"获取任务结果"，但返回体只有 `Status`、`HotTopicVersion`、`ErrorMessage`，并不包含播报单正文；必须再用 `HotTopicVersion` 调用 `GetHotTopicBroadcast` 获取内容。

> **注意**：`SummaryImageCount` 在查询接口示例中为 `90`，在提交接口示例中为 `3`，两处示例值差异较大且文档未给出取值上限，建议以较小值试跑并结合实际返回图片数验证。

## 来源文档

- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


