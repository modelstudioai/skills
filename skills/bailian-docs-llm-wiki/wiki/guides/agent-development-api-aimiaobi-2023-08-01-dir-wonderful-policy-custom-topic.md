# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

本页面汇总 AiMiaoBi（`2023-08-01`）妙策「自定义话题」目录下的全部 API，覆盖热点事件推荐、自定义话题分析、选题视角分析与视角/话题的查询删除。这组接口用于在百炼业务空间内围绕自定义热点主题生成分析文本、参考文章与选题视角，属于全妙解决方案产品的应用开发能力。完整接口清单见 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 | 空间标识参数 |
| --- | --- | --- | --- |
| `ListTopicRecommendEventList` | 获取热点推荐事件列表 | `aimiaobi:ListTopicRecommendEventList` / list | `AgentKey` |
| `ListTopicViewPointRecommendEventList` | 获取热点事件推荐观点列表 | `aimiaobi:ListTopicViewPointRecommendEventList` / list | `AgentKey` |
| `RunCustomHotTopicAnalysis` | 自定义热点话题分析（SSE） | `aimiaobi:RunCustomHotTopicAnalysis` / create | `WorkspaceId` |
| `RunCustomHotTopicViewPointAnalysis` | 自定义选题视角分析（SSE） | `aimiaobi:RunCustomHotTopicViewPointAnalysis` / create | `WorkspaceId` |
| `ListCustomViewPoints` | 获取自定义视角列表 | `aimiaobi:ListCustomViewPoints` / list | `AgentKey` |
| `DeleteCustomTopicByTopic` | 按热点名称删除自定义热点事件 | `aimiaobi:DeleteCustomTopicByTopic` / delete | `AgentKey` |
| `DeleteCustomTopicViewPointById` | 按 ID 删除自定义选题视角 | `aimiaobi:DeleteCustomTopicViewPointById` / delete | `AgentKey` |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：同一目录下两类接口的空间标识参数不一致——查询/删除类使用 `AgentKey`（示例 `xxxxx_p_efm`），两个 `Run*` 分析类使用 `WorkspaceId`。集成时需分别获取并传入，不要混用；`Run*` 接口传错 `WorkspaceId` 会返回 HTTP 403 `NoPermission`。

## 关键参数

### 分析类接口（POST + SSE）

请求语法：

```text
POST /quanmiao/miaoce/runCustomHotTopicAnalysis HTTP/1.1
POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis HTTP/1.1
```

[RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) 请求参数：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识 |
| `Prompt` | string | 是 | 用户输入 Prompt |
| `AskUser` | string | 否 | 模型反问内容（回填上一轮反问） |
| `UserBack` | string | 否 | 用户针对模型反问的输入 |
| `ForceAnalysisExistsTopic` | boolean | 否 | 重复话题是否强制分析并覆盖已有结果，默认 `false` |
| `SessionId` | string | 否 | 单次请求唯一标识 |
| `TaskId` | string | 否 | 整轮对话任务标识，默认由系统生成；后续任务传相同 `TaskId` 表示同一组对话 |

[RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) 请求参数：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识 |
| `Prompt` | string | 是 | 自定义选题视角的 Prompt |
| `AskUser` / `UserBack` | string | 否 | 模型反问 / 用户反馈 |
| `SearchQuery` | string | 否 | 改写后的 Query |
| `SkipAskUser` | boolean | 否 | 是否跳过反问环节 |
| `TopicId` / `Topic` / `TopicVersion` / `TopicSource` | string | 否 | 热点主题 ID、名称、版本、来源 |

两者响应结构一致（`CustomHoTTopicBaseLlmResponse`）：

- `Header`：`Event`（`task-started` / `task-finished` / `task-failed`）、`ErrorCode`、`ErrorMessage`、`SessionId`、`OriginSessionId`、`TaskId`、`TraceId`。
- `Payload.Output`：`Text`（生成文本）、`Attitude`（选题视角/观点）、`TopicId`、`AsyncTaskId`、`AskUser[]`（反问列表）、`Articles[]`（参考文章：`Title`、`Content`、`Summary`、`Author`、`Source`、`PubTime`、`Url`）。话题分析额外返回 `SearchQuery`（query 改写结果）及文章的 `DocId`、`DocUuid`、`Tag`；视角分析额外返回 `CustomViewPointId`。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。

### 查询类接口（分页）

三个 List 接口统一使用 `NextToken` + `MaxResults` 游标分页，响应含 `TotalCount`、`MaxResults`、`NextToken`。

