# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

妙策-选题热点是 AiMiaoBi（`2023-08-01`）API 下的一组接口，覆盖「热榜源 → 热点话题 → 多维视角 → 选题策划 → 导出」的完整链路。开发者可用它拉取头条/夸克/百度/新浪等三方热榜及聚合话题榜，围绕某个热点获取热门、时效性、新颖、网友四类视角，再生成并导出选题策划文档。除 `RunTopicSelectionMerge` 为 SSE 流式生成外，其余均为同步查询类接口。

## 接口总览

按调用顺序可分为四层，完整清单见 [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md)。

| 层级 | 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 数据源 | `ListHotSources` | 获取三方热榜源列表 | `aimiaobi:ListHotSources` / list |
| 数据源 | `ListHotNewsWithType` | 按新闻类别获取热点新闻列表 | `aimiaobi:ListHotNewsWithType` / list |
| 热点 | `ListHotTopics` | 获取热点话题列表（支持多条件筛选） | `aimiaobi:ListHotTopics` / list |
| 热点 | `GetTopicById` | 按 ID 获取单个热点事件详情 | `aimiaobi:GetTopicById` / get |
| 视角 | `ListHotViewPoints` | 热门视角（含观点占比、相关新闻） | `aimiaobi:ListHotViewPoints` / list |
| 视角 | `ListTimedViewAttitude` | 时效性视角（按发布时间组织） | `aimiaobi:ListTimedViewAttitude` / list |
| 视角 | `ListFreshViewPoints` | 新颖视角（直接返回视角+大纲） | `aimiaobi:ListFreshViewPoints` / list |
| 视角 | `ListWebReviewPoints` | 网友视角（含评论原文） | `aimiaobi:ListWebReviewPoints` / list |
| 策划 | `ListPlanningProposal` | 按视角类型获取选题策划列表 | `aimiaobi:ListPlanningProposal` / list |
| 策划 | `RunTopicSelectionMerge` | 多个选题视角融合为一个策划（SSE） | `aimiaobi:RunTopicSelectionMerge` / create |
| 导出 | `ExportHotTopicPlanningProposals` | 导出 word / xmind，返回临时 URL | `aimiaobi:ExportHotTopicPlanningProposals` / get |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 身份标识：AgentKey vs WorkspaceId

- 绝大多数接口使用 **`AgentKey`**（必填，形如 `xxxxx_p_efm`）作为业务空间唯一标识。
- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) 使用 **`WorkspaceId`**（必填）。

> **注意**：同一目录下的接口存在两套空间标识参数（`AgentKey` 与 `WorkspaceId`），且原始文档中指向的获取指引链接也不一致（部分指向 `get-accesskey-appid-and-agentkey`，部分指向全妙 PaaS AgentKey 获取指南）。集成时请以目标接口自身的参数表为准，不要复用同一个变量名传参。

### 热榜源与主题定位

`TopicSource` + `Topic` 是视角类、策划类、导出类接口的共同必填组合，用于唯一定位一个热点事件。

已枚举的热榜源取值：

| 取值 | 含义 |
| --- | --- |
| `Toutiao` | 头条 |
| `Quark` | 夸克 |
| `Baidu` | 百度 |
| `Sina` | 新浪 |
| `Custom` | 自定义主题 |
| `Aggregation` | 聚合后的全国热点话题榜 |

实际可用源建议运行时通过 `ListHotSources` 动态获取（返回 `Source`、`Description`、`Sort`、`Show`，其中 `Show=false` 表示不在控制台展示）。

> **注意**：[ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) 的请求参数说明只提到 `Aggregation` 并让开发者去查 `ListHotSources`，而其返回参数说明列出了上表 6 个固定值。两处描述口径不同，硬编码枚举有遗漏风险，推荐以 `ListHotSources` 结果为准。

### 分页

两种分页风格并存：

