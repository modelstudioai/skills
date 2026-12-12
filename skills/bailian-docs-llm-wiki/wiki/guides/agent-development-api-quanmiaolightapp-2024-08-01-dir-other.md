# agent development api quanmiaolightapp 2024 08 01 dir other

本页汇总百炼轻应用（QuanMiaoLightApp）API 版本 `2024-08-01` 中「其他」目录下的 14 个接口，覆盖新闻热榜播报、标签挖掘、企业 VOC 分析、异步任务管理与文件内容读取等能力。这些接口大多为「提交异步任务 → 轮询状态 → 拉取明细/导出」的调用范式，均需以业务空间 ID（`workspaceId`）作为路径前缀。完整目录见 [其他](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-other-a9f3d91b3e45e1b2.md)。

## 接口清单

| 接口 | 方法与路径（省略 `/{workspaceId}/quanmiao/lightapp` 前缀） | 用途 |
| --- | --- | --- |
| GenerateBroadcastNews | `POST /GenerateBroadcastNews` | 按用户意图返回对应频道热点列表（历史接口） |
| HotNewsRecommend | `POST /hotNewsRecommend` | 新闻热点推荐（历史接口） |
| ListHotTopicSummaries | `POST /listHotTopicSummaries` | 查询完整播报单（热榜），支持分页与版本 |
| SubmitTagMiningAnalysisTask | `POST /submitTagMiningAnalysisTask` | 提交标签挖掘异步任务 |
| GetTagMiningAnalysisTask | `GET /getTagMiningAnalysisTask` | 获取标签挖掘任务结果 |
| SubmitEnterpriseVocAnalysisTask | `POST /submitEnterpriseVocAnalysisTask` | 提交企业 VOC 分析异步任务 |
| GetEnterpriseVocAnalysisTask | `GET /getEnterpriseVocAnalysisTask` | 获取企业 VOC 任务结果与统计概览 |
| ListAnalysisTagDetailByTaskId | `GET /listAnalysisTagDetailByTaskId` | 分页获取挖掘结果明细 |
| ExportAnalysisTagDetailByTaskId | `POST /exportAnalysisTagDetailByTaskId` | 导出分析明细，返回临时下载 URL |
| BatchQueryTaskStatus | `POST /batchQueryTaskStatus` | 批量查询任务状态 |
| BatchCancelTasks | `PUT /batchCancelTasks` | 批量取消任务 |
| CancelAsyncTask | `POST /cancelAsyncTask` | 按 taskId 取消单个异步任务 |
| GetTaskExecutionStatistics | `GET /getTaskExecutionStatistics` | 查询任务执行情况统计（运行/排队/完成数、TPM） |
| GetFileContent | `POST /getFileContent` | 按 fileKey 获取文件文本内容 |

> **注意**：路径大小写不统一。`GenerateBroadcastNews` 的路径段为首字母大写，其余接口均为小驼峰（如 `submitTagMiningAnalysisTask`）。拼接 URL 时请严格按各接口文档的「请求语法」书写，不要统一转换大小写。

## 通用调用约定

- **路径参数**：所有接口都以 `/{workspaceId}` 开头，取值形如 `llm-xxx`，在百炼控制台首页左上角获取。
- **鉴权**：通过 RAM 权限策略的 `Action` 元素授权，权限点命名统一为 `quanmiaolightapp:<接口名>`，资源类型为「全部资源」（`*`），无条件关键字与关联操作。`BatchCancelTasks`、`BatchQueryTaskStatus`、`GetTaskExecutionStatistics` 三个接口文档标注「暂无授权信息透出」。
- **调试与 SDK**：可在 OpenAPI Explorer（`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/<接口名>`）直接运行并生成 SDK 示例；热榜类接口也可参考控制台「API」页签下的 Java / Python 示例。
- **响应结构**：统一包含 `requestId`、`code`、`message`、`httpStatusCode`、`success` 与业务 `data`。判断成功应以 `success` / `httpStatusCode` 为准，而非 `code`（不同接口的成功码写法不一致，有 `successful`、`Success`、`200` 等）。
- **常见错误码**：`403 NoPermission` —— *You are not authorized to perform this action, Please check the assignment of the workspaceId*，通常是 `workspaceId` 传错或未授权。其余错误码见错误中心。

> **注意**：多个接口文档的「正常返回示例」实际给出的是 `success: false`、`code: NoPermission`、`httpStatusCode: 403` 的失败样例（如 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)、[CancelAsyncTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-cancelasynctask-1bdeca35791a88d7.md)），仅用于展示字段结构，不代表成功响应的取值。

## 新闻热榜类接口

三个接口面向车机 / 内容平台的新闻热榜互动场景：

