# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

本页汇总 AiMiaoBi（2023-08-01）产品下「妙策-自定义话题」目录的全部 OpenAPI，覆盖自定义热点话题分析、选题视角分析，以及热点事件、推荐观点、自定义视角的查询与删除。这些接口用于在百炼全妙解决方案中构建「热点发现 → 话题分析 → 选题视角生成 → 内容管理」的写作辅助链路。接口清单见 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

## 接口清单与能力

| 接口 | 作用 | RAM Action 访问级别 | 业务空间参数 |
| --- | --- | --- | --- |
| RunCustomHotTopicAnalysis | 自定义热点话题分析（生成话题、检索参照文章、可反问） | `aimiaobi:RunCustomHotTopicAnalysis`（create） | WorkspaceId |
| RunCustomHotTopicViewPointAnalysis | 自定义选题视角分析（生成观点、视角 ID） | `aimiaobi:RunCustomHotTopicViewPointAnalysis`（create） | WorkspaceId |
| ListTopicRecommendEventList | 获取热点推荐事件列表 | list | AgentKey |
| ListTopicViewPointRecommendEventList | 获取指定热点事件的推荐观点列表 | list | AgentKey |
| ListCustomViewPoints | 获取自定义视角列表（含任务状态、大纲） | list | AgentKey |
| DeleteCustomTopicByTopic | 按热点名称删除自定义热点事件 | delete | AgentKey |
| DeleteCustomTopicViewPointById | 按视角 ID 删除自定义选题视角 | delete | AgentKey |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：两个 `Run*` 分析类接口使用 `WorkspaceId`（百炼业务空间 ID），而列表/删除类接口使用 `AgentKey`（形如 `xxxxx_p_efm`）。两者不是同一个标识，混用会导致 `403 NoPermission`，接入时需分别获取并配置。

## 关键参数

### 分析类接口（POST，SSE 流式返回）

请求语法：

```text
POST /quanmiao/miaoce/runCustomHotTopicAnalysis HTTP/1.1
POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis HTTP/1.1
```

[RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) 请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识 |
| Prompt | string | 是 | 用户输入 Prompt |
| AskUser | string | 否 | 模型反问内容（回填上一轮反问） |
| UserBack | string | 否 | 用户针对模型反问的输入 |
| ForceAnalysisExistsTopic | boolean | 否 | 话题重复时是否强制分析并覆盖已有结果，默认示例 `false` |
| SessionId | string | 否 | 单次请求唯一标识 |
| TaskId | string | 否 | 整轮对话任务标识；默认由系统生成，后续任务传相同 TaskId 表示同一组对话 |

[RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) 请求参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识 |
| Prompt | string | 是 | 自定义选题视角的 Prompt |
| AskUser / UserBack | string | 否 | 模型反问 / 用户反馈 |
| SearchQuery | string | 否 | 改写后的 Query（可复用话题分析返回的 `SearchQuery`） |
| SkipAskUser | boolean | 否 | 是否跳过反问，一次性出结果 |
| TopicId / Topic / TopicVersion / TopicSource | string | 否 | 热点主题 ID、名称、版本、来源 |

两者返回结构一致（`CustomHoTTopicBaseLlmResponse`）：

- `Header`：`Event`（`task-started` / `task-finished` / `task-failed`）、`ErrorCode`、`ErrorMessage`、`SessionId`、`OriginSessionId`、`TaskId`、`TraceId`。
- `Payload.Output`：`Text`（文本生成结果）、`Attitude`（选题视角/观点）、`TopicId`、`AsyncTaskId`、`AskUser`（反问列表）、`Articles`（参照文章：`Title`、`Content`、`Summary`、`Author`、`Source`、`PubTime`、`Url` 等）。话题分析额外返回 `SearchQuery`（Query 改写结果）与文章的 `DocId`/`DocUuid`/`Tag`；视角分析额外返回 `CustomViewPointId`。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。
- `RequestId`。

> **注意**：视角分析文档中 `Usage` 字段的描述误写为「镜像是否已经运行在 ECS 实例中」，属文档串写错误。按字段名与示例，`Usage` 实际为 Token 用量统计（InputTokens/OutputTokens/TotalTokens），请以话题分析文档的定义为准。

### 查询与删除类接口

分页统一使用 `NextToken` + `MaxResults`，返回 `NextToken`、`MaxResults`、`TotalCount`。