- **Token 分页**（`ListHotSources`、`ListHotTopics`、四个视角接口、`ListPlanningProposal`）：请求传 `NextToken` + `MaxResults`，响应回传 `NextToken`、`MaxResults`、`TotalCount`。`NextToken` 为空表示已到末页。
- **页码分页**（`ListHotNewsWithType`）：请求传 `Current`（当前页码）+ `Size`（每页记录数），响应中每个类别对象带 `TotalPages`。

### ListHotTopics 的筛选能力

| 参数 | 说明 |
| --- | --- |
| `Topics` / `TopicIds` | 按主题名称 / 主题 ID 数组精确筛选 |
| `TopicQuery` | 主题全文检索 |
| `TopicVersion` | 数据版本筛选（如 `2024-09-10_08`） |
| `WithNews` | 布尔，控制响应是否携带新闻 |
| `CustomField` | 自定义业务字段，keyword 精确匹配，长度上限 255 字符 |
| `CreateTimeStart` / `CreateTimeEnd` | 创建时间闭区间，格式 `yyyy-MM-dd HH:mm:ss` |

### 视角类型枚举 ViewPointType

`ListPlanningProposal`（必填）与 `ExportHotTopicPlanningProposals`（可选）共用：

`CustomViewPoints`（自定义视角）、`HotViewPoints`（热门视角）、`TimedViewPoints`（时效性视角）、`WebReviewPoints`（网友视角）、`FreshViewPoints`（新颖视角）。

选择 `CustomViewPoints` 时需配合 `CustomViewPointId` / `CustomViewPointIds` 指定自定义视角。

> **注意**：视角查询接口名为 `ListTimedViewAttitude`，但对应的 `ViewPointType` 枚举值是 `TimedViewPoints`（不是 `TimedViewAttitude`）。做接口名到枚举值的自动映射时会踩坑。

### 新闻类别 NewsType

`ListHotNewsWithType` 支持 `society`（社会时事）、`person`（人物新闻）、`government`（党政时事），可用 `NewsType` 单选或 `NewsTypes` 多选。

## 使用方式

### 典型调用链

```text
ListHotSources                     # 拿到可用 TopicSource
  └─ ListHotTopics                 # 拿到 Topic / Id / Version
       ├─ GetTopicById             # 需要结构化摘要与引用文章时
       ├─ ListHotViewPoints        # 热门视角
       ├─ ListTimedViewAttitude    # 时效性视角
       ├─ ListFreshViewPoints      # 新颖视角
       └─ ListWebReviewPoints      # 网友视角
            └─ ListPlanningProposal(ViewPointType=...)   # 生成/读取选题策划
                 ├─ RunTopicSelectionMerge(Topics=[...]) # 多视角融合
                 └─ ExportHotTopicPlanningProposals      # 导出 word/xmind
```

### 通用响应结构

查询类接口统一为 `Code` / `Data` / `HttpStatusCode` / `Message` / `RequestId` / `Success`，分页接口额外带 `NextToken` / `MaxResults` / `TotalCount`。判断成功请用 `Success` 字段，而非 `Code`。

> **注意**：多篇文档的正常返回示例中 `Code` 被填为 `"NoData"`（同时 `Success: true`、`Message: "success"`），这是示例占位值而非真实成功码；`ListHotNewsWithType` 的示例又写作 `"successful"`。不要把 `Code == "NoData"` 当作无数据判定条件。

### 视角数据结构差异

四类视角接口的 `Data` 元素结构并不统一：

- `ListHotViewPoints`：`Attitude` / `AttitudeType` / `Ratio` + `News[]`（新闻全文、配图、标签）+ `ViewPoints[]`
- `ListTimedViewAttitude`：`Attitude` / `Ratio` / `PubTime` / `Source` / `Title` / `Url` + `ViewPoints[]`（无 `News[]`，标题即观点）
- `ListWebReviewPoints`：`Attitude` / `Ratio` + `Comments[]`（`Username`、`Text`、`Source`、`Url`）+ `ViewPoints[]`
- `ListFreshViewPoints`：**直接**是 `{ Point, Summary, Outlines[] }`，没有外层观点包装

`ViewPoints[]` 与策划对象共享同一形态：`Point`（视角）、`Summary`（摘要）、`Outlines[{ Outline, Summary }]`（大纲及大纲摘要）。

