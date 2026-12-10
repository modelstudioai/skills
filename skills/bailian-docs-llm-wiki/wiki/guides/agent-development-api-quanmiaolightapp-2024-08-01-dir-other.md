# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼全妙轻应用（QuanMiaoLightApp）`2024-08-01` 版本 API 中"其他"分类下的 14 个接口，涵盖新闻热榜推荐、标签挖掘分析、企业 VOC 分析以及异步任务管理四大功能域。所有接口均以 `workspaceId` 作为路径参数，通过 RESTful 风格调用，支持 OpenAPI Explorer 在线调试和 SDK 集成。

## 功能概览与接口清单

根据 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) 目录文档，本分类包含以下接口：

### 新闻热榜类

| 接口 | 方法 | 说明 |
|------|------|------|
| GenerateBroadcastNews | POST | 理解用户意图，获取对应频道下热点列表 |
| HotNewsRecommend | POST | 新闻热点推荐，返回新闻标题、内容、来源等 |
| ListHotTopicSummaries | POST | 查询完整播报单（热榜），支持分页和版本筛选 |

> **注意**：[GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) 和 [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) 均为历史接口，官方建议使用 `RunHotTopicChat` 替代，该接口完全覆盖了上述两个接口的能力。同样，[ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) 建议迁移至 `GetHotTopicBroadcast` 接口，出入参更完善。

### 标签挖掘分析类

| 接口 | 方法 | 说明 |
|------|------|------|
| SubmitTagMiningAnalysisTask | POST | 提交标签挖掘异步任务 |
| GetTagMiningAnalysisTask | GET | 获取标签挖掘任务结果 |
| ListAnalysisTagDetailByTaskId | GET | 分页获取挖掘结果明细列表 |
| ExportAnalysisTagDetailByTaskId | POST | 导出分析明细为 Excel（临时 URL，1 小时失效） |

### 企业 VOC 分析类

| 接口 | 方法 | 说明 |
|------|------|------|
| SubmitEnterpriseVocAnalysisTask | POST | 提交企业 VOC 异步分析任务 |
| GetEnterpriseVocAnalysisTask | GET | 获取 VOC 分析任务结果及统计概览 |

### 任务管理类

| 接口 | 方法 | 说明 |
|------|------|------|
| CancelAsyncTask | POST | 根据单个任务 ID 取消异步任务 |
| BatchCancelTasks | PUT | 批量取消任务（最多 10000 条） |
| BatchQueryTaskStatus | POST | 批量查询任务状态（最多 100 条） |
| GetTaskExecutionStatistics | GET | 查询任务执行统计（运行中/排队/已完成数量及 TPM） |

### 文件工具类

| 接口 | 方法 | 说明 |
|------|------|------|
| GetFileContent | POST | 根据 fileKey 获取文件文本内容 |

## 关键参数说明

### 公共参数

- **workspaceId**（路径参数，string）：百炼业务空间唯一标识，格式如 `llm-xxx`，在百炼控制台首页左上角获取。几乎所有接口都需要此参数。

### 标签挖掘 / VOC 分析核心参数

参考 [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) 和 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)：

| 参数 | 类型 | 说明 |
|------|------|------|
| modelId | string | 模型 ID，如 `qwen-max` |
| tags | array\<object\> | 标签体系，每项含 `tagName` 和 `tagDefinePrompt` |
| contents | array | 待分析内容列表（与 `url`/`fileKey` 三选一） |
| url | string | 内容文件 URL，每条内容换行分隔 |
| taskDescription | string | 任务描述提示词 |
| outputFormat | string | 输出格式描述，不传则默认生成 JSON |
| batchTask | boolean | 是否走 BATCH API（费用减半，24 小时内完成） |
| apiKey | string | 百炼 API Key |

VOC 分析额外支持：
- **filterTags**：过滤标签体系
- **sourceTrace**：启用溯源（启用时不支持自定义 outputFormat）
- **positiveFilter**：正向/反向筛选，默认正向

