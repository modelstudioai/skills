# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

本页汇总 AiMiaoBi（AI 全妙）`2023-08-01` 版本下「妙策-自定义话题」目录的 7 个 OpenAPI，覆盖热点推荐事件/观点查询、自定义热点话题分析、自定义选题视角分析与视角的查询、删除。分析类接口为 POST + SSE 流式返回（`task-started` / `task-finished` / `task-failed`），查询与删除类接口为同步返回。目录索引见 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

## 接口清单

| 接口 | 作用 | RAM Action / 访问级别 | 空间标识参数 |
| --- | --- | --- | --- |
| ListTopicRecommendEventList | 获取热点推荐事件列表（字符串数组） | `aimiaobi:ListTopicRecommendEventList` / list | AgentKey |
| ListTopicViewPointRecommendEventList | 获取指定热点事件的推荐观点列表 | `aimiaobi:ListTopicViewPointRecommendEventList` / list | AgentKey |
| RunCustomHotTopicAnalysis | 自定义热点话题分析（生成话题、参照文章、改写 Query） | `aimiaobi:RunCustomHotTopicAnalysis` / create | WorkspaceId |
| RunCustomHotTopicViewPointAnalysis | 自定义选题视角分析（生成观点、大纲、视角 ID） | `aimiaobi:RunCustomHotTopicViewPointAnalysis` / create | WorkspaceId |
| ListCustomViewPoints | 查询自定义视角及其任务状态、大纲 | `aimiaobi:ListCustomViewPoints` / list | AgentKey |
| DeleteCustomTopicByTopic | 按热点名称删除自定义热点事件 | `aimiaobi:DeleteCustomTopicByTopic` / delete | AgentKey |
| DeleteCustomTopicViewPointById | 按视角 ID 删除自定义选题视角 | `aimiaobi:DeleteCustomTopicViewPointById` / delete | AgentKey |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：同一目录内空间标识参数不统一——两个 `Run*` 分析接口使用 `WorkspaceId`（百炼业务空间 ID），其余查询/删除接口使用 `AgentKey`（形如 `xxxxx_p_efm`）。集成时需分别获取并传入，不能互换。

## 关键参数

### 分析类接口（POST）

请求语法：

```text
POST /quanmiao/miaoce/runCustomHotTopicAnalysis HTTP/1.1
POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis HTTP/1.1
```

[RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) 请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 用户输入 Prompt |
| AskUser | string | 否 | 模型反问内容（回填上一轮反问） |
| UserBack | string | 否 | 用户针对模型反问的输入 |
| ForceAnalysisExistsTopic | boolean | 否 | 重复话题是否强制分析并覆盖已有分析结果，默认 `false` |
| SessionId | string | 否 | 单次请求唯一标识 |
| TaskId | string | 否 | 整轮对话任务标识；默认由系统生成，后续任务传入相同 TaskId 表示同一组对话 |

[RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) 请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 自定义选题视角的 Prompt |
| AskUser / UserBack | string | 否 | 模型反问 / 用户反馈 |
| SearchQuery | string | 否 | 改写后的 Query（可复用话题分析返回的 `SearchQuery`） |
| SkipAskUser | boolean | 否 | 是否跳过反问，示例值 `true` |
| TopicId / Topic / TopicVersion / TopicSource | string | 否 | 热点主题 ID、主题名、版本、来源 |

两者返回结构一致（`CustomHoTTopicBaseLlmResponse`）：

- `Header`：`Event`（SSE 事件）、`ErrorCode`、`ErrorMessage`、`SessionId`、`OriginSessionId`、`TaskId`、`TraceId`。
- `Payload.Output`：`Text`（文本生成结果）、`Attitude`（选题视角/观点）、`TopicId`、`AsyncTaskId`、`AskUser`（反问列表）、`Articles`（参照文章：`Title`/`Content`/`Summary`/`Author`/`Source`/`PubTime`/`Url` 等）。
  - 话题分析额外返回 `SearchQuery`，文章对象含 `DocId`、`DocUuid`、`Tag`。
  - 视角分析额外返回 `CustomViewPointId`（用于后续查询/删除）。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。
- `RequestId`。

> **注意**：视角分析文档中 `Usage` 字段的描述被误写为「镜像是否已经运行在 ECS 实例中（instance/none）」，属文档错误；按示例与话题分析文档，该字段为 Token 用量统计对象。

### 查询类接口

分页统一采用 `NextToken` + `MaxResults`，返回 `TotalCount`、`NextToken`、`MaxResults`。