### RunTopicSelectionMerge（SSE 流式）

请求：`WorkspaceId`（必填）、`Topics`（必填，`TopicSelection` 数组）、`Prompt`（可选，自定义融合 [prompt](prompt.md)，例如「请从 xxxx 的角度，分析 xxxx 事件」）。

响应为 `BaseLlmResponse` 分包结构：

- `Header.Event`：`task-started` / `task-finished` / `task-failed`
- `Header.SessionId` / `OriginSessionId` / `TaskId` / `TraceId` / `StatusCode` / `ErrorCode` / `ErrorMessage`
- `Payload.Output.Text`：增量文本；`Payload.Output.Topic`：融合后的 `TopicSelection`
- `Payload.Usage`：`InputTokens` / `OutputTokens` / `TotalTokens` / `TokenMap`
- `End`：布尔，标识响应包是否结束

消费端应以 `End == true` 或 `Event == task-finished` 作为终止条件，并对 `task-failed` 做重试/降级。

### 导出

`ExportHotTopicPlanningProposals` 的 `ExportType` 支持 `word` 与 `xmind`，可用 `Titles`、`ViewPointType`、`CustomViewPointIds` 过滤导出范围。返回 `Data` 是一个**可公开访问的 URL，一小时后失效**，需及时下载转存，不要长期缓存或对外分发该链接。

## 限制和注意事项

- **异步任务状态双字段**：`ListHotTopics` / `GetTopicById` 在自定义主题场景下同时返回字符串 `Status`（`PENDING` / `RUNNING` / `SUCCESSED` / `SUSPENDED` / `FAILED` / `CANCELED`）和整型 `TaskStatus`（0 待执行、1 执行中、2 成功、3 暂停「暂不使用」、4 失败、6 取消）。两者语义重叠，建议只用其中一个并做兼容映射；注意 `SUCCESSED` 是文档中的原始拼写。

  > **注意**：`TaskStatus` 的示例值在 `ListHotTopics` 中为 `26`、在 `GetTopicById` 中为 `14`，均超出文档定义的枚举范围，属示例占位错误，不可作为取值参考。

- **字段类型不一致**：`HotValue` 在 `ListHotTopics` 中标为 `integer`，在 `GetTopicById` 中标为 `long`；`DocUuid` 在 `ListHotNewsWithType` 中为 string，而 `ListHotViewPoints` 的示例里写成数字 `123456`。反序列化时建议按字符串/宽整型宽松处理。
- **时间格式不统一**：`ListHotTopics` 的 `CreateTime` 与筛选参数为 `yyyy-MM-dd HH:mm:ss`；`ListHotViewPoints` 的 `PubTime` 为 `YYYY-MM-dd HH:mm:ss`；`ListTimedViewAttitude` 的 `PubTime` 示例仅到分钟（`2024-01-22 10:29`）。解析需容错。
- **权限错误**：`RunTopicSelectionMerge` 明确列出 HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`），排查方向是 `WorkspaceId` 赋值是否正确。其余接口的错误码统一查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **调试与 SDK**：所有接口均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例代码，免去手工签名。
- **前端嵌入**：全妙产品支持 iframe 嵌入，若只需界面集成而非 API 编排，可参考「客户对接\_全妙公有云 iframe 定制方案」。
- **自定义主题场景**：`AsyncTaskId`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage` 仅在 `TopicSource=Custom` 时有意义，三方热榜场景下应忽略。

## 来源文档

- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtopicselectionmerge)
- [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics)
- [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhottopics)
- [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotnewswithtype)
- [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotsources)
- [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicbyid)
- [ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotviewpoints)
- [ListTimedViewAttitude - 获取时效性视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listtimedviewattitude-87c50823d6877c36.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtimedviewattitude)
- [ListFreshViewPoints - 获取新颖视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listfreshviewpoints-5ac76a5b6c3f4436.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listfreshviewpoints)
- [ListWebReviewPoints - 获取网友视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listwebreviewpoints-3943abfd6701e5cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwebreviewpoints)
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)


