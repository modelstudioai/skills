# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼轻应用（QuanMiaoLightApp）`2024-08-01` 版本 API 中「其他」目录下的全部接口，涵盖新闻热榜推荐、标签挖掘分析、企业 VOC 分析以及异步任务管理四大类能力。所有接口均以 `workspaceId` 作为路径参数，通过 RESTful 方式调用，支持 OpenAPI Explorer 在线调试和 SDK 集成。

---

## 接口总览

根据 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md) 目录文档，本分类共包含 14 个接口，按功能可分为以下几组：

| 功能分组 | 接口名称 | HTTP 方法 | 说明 |
|---------|---------|-----------|------|
| **新闻热榜** | GenerateBroadcastNews | POST | 播报单热点推荐（历史接口） |
| | HotNewsRecommend | POST | 新闻热点推荐（历史接口） |
| | ListHotTopicSummaries | POST | 查询完整播报单（热榜） |
| **标签挖掘** | SubmitTagMiningAnalysisTask | POST | 提交标签挖掘分析任务 |
| | GetTagMiningAnalysisTask | GET | 获取标签挖掘任务结果 |
| | ListAnalysisTagDetailByTaskId | GET | 获取挖掘结果明细列表 |
| | ExportAnalysisTagDetailByTaskId | POST | 导出分析明细（返回临时下载 URL） |
| **企业 VOC** | SubmitEnterpriseVocAnalysisTask | POST | 提交企业 VOC 异步分析任务 |
| | GetEnterpriseVocAnalysisTask | GET | 获取企业 VOC 分析任务结果 |
| **任务管理** | CancelAsyncTask | POST | 取消单个异步任务 |
| | BatchCancelTasks | PUT | 批量取消任务（最多 10000 条） |
| | BatchQueryTaskStatus | POST | 批量查询任务状态（最多 100 条） |
| | GetTaskExecutionStatistics | GET | 查询任务执行统计 |
| **文件** | GetFileContent | POST | 获取文件内容 |

---

## 一、新闻热榜类接口

### 1.1 GenerateBroadcastNews — 播报单热点推荐

理解用户意图（如"播报体育新闻"），返回对应频道下的热点列表。

> **注意**：该接口为**历史接口**，官方建议使用 `RunHotTopicChat`（播报单问答接口）替代，后者完全覆盖了当前接口的能力。详见 [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md)。

**请求语法：**
```
POST /{workspaceId}/quanmiao/lightapp/GenerateBroadcastNews
```

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| workspaceId | string | 是 | 业务空间 ID |
| prompt | string | 是 | 用户意图，如"帮我播报体育热点" |

**返回数据结构要点：**
- `data.hotTopicSummaries[]`：热点列表，每项包含 `category`（分类）、`hotTopic`（话题名）、`hotValue`（热度）、`textSummary`（摘要）、`images[]`（图片）等
- `data.usage`：token 消耗统计（inputTokens / outputTokens / totalTokens）
- `data.sessionId` / `data.taskId`：会话与任务标识

### 1.2 HotNewsRecommend — 新闻热点推荐

同样为历史接口，功能与 GenerateBroadcastNews 类似但返回结构不同。

> **注意**：官方同样建议迁移至 `RunHotTopicChat`。两个历史接口（GenerateBroadcastNews 和 HotNewsRecommend）的返回结构不一致——前者返回 `hotTopicSummaries`（含热度、版本号），后者返回 `news`（含标题、正文、来源、发布时间）。新项目应直接使用 RunHotTopicChat。

**请求语法：**
```
POST /{workspaceId}/quanmiao/lightapp/hotNewsRecommend
```

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| workspaceId | string | 是 | 业务空间 ID |
| prompt | string | 否 | 推荐提示词，如"今天的财经新闻" |

**返回数据：** `data.news[]` 包含 `title`、`content`、`url`、`pubTime`、`source`、`searchSource`、`imageUrls[]`。

### 1.3 ListHotTopicSummaries — 查询完整播报单

获取完整播报单内容，包括频道、热点、热度、播报摘要等，支持分页和版本筛选。

> **注意**：官方建议使用更新的 `GetHotTopicBroadcast` 接口（属于 AiMiaoBi 2023-08-01 版本），出入参更完善。详见 [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md)。

**请求语法：**
```
POST /{workspaceId}/quanmiao/lightapp/listHotTopicSummaries
```

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| workspaceId | string | 是 | 业务空间 ID |
| category | string | 否 | 分类筛选 |
| hotTopic | string | 否 | 热点话题筛选 |
| hotTopicVersion | string | 否 | 版本号，如 `2024-09-13_12` |
| nextToken | string | 否 | 分页 token |
| maxResults | integer | 否 | 每页最大数量，默认 100，最大 1000 |