- [GenerateBroadcastNews - 播报单（热榜）热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-generatebroadcas-c520c4e967994d1b.md)：入参 `prompt`（必填，如「帮我播报体育热点」），返回 `data.hotTopicSummaries[]`（含 `category`、`hotTopic`、`hotTopicVersion`、`hotValue`、`id`、`images[].url`、`textSummary`）以及 `sessionId`、`taskId`、意图理解结果 `text` 和 `usage` token 统计。
- [HotNewsRecommend - 新闻热点推荐](../../raw/_short/api-quanmiaolightapp-2024-08-01-hotnewsrecommend-a769ef75d82638e6.md)：入参 `prompt`（可选），返回 `data.news[]`，字段含 `title`、`content`、`url`、`pubTime`、`source`、`searchSource`（如 `QuarkCommonNews` 表示联网检索）、`imageUrls`。
- [ListHotTopicSummaries - 查询完整播报单（热榜）](../../raw/_short/api-quanmiaolightapp-2024-08-01-listhottopicsumm-17b85d02316fd91a.md)：可按 `category`、`hotTopic`、`hotTopicVersion`（形如 `2024-09-13_12`）筛选；不指定版本时默认返回最近版本。返回热点列表，每条包含文章列表 `news[]`（正文、发布时间、结构化评论摘要）与结构化摘要 `summary.summaries[]`、文本摘要 `textSummary`。分页使用 `nextToken` + `maxResults`（默认 100，最大 1000），响应回传 `totalCount`。

> **注意**：`GenerateBroadcastNews` 与 `HotNewsRecommend` 均被官方标注为**历史接口**，能力已被播报单问答接口 `RunHotTopicChat` 完全覆盖；`ListHotTopicSummaries` 建议改用妙笔（AiMiaoBi `2023-08-01`）的 `GetHotTopicBroadcast`，出入参更完善。新接入项目应优先选用替代接口。

## 标签挖掘与企业 VOC 分析

### 提交任务

两个提交接口结构高度相似，均返回 `data.taskId` 用于后续查询：

| 参数 | SubmitTagMiningAnalysisTask | SubmitEnterpriseVocAnalysisTask | 说明 |
| --- | --- | --- | --- |
| `modelId` | 支持 | 支持 | 模型 ID，示例 `qwen-max` |
| `taskDescription` | 支持 | 支持 | 任务描述提示词 |
| `tags[]` | 支持 | 支持 | 标签体系，元素含 `tagName` + `tagDefinePrompt` |
| `filterTags[]` | — | 支持 | 过滤标签，结构同 `tags` |
| `positiveFilter` | — | 支持 | `true` 正向筛选（默认）/ `false` 反向筛选 |
| `outputFormat` | 支持 | 支持 | 输出格式提示词；VOC 不传时按任务描述自动生成 JSON 格式 |
| `extraInfo` | 支持 | 支持 | 业务补充信息 |
| `contents` | `array<string>` | `array<object>`（`text` + `id`） | 待分析素材，类型不同需注意 |
| `url` | 支持 | 支持 | 素材文件 URL，每行一条内容 |
| `fileKey` | — | 支持 | 全妙 SaaS 页面上传得到的文件唯一 key |
| `sourceTrace` | — | 支持 | 是否启用溯源 |
| `batchTask` | 支持（无说明） | 支持 | 是否走模型 BATCH API |
| `apiKey` | 支持 | 支持 | 百炼 API Key，形如 `sk-xxx` |
| `businessType` | 支持（如 `clueMining`） | — | 业务类型 |

素材输入互斥规则：标签挖掘为 `contents` / `url` **二选一**；企业 VOC 为 `contents` / `url` / `fileKey` **三选一**。详见 [SubmitTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submittagmininga-fb6133af5249122f.md) 与 [SubmitEnterpriseVocAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitenterprise-701fa01d748f2f5b.md)。

### 查询结果

- `GetTagMiningAnalysisTask`：返回 `data.results[]`，每项含 `payload.output.text`（模型响应文本）、`payload.usage`（`inputToken` / `outputToken` / `totalToken`）、`header`（`requestId`、`event` 如 `task-finished`、`errorCode`、`errorMessage`）与 `customId`（对应素材索引）；外层含 `status`、`errorCode`、`errorMessage`。
- `GetEnterpriseVocAnalysisTask`：返回 `data.status`、`usage`（`inputTokens` / `outputTokens`）、`modelId` / `modelName`，以及 `statisticsOverview`：总条数 `count`、标签维度统计 `tagDimensionStatistics.tagValueCountStatistic[]` 与筛选维度统计 `filterDimensionStatistics.tagValueCountStatistic[]`（均为 `tagName` + `valueCount`）。
- `ListAnalysisTagDetailByTaskId`：必填 `taskId`，分页参数 `nextToken`（置空从头开始）+ `maxResults`；返回 `data[]`，含 `content`（素材原文）、`contentTags[].tagName` / `tags[]`、`originResponse`（原始模型响应），启用溯源时额外返回 `sourceList[]`。`nextToken` 为空表示读取完毕。

