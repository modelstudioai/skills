# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

妙策（AiMiaoBi）自定义话题模块提供了一组 API，用于热点话题分析、选题视角生成及相关数据管理。该模块属于阿里云百炼平台全妙解决方案产品的一部分，API 版本为 `2023-08-01`，涵盖话题分析执行、推荐事件查询、自定义视角管理及资源删除等能力。开发者可通过这些接口构建基于热点事件的智能内容生产工作流。

## API 总览

本模块共包含 7 个接口，按功能可分为三类：

| 类别 | 接口名称 | 说明 |
|------|---------|------|
| **分析执行** | RunCustomHotTopicAnalysis | 对自定义热点话题进行分析，返回参照文章、改写 Query、文本生成结果等 |
| **分析执行** | RunCustomHotTopicViewPointAnalysis | 对自定义选题视角进行分析，生成观点与大纲 |
| **列表查询** | ListTopicRecommendEventList | 获取系统推荐的热点事件列表 |
| **列表查询** | ListTopicViewPointRecommendEventList | 获取指定热点事件的推荐观点列表 |
| **列表查询** | ListCustomViewPoints | 获取已创建的自定义视角列表，含任务状态和大纲详情 |
| **删除操作** | DeleteCustomTopicByTopic | 根据话题名称删除自定义热点事件 |
| **删除操作** | DeleteCustomTopicViewPointById | 根据视角 ID 删除自定义选题视角 |

完整接口目录参见 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

## 关键参数说明

### 身份标识参数

本模块存在两套身份标识体系，需注意区分：

- **AgentKey**（string，必填）：业务空间唯一标识，用于列表查询和删除类接口（如 `ListTopicRecommendEventList`、`DeleteCustomTopicByTopic`）。格式示例：`xxxxx_p_efm`。
- **WorkspaceId**（string，必填）：百炼业务空间 ID，用于分析执行类接口（`RunCustomHotTopicAnalysis`、`RunCustomHotTopicViewPointAnalysis`）。

> **注意**：查询/删除接口使用 `AgentKey`，而分析执行接口使用 `WorkspaceId`，两者不可混用。获取方式分别参考各自文档中的链接说明。

### 分析执行接口的核心参数

以 [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) 为例：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| Prompt | string | 是 | 用户输入的分析提示词 |
| ForceAnalysisExistsTopic | boolean | 否 | 是否强制覆盖已有话题分析结果，默认 false |
| SessionId | string | 否 | 单次请求唯一标识 |
| TaskId | string | 否 | 整轮对话任务标识；相同 TaskId 的请求视为同一组对话 |
| AskUser | string | 否 | 模型反问内容（多轮交互场景） |
| UserBack | string | 否 | 用户对模型反问的回复 |

[RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) 额外支持以下参数：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| SkipAskUser | boolean | 否 | 是否跳过模型反问环节 |
| TopicId | string | 否 | 关联的热点主题 ID |
| Topic | string | 否 | 热点主题名称 |
| TopicVersion | string | 否 | 热点主题版本 |
| TopicSource | string | 否 | 热点主题来源 |
| SearchQuery | string | 否 | 改写后的搜索 Query |

### 分页参数

列表查询接口统一使用游标分页：

- **NextToken**（string）：翻页令牌，首次请求不传，后续从响应中获取。
- **MaxResults**（integer）：每页最大条数。`ListTopicViewPointRecommendEventList` 默认 5 条，其余接口无明确默认值说明。

## 使用方式

### 请求协议

- 分析执行接口采用 RESTful 风格，通过 SSE（Server-Sent Events）流式返回结果：
  - `POST /quanmiao/miaoce/runCustomHotTopicAnalysis`
  - `POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis`
- 查询和删除接口为标准 RPC 风格调用。
- 所有接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/) 在线调试并自动生成 SDK 代码。

### SSE 事件生命周期

分析执行接口的响应 Header 中包含 `Event` 字段，标识任务阶段：

| Event 值 | 含义 |
|-----------|------|
| `task-started` | 任务开始 |
| `task-finished` | 任务完成 |
| `task-failed` | 任务失败 |

### 典型调用流程

1. 调用 `ListTopicRecommendEventList` 获取推荐热点事件。
2. 调用 `RunCustomHotTopicAnalysis` 传入 Prompt 进行话题分析，获取 `TopicId` 和参照文章。
3. 调用 `RunCustomHotTopicViewPointAnalysis` 基于 TopicId 生成选题视角，获取 `CustomViewPointId`。
4. 通过 `ListCustomViewPoints` 查询视角详情（含大纲、摘要、任务状态）。
5. 不再需要时，使用 `DeleteCustomTopicByTopic` 或 `DeleteCustomTopicViewPointById` 清理资源。

### 返回结构

分析执行接口返回 `CustomHoTTopicBaseLlmResponse` 结构，核心字段：

```json
{
  "Header": { "Event": "task-finished", "SessionId": "...", "TaskId": "..." },
  "Payload": {
    "Output": {
      "Text": "生成的分析文本",
      "Articles": [{ "Title": "...", "Content": "...", "Source": "...", "Url": "..." }],
      "Attitude": "选题视角观点",
      "TopicId": "...",
      "SearchQuery": "改写后的检索词"
    },
    "Usage": { "InputTokens": 60, "OutputTokens": 13, "TotalTokens": 73 }
  }
}
```

查询/删除接口返回 `PlainResult` 或 `PageResult2` 结构，包含 `Code`、`Success`、`Data`、`RequestId` 等标准字段。

## 权限与授权

所有接口的 RAM Action 前缀为 `aimiaobi:`，资源类型均为"全部资源"（不支持资源级授权）。各接口访问级别：

| 访问级别 | 接口 |
|----------|------|
| create | RunCustomHotTopicAnalysis、RunCustomHotTopicViewPointAnalysis |
| list | ListTopicRecommendEventList、ListTopicViewPointRecommendEventList、ListCustomViewPoints |
| delete | DeleteCustomTopicByTopic、DeleteCustomTopicViewPointById |

分析执行接口在 WorkspaceId 无效时返回 HTTP 403，错误码 `NoPermission`。

## 限制与注意事项

- **异步任务状态**：`ListCustomViewPoints` 返回的 `TaskStatus` 为整数枚举（0=待执行, 1=执行中, 2=成功, 3=暂停, 4=失败可重试, 5=失败不可重试, 6=取消），同时有字符串 `Status` 字段（PENDING/RUNNING/SUCCESSED/SUSPENDED/FAILED/CANCELED）。开发时建议以 `TaskStatus` 整数值为准做逻辑判断。

> **注意**：`RunCustomHotTopicViewPointAnalysis` 文档中 `Usage` 字段的描述文本误写为 ECS 镜像状态说明，实际含义应为 Token 用量统计（InputTokens / OutputTokens / TotalTokens），与 `RunCustomHotTopicAnalysis` 一致。此为文档错误，不影响接口实际行为。

- **多轮对话**：分析接口支持模型反问机制。当响应中 `AskUser` 数组非空时，需将用户回复通过 `UserBack` 参数传入下一次请求，并携带相同的 `TaskId`。视角分析接口可通过 `SkipAskUser=true` 跳过反问。
- **重复话题处理**：`RunCustomHotTopicAnalysis` 默认不覆盖已有分析结果，需显式设置 `ForceAnalysisExistsTopic=true` 才会强制重新分析。
- **删除操作不可逆**：`DeleteCustomTopicByTopic` 按话题名称匹配删除，`DeleteCustomTopicViewPointById` 按 ID 精确删除，调用前请确认目标资源。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)