- `ListTopicRecommendEventList`：仅 `AgentKey` 必填；`Data` 为热点事件字符串数组。`MaxResults` 未标注默认值。
- `ListTopicViewPointRecommendEventList`：可选 `Id`（热点事件 ID）过滤；`MaxResults` 默认 5 条；`Data` 为热门观点字符串数组。
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md)：支持 `Topic`、`TopicId`、`Attitude` / `Attitudes`（观点及列表）、`CustomViewPointId` / `CustomViewPointIds` 过滤。`Data` 为对象数组，含 `Id`、`Attitude`、`AsyncTaskId`、`CreateTime`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage`，以及 `ViewPoints[].Point` / `Summary` / `Outlines[].Outline` / `Summary`。

任务状态双字段对照（`Status` 字符串 / `TaskStatus` 整型）：

| Status | TaskStatus | 含义 |
| --- | --- | --- |
| PENDING | 0 | 待执行 |
| RUNNING | 1 | 执行中 |
| SUCCESSED | 2 | 执行成功 |
| SUSPENDED | 3 | 暂停 |
| FAILED | 4 / 5 | 失败（4 可重试、5 不可重试） |
| CANCELED | 6 | 取消 |

> **注意**：`Status` 只有一个 `FAILED`，而 `TaskStatus` 区分可重试（4）与不可重试（5）。需要重试策略时应读取 `TaskStatus`，并结合 `TaskErrorMessage` 判断。另外该文档参数表将 `CreateUser` 标为 string，示例 JSON 中却是数字 `1`，解析时建议做兼容处理。

### 删除类接口

- `DeleteCustomTopicByTopic`：`AgentKey` + `Topic`（自定义主题名，必填）。
- `DeleteCustomTopicViewPointById`：`AgentKey` + `CustomViewPointId`（必填）。

两者返回 `PlainResult`：`Code`、`Data`（integer）、`HttpStatusCode`、`Message`、`RequestId`、`Success`。删除按名称/ID 定位，调用前建议先用对应 List 接口确认目标存在。

## 使用方式

1. **准备凭证与空间标识**：获取 AccessKey 用于签名，并分别获取 `AgentKey` 与百炼 `WorkspaceId`。可在 OpenAPI Explorer 中直接调试各接口并自动生成 SDK 示例代码，免去手工签名。
2. **选题**：调用 `ListTopicRecommendEventList` 拉取热点事件，再用事件 `Id` 调用 `ListTopicViewPointRecommendEventList` 获取推荐观点。
3. **话题分析**：以 `Prompt` 调用 `RunCustomHotTopicAnalysis`，按 SSE 事件消费流式结果；若返回 `AskUser` 反问，则在下一次请求中带上 `AskUser` + `UserBack`，并保持同一 `TaskId` 以归属同一组对话。记录返回的 `TopicId`、`SearchQuery`。
4. **视角分析**：将 `TopicId` / `Topic` / `SearchQuery` 传入 `RunCustomHotTopicViewPointAnalysis`；批量或自动化场景可设 `SkipAskUser=true` 跳过反问。记录返回的 `CustomViewPointId` 与 `AsyncTaskId`。
5. **轮询与消费结果**：用 `ListCustomViewPoints`（按 `CustomViewPointIds` 或 `TopicId` 过滤）查询任务状态，`TaskStatus=2` 后读取 `ViewPoints` 中的视角与大纲。
6. **清理**：不再需要的视角用 `DeleteCustomTopicViewPointById` 删除；整个自定义热点事件用 `DeleteCustomTopicByTopic` 按名称删除。

## 限制与注意事项

- **权限**：需为 RAM 用户/角色授予对应 `aimiaobi:*` Action；所有接口不支持资源级授权，授权范围只能是全部资源。
- **403 NoPermission**：两个 `Run*` 接口明确列出 `403 / NoPermission / You are not authorized to perform this action.`，排查方向为 `WorkspaceId` 赋值是否正确。其余接口错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。
- **覆盖风险**：`ForceAnalysisExistsTopic=true` 会覆盖已有话题分析结果，默认 `false`；生产环境慎开。
- **删除粒度不同**：热点事件按 `Topic` 名称删除（同名即命中），视角按 ID 删除；名称类删除需先确认唯一性。
- **分页**：`MaxResults` 仅在推荐观点接口标注默认 5，其他接口未给出默认值与上限，建议显式传值并以 `NextToken` 是否为空作为终止条件，不要依赖 `TotalCount` 计算页数。
- **异步语义**：分析接口返回 `AsyncTaskId`，SSE 的 `task-finished` 不代表视角生成任务已完成，最终结果需通过 `ListCustomViewPoints` 的任务状态确认。
- **字段语义差异**：`Attitude` 在话题分析文档中释义为「自定义选题视角」，在视角分析与视角列表中释义为「模型生成的观点」，跨接口透传时注意语义对齐。

## 来源文档

- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