- `ListTopicRecommendEventList`：仅 `AgentKey` 必填，`Data` 为热点事件字符串数组。
- `ListTopicViewPointRecommendEventList`：可选 `Id`（热点事件 ID）过滤，`MaxResults` 默认 5 条，`Data` 为热门观点字符串数组。
- `ListCustomViewPoints`：支持 `Topic`、`TopicId`、`Attitude` / `Attitudes`（观点及列表）、`CustomViewPointId` / `CustomViewPointIds` 过滤；返回对象含 `Id`、`Attitude`、`AsyncTaskId`、`CreateTime`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage` 及 `ViewPoints`（`Point`、`Summary`、`Outlines[].Outline/Summary`）。详见 [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md)。
- `DeleteCustomTopicByTopic`：必填 `AgentKey` + `Topic`（按名称删除，非 ID）。
- `DeleteCustomTopicViewPointById`：必填 `AgentKey` + `CustomViewPointId`。删除类返回 `PlainResult`，`Data` 为 integer（受影响数量语义），配合 `Success`、`Code`、`HttpStatusCode`、`Message`、`RequestId` 判断结果。

任务状态字段有两套表达，需按用途选择：

| Status（字符串） | TaskStatus（整数） | 含义 |
| --- | --- | --- |
| PENDING | 0 | 待执行 |
| RUNNING | 1 | 执行中 |
| SUCCESSED | 2 | 执行成功 |
| SUSPENDED | 3 | 暂停 |
| FAILED | 4 / 5 | 执行失败（4 可重试、5 不可重试） |
| CANCELED | 6 | 任务取消 |

> **注意**：`Status` 无法区分「可重试失败」与「不可重试失败」，重试逻辑请依据 `TaskStatus`（4/5）判断，并读取 `TaskErrorMessage`。另外 `ListCustomViewPoints` 文档中 `CreateUser` 声明为 string，但返回示例为数字 `1`，解析时应做兼容处理。

## 使用方式

1. **准备凭证与空间标识**：获取 AccessKey、AppId 与 AgentKey（列表/删除类）以及 WorkspaceId（分析类）。
2. **调试与生成 SDK**：在 OpenAPI Explorer 中直接运行接口（如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunCustomHotTopicAnalysis`），免签名计算，成功后可自动生成 SDK 示例代码。
3. **典型编排**：
   - `ListTopicRecommendEventList` 拉取热点事件 → `ListTopicViewPointRecommendEventList`（传 `Id`）获取该事件的推荐观点；
   - `RunCustomHotTopicAnalysis` 传入 `Prompt` 做话题分析，从返回中取 `TopicId`、`SearchQuery`；
   - `RunCustomHotTopicViewPointAnalysis` 传入 `TopicId`/`Topic` 与 `SearchQuery` 生成选题视角，取 `CustomViewPointId`；
   - `ListCustomViewPoints` 按 `TopicId` 或 `CustomViewPointIds` 轮询 `TaskStatus`，成功后读取 `ViewPoints` 与 `Outlines`；
   - 不再需要时用 `DeleteCustomTopicViewPointById`（按 ID）或 `DeleteCustomTopicByTopic`（按名称）清理。
4. **多轮反问处理**：分析接口返回 `Payload.Output.AskUser` 时，将反问内容填入下一次请求的 `AskUser`，用户回答填入 `UserBack`，并沿用同一 `TaskId` 保持对话上下文；不需要交互时对话题分析可省略、对视角分析可设 `SkipAskUser=true`。
5. **流式消费**：按 `Header.Event` 处理生命周期，`task-started` 开始、`task-finished` 结束、`task-failed` 失败（读 `ErrorCode`/`ErrorMessage`）；异步场景可用 `AsyncTaskId` 关联后续查询。

## 限制和注意事项

- **权限**：所有接口需在 RAM 策略中授予对应 `aimiaobi:*` Action；分析类接口返回 `403 NoPermission`（`You are not authorized to perform this action.`）时优先检查 `WorkspaceId` 赋值。
- **覆盖风险**：`ForceAnalysisExistsTopic=true` 会覆盖已有话题分析结果；`DeleteCustomTopicByTopic` 按名称匹配删除，名称重复或宽泛时可能误删，建议先用列表接口确认。
- **分页**：`MaxResults` 仅在 `ListTopicViewPointRecommendEventList` 中明确默认 5 条，其余接口未标注默认值与上限，建议显式传值并以 `NextToken` 是否为空作为终止条件，不要依赖 `TotalCount` 计算页数。
- **返回类型差异**：两个 `ListTopic*` 接口的 `Data` 是字符串数组（事件名/观点文本），不含 ID 等结构化字段；需要 ID、任务状态、大纲时使用 `ListCustomViewPoints`。
- **成功判定**：查询/删除类以 `Success` 为准，示例中 `Code` 为 `NoData` 但 `Success=true`，不要单凭 `Code` 字符串判失败。
- **错误码**：完整列表见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **计量**：分析类接口按 `Usage.TotalTokens` 统计模型消耗，长 Prompt 与大量参照文章会显著增加 Token 用量。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


