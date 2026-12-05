# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼轻应用（QuanMiaoLightApp）`2024-08-01` 版本 API 中「其他」目录下的全部接口，涵盖新闻热榜播报、标签挖掘分析、企业 VOC 分析以及异步任务管理四大类能力。所有接口均以 `workspaceId` 作为路径参数，通过 RESTful 风格调用，支持 OpenAPI Explorer 在线调试和 SDK 集成。

---

## 接口总览

根据 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) 目录文档，本分类共包含 14 个接口，按功能可分为以下几组：

| 功能分组 | 接口名称 | HTTP 方法 | 说明 |
|---------|---------|-----------|------|
| **新闻热榜** | GenerateBroadcastNews | POST | 理解用户意图，返回对应频道热点列表（历史接口） |
| | HotNewsRecommend | POST | 新闻热点推荐（历史接口） |
| | ListHotTopicSummaries | POST | 查询完整播报单，支持分页和版本筛选 |
| **标签挖掘** | SubmitTagMiningAnalysisTask | POST | 提交标签挖掘异步任务 |
| | GetTagMiningAnalysisTask | GET | 获取标签挖掘任务结果 |
| | ListAnalysisTagDetailByTaskId | GET | 分页获取挖掘结果明细 |
| | ExportAnalysisTagDetailByTaskId | POST | 导出挖掘明细为 Excel（临时下载链接，1 小时有效） |
| **企业 VOC** | SubmitEnterpriseVocAnalysisTask | POST | 提交企业 VOC 异步分析任务 |
| | GetEnterpriseVocAnalysisTask | GET | 获取 VOC 分析任务结果及统计概览 |
| **任务管理** | CancelAsyncTask | POST | 取消单个异步任务 |
| | BatchCancelTasks | PUT | 批量取消任务（最多 10000 条） |
| | BatchQueryTaskStatus | POST | 批量查询任务状态（最多 100 条） |
| | GetTaskExecutionStatistics | GET | 查询任务执行统计（运行中/排队/已完成数量及 TPM） |
| **文件** | GetFileContent | POST | 根据 fileKey 获取文件内容 |

---

## 通用约定

### 请求路径格式

所有接口的 URL 遵循统一模式：

```
{METHOD} /{workspaceId}/quanmiao/lightapp/{actionName} HTTP/1.1
```

其中 `workspaceId` 为百炼业务空间唯一标识（形如 `llm-xxx`），可在百炼控制台首页左上角获取。

### 通用响应结构

所有接口返回 JSON，包含以下公共字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `requestId` | string | 请求唯一标识 |
| `code` | string | 业务状态码，成功时通常为 `"successful"` 或 `"Success"` |
| `httpStatusCode` | integer | HTTP 状态码 |
| `message` | string | 错误说明 |
| `success` | boolean | 是否成功 |
| `data` | object/array/string | 业务数据（各接口不同） |

### 授权与鉴权

- RAM 权限策略中使用 `quanmiaolightapp:{ActionName}` 作为 Action。
- 大部分接口资源类型为「全部资源」（`*`），不支持资源级授权。
- 常见错误码 `403 NoPermission`：请检查 `workspaceId` 是否正确赋值。

> **注意**：`BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics` 三个接口文档标注"当前 API 暂无授权信息透出"，但实际调用仍可能返回 403 错误，建议确保 workspaceId 正确且账号具备相应权限。

---

## 新闻热榜类接口

### GenerateBroadcastNews / HotNewsRecommend

这两个接口功能相似：理解用户自然语言意图（如"播报体育新闻"），返回对应频道的热点新闻列表。

> **注意**：根据 [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) 和 [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) 的接口说明，两者均为**历史接口**，官方建议使用 `RunHotTopicChat`（播报单问答接口）替代，该接口完全覆盖了当前能力。

**关键参数：**

| 参数 | 必填 | 说明 |
|------|------|------|
| `workspaceId` | 是 | 业务空间 ID |
| `prompt` | GenerateBroadcastNews 必填；HotNewsRecommend 选填 | 用户意图文本，如"帮我播报体育热点" |

**返回差异：**
- `GenerateBroadcastNews` 返回 `hotTopicSummaries` 数组，包含分类、热度值、摘要、图片等结构化热点数据，以及 token 用量统计。
- `HotNewsRecommend` 返回 `news` 数组，包含标题、正文、来源、发布时间、图片等新闻详情。

### ListHotTopicSummaries

查询完整播报单内容，支持按分类、话题名称、版本号筛选，支持分页。

> **注意**：根据 [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) 文档，官方建议使用最新的 `GetHotTopicBroadcast` 接口（属于 AiMiaoBi 2023-08-01 版本），出入参更完善。

