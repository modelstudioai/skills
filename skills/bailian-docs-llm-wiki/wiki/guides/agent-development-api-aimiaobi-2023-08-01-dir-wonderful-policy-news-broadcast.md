# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策-新闻播报是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组热点播报单接口，提供热榜播报单查询与自定义播报单的异步生成能力。开发者既可以直接读取已生成的完整播报单（含话题、摘要、配图、原始新闻），也可以按频道、热度权重和摘要风格提交自定义任务，再轮询获取结果。三个接口均以 `WorkspaceId` 作为业务空间隔离维度。

## 接口总览

根据 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) 目录，本模块包含以下 API：

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GetHotTopicBroadcast | 查询完整播报单（热榜） | `aimiaobi:GetHotTopicBroadcast` | get |
| SubmitCustomHotTopicBroadcastJob | 提交自定义播报单任务 | `aimiaobi:SubmitCustomHotTopicBroadcastJob` | create |
| GetCustomHotTopicBroadcastJob | 获取自定义播报单任务结果 | `aimiaobi:GetCustomHotTopicBroadcastJob` | get |

三者均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。RAM 策略中直接使用上表 Action 即可。

## 使用方式

### 路径一：直接查询热榜播报单

调用 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md)，同步返回播报单列表。适用于展示既有热榜内容、按地域或关键词检索的场景。

### 路径二：异步生成自定义播报单

