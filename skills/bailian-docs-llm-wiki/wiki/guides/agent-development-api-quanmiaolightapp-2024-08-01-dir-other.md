# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼轻应用（QuanMiaoLightApp）`2024-08-01` 版本 API 中「其他」目录下的全部接口，涵盖新闻热榜推荐、标签挖掘分析、企业 VOC 分析以及异步任务的批量管理。这些接口均通过 RESTful 风格调用，路径统一为 `/{workspaceId}/quanmiao/lightapp/<action>`，适用于车机/内容平台新闻互动和文本数据挖掘等场景。完整接口索引见 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md)。

---

## 功能分类与接口总览

### 一、新闻热榜类

| 接口 | HTTP 方法 | 说明 |
|------|-----------|------|
| GenerateBroadcastNews | POST | 根据用户意图获取对应频道热点列表 |
| HotNewsRecommend | POST | 热点新闻推荐（含联网检索源） |
| ListHotTopicSummaries | POST | 查询完整播报单，支持分页和版本筛选 |

> **注意**：[GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) 和 [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) 均为历史接口，官方建议迁移至 `RunHotTopicChat`（播报单问答接口），后者完全覆盖了这两个接口的能力。同样，[ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) 建议使用更新的 `GetHotTopicBroadcast` 接口替代，出入参更完善。

### 二、标签挖掘分析类

| 接口 | HTTP 方法 | 说明 |
|------|-----------|------|
| SubmitTagMiningAnalysisTask | POST | 提交标签挖掘任务 |
| GetTagMiningAnalysisTask | GET | 获取标签挖掘任务结果 |
| ListAnalysisTagDetailByTaskId | GET | 分页获取挖掘结果明细 |
| ExportAnalysisTagDetailByTaskId | POST | 导出挖掘明细为 Excel（临时 URL，1 小时失效） |

### 三、企业 VOC 分析类

| 接口 | HTTP 方法 | 说明 |
|------|-----------|------|
| SubmitEnterpriseVocAnalysisTask | POST | 提交企业 VOC 异步分析任务 |
| GetEnterpriseVocAnalysisTask | GET | 获取 VOC 分析结果（含统计概览） |

### 四、任务管理类

| 接口 | HTTP 方法 | 说明 |
|------|-----------|------|
| CancelAsyncTask | POST | 按任务 ID 取消单个异步任务 |
| BatchCancelTasks | PUT | 批量取消任务（最多 10,000 条） |
| BatchQueryTaskStatus | POST | 批量查询任务状态（最多 100 条） |
| GetTaskExecutionStatistics | GET | 查询任务执行统计（运行/排队/完成数及 TPM） |

### 五、文件工具类

| 接口 | HTTP 方法 | 说明 |
|------|-----------|------|
| GetFileContent | POST | 根据 fileKey 获取妙笔服务文件内容 |

---

## 关键参数说明

### 公共参数

- **workspaceId**（路径参数，string）：百炼业务空间唯一标识，所有接口必传。在百炼控制台首页左上角获取。

### 标签挖掘 / VOC 提交参数

以 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) 为例（[SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) 参数结构类似）：

| 参数 | 类型 | 说明 |
|------|------|------|
| modelId | string | 模型 ID，如 `qwen-max` |
| taskDescription | string | 任务描述提示词 |
| tags | array\<object\> | 标签体系，每项含 `tagName` + `tagDefinePrompt` |
| filterTags | array\<object\> | 过滤标签（仅 VOC 接口支持） |
| contents | array | 待分析内容列表，与 `url`/`fileKey` 三选一 |
| url | string | 内容文件 URL（换行分隔，≤100MB / ≤6 万条） |
| fileKey | string | 妙笔上传文件的 OSS Key |
| outputFormat | string | 输出格式提示词 |
| batchTask | boolean | 启用 Batch API（费用减半，24h 内完成） |
| sourceTrace | boolean | 启用溯源（启用时不支持自定义 outputFormat） |
| positiveFilter | boolean | 正向/反向筛选（仅 VOC 接口） |

> **注意**：`contents` 数组方式提交时，VOC 接口限制不超过 200 个素材对象，每条文本不超过 1 万字符；超出需使用 `url` 或 `fileKey` 文件形式。标签挖掘接口的 `contents` 为字符串数组（非对象数组），两者数据结构不同，请勿混淆。

### 任务状态枚举

各接口返回的任务状态值存在细微差异：

