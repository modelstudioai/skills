# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼全妙轻应用（QuanMiaoLightApp）API 版本 `2024-08-01` 中「其他」目录下的接口，涵盖新闻热榜推荐、标签挖掘分析、企业 VOC 分析以及异步任务管理等功能。这些接口主要面向车机/内容平台新闻互动和文本数据分析场景，采用异步任务模式处理批量数据。完整的接口目录见 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md)。

## 接口总览

| 功能分类 | 接口名称 | HTTP 方法 | 说明 |
|---------|---------|-----------|------|
| 新闻热榜 | GenerateBroadcastNews | POST | 播报单热点推荐（历史接口） |
| 新闻热榜 | HotNewsRecommend | POST | 新闻热点推荐（历史接口） |
| 新闻热榜 | ListHotTopicSummaries | POST | 查询完整播报单（历史接口） |
| 标签挖掘 | SubmitTagMiningAnalysisTask | POST | 提交标签挖掘分析任务 |
| 标签挖掘 | GetTagMiningAnalysisTask | GET | 获取标签挖掘任务结果 |
| 标签挖掘 | ListAnalysisTagDetailByTaskId | GET | 获取挖掘结果明细列表 |
| 标签挖掘 | ExportAnalysisTagDetailByTaskId | POST | 导出分析明细为文件 |
| 企业 VOC | SubmitEnterpriseVocAnalysisTask | POST | 提交企业 VOC 异步分析任务 |
| 企业 VOC | GetEnterpriseVocAnalysisTask | GET | 获取企业 VOC 分析任务结果 |
| 任务管理 | CancelAsyncTask | POST | 取消单个异步任务 |
| 任务管理 | BatchCancelTasks | PUT | 批量取消任务（最多 10000 条） |
| 任务管理 | BatchQueryTaskStatus | POST | 批量查询任务状态（最多 100 条） |
| 任务管理 | GetTaskExecutionStatistics | GET | 查询任务执行统计 |
| 文件服务 | GetFileContent | POST | 获取文件内容 |

## 支持的模型

标签挖掘和企业 VOC 分析接口支持通过 `modelId` 参数指定模型，示例值为 `qwen-max`。启用 `batchTask` 模式时，支持的模型包括：通义千问 Max、Plus、Flash、Turbo、Long 的稳定版本及其部分 latest 版本，以及 QwQ 系列（qwq-32b-preview）。Batch API 费用减半，时效性为 24 小时内完成。

## 关键参数

### 公共路径参数

所有接口的请求路径均包含 `workspaceId`（百炼业务空间唯一标识），格式为 `/{workspaceId}/quanmiao/lightapp/<接口名>`。

### 标签挖掘核心参数

参考 [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md)：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| modelId | string | 否 | 模型 ID，如 `qwen-max` |
| businessType | string | 否 | 业务类型，如 `clueMining` |
| taskDescription | string | 否 | 任务描述提示词 |
| tags | array\<object\> | 否 | 标签体系列表，每项含 `tagName` 和 `tagDefinePrompt` |
| contents | array\<string\> | 否 | 待分析内容列表（与 url 二选一） |
| url | string | 否 | 待分析内容文件 URL（每条内容换行分隔） |
| outputFormat | string | 否 | 输出格式描述 |
| batchTask | boolean | 否 | 是否走 Batch API |

### 企业 VOC 分析核心参数

参考 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)，在标签挖掘基础上额外支持：

| 参数 | 类型 | 说明 |
|------|------|------|
| filterTags | array\<object\> | 过滤标签体系 |
| fileKey | string | 从全妙 SaaS 页面上传获取的文件 Key（url/fileKey/contents 三选一） |
| sourceTrace | boolean | 是否启用溯源（启用时不支持自定义 outputFormat） |
| positiveFilter | boolean | 正向筛选（true，默认）或反向筛选（false） |

**数据量限制：**
- `contents` 数组不超过 200 个对象，单条素材字符数不超过 1 万
- `url` 文件大小不超过 100MB，素材个数不超过 6 万条

### 分页参数

[ListAnalysisTagDetailByTaskId](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) 和 ListHotTopicSummaries 使用 `nextToken` + `maxResults` 分页模式。ListHotTopicSummaries 默认每页 100 条，最大 1000 条。

