# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

本页汇总 AiMiaoBi（2023-08-01 版本）「妙策-自定义话题」目录下的 7 个 OpenAPI 接口，覆盖自定义热点话题分析、选题视角分析、热点事件/观点推荐查询以及自定义话题与视角的删除操作。这些接口用于在百炼全妙解决方案中构建"热点发现 → 话题分析 → 选题视角生成 → 内容管理"的自动化链路。接口分为两类：`Run*` 为 SSE 流式的大模型分析接口（使用 `WorkspaceId`），`List*`/`Delete*` 为普通 RPC 风格的数据管理接口（使用 `AgentKey`）。

## 接口总览

目录索引见 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

| 接口 | 作用 | 访问级别 | 空间标识参数 |
| --- | --- | --- | --- |
| RunCustomHotTopicAnalysis | 自定义热点话题分析（流式） | create | WorkspaceId |
| RunCustomHotTopicViewPointAnalysis | 自定义选题视角分析（流式） | create | WorkspaceId |
| ListTopicRecommendEventList | 获取热点推荐事件列表 | list | AgentKey |
| ListTopicViewPointRecommendEventList | 获取热点事件推荐观点列表 | list | AgentKey |
| ListCustomViewPoints | 获取自定义视角列表（含大纲、任务状态） | list | AgentKey |
| DeleteCustomTopicByTopic | 按热点名称删除自定义热点事件 | delete | AgentKey |
| DeleteCustomTopicViewPointById | 按 ID 删除自定义选题视角 | delete | AgentKey |

所有接口的 RAM 授权资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。Action 命名规则为 `aimiaobi:<接口名>`。

## 分析类接口（SSE 流式）

### RunCustomHotTopicAnalysis

请求语法：`POST /quanmiao/miaoce/runCustomHotTopicAnalysis`

关键请求参数（详见 [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 用户输入的 Prompt |
| AskUser | string | 否 | 上一轮模型反问内容 |
| UserBack | string | 否 | 用户针对模型反问的回复 |
| ForceAnalysisExistsTopic | boolean | 否 | 话题重复时是否强制重新分析并覆盖已有结果 |
| SessionId | string | 否 | 单次请求唯一标识 |
| TaskId | string | 否 | 整轮对话任务标识；不填由系统生成，多次请求填相同值表示同一组对话 |

多轮交互模式：响应 `Payload.Output.AskUser` 返回反问列表时，下一次请求把反问填入 `AskUser`、用户答复填入 `UserBack`，并复用 `TaskId` 保持上下文。

### RunCustomHotTopicViewPointAnalysis

请求语法：`POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis`

关键请求参数（详见 [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 自定义选题视角的 Prompt |
| SkipAskUser | boolean | 否 | 是否跳过反问环节（一次性出结果时置 true） |
| AskUser / UserBack | string | 否 | 反问与用户反馈，用于多轮 |
| SearchQuery | string | 否 | 改写后的检索 Query |
| TopicId / Topic / TopicVersion / TopicSource | string | 否 | 关联的热点主题 ID、名称、版本与来源 |

### 统一的流式响应结构

两个 `Run*` 接口共用 `CustomHoTTopicBaseLlmResponse`：

- `Header`：`Event`（SSE 事件：`task-started` 开始 / `task-finished` 结束 / `task-failed` 失败）、`SessionId`、`OriginSessionId`、`TaskId`、`TraceId`、`ErrorCode`、`ErrorMessage`。
- `Payload.Output`：
  - `Text`：文本生成结果；
  - `Attitude`：选题视角/观点（视角分析接口中为模型生成的观点）；
  - `TopicId`：话题 ID；`CustomViewPointId`：自定义视角 ID（仅视角分析接口）；
  - `SearchQuery`：query 改写结果（仅话题分析接口）；
  - `AsyncTaskId`：异步任务 ID，可用于后续通过 `ListCustomViewPoints` 查询任务状态；
  - `AskUser`：反问列表；
  - `Articles`：参考文章列表，字段含 `Title`、`Author`、`Content`、`Summary`、`Source`、`PubTime`、`Url`，话题分析接口额外返回 `DocId`、`DocUuid`、`Tag`。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。
- `RequestId`：请求 ID。

## 查询与管理类接口

### 分页约定

`List*` 接口统一采用 Token 分页：请求传 `MaxResults`（`ListTopicViewPointRecommendEventList` 默认 5 条）与 `NextToken`；响应返回 `Data`、`MaxResults`、`NextToken`、`TotalCount`。当 `NextToken` 非空时继续翻页。

- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md)：`Data` 为热点事件字符串数组。
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md)：可选 `Id`（热点事件 ID）过滤，`Data` 为热门观点字符串数组。

