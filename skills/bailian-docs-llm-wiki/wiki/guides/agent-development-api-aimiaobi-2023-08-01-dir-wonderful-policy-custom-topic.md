# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

妙策（AiMiaoBi）自定义话题 API 组提供了围绕热点事件进行话题分析、选题视角生成及资源管理的完整接口集。开发者可通过该组 API 实现自定义热点话题的智能分析、多视角观点生成，以及对已创建话题和视角的查询与删除操作。所有接口属于 AiMiaoBi 产品 `2023-08-01` 版本，归属于百炼平台全妙解决方案产品线。

## API 总览

本目录包含 7 个接口，按功能可分为三类：

| 类别 | 接口名称 | 说明 |
|------|----------|------|
| **分析类** | RunCustomHotTopicAnalysis | 对自定义热点话题进行分析，返回参照文章、改写 Query、文本生成结果等 |
| **分析类** | RunCustomHotTopicViewPointAnalysis | 针对特定话题生成自定义选题视角与观点 |
| **查询类** | ListTopicRecommendEventList | 获取系统推荐的热点事件列表 |
| **查询类** | ListTopicViewPointRecommendEventList | 获取指定热点事件的推荐观点列表 |
| **查询类** | ListCustomViewPoints | 获取已创建的自定义视角列表，含任务状态与大纲详情 |
| **删除类** | DeleteCustomTopicByTopic | 根据话题名称删除自定义热点事件 |
| **删除类** | DeleteCustomTopicViewPointById | 根据视角 ID 删除自定义选题视角 |

完整接口目录参见 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

## 鉴权方式差异

> **注意**：本组接口存在两套不同的鉴权标识体系。分析类接口（`RunCustomHotTopicAnalysis`、`RunCustomHotTopicViewPointAnalysis`）使用 **WorkspaceId**（百炼业务空间 ID）作为必填参数；而查询类和删除类接口使用 **AgentKey**（业务空间唯一标识）。两者获取方式不同，开发时需注意区分，不可混用。

### RAM 权限

所有接口的 RAM Action 前缀为 `aimiaobi:`，资源类型均为"全部资源"（不支持资源级授权）。各接口访问级别如下：

- **create**：`RunCustomHotTopicAnalysis`、`RunCustomHotTopicViewPointAnalysis`
- **list**：`ListTopicRecommendEventList`、`ListTopicViewPointRecommendEventList`、`ListCustomViewPoints`
- **delete**：`DeleteCustomTopicByTopic`、`DeleteCustomTopicViewPointById`

## 核心分析接口

### RunCustomHotTopicAnalysis — 自定义热点话题分析

请求方式：`POST /quanmiao/miaoce/runCustomHotTopicAnalysis`

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 用户输入的分析 Prompt |
| ForceAnalysisExistsTopic | boolean | 否 | 是否强制覆盖已有话题分析结果，默认 false |
| SessionId | string | 否 | 单次请求唯一标识 |
| TaskId | string | 否 | 整轮对话任务标识，相同 TaskId 表示同一组对话 |
| AskUser | string | 否 | 模型反问内容（多轮交互场景） |
| UserBack | string | 否 | 用户对模型反问的回复 |

**响应结构**采用 SSE 流式协议，通过 `Header.Event` 字段标识事件阶段（`task-started` / `task-finished` / `task-failed`）。核心输出位于 `Payload.Output`，包含：

- `Text`：文本生成结果
- `Articles`：参照文章列表（含标题、作者、来源、摘要、URL 等）
- `SearchQuery`：大模型改写后的检索 Query
- `Attitude`：自定义选题视角
- `TopicId`：生成的话题 ID
- `AskUser`：模型反问列表（用于多轮交互）
- `Usage`：Token 消耗统计（InputTokens / OutputTokens / TotalTokens）

详细参数与示例见 [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md)。

### RunCustomHotTopicViewPointAnalysis — 自定义选题视角分析

请求方式：`POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis`

**关键请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Prompt | string | 是 | 自定义选题视角的 Prompt |
| TopicId | string | 否 | 关联的热点主题 ID |
| Topic | string | 否 | 热点主题名称 |
| TopicVersion | string | 否 | 热点主题版本 |
| TopicSource | string | 否 | 热点主题来源 |
| SkipAskUser | boolean | 否 | 是否跳过模型反问环节 |
| SearchQuery | string | 否 | 改写后的检索 Query |

响应同样采用 SSE 流式协议，输出中额外包含 `CustomViewPointId`（自定义视角 ID）和 `Attitude`（模型生成的观点），可用于后续通过 `ListCustomViewPoints` 查询或通过 `DeleteCustomTopicViewPointById` 删除。

详细参数与示例见 [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md)。

> **注意**：`RunCustomHotTopicViewPointAnalysis` 文档中 `Usage` 字段的描述文本存在错误（描述为"镜像是否已经运行在 ECS 实例中"），实际含义应为 Token 用量统计，与 `RunCustomHotTopicAnalysis` 中的 Usage 结构一致。开发时请以实际返回的 `InputTokens`、`OutputTokens`、`TotalTokens` 字段为准。

## 查询与管理接口

### 分页机制

查询类接口统一采用 **NextToken 游标分页**：

- 请求时传入 `MaxResults` 控制每页条数（`ListTopicViewPointRecommendEventList` 默认 5 条）
- 响应中返回 `NextToken`，将其传入下一次请求即可翻页
- `TotalCount` 返回总记录数

### ListCustomViewPoints 筛选能力

该接口支持多维度筛选，便于精确查找已创建的视角：

- `Topic` / `TopicId`：按话题筛选
- `Attitude` / `Attitudes`：按观点内容筛选（支持单个或列表）
- `CustomViewPointId` / `CustomViewPointIds`：按视角 ID 筛选（支持单个或列表）

返回数据中包含异步任务状态信息：
- `Status`（字符串枚举）：`PENDING` / `RUNNING` / `SUCCESSED` / `SUSPENDED` / `FAILED` / `CANCELED`
- `TaskStatus`（整数枚举）：0-待执行、1-执行中、2-成功、3-暂停、4-失败可重试、5-失败不可重试、6-取消

每条视角记录还包含 `ViewPoints` 数组，内含生成的视角观点（`Point`）、摘要（`Summary`）及大纲列表（`Outlines`）。

### 删除接口

- **DeleteCustomTopicByTopic**：通过 `Topic`（话题名称）删除，返回受影响的数据条数
- **DeleteCustomTopicViewPointById**：通过 `CustomViewPointId` 删除，返回受影响的数据条数

两者均使用 `AgentKey` 鉴权，返回统一的 `PlainResult` 结构。

## 典型调用流程

```
1. ListTopicRecommendEventList        → 获取推荐热点事件
2. RunCustomHotTopicAnalysis           → 对目标话题进行分析，获得 TopicId
3. RunCustomHotTopicViewPointAnalysis  → 基于 TopicId 生成选题视角，获得 CustomViewPointId
4. ListCustomViewPoints                → 查询视角详情与任务状态
5. ListTopicViewPointRecommendEventList→ 获取事件的推荐观点
6. DeleteCustomTopicViewPointById      → 清理不需要的视角
7. DeleteCustomTopicByTopic            → 清理不需要的话题
```

## 错误处理

分析类接口（Run 系列）在权限校验失败时返回 HTTP 403，错误码 `NoPermission`，需检查 `WorkspaceId` 是否正确赋值。其他错误码可通过[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)查阅。

所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 中在线调试，自动生成 SDK 代码示例。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)


