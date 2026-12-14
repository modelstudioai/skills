# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

本文档介绍阿里云百炼平台“妙策”解决方案中新闻播报相关的 API 接口，主要涵盖查询实时热榜播报单以及提交、获取自定义新闻播报任务的能力。开发者可通过这些接口实现基于热点话题的新闻内容聚合、摘要生成及个性化播报配置。

## 核心功能与接口概览

该模块包含三个主要 API，分别用于处理标准热榜查询和异步自定义播报任务：

1.  **GetHotTopicBroadcast**：同步查询完整的新闻播报单（热榜），支持按分类、地域、关键词筛选，并返回结构化摘要及关联新闻详情。
2.  **SubmitCustomHotTopicBroadcastJob**：提交一个异步任务，根据自定义配置（如频道、热度权重、摘要风格）生成专属播报单。
3.  **GetCustomHotTopicBroadcastJob**：轮询或查询已提交的自定义播报任务的执行状态及结果版本信息。

详细接口列表可参考 [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md)。

## 关键参数说明

### 通用必填参数
所有接口均需传入 `WorkspaceId`，即阿里云百炼业务空间的唯一标识。

### GetHotTopicBroadcast (查询热榜)
*   **筛选条件**：支持 `Topics`（话题）、`Category`（分类）、`Locations`（地域）及 `Query`（全文检索）。注意当使用 `LocationQuery` 或 `Query` 时，分页参数 `Current` 将失效。
*   **内容配置 (`StepForNewsBroadcastContentConfig`)**：
    *   `Categories`：指定科技、经济等频道。
    *   `TopicCount`：控制返回的话题数量。
    *   `CalcTotalToken`：是否计算预估 Token 消耗。
*   **输出风格 (`StepForCustomSummaryStyleConfig`)**：
    *   `SummaryModel`：指定生成摘要使用的模型（如 qwen-max）。
    *   `SummaryPrompt`：自定义摘要生成的 Prompt。
    *   `SummaryImageCount`：摘要配图数量。

> **注意**：在 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) 文档中，`CustomHotValueWeights` 字段标记为 `deprecated`（已废弃），建议避免在新开发中使用该参数进行热度加权。

### SubmitCustomHotTopicBroadcastJob (提交自定义任务)
此接口用于创建异步任务，核心配置对象为 `HotTopicBroadcastConfig`：
*   **必填子对象**：`StepForNewsBroadcastContentConfig` 和 `StepForCustomSummaryStyleConfig` 在此接口中均为必填项，需明确指定播报内容和输出风格。
*   **自定义权重**：支持通过 `CustomHotValueWeights` 设置维度（如 views）及其权重，以调整热点排序逻辑。

### GetCustomHotTopicBroadcastJob (获取任务结果)
*   **TaskId**：必填，由 `SubmitCustomHotTopicBroadcastJob` 返回的任务唯一 ID。
*   **Status**：返回任务当前状态，包括 `PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）等。

## 使用方式与流程

典型的自定义新闻播报工作流如下：

1.  **提交任务**：调用 `SubmitCustomHotTopicBroadcastJob`，传入业务空间 ID 及详细的播报配置（频道、模型、Prompt 等）。接口将立即返回一个 `TaskId`。
2.  **轮询状态**：使用返回的 `TaskId` 调用 `GetCustomHotTopicBroadcastJob`。检查返回数据中的 `Status` 字段。
3.  **获取结果**：当 `Status` 变为 `SUCCESSED` 时，表示播报单生成完成。此时可结合 `HotTopicVersion` 或其他后续接口获取具体的播报内容数据。

对于简单的热榜展示需求，可直接调用 `GetHotTopicBroadcast` 获取实时数据，无需异步轮询。

## 限制与注意事项

*   **权限要求**：调用上述 API 需要在 RAM 策略中授予对应的 Action 权限，例如 `aimiaobi:GetHotTopicBroadcast` 和 `aimiaobi:SubmitCustomHotTopicBroadcastJob`。具体授权信息详见各接口文档的“授权信息”章节。
*   **Token 计费**：部分接口（如 `GetHotTopicBroadcast`）支持 `CalcTotalToken` 参数来预估输入/输出 Token 数，实际调用会产生相应的模型推理费用，请根据 `InputToken` 和 `OutputToken` 监控成本。
*   **数据时效性**：热榜数据具有强时效性，`HotTopicVersion` 标识了数据的版本时间戳，建议在缓存策略中考虑版本更新频率。
*   **调试工具**：推荐使用 OpenAPI Explorer 直接运行接口以自动生成 SDK 代码示例，减少签名计算错误。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)