### ListCustomViewPoints

支持按 `Topic`、`TopicId`、`Attitude` / `Attitudes`（观点列表）、`CustomViewPointId` / `CustomViewPointIds`（视角 ID 列表）组合过滤，详见 [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md)。

`Data` 为对象数组，单条记录包含：

- `Id`：自定义视角 ID；`Attitude`：观点；`CreateTime`、`CreateUser`；
- `AsyncTaskId`：分析该视角的异步任务 ID；
- `Status`：`PENDING` / `RUNNING` / `SUCCESSED` / `SUSPENDED` / `FAILED` / `CANCELED`；
- `TaskStatus`：数值状态，0 待执行、1 执行中、2 成功、3 暂停、4 失败可重试、5 失败不可重试、6 取消；
- `TaskErrorMessage`：失败原因；
- `ViewPoints[]`：`Point`（生成的视角）、`Summary`（摘要）、`Outlines[]`（`Outline` 大纲 + `Summary` 大纲摘要）。

轮询建议：以 `AsyncTaskId` 或 `CustomViewPointId` 查询，`TaskStatus` 为 2 时读取 `ViewPoints`；为 4 时可重试，5 时终止。

### 删除接口

- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md)：必填 `AgentKey` + `Topic`（按名称删除）。
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md)：必填 `AgentKey` + `CustomViewPointId`。

两者返回 `PlainResult`：`Code`、`Data`（integer，受影响记录数）、`HttpStatusCode`、`Message`、`RequestId`、`Success`。

## 使用方式

1. 在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`）中直接调试，免签名并可自动生成 SDK 示例代码。
2. 生产调用使用阿里云 SDK，产品名 `AiMiaoBi`，版本 `2023-08-01`。
3. 典型编排：
   - `ListTopicRecommendEventList` 拉取热点事件 → `ListTopicViewPointRecommendEventList` 获取推荐观点；
   - `RunCustomHotTopicAnalysis` 生成话题分析（拿到 `TopicId`）→ `RunCustomHotTopicViewPointAnalysis` 传入 `TopicId` 生成选题视角（拿到 `CustomViewPointId` / `AsyncTaskId`）；
   - `ListCustomViewPoints` 轮询结果与大纲；
   - 不再需要时用 `DeleteCustomTopicViewPointById` / `DeleteCustomTopicByTopic` 清理。

## 限制与注意事项

- **鉴权参数不统一**：`Run*` 接口用 `WorkspaceId`，`List*`/`Delete*` 接口用 `AgentKey`，二者不可互换。`Run*` 接口返回 403 `NoPermission`（`You are not authorized to perform this action.`）时，优先检查 `WorkspaceId` 赋值与 RAM 授权。
- **流式解析**：`Run*` 接口按 SSE 返回，需以 `Header.Event` 判断生命周期，`task-failed` 时读取 `ErrorCode` / `ErrorMessage`，不要按单次 JSON 响应处理。
- **重复话题覆盖风险**：`ForceAnalysisExistsTopic=true` 会覆盖已有话题分析结果，属破坏性操作，谨慎开启。
- **删除按名称匹配**：`DeleteCustomTopicByTopic` 以 `Topic` 名称为键，同名话题存在误删风险，建议先查询确认。
- **错误码**：完整列表见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：[RunCustomHotTopicViewPointAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) 中 `Usage` 字段的描述为"镜像是否已经运行在 ECS 实例中（instance/none）"，与 Token 用量语义完全无关，属文档串写错误。实际含义应以子字段 `InputTokens`/`OutputTokens`/`TotalTokens` 及话题分析接口的"token 使用量"描述为准。

> **注意**：`ListCustomViewPoints` 的 `CreateUser` 在参数表中标注为 string，但返回示例中为数字 `1`；同一接口的 `Articles`/`ViewPoints` 等数组在两个 `Run*` 文档中的元素名也不一致（`Article` vs `Articles`）。反序列化时建议对类型做宽松处理，并以实际返回报文为准。

> **注意**：`List*` 与 `Delete*` 接口的成功示例中 `Code` 均为 `NoData` 而 `Message` 为 `success`、`Success` 为 `true`，示例值仅为占位。判断成功请使用 `Success` 与 `HttpStatusCode`，不要依赖 `Code` 的字面值。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


