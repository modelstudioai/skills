# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼轻应用（QuanMiaoLightApp）API 版本 `2024-08-01` 中「其他」目录下的 14 个接口，覆盖新闻热榜播报、标签挖掘、企业 VOC 分析、异步任务管理与文件内容读取五类能力。这些接口均为 ROA 风格，路径统一为 `/{workspaceId}/quanmiao/lightapp/{action}`，多数分析类接口采用「提交任务 → 轮询状态 → 拉取明细/导出」的异步模式。完整接口清单见 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md)。

## 接口总览

| 分类 | 接口 | 方法与路径（省略 `/{workspaceId}/quanmiao/lightapp` 前缀） |
| --- | --- | --- |
| 新闻热榜 | GenerateBroadcastNews | `POST /GenerateBroadcastNews` |
| 新闻热榜 | HotNewsRecommend | `POST /hotNewsRecommend` |
| 新闻热榜 | ListHotTopicSummaries | `POST /listHotTopicSummaries` |
| 标签挖掘 | SubmitTagMiningAnalysisTask | `POST /submitTagMiningAnalysisTask` |
| 标签挖掘 | GetTagMiningAnalysisTask | `GET /getTagMiningAnalysisTask` |
| 标签挖掘 | ListAnalysisTagDetailByTaskId | `GET /listAnalysisTagDetailByTaskId` |
| 标签挖掘 | ExportAnalysisTagDetailByTaskId | `POST /exportAnalysisTagDetailByTaskId` |
| 企业 VOC | SubmitEnterpriseVocAnalysisTask | `POST /submitEnterpriseVocAnalysisTask` |
| 企业 VOC | GetEnterpriseVocAnalysisTask | `GET /getEnterpriseVocAnalysisTask` |
| 任务管理 | BatchQueryTaskStatus | `POST /batchQueryTaskStatus` |
| 任务管理 | BatchCancelTasks | `PUT /batchCancelTasks` |
| 任务管理 | CancelAsyncTask | `POST /cancelAsyncTask` |
| 任务管理 | GetTaskExecutionStatistics | `GET /getTaskExecutionStatistics` |
| 文件 | GetFileContent | `POST /getFileContent` |

> **注意**：`GenerateBroadcastNews` 与 `HotNewsRecommend` 均被官方标注为历史接口，能力已被「播报单（热榜）问答接口 RunHotTopicChat」完全覆盖；`ListHotTopicSummaries` 建议改用 AiMiaoBian `2023-08-01` 的 `GetHotTopicBroadcast`（出入参更完善）。新项目不要再基于这三个接口开发。详见 [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) 与 [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md)。

## 模型与功能支持

- **模型选择**：标签挖掘与企业 VOC 提交接口均支持 `modelId` 参数（示例值 `qwen-max`），不传时由服务端选择默认模型；VOC 结果接口会回传 `modelId` / `modelName`（如 `qwen-max` / 千问-MAX）。
- **Batch API 降本**：`batchTask=true` 时走模型 BATCH API，**费用减半、时效性 24 小时内**。支持 Batch 的模型为通义千问 Max、Plus、Flash、Turbo、Long 的稳定版本及部分 latest 版本，以及 QwQ 系列（`qwq-32b-preview`）。
- **溯源**：VOC 的 `sourceTrace=true` 会在明细中返回 `sourceList`（溯源原文），但**启用溯源时不支持自定义 `outputFormat`**。
- **筛选标签**：VOC 支持 `filterTags` 与 `positiveFilter`（`true` 正向筛选，默认；`false` 反向筛选），统计结果分别落在 `tagDimensionStatistics` 与 `filterDimensionStatistics`。

## 关键参数

### 公共参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `workspaceId` | Path | 百炼业务空间唯一标识，形如 `llm-xxx`。多数接口标为必填，部分标为可选，实际调用建议一律传入，否则易触发 403 `NoPermission` |
| `apiKey` | Body | 百炼 API Key（`sk-xxx`），标签挖掘 / VOC 提交接口可选 |
| `taskId` | Query/Body | 异步任务 ID，由提交接口返回 |
| `taskCode` | Query/Body | 任务类型标识（如 `EssayCorrectionTask`），批量查询/取消/统计接口必填 |

