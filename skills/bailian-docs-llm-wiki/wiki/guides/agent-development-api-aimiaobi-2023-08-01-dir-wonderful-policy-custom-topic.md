# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

本页面汇总百炼平台「妙策」产品中**自定义话题**模块的 API 接口（AiMiaoBi / 2023-08-01 版本）。该模块提供热点事件管理、话题分析、选题视角分析及视角管理等能力，支持开发者通过 API 实现自定义热点内容的生成与管理。完整接口目录参见 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

---

## 接口总览

| 接口名称 | 功能说明 | 访问级别 |
|---|---|---|
| `RunCustomHotTopicAnalysis` | 自定义热点话题分析（SSE 流式） | create |
| `RunCustomHotTopicViewPointAnalysis` | 自定义选题视角分析（SSE 流式） | create |
| `ListTopicRecommendEventList` | 获取热点推荐事件列表 | list |
| `ListTopicViewPointRecommendEventList` | 获取热点事件推荐观点列表 | list |
| `ListCustomViewPoints` | 获取自定义视角列表 | list |
| `DeleteCustomTopicByTopic` | 按话题名称删除自定义热点事件 | delete |
| `DeleteCustomTopicViewPointById` | 按 ID 删除自定义选题视角 | delete |

所有接口的 RAM 授权 Action 前缀为 `aimiaobi:`，资源类型均为"全部资源"，不支持资源级授权。

---

## 核心分析接口

### RunCustomHotTopicAnalysis — 自定义热点话题分析

通过用户输入的 Prompt 对热点话题进行分析，返回参照文章、改写 Query、文本生成结果等。采用 **SSE（Server-Sent Events）** 流式响应。

**请求方式：** `POST /quanmiao/miaoce/runCustomHotTopicAnalysis`

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `Prompt` | string | 是 | 用户输入的分析 Prompt |
| `ForceAnalysisExistsTopic` | boolean | 否 | 是否强制覆盖已有话题分析（默认 false） |
| `SessionId` | string | 否 | 单次请求唯一标识 |
| `TaskId` | string | 否 | 整轮对话任务标识；相同 TaskId 表示同一组对话 |
| `AskUser` | string | 否 | 模型反问内容（多轮交互时使用） |
| `UserBack` | string | 否 | 用户对模型反问的回复 |

**响应结构要点：**
- `Header.Event`：SSE 事件类型，取值 `task-started` / `task-finished` / `task-failed`
- `Payload.Output.Text`：文本生成结果
- `Payload.Output.Articles`：参照文章列表（含标题、作者、来源、摘要、URL 等）
- `Payload.Output.SearchQuery`：Query 改写结果
- `Payload.Output.Attitude`：自定义选题视角
- `Payload.Usage`：Token 用量统计（InputTokens / OutputTokens / TotalTokens）

详细参数与示例见 [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md)。

### RunCustomHotTopicViewPointAnalysis — 自定义选题视角分析

针对特定话题进行选题视角分析，同样采用 SSE 流式响应。

**请求方式：** `POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis`

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `Prompt` | string | 是 | 自定义选题视角的 Prompt |
| `SkipAskUser` | boolean | 否 | 是否跳过模型反问环节 |
| `TopicId` | string | 否 | 热点主题 ID |
| `Topic` | string | 否 | 热点主题名称 |
| `TopicVersion` | string | 否 | 热点主题版本 |
| `TopicSource` | string | 否 | 热点主题来源 |
| `SearchQuery` | string | 否 | 改写后的 Query |

**响应特有字段：**
- `Payload.Output.CustomViewPointId`：生成的自定义视角 ID
- `Payload.Output.Attitude`：模型生成的选题视角观点

详细参数与示例见 [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md)。

> **注意**：两个分析接口使用 `WorkspaceId` 作为业务空间标识，而查询/删除类接口使用 `AgentKey`。两者均指向百炼业务空间，但参数名不同，开发时需注意区分。此外，`RunCustomHotTopicViewPointAnalysis` 文档中 `Usage` 字段的描述存在错误（误写为 ECS 镜像状态说明），实际含义应为 Token 用量统计，与 `RunCustomHotTopicAnalysis` 一致。

---

## 查询类接口

### ListTopicRecommendEventList — 获取热点推荐事件列表

分页获取系统推荐的热点事件。必填参数为 `AgentKey`，支持 `NextToken` + `MaxResults` 分页。返回 `Data` 为热点事件字符串数组。

### ListTopicViewPointRecommendEventList — 获取热点事件推荐观点列表

根据热点事件 ID（`Id` 参数）获取推荐观点列表。`MaxResults` 默认 5 条。返回 `Data` 为观点字符串数组。

### ListCustomViewPoints — 获取自定义视角列表

支持多维度筛选：按 `Topic`、`TopicId`、`Attitude`/`Attitudes`、`CustomViewPointId`/`CustomViewPointIds` 过滤。返回结构化数据，包含：

- `Id`：自定义视角 ID
- `Attitude`：观点
- `Status` / `TaskStatus`：任务执行状态（PENDING / RUNNING / SUCCESSED / FAILED 等）
- `ViewPoints`：选题视角列表，每个视角包含 `Point`（观点）、`Summary`（摘要）及 `Outlines`（大纲列表）

详细参数见 [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md)。

---

## 删除类接口

| 接口 | 必填参数 | 说明 |
|---|---|---|
| `DeleteCustomTopicByTopic` | `AgentKey` + `Topic`（话题名称） | 按名称匹配删除热点事件 |
| `DeleteCustomTopicViewPointById` | `AgentKey` + `CustomViewPointId` | 按 ID 精确删除选题视角 |

两者返回结构一致（`PlainResult`），`Data` 为 integer 类型，`Success` 标识操作是否成功。

---

## 通用约定与注意事项

1. **认证方式**：所有接口通过阿里云 OpenAPI 签名机制鉴权，可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试并自动生成 SDK 代码。
2. **分页模式**：查询类接口统一使用 `NextToken` + `MaxResults` 游标分页，响应中包含 `TotalCount` 和下一页 `NextToken`。
3. **SSE 流式响应**：两个 `Run*` 分析接口通过 SSE 推送事件，需监听 `task-started`、`task-finished`、`task-failed` 三种事件类型来处理生命周期。
4. **多轮对话**：`RunCustomHotTopicAnalysis` 支持通过 `AskUser` / `UserBack` 实现模型反问交互；`RunCustomHotTopicViewPointAnalysis` 可通过 `SkipAskUser=true` 跳过反问。
5. **错误处理**：分析接口在 `WorkspaceId` 无效时返回 HTTP 403（`NoPermission`）。其他错误码参见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