**返回数据：** `data[]` 数组，每项包含完整的热点信息、关联文章列表（`news[]`）、结构化摘要（`summary.summaries[]`）和文本摘要（`textSummary`）。支持 `nextToken` + `totalCount` 分页。

---

## 二、标签挖掘分析接口

标签挖掘采用**异步任务模式**：提交任务 → 轮询状态 → 获取结果/导出明细。

### 2.1 SubmitTagMiningAnalysisTask — 提交标签挖掘任务

**请求语法：**
```
POST /{workspaceId}/quanmiao/lightapp/submitTagMiningAnalysisTask
```

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| workspaceId | string | 是 | 业务空间 ID（路径参数） |
| modelId | string | 否 | 模型 ID，如 `qwen-max` |
| businessType | string | 否 | 业务类型，如 `clueMining` |
| taskDescription | string | 否 | 任务描述提示词 |
| tags | array\<object\> | 否 | 标签体系，每项含 `tagName` 和 `tagDefinePrompt` |
| contents | array\<string\> | 否 | 待分析内容列表（与 `url` 二选一） |
| url | string | 否 | 内容文件 URL，每条内容换行分隔（与 `contents` 二选一） |
| outputFormat | string | 否 | 输出格式描述 |
| extraInfo | string | 否 | 额外信息 |
| apiKey | string | 否 | 百炼 API Key |
| batchTask | boolean | 否 | 是否使用 Batch API |

**返回：** `data.taskId` — 用于后续查询和导出。

### 2.2 GetTagMiningAnalysisTask — 获取任务结果

**请求语法：**
```
GET /{workspaceId}/quanmiao/lightapp/getTagMiningAnalysisTask?taskId=xxx
```

**返回数据结构：**
- `data.status`：任务状态枚举值见下方「任务状态」章节
- `data.results[]`：分析结果列表，每项包含：
  - `payload.output.text`：模型响应文本
  - `payload.usage`：token 用量（inputToken / outputToken / totalToken）
  - `header.event`：事件类型（如 `task-finished`）
  - `customId`：索引标识

> **注意**：GetTagMiningAnalysisTask 返回的 usage 字段名为 `inputToken` / `outputToken` / `totalToken`（无 s），而 GenerateBroadcastNews 和 GetEnterpriseVocAnalysisTask 使用的是 `inputTokens` / `outputTokens`（有 s）。开发时需注意字段名差异。

### 2.3 ListAnalysisTagDetailByTaskId — 获取挖掘明细列表

**请求语法：**
```
GET /{workspaceId}/quanmiao/lightapp/listAnalysisTagDetailByTaskId?taskId=xxx
```

支持 `nextToken` + `maxResults` 分页。返回 `data[]` 数组，每项包含：
- `content`：原始素材内容
- `contentTags[]`：标签挖掘结果（`tagName` + `tags[]`）
- `originResponse`：原始模型响应
- `sourceList[]`：溯源原文（需启用 `sourceTrace`）

### 2.4 ExportAnalysisTagDetailByTaskId — 导出分析明细

