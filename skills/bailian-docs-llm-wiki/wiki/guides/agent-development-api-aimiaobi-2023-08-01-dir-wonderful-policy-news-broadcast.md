# agent development api aimiaobi 2023 08 01 dir wonderful policy news broadcast

妙策新闻播报 API 提供基于热点话题的新闻聚合与自定义播报单生成功能，支持实时查询热榜及异步提交定制化内容任务。开发者可通过该接口获取结构化新闻数据、配置摘要风格及地域筛选条件，实现自动化新闻简报生成。核心流程包括直接查询现有热榜或提交自定义任务后轮询结果。

## 支持的模型与功能

该模块主要包含三个核心接口，分别对应同步查询和异步任务处理两种模式：

1.  **GetHotTopicBroadcast**：用于查询完整的新闻播报单（热榜）。支持按分类、地域、关键词进行全文检索，并可配置摘要模型和输出风格。详见 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md)。
2.  **SubmitCustomHotTopicBroadcastJob**：提交一个自定义播报单生成任务。适用于需要深度定制内容结构、热度权重或特定摘要风格的场景。任务提交后返回 `TaskId`。详见 [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md)。
3.  **GetCustomHotTopicBroadcastJob**：根据 `TaskId` 获取自定义任务的执行状态和结果。需轮询此接口直到任务状态变为 `SUCCESSED` 或 `FAILED`。详见 [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md)。

## 关键参数说明

### 通用必填参数
*   **WorkspaceId** (string): 阿里云百炼业务空间唯一标识。所有接口均需传入此参数以隔离不同业务空间的数据。

### GetHotTopicBroadcast 特有参数
*   **Query / LocationQuery**: 支持对标题、摘要、地域进行全文检索。注意：当存在这两个参数时，分页参数 `Current` 将不生效。
*   **StepForNewsBroadcastContentConfig**: 对象类型，用于配置频道列表 (`Categories`)、话题数量 (`TopicCount`) 等。
*   **StepForCustomSummaryStyleConfig**: 对象类型，用于配置摘要模型 (`SummaryModel`, 如 `qwen-max`)、配图数量 (`SummaryImageCount`) 及自定义 Prompt。
*   **CalcTotalToken**: 布尔值，若设为 `true`，返回结果中将包含预计消耗的 Token 统计信息。

> **注意**：在 [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) 中，`CustomHotValueWeights` 字段已被标记为 `deprecated`（已废弃），建议在自定义任务中使用 `SubmitCustomHotTopicBroadcastJob` 接口中的同名非废弃字段进行热度权重配置。

### SubmitCustomHotTopicBroadcastJob 特有参数
*   **HotTopicBroadcastConfig**: 必填对象，包含以下子配置：
    *   `StepForNewsBroadcastContentConfig`: 定义内容来源和筛选逻辑。
    *   `StepForCustomSummaryStyleConfig`: 定义输出风格和模型参数。
    *   `Topics`: 可选的话题名称数组，用于精确指定热点主题。

### GetCustomHotTopicBroadcastJob 特有参数
*   **TaskId** (string): 必填，由 `SubmitCustomHotTopicBroadcastJob` 返回的任务唯一 ID。

## 使用方式

### 场景一：快速查询当前热榜
直接调用 `GetHotTopicBroadcast`，传入 `WorkspaceId` 和必要的筛选条件（如 `Category` 或 `Query`）。接口同步返回包含新闻列表、摘要、图片链接及 Token 消耗预估的 JSON 数据。

### 场景二：生成定制化播报单
1.  **提交任务**：调用 `SubmitCustomHotTopicBroadcastJob`，构建复杂的 `HotTopicBroadcastConfig` 对象，指定特定的摘要模型（如 `qwen-max`）、自定义 Prompt 以及热度权重维度。
2.  **获取 TaskId**：从响应中提取 `Data.TaskId`。
3.  **轮询结果**：定期调用 `GetCustomHotTopicBroadcastJob`，传入 `WorkspaceId` 和 `TaskId`。
4.  **判断状态**：检查返回的 `Data.Status` 字段。
    *   `PENDING` / `RUNNING`: 继续轮询。
    *   `SUCCESSED`: 任务完成，可进一步获取详细结果（注：当前文档示例中仅展示状态，具体结果数据结构可能需结合其他接口或后续版本确认）。
    *   `FAILED` / `CANCELED`: 任务终止，检查 `ErrorMessage`。

## 限制和注意事项

1.  **权限要求**：调用这些 API 需要在 RAM 策略中授予相应的 Action 权限，例如 `aimiaobi:GetHotTopicBroadcast`、`aimiaobi:SubmitCustomHotTopicBroadcastJob` 和 `aimiaobi:GetCustomHotTopicBroadcastJob`。资源类型均为“全部资源”。
2.  **分页行为**：在 `GetHotTopicBroadcast` 中，如果使用 `Query` 或 `LocationQuery` 进行全文检索，传统的页码分页 (`Current`, `Size`) 可能会失效，建议通过调整 `TopicCount` 或时间范围来控制返回数据量。
3.  **异步任务时效性**：`SubmitCustomHotTopicBroadcastJob` 是异步操作，生成耗时取决于配置的复杂度（如配图数量、模型选择）。请合理设置轮询间隔，避免高频请求触发限流。
4.  **Token 计费**：部分接口支持返回 `InputToken` 和 `OutputToken` 信息，实际费用将根据调用的大模型（如 `qwen-max`）及生成的文本长度计算。建议在开发阶段开启 `CalcTotalToken` 进行成本预估。

## 来源文档

- [妙策-新闻播报](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-policy-new-5cf14b8cfbb0a36a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-policy-news-broadcast)
- [GetHotTopicBroadcast - 查询完整播报单（热榜）](../../raw/_short/api-aimiaobi-2023-08-01-gethottopicbroadcast-8bd753b9c4dd8b39.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gethottopicbroadcast)
- [SubmitCustomHotTopicBroadcastJob - 提交自定义播报单任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomhottopicbroa-ef63e50230f3647a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomhottopicbroadcastjob)
- [GetCustomHotTopicBroadcastJob - 获取自定义播报单任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomhottopicbroadca-d81006ae3cdf61d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomhottopicbroadcastjob)


