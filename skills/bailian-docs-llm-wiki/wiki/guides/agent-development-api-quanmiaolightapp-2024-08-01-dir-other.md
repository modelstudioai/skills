# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼「全妙轻应用」（QuanMiaoLightApp）API 版本 `2024-08-01` 中「其他」目录下的 14 个接口，覆盖新闻热榜播报、标签挖掘、企业 VOC 分析、异步任务管理与文件内容读取等能力。这些接口大多为「提交异步任务 → 轮询状态 → 拉取明细/导出」的模式，路径统一以 `/{workspaceId}/quanmiao/lightapp/` 为前缀。完整目录见 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md)。

## 接口清单

| 接口 | 方法与路径（省略 `/{workspaceId}/quanmiao/lightapp` 前缀） | 用途 |
| --- | --- | --- |
| GenerateBroadcastNews | `POST /GenerateBroadcastNews` | 理解用户意图，返回对应频道热点列表（历史接口） |
| HotNewsRecommend | `POST /hotNewsRecommend` | 新闻热点推荐，返回新闻正文/链接/图片（历史接口） |
| ListHotTopicSummaries | `POST /listHotTopicSummaries` | 查询完整播报单（热榜），支持分类、版本、分页 |
| SubmitTagMiningAnalysisTask | `POST /submitTagMiningAnalysisTask` | 提交标签挖掘异步任务 |
| GetTagMiningAnalysisTask | `GET /getTagMiningAnalysisTask` | 获取标签挖掘任务结果（含模型原始输出与 usage） |
| ListAnalysisTagDetailByTaskId | `GET /listAnalysisTagDetailByTaskId` | 分页获取挖掘结果明细 |
| ExportAnalysisTagDetailByTaskId | `POST /exportAnalysisTagDetailByTaskId` | 导出明细为 xlsx，返回临时下载 URL |
| SubmitEnterpriseVocAnalysisTask | `POST /submitEnterpriseVocAnalysisTask` | 提交企业 VOC 异步分析任务 |
| GetEnterpriseVocAnalysisTask | `GET /getEnterpriseVocAnalysisTask` | 获取 VOC 任务状态、用量与标签统计概览 |
| CancelAsyncTask | `POST /cancelAsyncTask` | 按 taskId 取消单个异步任务 |
| BatchCancelTasks | `PUT /batchCancelTasks` | 按 taskCode 批量取消任务 |
| BatchQueryTaskStatus | `POST /batchQueryTaskStatus` | 按 taskCode 批量查询任务状态 |
| GetTaskExecutionStatistics | `GET /getTaskExecutionStatistics` | 查询任务执行情况统计（运行/排队/完成数、TPM） |
| GetFileContent | `POST /getFileContent` | 按 fileKey 读取文件文本内容 |

> **注意**：`BatchCancelTasks` 使用 `PUT`，与其他写接口的 `POST` 不一致；`GetTagMiningAnalysisTask`、`GetEnterpriseVocAnalysisTask`、`ListAnalysisTagDetailByTaskId`、`GetTaskExecutionStatistics` 为 `GET`，参数走 query，其余走 body。

## 支持的模型与功能

- **模型选择**：标签挖掘与 VOC 任务通过 `modelId` 指定模型，文档示例为 `qwen-max`；VOC 结果中会回传 `modelId` 与 `modelName`（如「千问-MAX」）。
- **Batch API 降本**：`batchTask=true` 时走模型 BATCH API，费用减半、时效性 24 小时内。据 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)，支持 Batch 的模型为通义千问 Max、Plus、Flash、Turbo、Long 的稳定版本及部分 latest 版本，以及 QwQ 系列（`qwq-32b-preview`）。
- **标签体系**：`tags`（内容标签）与 `filterTags`（过滤标签，仅 VOC）均由 `tagName` + `tagDefinePrompt` 定义，标签语义完全由 Prompt 描述驱动。
- **溯源**：VOC 支持 `sourceTrace`，开启后明细接口返回 `sourceList` 溯源原文。
- **热榜数据**：返回频道 `category`、热点 `hotTopic`、版本号 `hotTopicVersion`（形如 `2024-09-13_12`）、热度 `hotValue`、文本摘要与结构化摘要、关联新闻列表。

## 关键参数

### 通用

| 参数 | 说明 |
| --- | --- |
| `workspaceId` | 路径参数，百炼业务空间唯一标识（`llm-xxx`），所有接口必传 |
| `taskId` | 提交类接口返回，后续查询/取消/导出均以此为准 |
| `taskCode` | 批量类接口与统计接口的任务类型标识，示例 `EssayCorrectionTask` |
| `apiKey` | 百炼 API Key（`sk-xxx`），提交类接口可选传入 |

> **注意**：多篇文档（如 `GetTagMiningAnalysisTask`、`CancelAsyncTask`、`BatchCancelTasks`）将 `workspaceId` 标为「否」，但它是 URL 路径占位符，实际不可省略；缺失会触发 403 `NoPermission`。以路径语法为准。

### 提交类任务（标签挖掘 / VOC）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `taskDescription` | string | 任务描述，例如「按标签体系对数据进行打标」 |
| `tags[].tagName` / `tagDefinePrompt` | string | 标签名与标签定义 Prompt |
| `filterTags[]` | array | 仅 VOC，过滤标签；配合 `positiveFilter`（true 正向筛选，默认；false 反向） |
| `outputFormat` | string | 输出格式提示词；VOC 不传时按任务描述自动生成 JSON 格式 |
| `contents` / `url` / `fileKey` | — | 素材来源。标签挖掘为 `contents`、`url` 二选一；VOC 为三选一 |
| `extraInfo` | string | 业务补充信息 |
| `sourceTrace` | boolean | 仅 VOC，启用溯源 |
| `batchTask` | boolean | 是否走 BATCH API |