**请求语法：**
```
POST /{workspaceId}/quanmiao/lightapp/exportAnalysisTagDetailByTaskId
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| taskId | string | 是 | 任务 ID |
| category | string | 否 | 单分类筛选 |
| categories | array\<string\> | 否 | 多分类筛选 |

**返回：** `data` 为临时公网可下载的 URL（xlsx 格式），**1 小时后失效**。

---

## 三、企业 VOC 分析接口

企业 VOC（Voice of Customer）分析同样采用异步任务模式，相比标签挖掘增加了过滤标签、溯源、正向/反向筛选等高级能力。

### 3.1 SubmitEnterpriseVocAnalysisTask — 提交 VOC 任务

详见 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)。

**请求语法：**
```
POST /{workspaceId}/quanmiao/lightapp/submitEnterpriseVocAnalysisTask
```

**关键参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| modelId | string | 否 | 模型 ID，如 `qwen-max` |
| taskDescription | string | 否 | 任务描述 |
| tags | array\<object\> | 否 | 内容标签体系（tagName + tagDefinePrompt） |
| filterTags | array\<object\> | 否 | 过滤标签体系（tagName + tagDefinePrompt） |
| contents | array\<object\> | 否 | 素材列表，每项含 `text`（≤1 万字符）和 `id`；数组不超过 200 条 |
| url | string | 否 | 素材文件 URL（≤100MB，≤6 万条） |
| fileKey | string | 否 | 妙笔服务文件 Key（从全妙 SaaS 页面上传获取） |
| sourceTrace | boolean | 否 | 启用溯源（启用时不支持自定义 outputFormat） |
| batchTask | boolean | 否 | 使用 Batch API（费用减半，时效 24 小时内） |
| positiveFilter | boolean | 否 | 正向筛选（true，默认）或反向筛选（false） |
| outputFormat | string | 否 | 输出格式提示词 |
| apiKey | string | 否 | 百炼 API Key |

**数据输入限制（三选一）：**
- `contents`：直接传入，≤200 条，每条 ≤1 万字符
- `url`：文件 URL，≤100MB，≤6 万条
- `fileKey`：妙笔平台上传的文件标识

**Batch API 支持的模型：** 通义千问 Max、Plus、Flash、Turbo、Long 的稳定版本及部分 latest 版本，以及 QwQ 系列（qwq-32b-preview）。

### 3.2 GetEnterpriseVocAnalysisTask — 获取 VOC 任务结果

**请求语法：**
```
GET /{workspaceId}/quanmiao/lightapp/getEnterpriseVocAnalysisTask?taskId=xxx
```

**返回数据结构：**
- `data.status`：任务状态
- `data.modelId` / `data.modelName`：使用的模型信息
- `data.usage`：token 消耗
- `data.statisticsOverview`：统计概览
  - `count`：总分析数据条数
  - `tagDimensionStatistics.tagValueCountStatistic[]`：标签维度统计
  - `filterDimensionStatistics.tagValueCountStatistic[]`：筛选标签统计

---

## 四、任务管理接口

### 4.1 任务状态枚举

不同接口返回的状态值存在细微差异：

| 状态值 | 含义 | 出现接口 |
|--------|------|---------|
| PENDING | 待执行/排队中 | BatchQueryTaskStatus、GetEnterpriseVocAnalysisTask |
| RUNNING | 执行中 | BatchQueryTaskStatus、GetEnterpriseVocAnalysisTask |
| SUCCESSED | 成功 | 全部 |
| FAILED | 失败 | 全部 |
| CANCELED | 已取消 | 全部 |
| NOT_FOUND | 任务不存在 | BatchQueryTaskStatus |
| SUSPENDE | 挂起 | GetTagMiningAnalysisTask |

> **注意**：GetTagMiningAnalysisTask 文档中的状态值拼写为 `PENDIN`、`RUNNIN`、`SUSPENDE`（缺少末尾字母），而 BatchQueryTaskStatus 使用标准拼写 `PENDING`、`RUNNING`。开发时应以实际 API 返回值为准，建议做兼容处理。

### 4.2 CancelAsyncTask — 取消单个任务

```
POST /{workspaceId}/quanmiao/lightapp/cancelAsyncTask
```
参数：`taskId`（string）。返回 `data`（boolean）表示取消是否成功。

### 4.3 BatchCancelTasks — 批量取消任务

```
PUT /{workspaceId}/quanmiao/lightapp/batchCancelTasks
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| taskCode | string | 是 | 任务类型标识，如 `EssayCorrectionTask` |
| taskIds | array\<string\> | 否 | 任务 ID 列表，**最多 10000 条** |

返回 `data.results[]`，每项含 `taskId`、`success`、`errorMessage`。

### 4.4 BatchQueryTaskStatus — 批量查询状态

```
POST /{workspaceId}/quanmiao/lightapp/batchQueryTaskStatus
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| taskCode | string | 是 | 任务类型标识 |
| taskIds | array\<string\> | 否 | 任务 ID 列表，**最多 100 条** |

返回 `data.taskStatusList[]`，每项含 `taskId`、`status`、`errorMessage`。

### 4.5 GetTaskExecutionStatistics — 任务执行统计

```
GET /{workspaceId}/quanmiao/lightapp/getTaskExecutionStatistics?taskCode=xxx
```

返回：
- `runningCount`：运行中任务数
- `waitingCount`：排队中任务数
- `completedCount`：已完成任务数
- `tpmPerMinute[]`：最近一天内每分钟完成任务数（`time` + `count`）

---

## 五、文件接口

### GetFileContent — 获取文件内容

```
POST /{workspaceId}/quanmiao/lightapp/getFileContent
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| workspaceId | string | 是 | 业务空间 ID |
| fileKey | string | 否 | 妙笔服务文件唯一标识（OSS 路径格式） |

返回 `data.content`（string）为文件文本内容。

---

## 通用说明

### 请求路径规范

所有接口路径格式为：
```
/{workspaceId}/quanmiao/lightapp/{actionName}
```
`workspaceId` 为百炼业务空间唯一标识，可在百炼控制台首页左上角获取。

### 统一响应结构

所有接口返回以下公共字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| requestId | string | 请求唯一标识 |
| code | string | 状态码 |
| message | string | 错误说明 |
| httpStatusCode | integer | HTTP 状态码 |
| success | boolean | 是否成功 |
| data | object/array/string | 业务数据（各接口不同） |

### 授权与错误码

- RAM 权限 Action 格式：`quanmiaolightapp:{ApiName}`
- 通用错误码 `403 NoPermission`：请检查 workspaceId 是否正确赋值
- 完整错误码参考：[错误中心](https://api.ali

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