| 来源接口 | 状态值 |
|----------|--------|
| BatchQueryTaskStatus | `PENDING`, `RUNNING`, `SUCCESSED`, `FAILED`, `CANCELED`, `NOT_FOUND` |
| GetTagMiningAnalysisTask | `SUCCESSED`, `FAILED`, `CANCELED`, `PENDIN`, `SUSPENDE`, `RUNNIN` |
| GetEnterpriseVocAnalysisTask | `PENDING`, `RUNNING`, `SUCCESSED`, `FAILED`, `CANCELED` |

> **注意**：[GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) 文档中的状态值 `PENDIN`、`SUSPENDE`、`RUNNIN` 疑似截断拼写（应为 `PENDING`、`SUSPENDED`、`RUNNING`），开发时请以实际返回值为准并做好兼容处理。

---

## 使用方式

### 请求格式

所有接口遵循统一路径模式：

```
{METHOD} /{workspaceId}/quanmiao/lightapp/{actionName} HTTP/1.1
```

- 提交类接口使用 `POST`，查询类使用 `GET`，批量取消使用 `PUT`。
- 请求体为 JSON，响应体统一包含 `requestId`、`code`、`success`、`httpStatusCode`、`message`、`data` 字段。

### SDK 调用

可通过 OpenAPI Explorer 在线调试并自动生成 Java / Python SDK 代码示例。也可在百炼控制台对应轻应用的「API」页签查看示例代码。

### 典型工作流（标签挖掘）

1. 调用 `SubmitTagMiningAnalysisTask` 提交任务 → 获得 `taskId`
2. 轮询 `GetTagMiningAnalysisTask` 或 `BatchQueryTaskStatus` 等待状态变为 `SUCCESSED`
3. 调用 `ListAnalysisTagDetailByTaskId` 分页读取明细
4. 如需离线分析，调用 `ExportAnalysisTagDetailByTaskId` 获取临时下载链接（有效期 1 小时）

---

## 限制与注意事项

1. **权限**：所有接口均需 RAM 授权 `quanmiaolightapp:<ActionName>`，资源类型为全部资源（`*`）。未授权时返回 HTTP 403 / `NoPermission`。
2. **批量操作上限**：`BatchCancelTasks` 最多传入 10,000 个 taskId；`BatchQueryTaskStatus` 最多 100 个。
3. **分页**：`ListHotTopicSummaries` 默认每页 100 条，最大 1,000 条；`ListAnalysisTagDetailByTaskId` 通过 `nextToken` + `maxResults` 分页。
4. **Batch API 模型限制**：`batchTask=true` 仅支持通义千问 Max/Plus/Flash/Turbo/Long 的稳定版本及部分 latest 版本，以及 QwQ 系列（`qwq-32b-preview`）。
5. **导出链接时效**：`ExportAnalysisTagDetailByTaskId` 返回的下载 URL 为临时公网链接，1 小时后失效，请及时下载。
6. **历史接口迁移**：新闻热榜相关的三个接口均已标记为历史接口，新项目应优先使用 `RunHotTopicChat` 和 `GetHotTopicBroadcast`。

## 来源文档

- [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-other)
- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generatebroadcastnews)
- [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submittagmininganalysistask)
- [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listhottopicsummaries)
- [GetTagMiningAnalysisTask - 获取标签挖掘分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettagmininganalysistask)
- [GetFileContent - 获取文件内容](../../raw/_short/api-quanmiaolightapp-2024-08-01-getfilecontent-b1dd74b6c9057f18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getfilecontent)
- [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-hotnewsrecommend)
- [BatchCancelTasks](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchcanceltasks-9234e45358e1202a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchcanceltasks)
- [BatchQueryTaskStatus](../../raw/_short/api-quanmiaolightapp-2024-08-01-batchquerytaskst-3aa3c8014ce28c9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-batchquerytaskstatus)
- [ExportAnalysisTagDetailByTaskId - 根据任务ID导出分析明细](../../raw/_short/api-quanmiaolightapp-2024-08-01-exportanalysista-722b13f9c37799ed.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-exportanalysistagdetailbytaskid)
- [CancelAsyncTask - 根据任务ID取消异步任务的执行](../../raw/_short/api-quanmiaolightapp-2024-08-01-cancelasynctask-1bdeca35791a88d7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-cancelasynctask)
- [GetTaskExecutionStatistics](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettaskexecution-0755a796b0945344.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-gettaskexecutionstatistics)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC分析任务结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getenterprisevoc-e53e5a1331ac721e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getenterprisevocanalysistask)
- [ListAnalysisTagDetailByTaskId - 获取挖掘结果明细列表](../../raw/_short/api-quanmiaolightapp-2024-08-01-listanalysistagd-1792c3dc1ad0c7d8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitenterprisevocanalysistask)


