# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

妙策（AiMiaoBi）选题热点 API 旨在为开发者提供从全网热榜获取、热点事件聚合到多维视角策划的一站式内容创作辅助能力。该模块支持通过标准 RESTful 接口查询实时热点新闻、获取不同维度的选题视角（如热门、时效性、新颖性等），并允许对多个选题进行 AI 智能融合与文档导出，适用于新闻聚合、自媒体选题及舆情分析等场景。

## 核心功能与模型支持

该 API 集合主要围绕“热点发现”与“选题策划”两大环节展开，底层依托于阿里云百炼平台的自然语言处理与大模型能力。

### 1. 热点数据获取
开发者可以通过以下接口获取原始热点数据：
*   **ListHotSources**：获取所有支持的平台热榜源列表（如头条、夸克、百度、新浪等）。这是构建筛选逻辑的基础，详见 [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md)。
*   **ListHotNewsWithType**：按新闻类别（社会时事、人物新闻、党政时事）获取具体的热点新闻列表，包含标题、摘要、发布时间及原文链接。
*   **ListHotTopics**：获取聚合后的热点话题列表，支持按热榜源、主题名称、创建时间范围及自定义业务字段进行筛选。返回结果包含热度值、结构化摘要及关联文章信息。
*   **GetTopicById**：根据话题 ID 获取单个热点事件的详细信息，包括异步任务状态（针对自定义主题）和详细摘要。

### 2. 多维视角策划
在确定热点后，API 提供了多种视角的生成与查询接口，帮助创作者找到差异化切入点：
*   **ListHotViewPoints**：获取基于当前热点的**热门视角**，通常反映大众关注度最高的讨论方向。
*   **ListTimedViewAttitude**：获取**时效性视角**，侧重于事件随时间演变的不同态度或观点。
*   **ListFreshViewPoints**：获取**新颖视角**，旨在挖掘较少被关注但具有潜力的独特切入点。
*   **ListWebReviewPoints**：获取**网友视角**，直接提取社交媒体或评论区中的用户真实反馈与观点占比。
*   **ListPlanningProposal**：综合上述视角，获取最终的**选题策划列表**，包含大纲（Outlines）和摘要，可直接用于内容生成。

### 3. AI 智能融合与导出
*   **RunTopicSelectionMerge**：这是一个高级功能接口，允许开发者传入多个选题视角对象，利用大模型进行智能融合，生成一个新的、更全面的选题策划方案。该接口采用 SSE（Server-Sent Events）流式响应，适合实时展示生成过程。参考 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) 了解其请求结构与 Token 用量统计。
*   **ExportHotTopicPlanningProposals**：将生成的选题策划文档导出为 Word 或 XMind 格式，返回一个可公开访问的 URL。

## 关键参数说明

调用所有接口时，必须注意以下通用参数及特定业务参数：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `AgentKey` | string | 是 | 业务空间唯一标识。需在控制台获取，格式通常为 `xxxxx_p_efm`。 |
| `WorkspaceId` | string | 视接口而定 | 部分接口（如 RunTopicSelectionMerge）使用此参数替代 AgentKey 或作为补充，需确保权限正确。 |
| `TopicSource` | string | 否/是 | 热榜源标识。常见值：`Toutiao`, `Quark`, `Baidu`, `Sina`, `Custom`, `Aggregation`。在视角类接口中通常为必填。 |
| `Topic` | string | 否/是 | 热榜主题名称。在视角类接口中通常为必填，需与 TopicSource 配合使用。 |
| `NextToken` / `MaxResults` | string/int | 否 | 分页控制参数。大多数 List 接口采用 Token 分页机制而非传统页码。 |
| `NewsType` / `NewsTypes` | string/array | 否 | 仅用于 `ListHotNewsWithType`，指定新闻类别过滤。 |
| `ViewPointType` | string | 是 | 仅用于 `ListPlanningProposal`，指定策划类型，如 `HotViewPoints`, `FreshViewPoints` 等。 |

> **注意**：在 [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) 接口中，`CustomField` 参数支持精确匹配，长度上限为 255 字符；而 `CreateTimeStart` 和 `CreateTimeEnd` 需严格遵循 `yyyy-MM-dd HH:mm:ss` 格式。

## 使用方式与最佳实践

1.  **初始化阶段**：首先调用 `ListHotSources` 获取当前可用的热榜源列表，将其缓存以减少后续请求开销。
2.  **热点发现**：使用 `ListHotTopics` 或 `ListHotNewsWithType` 拉取最新热点。建议结合 `WithNews=true` 参数以获取更丰富的上下文信息。
3.  **视角挖掘**：选定具体 `Topic` 和 `TopicSource` 后，并行调用 `ListHotViewPoints`、`ListFreshViewPoints` 等接口，对比不同视角的内容差异。
4.  **智能策划**：若需要深度整合，可将前一步获取的多个视角对象组装成数组，传入 `RunTopicSelectionMerge` 接口。注意该接口返回的是流式数据，客户端需正确处理 SSE 事件（`task-started`, `task-finished`）。
5.  **结果导出**：最终确定的策划方案可通过 `ExportHotTopicPlanningProposals` 导出，便于团队协作或存档。

## 限制与注意事项

*   **权限配置**：所有 API 均需要在 RAM 策略中授予对应的 Action 权限（如 `aimiaobi:ListHotTopics`）。若遇到 `403 NoPermission` 错误，请检查 `WorkspaceId` 或 `AgentKey` 是否属于当前授权账号。
*   **URL 有效期**：`ExportHotTopicPlanningProposals` 返回的下载链接仅在 **1 小时**内有效，过期后需重新调用接口生成。
*   **异步任务状态**：对于 `Custom`（自定义）来源的话题，`ListHotTopics` 和 `GetTopicById` 返回的 `Status` 字段可能处于 `PENDING` 或 `RUNNING` 状态。开发者需轮询或监听直到状态变为 `SUCCESSED` 才能获取完整数据。
*   **数据一致性**：不同热榜源的数据更新频率不同，`Aggregation`（聚合）榜单可能存在延迟。在对时效性要求极高的场景中，建议优先查询单一头部平台（如 Toutiao 或 Baidu）的原始榜单。

## 来源文档

- [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics)
- [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotnewswithtype)
- [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotsources)
- [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhottopics)
- [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicbyid)
- [ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotviewpoints)
- [ListTimedViewAttitude - 获取时效性视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listtimedviewattitude-87c50823d6877c36.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtimedviewattitude)
- [ListFreshViewPoints - 获取新颖视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listfreshviewpoints-5ac76a5b6c3f4436.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listfreshviewpoints)
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)
- [ListWebReviewPoints - 获取网友视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listwebreviewpoints-3943abfd6701e5cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwebreviewpoints)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)
- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtopicselectionmerge)


