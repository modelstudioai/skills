# agent development api aimiaobi 2023 08 01 dir wonderful policy custom topic

本文档汇总了阿里云百炼平台“妙策”产品中关于自定义热点话题与选题视角分析的 API 接口。开发者可通过这些接口实现热点事件的增删查、自定义话题的深度分析以及多视角内容的生成与管理，适用于舆情监控、内容创作辅助等场景。

## 核心功能概览

该模块主要包含两类能力：**热点事件管理**与**智能分析**。
*   **热点事件管理**：支持获取系统推荐的热点事件列表、删除用户自定义的热点事件，以及查询特定热点下的推荐观点。
*   **智能分析**：提供基于 Prompt 的自定义热点话题分析，以及针对特定选题视角（Attitude/ViewPoint）的深度内容生成与分析。同时支持对已生成的自定义视角进行列表查询和删除操作。

详细的功能入口可参考 [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md)。

## 关键 API 说明

### 1. 热点事件查询与管理

#### ListTopicRecommendEventList - 获取热点推荐事件列表
用于获取系统推荐的热点事件列表，支持分页。
*   **必填参数**：`AgentKey` (业务空间唯一标识)
*   **可选参数**：`NextToken`, `MaxResults`
*   **返回数据**：包含热点事件字符串数组及分页信息。

#### ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表
根据热点事件 ID 获取相关的推荐观点列表。
*   **必填参数**：`AgentKey`
*   **可选参数**：`Id` (热点事件 ID), `NextToken`, `MaxResults`
*   **注意**：此接口主要用于查看系统预置或历史生成的观点，而非实时分析结果。

#### DeleteCustomTopicByTopic - 删除自定义热点事件
根据热点名称删除用户手动添加的自定义热点事件。
*   **必填参数**：`AgentKey`, `Topic` (自定义主题名称)
*   **权限要求**：需要 `aimiaobi:DeleteCustomTopicByTopic` 权限。

### 2. 自定义话题与视角分析

#### RunCustomHotTopicAnalysis - 自定义热点话题分析
这是核心的分析接口，通过 POST 请求发起异步任务，对输入的 Prompt 进行热点关联分析和内容生成。
*   **请求方式**：`POST /quanmiao/miaoce/runCustomHotTopicAnalysis`
*   **必填参数**：
    *   `WorkspaceId`: 阿里云百炼业务空间 ID。
    *   `Prompt`: 用户输入的分析指令。
*   **重要可选参数**：
    *   `ForceAnalysisExistsTopic`: 布尔值。若设为 `true`，则强制覆盖已有话题分析；默认为 `false`。
    *   `TaskId`: 整轮对话任务唯一标识。若后续请求传入相同的 `TaskId`，系统将视为同一组对话上下文。
*   **返回结构**：采用 SSE (Server-Sent Events) 格式，包含 `Header` (状态、SessionID) 和 `Payload` (文章引用、文本结果、Token 用量等)。

> **注意**：在 [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) 中，`WorkspaceId` 是必填项，而部分其他管理类接口使用的是 `AgentKey`。请确保在调用不同接口时正确区分这两个标识符的来源和用途。

#### RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析
针对特定的选题视角（如立场、角度）进行深度分析。
*   **请求方式**：`POST /quanmiao/miaoce/runCustomHotTopicViewPointAnalysis`
*   **必填参数**：`WorkspaceId`, `Prompt`
*   **特色参数**：
    *   `SkipAskUser`: 是否跳过模型反问环节，直接输出结果。
    *   `TopicId` / `Topic`: 指定关联的热点主题。
*   **返回数据**：除了常规文本外，还包含 `CustomViewPointId`，可用于后续查询或删除该视角。

### 3. 自定义视角管理

#### ListCustomViewPoints - 获取自定义视角列表
查询已生成的自定义选题视角及其状态。
*   **筛选条件**：支持按 `Topic`, `Attitude` (观点), `CustomViewPointId` 等字段过滤。
*   **状态字段**：返回数据中包含 `Status` (PENDING, RUNNING, SUCCESSED, FAILED 等) 和 `TaskStatus` (数字编码)，便于前端展示任务进度。

#### DeleteCustomTopicViewPointById - 删除自定义选题视角
根据视角 ID 删除不再需要的自定义选题视角。
*   **必填参数**：`AgentKey`, `CustomViewPointId`
*   **参考文档**：[DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md)

## 使用限制与注意事项

1.  **身份标识差异**：
    *   管理类接口（如删除、列表查询）通常使用 `AgentKey`。
    *   分析类接口（如 Run...Analysis）通常使用 `WorkspaceId`。
    *   请务必查阅各接口的具体参数定义，避免混用导致 403 NoPermission 错误。

2.  **异步处理机制**：
    *   `RunCustomHotTopicAnalysis` 和 `RunCustomHotTopicViewPointAnalysis` 均为长耗时操作，建议通过 `AsyncTaskId` 或轮询 `ListCustomViewPoints` 中的 `Status` 字段来获取最终结果。
    *   返回的 `Articles` 字段包含参考来源，建议在应用层保留这些元数据以增强内容可信度。

3.  **权限配置**：
    *   所有接口均需在 RAM 策略中授予对应的 Action 权限（如 `aimiaobi:RunCustomHotTopicAnalysis`）。
    *   若遇到 `403 NoPermission`，请检查 `WorkspaceId` 是否正确赋值，以及当前 AK/SK 是否具有相应资源的访问权限。

4.  **数据一致性**：
    *   删除自定义热点事件 (`DeleteCustomTopicByTopic`) 仅影响事件本身，不会自动级联删除已生成的相关视角分析结果。如需清理完整数据链，需分别调用视角删除接口。

## 来源文档

- [妙策-自定义话题](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-cus-5edee657cbdab901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-custom-topic)
- [DeleteCustomTopicByTopic - 删除自定义热点事件](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicbytopic-0b9cd39aeb957af4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicbytopic)
- [ListTopicViewPointRecommendEventList - 获取热点事件推荐观点列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicviewpointrecomm-71836941fef7f644.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicviewpointrecommendeventlist)
- [ListTopicRecommendEventList - 获取热点推荐事件列表](../../raw/_short/api-aimiaobi-2023-08-01-listtopicrecommendeventl-6b169c8697e358f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtopicrecommendeventlist)
- [RunCustomHotTopicAnalysis - 自定义热点话题分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicanalysi-8bd7a8fe36026851.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicanalysis)
- [RunCustomHotTopicViewPointAnalysis - 自定义选题视角分析](../../raw/_short/api-aimiaobi-2023-08-01-runcustomhottopicviewpoi-ed90e405982fea66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcustomhottopicviewpointanalysis)
- [ListCustomViewPoints - 获取自定义视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomviewpoints-2498b20aeb2e3417.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomviewpoints)
- [DeleteCustomTopicViewPointById - 删除自定义选题视角](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtopicviewpoi-1b44cc137249a490.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtopicviewpointbyid)