### 标签挖掘提交（SubmitTagMiningAnalysisTask）

- `taskDescription`：任务描述提示词。
- `tags[]`：标签体系，每项含 `tagName` + `tagDefinePrompt`（标签定义提示词）。
- `outputFormat`：输出格式约束，例如 `请返回如下JSON格式，{"key1":"","key2":""}`。
- `businessType`：业务类型（示例 `clueMining`）；`extraInfo`：额外信息。
- **数据源二选一**：`contents[]`（字符串数组）或 `url`（文本文件 URL，每条内容以换行符分隔）。
- 返回 `data.taskId`。参数细节见 [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md)。

### 企业 VOC 提交（SubmitEnterpriseVocAnalysisTask）

- **数据源三选一**：`contents[]`（对象数组，含 `text` + `id`）、`url`、`fileKey`。
- `contents[]` 最多 **200 条**，单条 `text` 不超过 **1 万字符**；超量请改用 `url` 或 `fileKey`。
- `url` 文件整体不超过 **100 MB**，素材条数不超过 **6 万条**。
- `fileKey` 为全妙 SaaS 页面上传后获得的唯一 key（形如 `oss://default/aimiaobi-service-prod/...`）。
- `outputFormat` 不传时，服务端会依据 `taskDescription` 自动生成 JSON 格式约束。
- 完整约束见 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)。

### 分页参数

`ListHotTopicSummaries` 与 `ListAnalysisTagDetailByTaskId` 使用 `nextToken` + `maxResults` 游标分页：`nextToken` 置空表示从头读取，返回的 `nextToken` 为空表示读取完毕。`ListHotTopicSummaries` 的 `maxResults` **默认 100、最大 1000**，并可按 `category` / `hotTopic` / `hotTopicVersion`（如 `2024-09-13_12`）过滤；不指定版本时返回最近版本播报单。

## 使用方式

### 典型异步流程

```text
1. POST /{workspaceId}/quanmiao/lightapp/submitEnterpriseVocAnalysisTask
   → data.taskId
2. GET  /{workspaceId}/quanmiao/lightapp/getEnterpriseVocAnalysisTask?taskId=...
   → data.status（PENDING / RUNNING / SUCCESSED / FAILED / CANCELED）
   → data.statisticsOverview（总条数、标签值分布）、data.usage
3. GET  /{workspaceId}/quanmiao/lightapp/listAnalysisTagDetailByTaskId?taskId=...&maxResults=100
   → data[].content / contentTags[].tagName / tags[] / originResponse / sourceList
4. POST /{workspaceId}/quanmiao/lightapp/exportAnalysisTagDetailByTaskId
   → data 为 xlsx 临时下载 URL（1 小时失效）
```

标签挖掘流程同构：`submitTagMiningAnalysisTask` → `getTagMiningAnalysisTask` → `listAnalysisTagDetailByTaskId` / `exportAnalysisTagDetailByTaskId`。

### 批量任务管理

- `BatchQueryTaskStatus`：按 `taskCode` + `taskIds[]` 查询，返回 `taskStatusList[]`（`taskId` / `status` / `errorMessage`）。
- `BatchCancelTasks`：按 `taskCode` + `taskIds[]` 取消，返回逐条 `results[]`（`taskId` / `success` / `errorMessage`），需按条判断成功与否。
- `CancelAsyncTask`：单任务取消，`data` 为 boolean 表示是否取消成功。
- `GetTaskExecutionStatistics`：按 `taskCode` 返回 `runningCount` / `waitingCount` / `completedCount`，以及最近一天分钟粒度的 `tpmPerMinute[]`（`time` 格式 `yyyy-MM-dd HH:mm`）。

### 文件内容读取

`GetFileContent` 传入 `fileKey`（妙笔服务文件唯一标识）返回 `data.content` 纯文本，可用于在提交分析前校验上传文件内容。见 [GetFileContent - 获取文件内容](../../raw/_short/api-quanmiaolightapp-2024-08-01-getfilecontent-b1dd74b6c9057f18.md)。

