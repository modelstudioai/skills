# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

妙策（AiMiaoBi）自定义话题 API 组提供了围绕热点事件进行话题分析、选题视角生成及资源管理的完整接口集。开发者可通过这些接口实现自定义热点话题的创建与分析、推荐观点获取、视角管理等功能，适用于内容创作和舆情分析场景。本文档汇总了该 API 目录下全部 7 个接口的核心参数与使用方式。

## 接口总览

根据 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) 目录，本组包含以下接口：

| 接口名称 | 功能 | 访问级别 |
|---------|------|---------|
| RunCustomHotTopicAnalysis | 自定义热点话题分析 | create |
| RunCustomHotTopicViewPointAnalysis | 自定义选题视角分析 | create |
| ListTopicRecommendEventList | 获取热点推荐事件列表 | list |
| ListTopicViewPointRecommendEventList | 获取热点事件推荐观点列表 | list |
| ListCustomViewPoints | 获取自定义视角列表 | list |
| DeleteCustomTopicByTopic | 删除自定义热点事件 | delete |
| DeleteCustomTopicViewPointById | 删除自定义选题视角 | delete |

所有接口的 RAM 授权 Action 前缀为 `aimiaobi:`，资源类型均为"全部资源"，不支持资源级授权。

## 分析类接口

### RunCustomHotTopicAnalysis — 自定义热点话题分析

请求语法：`POST /quanmiao/miaoce/runCustomHotTopicAnalysis`

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 用户输入的分析 Prompt |
| ForceAnalysisExistsTopic | boolean | 否 | 是否强制覆盖已有话题分析结果 |
| SessionId | string | 否 | 单次请求唯一标识 |
| TaskId | string | 否 | 整轮对话任务标识，相同 TaskId 表示同一组对话 |
| AskUser | string | 否 | 模型反问内容 |
| UserBack | string | 否 | 用户对模型反问的回复 |

**返回结构**采用 SSE 流式响应，Header 中包含 `Event` 字段标识任务状态（`task-started` / `task-finished` / `task-failed`）。Payload.Output 包含：
- `Text`：文本生成结果
- `Articles`：参照文章列表（含标题、作者、来源、摘要等）
- `AskUser`：模型反问列表
- `SearchQuery`：query 改写结果
- `Attitude`：自定义选题视角
- `TopicId`：话题 ID
- `AsyncTaskId`：异步任务 ID

Usage 中返回 InputTokens / OutputTokens / TotalTokens。

详细参数参见 [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md)。

### RunCustomHotTopicViewPointAnalysis — 自定义选题视角分析

请求语法：`POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis`

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 自定义选题视角的 Prompt |
| SkipAskUser | boolean | 否 | 是否跳过模型反问环节 |
| TopicId | string | 否 | 热点主题 ID |
| Topic | string | 否 | 热点主题名称 |
| TopicVersion | string | 否 | 热点主题版本 |
| TopicSource | string | 否 | 热点主题来源 |
| SearchQuery | string | 否 | 改写后的 Query |

返回结构与 RunCustomHotTopicAnalysis 类似，额外包含 `CustomViewPointId`（自定义视角 ID）和 `Attitude`（模型生成的观点）。

> **注意**：RunCustomHotTopicViewPointAnalysis 文档中 Usage 字段的描述存在错误（误写为 ECS 镜像运行状态说明），实际含义应为 Token 用量统计（InputTokens / OutputTokens / TotalTokens），请以 [RunCustomHotTopicAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) 中的 Usage 定义为准。

## 查询类接口

### ListTopicRecommendEventList — 获取热点推荐事件列表

通过 `AgentKey` 鉴权，支持分页（`NextToken` + `MaxResults`）。返回 Data 为字符串数组，每项为一个热点事件名称。

### ListTopicViewPointRecommendEventList — 获取热点事件推荐观点列表

在 AgentKey 基础上可通过 `Id`（热点事件 ID）筛选特定事件的推荐观点。默认每页 5 条。返回 Data 为观点字符串数组。

### ListCustomViewPoints — 获取自定义视角列表

支持多维度筛选：`Topic`、`Attitude`/`Attitudes`、`CustomViewPointId`/`CustomViewPointIds`、`TopicId`。返回结构化对象，包含：
- `Id`：视角 ID
- `Attitude`：观点
- `Status`：任务状态（PENDING / RUNNING / SUCCESSED / SUSPENDED / FAILED / CANCELED）
- `TaskStatus`：数值状态码（0~6）
- `ViewPoints`：选题视角列表，每个视角含 `Point`（观点）、`Summary`（摘要）、`Outlines`（大纲列表）

详细字段参见 [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md)。

## 删除类接口

| 接口 | 必填参数 | 说明 |
|------|---------|------|
| DeleteCustomTopicByTopic | AgentKey, Topic | 按热点名称删除自定义热点事件 |
| DeleteCustomTopicViewPointById | AgentKey, CustomViewPointId | 按视角 ID 删除自定义选题视角 |

两者均返回 PlainResult 结构（Code / Data / Success / RequestId）。

## 鉴权差异与注意事项

> **注意**：分析类接口（Run*）使用 `WorkspaceId` 作为业务空间标识，而查询和删除类接口使用 `AgentKey`。两者获取方式不同，开发时需注意区分。WorkspaceId 通过百炼控制台获取，AgentKey 格式通常为 `xxxxx_p_efm`。

**通用注意事项：**

1. **SSE 流式响应**：两个 Run 接口返回 SSE 事件流，客户端需处理 `task-started`、`task-finished`、`task-failed` 三种事件。
2. **多轮对话**：RunCustomHotTopicAnalysis 支持通过 `AskUser` / `UserBack` 实现模型反问交互；RunCustomHotTopicViewPointAnalysis 可通过 `SkipAskUser=true` 跳过反问。
3. **重复话题处理**：RunCustomHotTopicAnalysis 的 `ForceAnalysisExistsTopic` 参数控制是否覆盖已有分析，默认为 false。
4. **错误码 403 NoPermission**：两个分析接口均可能返回此错误，需检查 WorkspaceId 是否正确赋值。
5. **分页机制**：所有 List 接口统一使用 NextToken 游标分页，首次请求不传 NextToken，后续从响应中获取。
6. **调试工具**：所有接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 在线调试并自动生成 SDK 代码。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


