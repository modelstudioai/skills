# agent development api quanmiaolightapp 2024 08 01 dir other

本文档汇总了阿里云百炼平台“全妙轻应用”系列中，版本为 `2024-08-01` 的“其他”类 API 接口。这些接口主要涵盖新闻热点推荐、标签挖掘分析、企业 VOC（客户之声）分析以及异步任务管理等核心功能，旨在帮助开发者快速集成智能内容分析与处理服务。

## 核心功能模块

### 1. 新闻与热点互动
该模块提供基于用户意图的新闻热点获取能力，适用于车机或内容平台的播报场景。

*   **GenerateBroadcastNews**：理解用户意图（如“播报体育新闻”），返回对应频道的热点列表。
    > **注意**：此接口为历史接口，官方建议迁移至“播报单（热榜）问答接口 RunHotTopicChat”，后者完全覆盖了当前接口的能力且更完善。详见 [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md)。
*   **ListHotTopicSummaries**：查询完整播报单（热榜）内容，支持按分类、热点话题及版本筛选，默认获取最近版本数据。
    > **注意**：同样建议优先使用最新的 `GetHotTopicBroadcast` 接口以获得更完善的出入参支持。详见 [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md)。
*   **HotNewsRecommend**：根据提示词推荐热点新闻，返回包含标题、内容、链接及图片的结构化新闻列表。

### 2. 标签挖掘与分析
针对非结构化文本数据进行自动化标签提取和分析，支持同步提交与异步结果查询。

*   **SubmitTagMiningAnalysisTask**：提交标签挖掘任务。需定义标签体系（`tags`）、任务描述及待分析内容（通过 `url` 或 `contents` 传入）。
*   **GetTagMiningAnalysisTask**：根据 `taskId` 获取标签挖掘任务的执行状态及分析结果。
*   **ListAnalysisTagDetailByTaskId**：分页获取挖掘结果的明细列表，支持查看每条素材的具体标签值及原始响应。
*   **ExportAnalysisTagDetailByTaskId**：导出分析明细为 Excel 文件，返回临时公网下载 URL（有效期 1 小时）。

### 3. 企业 VOC 分析
专注于企业客户反馈数据的深度分析，支持复杂的标签体系和溯源功能。

*   **SubmitEnterpriseVocAnalysisTask**：提交企业 VOC 异步分析任务。支持自定义模型（如 `qwen-max`）、正向/反向筛选、溯源开关及 Batch API 调用以降低成本。
*   **GetEnterpriseVocAnalysisTask**：获取 VOC 分析任务结果，包含统计概览（总条数、标签维度统计）及 Token 消耗详情。

### 4. 通用任务管理
用于监控和管理上述异步任务的生命周期。

*   **BatchQueryTaskStatus**：批量查询任务状态（最多 100 条），返回每个任务的状态（PENDING, RUNNING, SUCCESSED, FAILED, CANCELED 等）。
*   **BatchCancelTasks**：批量取消指定类型的任务（最多 10000 条）。
*   **CancelAsyncTask**：根据单个 `taskId` 取消异步任务执行。
*   **GetTaskExecutionStatistics**：查询特定任务类型（`taskCode`）的执行统计信息，包括运行中、排队中、已完成数量及每分钟 TPM 趋势。
*   **GetFileContent**：根据 `fileKey` 获取已上传文件的内容，常用于后续处理流程中的数据读取。

## 关键参数说明

| 参数名 | 类型 | 必填 | 描述 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 业务空间唯一标识 | 需在百炼控制台首页左上角获取，格式通常为 `llm-xxx` |
| `taskId` | string | 视接口而定 | 异步任务 ID | 由 Submit 类接口返回，用于 Get/Cancel/List 类接口 |
| `modelId` | string | 否 | 模型 ID | 如 `qwen-max`，部分接口支持指定不同大模型以提升效果或成本效益 |
| `prompt` / `taskDescription` | string | 视接口而定 | 用户意图或任务描述 | 指导模型如何理解输入数据或执行分析逻辑 |
| `contents` / `url` | array/string | 二选一 | 待分析数据源 | 标签挖掘和 VOC 分析支持直接传入文本列表或文件 URL |
| `batchTask` | boolean | 否 | 是否启用 Batch API | 启用后费用减半，但时效性要求放宽至 24 小时内完成 |

## 使用方式与限制

1.  **调用方式**：所有接口均通过 HTTP POST 或 GET 请求调用，路径格式为 `/{workspaceId}/quanmiao/lightapp/{ActionName}`。建议使用 SDK（Java/Python）进行集成，可参考控制台“API”页签下的示例代码。
2.  **权限控制**：调用前需确保 RAM 用户或角色拥有对应的 `quanmiaolightapp:*` 操作权限。若遇到 `403 NoPermission` 错误，请检查 `workspaceId` 赋值是否正确及权限策略配置。
3.  **数据量限制**：
    *   `SubmitEnterpriseVocAnalysisTask` 中 `contents` 数组不超过 200 个元素；若超过，请使用 `url` 或 `fileKey` 方式上传文件（文件大小不超过 100M，素材个数不超过 6w 条）。
    *   `BatchQueryTaskStatus` 单次最多查询 100 个任务状态。
    *   `BatchCancelTasks` 单次最多取消 10000 个任务。
4.  **Token 计费**：大部分 AI 分析接口会返回 `usage` 字段，包含 `inputTokens` 和 `outputTokens`，开发者需关注 Token 消耗以控制成本。

> **注意**：部分文档中提到 `GenerateBroadcastNews` 和 `ListHotTopicSummaries` 为历史接口，虽然目前仍可用，但为了获得更好的维护性和功能扩展，强烈建议新项目采用推荐的替代接口（如 `RunHotTopicChat` 和 `GetHotTopicBroadcast`）。

## 来源文档

- [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-other)
- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generatebroadcastnews)
- [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submittagmininganalysistask)
- [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listhottopicsummaries)
- [GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettagmininganalysistask)
- [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-hotnewsrecommend)
- [BatchCancelTasks](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchcanceltasks-9234e45358e1202a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchcanceltasks)
- [GetFileContent - 获取文件内容](../../raw/_short/api-quanmiaolightapp-2024-08-01-getfilecontent-b1dd74b6c9057f18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getfilecontent)
- [BatchQueryTaskStatus](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchquerytaskst-3aa3c8014ce28c9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchquerytaskstatus)
- [CancelAsyncTask - 根据任务ID取消异步任务的执行](../../raw/_short/api-quanmiaolightapp-2024-08-01-cancelasynctask-1bdeca35791a88d7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-cancelasynctask)
- [ExportAnalysisTagDetailByTaskId - 根据任务ID导出分析明细](../../raw/_short/api-quanmiaolightapp-2024-08-01-exportanalysista-722b13f9c37799ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-exportanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getenterprisevoc-e53e5a1331ac721e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getenterprisevocanalysistask)
- [GetTaskExecutionStatistics](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettaskexecution-0755a796b0945344.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettaskexecutionstatistics)
- [ListAnalysisTagDetailByTaskId - 获取挖掘结果明细列表](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitenterprisevocanalysistask)