### 调用与鉴权

- 可在 OpenAPI Explorer（`api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/{Action}`）在线调试并生成 SDK 示例；热榜类接口也可参考百炼控制台「API」页签下的 Java / Python 示例。
- RAM 授权 Action 形如 `quanmiaolightapp:SubmitTagMiningAnalysisTask`，资源类型均为「全部资源（`*`）」，无条件关键字与关联操作。`BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics` 文档标注「暂无授权信息透出」，但错误码中同样包含 403 `NoPermission`。

## 限制与注意事项

- **批量条数上限不一致**：`BatchCancelTasks` 的 `taskIds` 最多 **10000** 条，而 `BatchQueryTaskStatus` 最多 **100** 条。批量取消后若需核对状态，需分批查询。
- **导出链接时效**：`ExportAnalysisTagDetailByTaskId` 返回的公网下载 URL **1 小时后失效**，需及时下载或转存。
- **互斥参数**：`sourceTrace=true` 与自定义 `outputFormat` 互斥；数据源 `contents` / `url` / `fileKey` 必须择一。
- **常见错误码**：403 `NoPermission`（`Please check the assignment of the workspaceId`）为最高频错误，优先排查 `workspaceId` 与 RAM 授权；其余错误码见错误中心 `api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。

> **注意**：任务状态枚举在不同文档中拼写不一致。[GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) 写作 `SUCCESSED / FAILED / CANCELED / PENDIN / SUSPENDE / RUNNIN`（疑似截断），而 `BatchQueryTaskStatus`、`GetEnterpriseVocAnalysisTask` 写作 `PENDING / RUNNING / SUCCESSED / FAILED / CANCELED`（后者另有 `NOT_FOUND`）。注意成功态是 `SUCCESSED` 而非 `SUCCEEDED`；建议以 [BatchQueryTaskStatus](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchquerytaskst-3aa3c8014ce28c9d.md) 的枚举为准，并对未知值做兜底处理。

> **注意**：部分返回字段类型在文档表格与示例中不一致：`GetFileContent` 的 `success` 表格标为 string、示例为 boolean；`GetTagMiningAnalysisTask` 的 `httpStatusCode` 表格标为 string、示例为数字；`HotNewsRecommend` 的 `code` 表格标为 string（示例值 `200`）、示例 JSON 中为数字。反序列化时建议对这些字段做宽松类型处理。

> **注意**：`CancelAsyncTask`、`SubmitEnterpriseVocAnalysisTask`、`GetEnterpriseVocAnalysisTask` 等文档的「正常返回示例」实际展示的是 403 `NoPermission` 失败报文（`success: false`），不要据此判断成功响应结构；成功时应以 `success=true` 且 `code` 为 `successful` / `Success` 为准。

## 来源文档

- [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-other)
- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generatebroadcastnews)
- [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submittagmininganalysistask)
- [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listhottopicsummaries)
- [GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettagmininganalysistask)
- [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-hotnewsrecommend)
- [GetFileContent - 获取文件内容](../../raw/_short/api-quanmiaolightapp-2024-08-01-getfilecontent-b1dd74b6c9057f18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getfilecontent)
- [BatchCancelTasks](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchcanceltasks-9234e45358e1202a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchcanceltasks)
- [BatchQueryTaskStatus](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchquerytaskst-3aa3c8014ce28c9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchquerytaskstatus)
- [CancelAsyncTask - 根据任务ID取消异步任务的执行](../../raw/_short/api-quanmiaolightapp-2024-08-01-cancelasynctask-1bdeca35791a88d7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-cancelasynctask)
- [ExportAnalysisTagDetailByTaskId - 根据任务ID导出分析明细](../../raw/_short/api-quanmiaolightapp-2024-08-01-exportanalysista-722b13f9c37799ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-exportanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getenterprisevoc-e53e5a1331ac721e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getenterprisevocanalysistask)
- [GetTaskExecutionStatistics](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettaskexecution-0755a796b0945344.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettaskexecutionstatistics)
- [ListAnalysisTagDetailByTaskId - 获取挖掘结果明细列表](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitenterprisevocanalysistask)


