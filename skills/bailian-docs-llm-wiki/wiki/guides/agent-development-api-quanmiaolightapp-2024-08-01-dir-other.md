# agent development api quanmiaolightapp 2024 08 01 dir other

本文档汇总了阿里云百炼轻应用（QuanMiaoLightApp）在 `2024-08-01` 版本中“其他”目录下的 API 接口，主要涵盖新闻热榜互动、标签挖掘分析、企业 VOC 分析以及[异步任务管理](../concepts/async-task-management.md)等功能。这些接口旨在帮助开发者快速集成内容推荐、数据打标及任务状态监控能力，部分历史接口已建议迁移至更完善的替代方案。

## 核心功能与接口概览

该目录下的接口主要分为三大类：新闻热点相关、标签/VOC 分析相关、以及通用任务管理相关。

### 1. 新闻热点与播报
此类接口用于获取车机或内容平台的新闻热榜数据。

*   **GenerateBroadcastNews**：理解用户意图（如“播报体育新闻”），返回对应频道的热点列表。
    *   > **注意**：此为历史接口，官方文档明确指出其能力已被“播报单（热榜）问答接口 RunHotTopicChat”完全覆盖，建议新接入使用后者 [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md)。
*   **ListHotTopicSummaries**：查询完整播报单内容，支持按分类、热点名称、版本筛选，并支持分页。
    *   > **注意**：同样为历史接口，建议迁移至出入参更完善的 `GetHotTopicBroadcast` 接口 [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md)。
*   **HotNewsRecommend**：基于提示词推荐热点新闻，返回包含标题、内容、来源及图片的新闻列表。
    *   > **注意**：亦被标记为历史接口，建议走 `RunHotTopicChat` [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md)。

### 2. 标签挖掘与企业 VOC 分析
此类接口支持对文本数据进行自动化标签提取和分析，适用于舆情监控、线索挖掘等场景。

*   **SubmitTagMiningAnalysisTask**：提交标签挖掘任务。支持通过 `contents` 数组或 `url` 传入待分析数据，可自定义标签体系（`tags`）和输出格式。
*   **GetTagMiningAnalysisTask**：根据 `taskId` 获取标签挖掘任务的执行结果，包括模型响应文本、Token 消耗及任务状态。
*   **SubmitEnterpriseVocAnalysisTask**：提交企业 VOC（Voice of Customer）分析任务。支持更复杂的配置，如过滤标签（`filterTags`）、溯源开关（`sourceTrace`）以及 Batch API 调用以降低成本。
*   **GetEnterpriseVocAnalysisTask**：获取 VOC 分析任务结果，包含统计概览（总条数、标签维度统计）及 Token 用量。
*   **ListAnalysisTagDetailByTaskId**：分页获取挖掘结果的明细列表，支持查看每条素材的具体标签值及原始响应。
*   **ExportAnalysisTagDetailByTaskId**：将分析明细导出为 Excel 文件，返回临时公网下载 URL（有效期 1 小时）。

### 3. 通用任务管理
针对上述异步任务提供的统一管理能力。

*   **BatchQueryTaskStatus**：批量查询任务状态（最多 100 条），返回每个任务的状态（PENDING, RUNNING, SUCCESSED, FAILED, CANCELED, NOT_FOUND）。
*   **BatchCancelTasks**：批量取消任务（最多 10000 条），需指定 `taskCode` 和 `taskIds`。
*   **CancelAsyncTask**：取消单个异步任务。
*   **GetTaskExecutionStatistics**：查询特定任务类型（`taskCode`）的执行统计信息，包括运行中、排队中、已完成的任务数量及最近一天的 TPM（每分钟完成任务数）趋势。
*   **GetFileContent**：根据 `fileKey` 获取妙笔服务中的文件内容。

## 关键参数说明

在使用上述接口时，以下参数至关重要：

