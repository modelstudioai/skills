# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

本文档汇总了阿里云百炼平台“妙策”产品中关于自定义热点话题与选题视角管理的 API 接口。开发者可通过这些接口实现热点事件的增删查、自定义视角的生成与分析，以及基于 SSE（Server-Sent Events）的流式任务处理，从而构建智能化的内容策划 Agent。

## 核心功能与接口概览

该模块主要包含两类操作：一是针对**热点事件**的管理与推荐查询，二是针对**自定义选题视角**的分析与管理。所有接口均归属于 `AiMiaoBi` 服务，版本为 `2023-08-01`。

### 1. 热点事件管理
*   **删除自定义热点事件**：根据热点名称移除已录入的自定义事件。详见 [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md)。
*   **获取热点推荐事件列表**：分页获取系统推荐的热点事件列表。详见 [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md)。
*   **获取热点事件推荐观点列表**：针对特定热点事件 ID，获取相关的推荐观点。详见 [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md)。

### 2. 自定义选题视角分析与管理
*   **自定义热点话题分析**：发起异步或流式任务，对指定 Prompt 进行热点话题深度分析。详见 [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md)。
*   **自定义选题视角分析**：基于特定视角 Prompt 生成选题观点及大纲。详见 [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md)。
*   **获取自定义视角列表**：查询已生成的自定义视角及其状态、大纲详情。详见 [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md)。
*   **删除自定义选题视角**：根据视角 ID 删除特定的选题视角记录。详见 [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md)。

## 关键参数说明

不同接口的鉴权标识和输入参数存在差异，开发时需特别注意区分：

| 参数名 | 类型 | 必填 | 适用接口示例 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| **AgentKey** | string | 是 | Delete/List 类接口 | 业务空间唯一标识，用于传统 CRUD 操作。 |
| **WorkspaceId** | string | 是 | Run 类分析接口 | 阿里云百炼业务空间 ID，用于大模型推理任务。 |
| **Prompt** | string | 是 | RunCustomHotTopic... | 用户输入的提示词，驱动模型进行分析或生成。 |
| **Topic / TopicId** | string | 否 | List/Delete/Run 类 | 热点主题名称或 ID，用于关联具体事件。 |
| **NextToken** | string | 否 | List 类接口 | 分页游标，用于获取下一页数据。 |
| **MaxResults** | integer | 否 | List 类接口 | 单页最大返回结果数。 |

> **注意**：在调用 `RunCustomHotTopicAnalysis` 和 `RunCustomHotTopicViewPointAnalysis` 时，必须使用 `WorkspaceId` 而非 `AgentKey`。而在执行删除或列表查询操作时，通常使用 `AgentKey`。请确保在 RAM 权限策略中正确配置对应的 Action（如 `aimiaobi:RunCustomHotTopicAnalysis`）。

## 使用方式与响应结构

### 同步 vs 异步/流式
*   **CRUD 操作**（删除、列表查询）：通常为标准的 RESTful JSON 响应，直接返回 `Code`, `Data`, `Success` 等字段。
*   **分析任务**（Run 系列）：支持 SSE（Server-Sent Events）流式响应。响应体中包含 `Header` 和 `Payload`。
    *   `Header.Event`：指示任务状态，如 `task-started`（开始）、`task-finished`（结束）、`task-failed`（失败）。
    *   `Payload.Output`：包含生成的文本 (`Text`)、参考文章 (`Articles`)、反问信息 (`AskUser`) 以及 Token 用量统计 (`Usage`)。

### 多轮对话支持
部分分析接口支持通过 `SessionId` 和 `TaskId` 维持上下文。若后续请求传入相同的 `TaskId`，系统将视为同一组对话任务，有助于保持分析逻辑的连贯性。

## 限制与注意事项

1.  **权限控制**：所有接口均需通过 RAM 授权。若遇到 `403 NoPermission` 错误，请检查 `WorkspaceId` 赋值是否正确，以及当前账号是否具备对应 Action 的执行权限。
2.  **重复话题处理**：在调用 `RunCustomHotTopicAnalysis` 时，可通过 `ForceAnalysisExistsTopic` 参数控制是否覆盖已有的话题分析结果。默认情况下可能不会强制覆盖，需根据业务需求显式设置。
3.  **分页机制**：列表类接口采用 `NextToken` 机制进行分页，而非传统的 PageNumber。务必在循环请求中更新 `NextToken` 直至为空，以获取完整数据。
4.  **调试建议**：建议在 OpenAPI Explorer 中先行调试接口，验证签名计算和参数格式，再集成到生产代码中。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