## 使用方式

### 典型调用流程（标签挖掘/VOC 分析）

```
1. 提交任务 → SubmitTagMiningAnalysisTask / SubmitEnterpriseVocAnalysisTask
   ↓ 返回 taskId
2. 轮询状态 → GetTagMiningAnalysisTask / GetEnterpriseVocAnalysisTask
   ↓ status = SUCCESSED
3. 获取明细 → ListAnalysisTagDetailByTaskId（分页遍历）
4. 导出文件 → ExportAnalysisTagDetailByTaskId（返回临时下载 URL，1 小时有效）
```

### 任务状态枚举

| 状态值 | 含义 |
|--------|------|
| PENDING | 待执行/排队中 |
| RUNNING | 执行中 |
| SUCCESSED | 成功 |
| FAILED | 失败 |
| CANCELED | 已取消 |
| NOT_FOUND | 任务不存在（仅 BatchQueryTaskStatus） |

### 批量操作

- **批量查询状态**：`BatchQueryTaskStatus`，需提供 `taskCode`（任务类型标识）和 `taskIds`（最多 100 条）
- **批量取消**：`BatchCancelTasks`，需提供 `taskCode` 和 `taskIds`（最多 10000 条）
- **执行统计**：`GetTaskExecutionStatistics` 返回运行中/排队中/已完成数量及最近一天每分钟完成任务数

### 调试与 SDK

所有接口均可在 OpenAPI Explorer 中直接调试，免去签名计算。控制台「API」页签提供 Java、Python SDK 示例代码。

## 限制和注意事项

> **注意**：GenerateBroadcastNews 和 HotNewsRecommend 均为历史接口，官方建议使用 `RunHotTopicChat`（播报单问答接口）替代，该接口完全覆盖了这两个历史接口的能力。

> **注意**：ListHotTopicSummaries 也是历史接口，官方建议使用最新的 `GetHotTopicBroadcast` 接口替代，出入参更完善。

> **注意**：GetTagMiningAnalysisTask 返回的任务状态字段存在拼写不一致问题——文档中出现 `PENDIN`、`SUSPENDE`、`RUNNIN` 等截断值，而 BatchQueryTaskStatus 中使用标准值 `PENDING`、`RUNNING`。开发时应以实际返回值为准，做好兼容处理。

- 所有接口的 RAM 授权 Action 前缀为 `quanmiaolightapp:`，资源类型为全部资源（`*`）
- 通用错误码 `403 NoPermission` 表示 workspaceId 权限校验失败，需检查业务空间配置
- ExportAnalysisTagDetailByTaskId 返回的下载 URL 有效期仅 1 小时，需及时下载
- 启用 `sourceTrace` 溯源时，不支持自定义 `outputFormat`
- BatchCancelTasks 使用 **PUT** 方法（非 POST），注意区分

## 来源文档

- [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-other)
- [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submittagmininganalysistask)
- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generatebroadcastnews)
- [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listhottopicsummaries)
- [GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettagmininganalysistask)
- [GetFileContent - 获取文件内容](../../raw/_short/api-quanmiaolightapp-2024-08-01-getfilecontent-b1dd74b6c9057f18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getfilecontent)
- [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-hotnewsrecommend)
- [BatchQueryTaskStatus](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchquerytaskst-3aa3c8014ce28c9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchquerytaskstatus)
- [BatchCancelTasks](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchcanceltasks-9234e45358e1202a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchcanceltasks)
- [ExportAnalysisTagDetailByTaskId - 根据任务ID导出分析明细](../../raw/_short/api-quanmiaolightapp-2024-08-01-exportanalysista-722b13f9c37799ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-exportanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getenterprisevoc-e53e5a1331ac721e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getenterprisevocanalysistask)
- [GetTaskExecutionStatistics](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettaskexecution-0755a796b0945344.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettaskexecutionstatistics)
- [ListAnalysisTagDetailByTaskId - 获取挖掘结果明细列表](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitenterprisevocanalysistask)
- [CancelAsyncTask - 根据任务ID取消异步任务的执行](../../raw/_short/api-quanmiaolightapp-2024-08-01-cancelasynctask-1bdeca35791a88d7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-cancelasynctask)