- `ListTopicRecommendEventList`：仅 `AgentKey` 必填，`Data` 为热点事件字符串数组。
- `ListTopicViewPointRecommendEventList`：可用 `Id`（热点事件 ID）过滤，`MaxResults` 默认 5 条，`Data` 为热门观点字符串数组。
- `ListCustomViewPoints`：支持 `Topic`、`TopicId`、`Attitude` / `Attitudes[]`、`CustomViewPointId` / `CustomViewPointIds[]` 多条件筛选；`Data` 为对象数组，含 `Id`、`Attitude`、`AsyncTaskId`、`CreateTime`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage` 以及 `ViewPoints[]`（`Point`、`Summary`、`Outlines[].Outline/Summary`）。详见 [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md)。

任务状态有两套表示，需按字段区分：

| `TaskStatus`（integer） | `Status`（string） |
| --- | --- |
| 0 待执行 | `PENDING` |
| 1 执行中 | `RUNNING` |
| 2 执行成功 | `SUCCESSED` |
| 3 暂停 | `SUSPENDED` |
| 4 执行失败-可重试 / 5 执行失败-不可重试 | `FAILED` |
| 6 任务取消 | `CANCELED` |

### 删除类接口

- `DeleteCustomTopicByTopic`：必填 `AgentKey` + `Topic`（按名称删除，非 ID）。
- `DeleteCustomTopicViewPointById`：必填 `AgentKey` + `CustomViewPointId`。

两者返回 `PlainResult`：`Code`、`Data`（integer）、`HttpStatusCode`、`Message`、`RequestId`、`Success`。

## 使用方式

1. 准备凭证与空间标识：查询/删除类取 `AgentKey`，分析类取 `WorkspaceId`。
2. 在 OpenAPI Explorer 中调试任一接口（如 `AiMiaoBi/2023-08-01/RunCustomHotTopicAnalysis`），可免签名计算并自动生成 SDK 示例代码。
3. 典型调用链：
   - `ListTopicRecommendEventList` 拿到候选热点 → `ListTopicViewPointRecommendEventList`（传 `Id`）拿到该事件的推荐观点。
   - `RunCustomHotTopicAnalysis` 提交 `Prompt` 做话题分析，从响应取 `TopicId`、`SearchQuery`、`Articles`。
   - `RunCustomHotTopicViewPointAnalysis` 传入 `TopicId` / `Topic` 与视角 `Prompt`，得到 `Attitude` 与 `CustomViewPointId`。
   - `ListCustomViewPoints` 轮询 `TaskStatus` / `Status` 直到成功，读取 `ViewPoints` 与大纲。
   - 不再需要时用 `DeleteCustomTopicViewPointById`、`DeleteCustomTopicByTopic` 清理。
4. 多轮交互：模型返回 `AskUser[]` 时，下一次请求把反问填入 `AskUser`、用户回答填入 `UserBack`，并保持同一 `TaskId`；不需要澄清时对视角分析设置 `SkipAskUser=true`。
5. 流式处理：按 `Header.Event` 判断 `task-started` / `task-finished` / `task-failed`，失败时读取 `ErrorCode`、`ErrorMessage`，并用 `TraceId`、`RequestId` 排查。

## 限制和注意事项

- 分析类接口为异步 + SSE 语义，返回 `AsyncTaskId`；不要以单次 HTTP 返回作为最终结果，应结合 `ListCustomViewPoints` 的任务状态判断完成。
- 重复话题默认不覆盖，需显式设置 `ForceAnalysisExistsTopic=true` 才会重新分析并覆盖已有话题分析结果。
- `DeleteCustomTopicByTopic` 以话题名称为键，同名话题存在误删风险；删除视角建议优先使用 ID 方式。
- 分页接口需用返回的 `NextToken` 继续拉取，`MaxResults` 仅为期望上限（`ListTopicViewPointRecommendEventList` 默认 5）。
- 权限需在 RAM 策略 `Action` 中授予对应 `aimiaobi:*` 权限点；由于不支持资源级授权，授权范围即全部资源，谨慎分配 delete/create 级别权限。
- 错误码统一参见 AiMiaoBi `2023-08-01` 错误中心；文档中明确列出的仅 `403 NoPermission`（提示检查 `workspaceId` 赋值）。

> **注意**：`RunCustomHotTopicViewPointAnalysis` 返回参数表中 `Usage` 字段的描述被写为「镜像是否已经运行在 ECS 实例中（instance/none）」，与其子字段 `InputTokens` / `OutputTokens` / `TotalTokens` 及示例明显不符，应为 Token 用量统计，属文档串写错误。

> **注意**：多个接口的成功示例中 `Code` 取值为 `NoData` 而 `Message` 为 `success`、`Success` 为 `true`，示例值不自洽。判断调用结果请以 `Success` 与 `HttpStatusCode` 为准，不要依赖 `Code == "NoData"`。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