### 分页与筛选

- `ListHotTopicSummaries`：`category`、`hotTopic`、`hotTopicVersion` 可选筛选；`maxResults` 默认 100、最大 1000；用 `nextToken` 翻页，响应含 `totalCount`。
- `ListAnalysisTagDetailByTaskId`：`nextToken` 置空表示从头读取，返回的 `nextToken` 为空代表读完。
- `ExportAnalysisTagDetailByTaskId`：支持 `category` 单分类与 `categories` 多分类筛选。

### 任务状态枚举

`BatchQueryTaskStatus` / `GetEnterpriseVocAnalysisTask` 定义为：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消），批量查询额外有 `NOT_FOUND`（任务不存在）。

> **注意**：[GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) 中的枚举写作 `PENDIN`、`SUSPENDE`、`RUNNIN`（疑似文档截断），且多出「挂起」状态。建议客户端做容错匹配（前缀/去尾字符比较），不要硬编码全等判断。

## 使用方式

1. **调试与 SDK**：所有接口均可在 OpenAPI Explorer（`api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/<Action>`）直接运行并自动生成 SDK 示例；热榜类接口也可参考控制台「API」页签下的 Java / Python 示例。
2. **提交任务**：调用 `SubmitTagMiningAnalysisTask` 或 `SubmitEnterpriseVocAnalysisTask`，从 `data.taskId` 取任务 ID。
3. **轮询状态**：单任务用对应的 `Get*AnalysisTask`；批量场景用 `BatchQueryTaskStatus`（一次最多 100 个 taskId），或用 `GetTaskExecutionStatistics` 观察 `runningCount` / `waitingCount` / `completedCount` 与最近一天分钟级完成量 `tpmPerMinute`。
4. **消费结果**：
   - 逐条明细：`ListAnalysisTagDetailByTaskId`，返回 `content`、`contentTags[].tagName/tags`、`originResponse`（模型原始响应）、`sourceList`。
   - 模型级输出与计费：`GetTagMiningAnalysisTask` 的 `results[].payload.output.text` 与 `usage.inputToken/outputToken/totalToken`。
   - 统计概览：`GetEnterpriseVocAnalysisTask` 的 `statisticsOverview.count`、`tagDimensionStatistics`、`filterDimensionStatistics`。
   - 离线导出：`ExportAnalysisTagDetailByTaskId` 返回 xlsx 下载 URL。
5. **取消任务**：单个用 `CancelAsyncTask`（`data` 为 boolean 表示是否取消成功）；批量用 `BatchCancelTasks`，逐条返回 `taskId` / `success` / `errorMessage`。
6. **读取文件**：`GetFileContent` 传入妙笔服务的 `fileKey`（`oss://...`），返回 `data.content`。

## 限制和注意事项

**容量与配额**

- VOC `contents` 数组不超过 200 个，单条 `text` 不超过 1 万字符；超量请改用 `url` 或 `fileKey`。
- VOC `url` 文件整体不超过 100 MB，素材条数不超过 6 万条。
- 标签挖掘 `url` 指向的文本文件，每条内容以换行符分隔。
- `BatchQueryTaskStatus.taskIds` 最多 100 条；`BatchCancelTasks.taskIds` 最多 10000 条。
- `ListHotTopicSummaries.maxResults` 默认 100、上限 1000。

**时效性**

- `ExportAnalysisTagDetailByTaskId` 返回的是临时公网下载 URL，**1 小时后失效**，需及时下载或重新导出。
- `batchTask=true` 的任务时效性为 24 小时内，不适合实时链路。

**互斥与依赖**

- 启用 `sourceTrace` 时不支持自定义 `outputFormat`。
- `contents` / `url` / `fileKey` 互斥，只能选一种；`fileKey` 需从全妙 SaaS 页面上传获取。

**错误处理**

- 统一错误码 403 `NoPermission`：`You are not authorized to perform this action, Please check the assignment of the workspaceId.`，优先排查 workspaceId 与 RAM 授权。
- RAM 授权点形如 `quanmiaolightapp:<Action>`，资源类型为「全部资源」，不支持资源级授权；`BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics` 文档标注「暂无授权信息透出」。
- 判断成功请以 `success` + `httpStatusCode` 为准，`code` 字段在不同接口中取值风格不统一（`successful` / `Success` / `200`）。

> **注意**：`GenerateBroadcastNews` 与 `HotNewsRecommend` 均为历史接口，官方建议改用播报单（热榜）问答接口 `RunHotTopicChat`，其能力完全覆盖这两个接口；新集成不应再使用。

> **注意**：[ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) 建议迁移到 `GetHotTopicBroadcast`（出入参更完善），但该接口属于 **AiMiaoBi 2023-08-01** 命名空间，而非本目录的 QuanMiaoLightApp 2024-08-01，迁移时需更换产品与 SDK 客户端。

> **注意**：返回字段类型在文档间存在不一致：`GetFileContent.success` 标为 string（示例为 boolean `true`）、`GetTagMiningAnalysisTask.httpStatusCode` 标为 string（示例为数字 200）、`HotNewsRecommend.code` 标为 string（示例为数字 200）。反序列化时建议对这些字段做宽松类型处理。

> **注意**：`CancelAsyncTask`、`SubmitEnterpriseVocAnalysisTask`、`GetEnterpriseVocAnalysisTask` 的「正常返回示例」实际展示的是 403 无权限响应（`success: false`），不能作为成功响应的参考模板。

## 来源文档

- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generatebroadcastnews)
- [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-other)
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