**关键参数：**

| 参数 | 必填 | 说明 |
|------|------|------|
| `workspaceId` | 是 | 业务空间 ID |
| `category` | 否 | 分类筛选 |
| `hotTopicVersion` | 否 | 版本号，格式如 `2024-09-13_12`，不传则取最新版本 |
| `nextToken` | 否 | 分页标记 |
| `maxResults` | 否 | 每页数量，默认 100，最大 1000 |

返回数据包含热点话题的分类、热度、结构化摘要（`summary.summaries`）、关联文章列表（含评论）等。

---

## 标签挖掘类接口

### SubmitTagMiningAnalysisTask

提交标签挖掘异步任务。根据自定义标签体系对文本数据进行自动打标。

**关键参数（参考 [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md)）：**

| 参数 | 必填 | 说明 |
|------|------|------|
| `workspaceId` | 是（路径） | 业务空间 ID |
| `modelId` | 否 | 模型 ID，如 `qwen-max` |
| `tags` | 否 | 标签体系数组，每项含 `tagName` + `tagDefinePrompt` |
| `taskDescription` | 否 | 任务描述提示词 |
| `outputFormat` | 否 | 输出格式要求 |
| `contents` / `url` | 二选一 | 待分析内容列表或内容文件 URL（换行分隔） |
| `batchTask` | 否 | 是否走 Batch API |

返回 `taskId`，用于后续查询结果。

### GetTagMiningAnalysisTask

根据 `taskId` 获取挖掘任务结果。返回每条数据的模型输出文本（`payload.output.text`）、token 用量、任务状态等。

**任务状态枚举：** `SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）、`PENDIN`（排队中）、`SUSPENDE`（挂起）、`RUNNIN`（处理中）。

> **注意**：[GetTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) 中的状态值拼写（如 `PENDIN`、`RUNNIN`、`SUSPENDE`）与 `BatchQueryTaskStatus` 中的标准拼写（`PENDING`、`RUNNING`）不一致，开发时请以实际返回值为准并做好兼容处理。

### ListAnalysisTagDetailByTaskId

分页获取挖掘结果明细，返回每条素材的内容、标签打标结果（`contentTags`）、原始模型响应（`originResponse`）。启用 `sourceTrace` 时还会返回溯源原文列表。

### ExportAnalysisTagDetailByTaskId

将挖掘明细导出为 Excel 文件，返回临时公网下载 URL（**1 小时失效**）。支持按 `category` / `categories` 进行分类筛选。

---

## 企业 VOC 分析类接口

### SubmitEnterpriseVocAnalysisTask

提交企业 VOC（Voice of Customer）异步分析任务，相比标签挖掘增加了过滤标签、溯源、正向/反向筛选等高级能力。

**关键参数（参考 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)）：**

| 参数 | 必填 | 说明 |
|------|------|------|
| `workspaceId` | 路径参数 | 业务空间 ID |
| `modelId` | 否 | 模型 ID，如 `qwen-max` |
| `tags` | 否 | 内容标签体系（`tagName` + `tagDefinePrompt`） |
| `filterTags` | 否 | 过滤标签体系，用于筛选数据 |
| `positiveFilter` | 否 | `true`=正向筛选（默认），`false`=反向筛选 |
| `contents` / `url` / `fileKey` | 三选一 | 素材输入方式 |
| `sourceTrace` | 否 | 启用溯源（启用时不支持自定义 outputFormat） |
| `batchTask` | 否 | 走 Batch API，费用减半，时效 24 小时内 |

**输入限制：**
- `contents` 数组方式：不超过 **200 条**，每条字符数不超过 **1 万**。
- `url` / `fileKey` 文件方式：文件大小不超过 **100MB**，素材条数不超过 **6 万条**。
- 超出 contents 数组限制时，请使用文件形式上传。

**Batch API 支持模型：** 通义千问 Max、Plus、Flash、Turbo、Long 的稳定版本及部分 latest 版本，以及 QwQ 系列（qwq-32b-preview）。

### GetEnterpriseVocAnalysisTask

获取 VOC 任务结果，除任务状态外还返回：
- **统计概览**（`statisticsOverview`）：总分析条数、标签维度统计、筛选标签统计。
- **token 用量**（`usage`）：输入/输出 token 数。
- **模型信息**：`modelId` 和 `modelName`。

---

## 异步任务管理接口

### CancelAsyncTask

根据单个 `taskId` 取消异步任务。返回 `data`（boolean）表示取消是否成功。

### BatchCancelTasks

批量取消任务，使用 **PUT** 方法。

| 参数 | 必填 | 说明 |
|------|------|------|
| `taskCode` | 是 | 任务类型标识，如 `EssayCorrectionTask` |
| `taskIds` | 否 | 任务 ID 数组，最多 **10000** 条 |

返回每个任务的取消结果（成功/失败及错误信息）。

### BatchQueryTaskStatus

批量查询任务状态，使用 POST 方法。

| 参数 | 必填 | 说明 |
|------|------|------|
| `taskCode` | 是 | 任务类型标识 |
| `taskIds` | 否 | 任务 ID 数组，最多 **100** 条 |

**标准状态枚举：** `PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）、`NOT_FOUND`（任务不存在）。