| 参数名 | 类型 | 必填 | 描述 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 百炼业务空间唯一标识 | 需在控制台首页左上角获取，格式通常为 `llm-xxx` |
| `taskId` | string | 视接口而定 | 异步任务 ID | 由 Submit 类接口返回，用于后续查询、取消或导出 |
| `taskCode` | string | 视接口而定 | 任务类型标识 | 如 `EssayCorrectionTask`，用于批量操作和统计 |
| `modelId` | string | 否 | 模型 ID | 默认可能使用系统预设模型，可指定如 `qwen-max` |
| `batchTask` | boolean | 否 | 是否使用 Batch API | 启用后费用减半，但时效性要求放宽至 24 小时内完成 |

## 使用方式与限制

### 调用方式
所有接口均遵循 RESTful 风格，基础路径为 `/{workspaceId}/quanmiao/lightapp/...`。
*   **同步接口**：如 `GenerateBroadcastNews`、`HotNewsRecommend`，直接返回结果。
*   **异步接口**：如 `SubmitTagMiningAnalysisTask`、`SubmitEnterpriseVocAnalysisTask`，先提交任务获取 `taskId`，再通过 `Get...Task` 或 `BatchQueryTaskStatus` 轮询结果。

### 权限与安全
*   **RAM 授权**：大部分接口需要在 RAM 策略中授予对应的 Action 权限，例如 `quanmiaolightapp:GenerateBroadcastNews`、`quanmiaolightapp:SubmitTagMiningAnalysisTask` 等。若未授权，通常会返回 `403 NoPermission` 错误。
*   **API Key**：部分提交任务的接口（如标签挖掘）允许传入 `apiKey`，若不传则使用当前账号默认的百炼 API Key。

### 数据限制
*   **输入规模**：
    *   `SubmitEnterpriseVocAnalysisTask` 的 `contents` 数组不超过 200 个元素；若数据量大，建议使用 `url` 或 `fileKey` 方式传入文件，整体文件大小不超过 100M，素材个数不超过 6w 条。
    *   `BatchQueryTaskStatus` 单次最多查询 100 个任务 ID。
    *   `BatchCancelTasks` 单次最多取消 10000 个任务 ID。
*   **分页机制**：查询列表类接口（如 `ListHotTopicSummaries`, `ListAnalysisTagDetailByTaskId`）通常采用 `nextToken` + `maxResults` 的分页模式，`maxResults` 默认 100，最大 1000。

### 注意事项
> **注意**：由于部分接口（如 GenerateBroadcastNews, ListHotTopicSummaries, HotNewsRecommend）已被标记为“历史接口”，虽然目前仍可调用，但为了获得更好的维护支持和功能扩展，强烈建议开发者评估迁移至推荐的替代接口（如 RunHotTopicChat 或 GetHotTopicBroadcast）。此外，导出文件链接具有时效性（1 小时），请在获取后立即下载。

## 来源文档

- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generatebroadcastnews)
- [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-other)
- [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listhottopicsummaries)
- [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submittagmininganalysistask)
- [GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettagmininganalysistask)
- [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-hotnewsrecommend)
- [GetFileContent - 获取文件内容](../../raw/_short/api-quanmiaolightapp-2024-08-01-getfilecontent-b1dd74b6c9057f18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getfilecontent)
- [BatchCancelTasks](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchcanceltasks-9234e45358e1202a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchcanceltasks)
- [BatchQueryTaskStatus](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchquerytaskst-3aa3c8014ce28c9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchquerytaskstatus)
- [ExportAnalysisTagDetailByTaskId - 根据任务ID导出分析明细](../../raw/_short/api-quanmiaolightapp-2024-08-01-exportanalysista-722b13f9c37799ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-exportanalysistagdetailbytaskid)
- [CancelAsyncTask - 根据任务ID取消异步任务的执行](../../raw/_short/api-quanmiaolightapp-2024-08-01-cancelasynctask-1bdeca35791a88d7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-cancelasynctask)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getenterprisevoc-e53e5a1331ac721e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getenterprisevocanalysistask)
- [GetTaskExecutionStatistics](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettaskexecution-0755a796b0945344.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettaskexecutionstatistics)
- [ListAnalysisTagDetailByTaskId - 获取挖掘结果明细列表](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitenterprisevocanalysistask)


