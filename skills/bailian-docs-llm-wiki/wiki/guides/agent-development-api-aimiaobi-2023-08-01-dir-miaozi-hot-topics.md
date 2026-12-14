# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

妙策（Miaozi）热点选题 API 旨在为开发者提供从全网热榜获取、视角分析到内容策划的一站式能力。该模块支持聚合多源热点数据，通过 AI 生成时效性、新颖性及网友观点等多维度的选题视角，并允许将多个视角融合以生成最终的策划大纲。

## 核心功能与接口概览

该 API 集合主要包含以下三类功能：
1.  **热点数据获取**：拉取三方热榜源列表及具体热点话题详情。
2.  **视角分析与生成**：针对特定热点，获取热门、时效性、新颖性及网友评论视角。
3.  **策划与导出**：基于视角生成或融合选题策划方案，并支持导出文档。

### 1. 热点数据获取

*   **ListHotSources**：获取所有支持的平台热榜源标识（如 Toutiao, Quark, Baidu, Sina 等）。这是后续查询热点的基础。
*   **ListHotTopics**：根据热榜源、关键词或 ID 获取具体的热点事件列表。支持按创建时间、自定义字段筛选，并可返回关联的新闻摘要和结构化主题信息。详见 [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md)。
*   **GetTopicById**：通过热点 ID 精确获取单个热点事件的详细信息，包括热度值、来源、版本及异步任务状态（适用于自定义主题场景）。
*   **ListHotNewsWithType**：按新闻类别（社会时事、人物新闻、党政时事）获取热点新闻列表，支持分页和多选类别。

### 2. 视角分析与生成

针对已确定的热点主题（`Topic`）和热榜源（`TopicSource`），系统提供多种视角的挖掘能力：

*   **ListHotViewPoints**：获取当前最热门的公众观点及其占比，同时返回相关的新闻文章列表。
*   **ListTimedViewAttitude**：获取具有时效性的观点态度，适合追踪快速发酵的事件。
*   **ListFreshViewPoints**：挖掘新颖、独特的切入角度，帮助内容差异化竞争。
*   **ListWebReviewPoints**：聚合网友评论中的典型观点，反映大众情绪和争议点。

> **注意**：上述四个视角接口均需要传入 `AgentKey`、`TopicSource` 和 `Topic` 作为必填参数。返回结构中通常包含 `ViewPoints` 数组，每个元素含有生成的视角标题（`Point`）、摘要（`Summary`）以及详细的大纲（`Outlines`）。

### 3. 策划融合与导出

*   **RunTopicSelectionMerge**：这是一个 LLM 驱动的功能，允许开发者传入多个待融合的选题视角（`Topics` 数组），并通过自定义 Prompt 指导模型将这些视角整合为一个统一的选题策划对象。该接口返回流式响应（SSE），包含生成的文本结果和结构化的 Topic 对象。参考 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) 了解请求参数细节。
*   **ListPlanningProposal**：获取已生成的选题策划列表，可按视角类型（如 CustomViewPoints, HotViewPoints 等）进行筛选。
*   **ExportHotTopicPlanningProposals**：将选题策划结果导出为 Word 或 XMind 格式。返回一个可公开访问的 URL，**该链接有效期为一小时**。详见 [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md)。

## 关键参数说明

| 参数名 | 类型 | 描述 | 备注 |
| :--- | :--- | :--- | :--- |
| `AgentKey` | string | 业务空间唯一标识 | 几乎所有接口的必填项，需提前在控制台获取 |
| `WorkspaceId` | string | 业务空间 ID | 仅在 `RunTopicSelectionMerge` 中使用 |
| `TopicSource` | string | 热榜源标识 | 如 `Toutiao`, `Quark`, `Aggregation` (聚合榜) |
| `Topic` | string | 热榜主题名称 | 需与 `TopicSource` 配合使用 |
| `NextToken` / `MaxResults` | string/int | 分页控制 | 用于 List 类接口的游标分页 |
| `Prompt` | string | 自定义融合指令 | 仅用于 `RunTopicSelectionMerge`，影响生成风格 |

## 使用方式与限制

1.  **鉴权与权限**：
    *   所有接口均需通过 RAM 授权。例如调用 `RunTopicSelectionMerge` 需要 `aimiaobi:RunTopicSelectionMerge` 权限。
    *   若遇到 `403 NoPermission` 错误，请检查 `WorkspaceId` 或 `AgentKey` 是否正确赋值，以及 RAM 用户是否具备对应 Action 权限。

2.  **数据一致性**：
    *   热点数据具有时效性，建议在使用 `ListHotTopics` 获取最新数据后，立即调用视角分析接口。
    *   `TopicVersion` 可用于锁定特定时间点的数据快照，避免在长流程处理中因数据更新导致的不一致。

3.  **异步任务处理**：
    *   对于自定义主题（Custom Source），部分操作可能涉及异步任务。返回参数中的 `Status` 或 `TaskStatus` 字段指示任务进度（PENDING, RUNNING, SUCCESSED, FAILED 等）。开发者需轮询或监听回调以获取最终结果。

4.  **导出限制**：
    *   导出的文档 URL 仅在一小时内有效，请在获取链接后立即下载或转发至内部存储系统。

5.  **iframe 嵌入**：
    *   全妙产品支持 iframe 嵌入模式，若前端集成需求较高，可参考官方提供的 [客户对接_全妙公有云 iframe 定制方案](../../quanmiao-more/iframe-embedding-scheme.md) 进行非 API 方式的集成。

## 来源文档

- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtopicselectionmerge)
- [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotnewswithtype)
- [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotsources)
- [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhottopics)
- [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicbyid)
- [ListTimedViewAttitude - 获取时效性视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listtimedviewattitude-87c50823d6877c36.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtimedviewattitude)
- [ListFreshViewPoints - 获取新颖视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listfreshviewpoints-5ac76a5b6c3f4436.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listfreshviewpoints)
- [ListWebReviewPoints - 获取网友视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listwebreviewpoints-3943abfd6701e5cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwebreviewpoints)
- [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)
- [ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotviewpoints)
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)