### GetTaskExecutionStatistics

查询指定 `taskCode` 下的任务执行统计：
- `runningCount`：运行中任务数
- `waitingCount`：排队中任务数
- `completedCount`：已完成任务数
- `tpmPerMinute`：最近一天内每分钟完成任务数的时间序列

---

## 文件内容接口

### GetFileContent

根据 `fileKey`（妙笔服务文件唯一标识，OSS 路径格式）获取文件文本内容。常用于配合 VOC 分析等场景中读取已上传文件。

---

## 典型调用流程

以标签挖掘为例，完整的异步调用流程：

```
1. 提交任务
   POST /{workspaceId}/quanmiao/lightapp/submitTagMiningAnalysisTask
   → 返回 taskId

2. 轮询状态（二选一）
   GET  /{workspaceId}/quanmiao/lightapp/getTagMiningAnalysisTask?taskId=xxx
   POST /{workspaceId}/quanmiao/lightapp/batchQueryTaskStatus

3. 获取结果
   GET  /{workspaceId}/quanmiao/lightapp/listAnalysisTagDetailByTaskId?taskId=xxx
   或导出：
   POST /{workspaceId}/quanmiao/lightapp/exportAnalysisTagDetailByTaskId

4. （可选）取消任务
   POST /{workspaceId}/quanmiao/lightapp/cancelAsyncTask
```

---

## 限制与注意事项

1. **历史接口迁移**：`GenerateBroadcastNews` 和 `HotNewsRecommend` 已被 `RunHotTopicChat` 替代；`ListHotTopicSummaries` 建议迁移至 `GetHotTopicBroadcast`。新项目请直接使用新接口。

2. **分页机制**：`ListHotTopicSummaries` 和 `ListAnalysisTagDetailByTaskId` 使用 `nextToken` + `maxResults` 分页模式，`nextToken` 为空表示数据读取完毕。

3. **导出链接时效**：`ExportAnalysisTagDetailByTaskId` 返回的下载 URL 仅 **1 小时有效**，请及时下载。

4. **Batch API 成本优化**：`SubmitEnterpriseVocAnalysisTask` 和 `SubmitTagMiningAnalysisTask` 均支持 `batchTask=true`，费用减半但时效延长至 24 小时内，适合非实时场景。

5. **溯源与输出格式互斥**：VOC 任务启用 `sourceTrace=true` 时，不支持自定义 `outputFormat`。

6. **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/) 中在线调试，自动生成 SDK 代码示例（Java / Python）。

## 来源文档

- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generatebroadcastnews)
- [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-other)
- [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submittagmininganalysistask)
- [GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettagmininganalysistask)
- [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-hotnewsrecommend)
- [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listhottopicsummaries)
- [GetFileContent - 获取文件内容](../../raw/_short/api-quanmiaolightapp-2024-08-01-getfilecontent-b1dd74b6c9057f18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getfilecontent)
- [BatchCancelTasks](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchcanceltasks-9234e45358e1202a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchcanceltasks)
- [BatchQueryTaskStatus](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchquerytaskst-3aa3c8014ce28c9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchquerytaskstatus)
- [ExportAnalysisTagDetailByTaskId - 根据任务ID导出分析明细](../../raw/_short/api-quanmiaolightapp-2024-08-01-exportanalysista-722b13f9c37799ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-exportanalysistagdetailbytaskid)
- [CancelAsyncTask - 根据任务ID取消异步任务的执行](../../raw/_short/api-quanmiaolightapp-2024-08-01-cancelasynctask-1bdeca35791a88d7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-cancelasynctask)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getenterprisevoc-e53e5a1331ac721e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getenterprisevocanalysistask)
- [GetTaskExecutionStatistics](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettaskexecution-0755a796b0945344.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettaskexecutionstatistics)
- [ListAnalysisTagDetailByTaskId - 获取挖掘结果明细列表](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitenterprisevocanalysistask)