1. 调用 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) 提交配置，返回 `Data.TaskId`。
2. 用该 `TaskId` 轮询 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)，直到 `Status` 进入终态。
3. 任务成功后返回 `HotTopicVersion`，将其作为 `GetHotTopicBroadcast` 的 `HotTopicVersion` 入参，拉取完整播报单内容。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELED`（取消）。失败时读取 `Data.ErrorMessage`。

> **注意**：成功状态的字面量为 `SUCCESSED`（非标准拼写 `SUCCEEDED`），代码中做字符串比较时请以文档枚举为准，不要自行"纠正"。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，三个接口均需传入。

### GetHotTopicBroadcast 请求参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| HotTopicVersion | string | 热点版本，如 `2024-10-11_13`；用于定位某次生成的播报单 |
| Topics | array\<string\> | 按热点主题筛选 |
| Category | string | 分类筛选 |
| Locations | array\<string\> | 地域 keyword 过滤，如 `重庆` |
| LocationQuery | string | 地域全文检索，如 `重庆 成都 浙江 杭州` |
| Query | string | 针对标题、热点摘要、地域的全文检索 |
| Size / Current | integer | 每页大小 / 当前页码 |
| CalcTotalToken | boolean | 是否计算总 Token 数，默认示例为 `false` |
| StepForNewsBroadcastContentConfig | object | 播报单内容配置：`Categories`、`TopicCount`、`CustomHotValueWeights` |
| StepForCustomSummaryStyleConfig | object | 输出风格配置：`SummaryModel`、`SummaryPrompt`、`SummaryImageCount` |

> **注意**：`LocationQuery` 或 `Query` 存在时，`Current`（分页页码）不生效。需要分页遍历的场景请改用 `Locations` 等 keyword 过滤参数。

> **注意**：`StepForNewsBroadcastContentConfig.CustomHotValueWeights` 在 GetHotTopicBroadcast 中已标记 `deprecated`，但在 SubmitCustomHotTopicBroadcastJob 中仍是有效参数（且多了 `DimensionName` 字段）。自定义热度权重请在提交任务时配置，不要在查询接口中依赖该字段。

### SubmitCustomHotTopicBroadcastJob 请求参数

- `HotTopicBroadcastConfig`（object，必填），包含两个必填子对象：
  - `StepForNewsBroadcastContentConfig`（必填）
    - `Categories`：频道列表，如 `科技`、`经济`、`时政`、`娱乐`
    - `TopicCount`：话题数量，如 `10`
    - `CustomHotValueWeights`：数组，元素含 `Dimension`（维度 KEY，如 `views`）、`DimensionName`、`Weight`
  - `StepForCustomSummaryStyleConfig`（必填）
    - `SummaryModel`：摘要模型，文档示例为 `qwen-max`
    - `SummaryPrompt`：自定义摘要 Prompt
    - `SummaryImageCount`：摘要配图数量，示例 `3`
- `HotTopicVersion`（string，可选）、`Topics`（array，可选）

虽然两个 Config 对象本身必填，其内部字段均为可选，可只传空对象走默认配置。

### 返回结构要点

`GetHotTopicBroadcast` 的 `Data.Data[]` 为热点列表，单个热点包含：

- 标识与热度：`Id`、`HotTopic`、`HotTopicVersion`、`Category`、`HotValue`、`CustomHotValue`
- 摘要：`TextSummary`（文本摘要）、`CustomTextSummary`（自定义风格摘要）、`Summary.Summaries[]`（结构化 `Title` + `Summary`）
- 素材：`Images[].Url`、`Locations[]`、`Url`（热榜链接）、`PubTime`、`CreateTime`
- 原始新闻：`News[]`，含 `Title`、`Content`、`Summary`、`Author`、`Domain`、`Website`、`PubTime`、`ImgList`、`Comments[]`、`AnalysisCategory`、`AnalysisTopic` 等
- Token 计量：热点级 `InputToken` / `OutputToken`，摘要级 `Summary.InputToken` / `OutputToken`

分页与成本预估：`Data.TotalCount` 为总数；`Data.TotalTokenInfo` 给出 `HotTopicCount`、`InputTokens`、`OutputTokens`、`WordCount`，可用于生成前的成本估算（需 `CalcTotalToken=true`）。

所有接口共享外层字段：`Code`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。判断成功请以 `Success` / `HttpStatusCode` 为准。

> **注意**：文档示例中 `Code` 取值为 `NoData`，同时 `Success` 为 `true`、`Message` 为 `success`，示例值之间不自洽。不要把 `Code == "NoData"` 当作成功判据，也不要据此判定无数据；建议以 `Success` 布尔值和 `Data` 是否为空联合判断。

## 限制与注意事项

- **分页失效条件**：全文检索类参数（`Query`、`LocationQuery`）会禁用 `Current`，见上文说明。
- **废弃字段**：查询接口的 `CustomHotValueWeights` 已废弃，新代码请迁移到提交任务接口。
- **TaskId 语义**：GetCustomHotTopicBroadcastJob 文档对 `TaskId` 的说明为"默认无需填写，系统将自动生成；相同 TaskId 表示同一组对话"，但该参数在请求表中标记为**必填**。实际调用必须传入 Submit 接口返回的 `TaskId`，该段说明疑似复用了其他接口的模板，勿据此省略参数。
- **结果获取分离**：GetCustomHotTopicBroadcastJob 仅返回 `Status`、`HotTopicVersion`、`ErrorMessage`，**不返回播报单正文**。必须再调 GetHotTopicBroadcast 并带上 `HotTopicVersion` 才能拿到内容。
- **模型选择**：`SummaryModel` 为自由字符串，文档仅在提交接口给出 `qwen-max` 示例，查询接口示例为占位文本。可用模型清单需参考百炼模型列表，不要硬编码未经确认的模型名。
- **调试与 SDK**：三个接口均可在 OpenAPI Explorer 直接运行并自动生成 SDK 示例，免去手工签名：
  - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetHotTopicBroadcast`
  - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitCustomHotTopicBroadcastJob`
  - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetCustomHotTopicBroadcastJob`
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **轮询建议**：文档未给出任务超时与轮询间隔约束，实现时请自行设置退避策略与最大等待时间，并对 `SUSPENDED`、`CANCELED` 等非典型终态做兜底处理。

## 来源文档

- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