> **注意**：任务状态枚举在不同文档中不一致。[GetTagMiningAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-gettagmininganal-393e2a0a656583f3.md) 写作 `SUCCESSED / FAILED / CANCELED / PENDIN / SUSPENDE / RUNNIN`（后三者疑似缺字），而 `BatchQueryTaskStatus`、`GetEnterpriseVocAnalysisTask` 写作 `PENDING / RUNNING / SUCCESSED / FAILED / CANCELED`（批量查询另有 `NOT_FOUND`）。建议做容错匹配（如前缀判断），不要硬编码完整字符串。注意成功态是 `SUCCESSED` 而非 `SUCCESS`。

> **注意**：`ListAnalysisTagDetailByTaskId` 的 `sourceList` 说明依赖 `sourceTrace`，但 `SubmitTagMiningAnalysisTask` 的请求参数中并未列出 `sourceTrace`，该开关目前仅在 `SubmitEnterpriseVocAnalysisTask` 中明确定义。标签挖掘任务能否溯源需以实际接口返回为准。

## 任务管理接口

三个批量接口均以 `taskCode`（任务类型标识，如 `EssayCorrectionTask`）为必填参数：

- `BatchQueryTaskStatus`：`taskIds` 最多 **100** 条，返回 `data.taskStatusList[]`（`taskId`、`status`、失败时的 `errorMessage`）。
- `BatchCancelTasks`：`taskIds` 最多 **10000** 条，返回 `data.results[]`（`taskId`、`success`、失败时的 `errorMessage`）。注意 HTTP 方法为 **PUT**。
- `GetTaskExecutionStatistics`：返回 `runningCount`、`waitingCount`、`completedCount`，以及最近一天分钟粒度完成量 `tpmPerMinute[]`（`time` 格式 `yyyy-MM-dd HH:mm`、`count`）。
- `CancelAsyncTask`：单任务取消，入参 `taskId`，`data` 为 boolean 表示取消是否成功。

> **注意**：批量取消（10000）与批量查询（100）的 `taskIds` 上限不同，取消后若需核对状态，需将 ID 列表按 100 条分批查询。

## 文件与明细导出

- `GetFileContent`：入参 `fileKey`（妙笔服务文件唯一标识，形如 `oss://default/aimiaobi-service-prod/...docx`），返回 `data.content` 文本内容。可与 VOC 任务的 `fileKey` 输入配合使用。
- `ExportAnalysisTagDetailByTaskId`：必填 `taskId`，可选 `category`（单分类）或 `categories[]`（多分类）筛选，返回 `data` 为一个 xlsx 下载 URL，**1 小时后失效**，需及时下载或落盘。

## 限制与注意事项

1. **素材规模限制（企业 VOC）**：`contents` 数组不超过 200 个元素，单条 `text` 不超过 1 万字符；超出请改用 `url` 或 `fileKey`。使用 `url` 时整体文件不超过 100 MB、素材条数不超过 6 万条。
2. **BATCH API**：`batchTask=true` 时费用减半，但时效性为 24 小时内返回。支持的模型为通义千问 Max、Plus、Flash、Turbo、Long 的稳定版本及部分 latest 版本，以及 QwQ 系列（`qwq-32b-preview`）。对时延敏感的在线场景不要开启。
3. **溯源与输出格式互斥**：启用 `sourceTrace` 时不支持自定义 `outputFormat`。
4. **分页**：`ListHotTopicSummaries` 的 `maxResults` 默认 100、最大 1000；`ListAnalysisTagDetailByTaskId` 未标注上限，示例返回 100。两者均使用 `nextToken` 游标翻页，不要用页码。
5. **字段类型不一致**：`GetTagMiningAnalysisTask` 的 `httpStatusCode` 标注为 string、`GetFileContent` 的 `success` 标注为 string，但示例中分别为数字与布尔值。反序列化时建议宽松处理（字符串/数字/布尔兼容）。
6. **必填标注不一致**：`workspaceId` 在部分接口标为「是」、部分标为「否」（如 `BatchCancelTasks`、`SubmitEnterpriseVocAnalysisTask`、`CancelAsyncTask`），但它是路径参数，实际调用中必须提供。同理 `GetTagMiningAnalysisTask` / `GetEnterpriseVocAnalysisTask` 的 `taskId` 虽标为可选，缺失时无法定位任务。
7. **token 字段命名不统一**：热榜与 VOC 用 `inputTokens` / `outputTokens` / `totalTokens`，标签挖掘结果用 `inputToken` / `outputToken` / `totalToken`（单数），做用量统计时需分别映射。
8. **历史接口迁移**：热榜相关的三个接口均已有推荐替代方案，存量调用建议排期迁移，避免后续能力停止演进。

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