> **注意**：VOC 分析的 `contents` 数组上限为 200 条，单条素材字符数不超过 1 万；通过 `url` 上传时文件大小不超过 100MB、素材不超过 6 万条。标签挖掘的 `contents` 和 `url` 为二选一关系，而 VOC 分析为 `url`、`fileKey`、`contents` 三选一。

### 支持的模型

`batchTask` 模式支持的模型包括：通义千问 Max、Plus、Flash、Turbo、Long 的稳定版本及部分 latest 版本，以及 QwQ 系列（qwq-32b-preview）。

### 任务状态枚举

各接口返回的任务状态值存在细微差异：

| 状态值 | 含义 | 出现接口 |
|--------|------|----------|
| PENDING | 待执行/排队中 | BatchQueryTaskStatus、GetEnterpriseVocAnalysisTask |
| RUNNING | 执行中 | BatchQueryTaskStatus、GetEnterpriseVocAnalysisTask |
| SUCCESSED | 成功 | 多个接口 |
| FAILED | 失败 | 多个接口 |
| CANCELED | 已取消 | 多个接口 |
| NOT_FOUND | 任务不存在 | BatchQueryTaskStatus |

> **注意**：[GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) 中状态值拼写为 `PENDIN`、`SUSPENDE`、`RUNNIN`（缺少末尾字母），与其他接口（如 `PENDING`、`RUNNING`）不一致，开发时需注意兼容处理。

## 使用方式

### 请求路径格式

```
{METHOD} /{workspaceId}/quanmiao/lightapp/{actionName} HTTP/1.1
```

### 典型调用流程（以标签挖掘为例）

1. **提交任务**：调用 `SubmitTagMiningAnalysisTask`，传入标签体系和待分析内容，获取 `taskId`
2. **轮询状态**：调用 `GetTagMiningAnalysisTask` 或 `BatchQueryTaskStatus` 查询任务进度
3. **获取结果**：任务完成后通过 `ListAnalysisTagDetailByTaskId` 分页获取明细
4. **导出明细**：调用 `ExportAnalysisTagDetailByTaskId` 获取临时下载 URL（有效期 1 小时）

### 分页机制

`ListHotTopicSummaries` 和 `ListAnalysisTagDetailByTaskId` 使用 `nextToken` + `maxResults` 分页模式：
- `nextToken` 为空表示从头读取
- 返回的 `nextToken` 为空表示数据已读完
- `ListHotTopicSummaries` 默认每页 100 条，最大 1000 条

### RAM 授权

所有接口的 RAM Action 格式为 `quanmiaolightapp:{ApiName}`，资源类型为全部资源（`*`）。部分较新接口（BatchCancelTasks、BatchQueryTaskStatus、GetTaskExecutionStatistics）暂无授权信息透出。

### 错误处理

常见错误码：
- **403 NoPermission**：workspaceId 赋值错误或无权限，需检查业务空间配置
- 更多错误码参见 [错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)

## 限制和注意事项

1. **历史接口迁移**：GenerateBroadcastNews、HotNewsRecommend 应迁移至 RunHotTopicChat；ListHotTopicSummaries 应迁移至 GetHotTopicBroadcast
2. **批量操作上限**：BatchCancelTasks 最多 10000 条任务 ID，BatchQueryTaskStatus 最多 100 条
3. **导出 URL 时效**：ExportAnalysisTagDetailByTaskId 返回的下载链接 1 小时后失效
4. **BATCH API 约束**：启用 batchTask 后费用减半但时效性降为 24 小时内，且仅部分模型支持
5. **溯源与格式互斥**：VOC 分析启用 sourceTrace 时不支持自定义 outputFormat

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
- [ListAnalysisTagDetailByTaskId - 获取挖掘结果明细列表](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listanalysistagdetailbytaskid)
- [GetTaskExecutionStatistics](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettaskexecution-0755a796b0945344.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettaskexecutionstatistics)
- [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitenterprisevocanalysistask)


