# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策-企业 VOC 挖掘是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组 OpenAPI，用于把企业的评论、工单、客服对话等原始素材交给大模型做标签挖掘、总结概括与筛选。整组接口采用「校验模板 → 提交异步任务 → 轮询任务状态 → 拉取明细/分类/导出」的工作流，共 6 个接口，详见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)。

## 接口总览

| 接口 | 作用 | RAM Action |
| --- | --- | --- |
| ValidateUploadTemplate | 校验上传的 VOC 模板文件，返回条数统计 | `aimiaobi:ValidateUploadTemplate` |
| SubmitEnterpriseVocAnalysisTask | 提交异步分析任务，返回 `TaskId` | `aimiaobi:SubmitEnterpriseVocAnalysisTask` |
| GetEnterpriseVocAnalysisTask | 查询任务状态、统计概览与 token 消耗 | `aimiaobi:GetEnterpriseVocAnalysisTask` |
| ListAnalysisTagDetailByTaskId | 分页获取逐条标签明细 | `aimiaobi:ListAnalysisTagDetailByTaskId` |
| GetCategoriesByTaskId | 获取结果的分类树及各类目 VOC 数量 | `aimiaobi:GetCategoriesByTaskId` |
| ExportAnalysisTagDetailByTaskId | 导出明细为 xlsx，返回临时下载 URL | `aimiaobi:ExportAnalysisTagDetailByTaskId` |

所有接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 支持的模型与任务类型

### 模型

`ModelId` 为必填参数，示例值为 `qwen-max`。文档未给出可选模型的完整枚举，实际可用范围以业务空间开通情况为准。

### 素材类型（MaterialType）

- `shortContent`：长短评论或工单
- `dialogue`：对话

### 标签任务类型（TagTaskType / TagType）

| 取值 | 含义 | `TagValueDefinePrompt` 写法 |
| --- | --- | --- |
| `singleTagValue` | 单标签 | 逗号分隔的枚举值，如 `是,否` |
| `multiTagValues` | 多标签 | 逗号分隔的枚举值 |
| `summaryAndOverview` | 总结概括 | 总结概括用的 Prompt |
| `filter` | 筛选 | 仅出现在提交接口的 `FilterTags` 中 |

> **注意**：`filter` 仅在 [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) 的枚举中出现；查询类接口（Get/List）的 `TagTaskType` 说明只列出前三种。筛选维度的结果通过 `FilterDimensionStatistics` 单独返回，不要按内容标签维度解析。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，所有接口都需要。
- `TaskId`（string）：提交接口不传时由系统自动生成；查询/导出接口必填。多个任务复用同一 `TaskId` 表示属于同一组对话。
- `TaskType`（string，选填）：`lightAppSass`（SaaS 页调用）、`sdkBatchTask`（SDK 批量调用任务）。

### 提交任务（SubmitEnterpriseVocAnalysisTask）

必填：`WorkspaceId`、`ModelId`、`ContentTags`。

数据来源二选一：

- 文件方式：`FileKey`，形如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName`
- 内联方式：`Contents[]`，每项含 `Text`（待挖掘素材）与 `ExtraInfo`（额外补充信息，直接透传给大模型）

标签定义 `ContentTags[]` / `FilterTags[]` 结构一致：

| 字段 | 说明 |
| --- | --- |
| `TagName` | 标签名称，支持层级写法 `一级标签-二级标签` |
| `TagDefinePrompt` | 标签定义 |
| `TagValueDefinePrompt` | 标签值定义（枚举值或总结 Prompt） |
| `TagTaskType` / `TagType` | 任务类型，`ContentTags` 用前者，`FilterTags` 用后者 |

其他：`PositiveSample`（正面样本文本）、`PositiveSampleFileKey`（正面样本 xlsx）、`ApiKey`（集成接入用的 API Key，形如 `sk-xxx`）。

返回 `Data.TaskId`，后续所有查询都依赖它。

### 模板校验（ValidateUploadTemplate）

`TemplateType` 必填：`Content`（内容素材模板）、`PositiveSample`（正面样本）；`FileKey` 必填。返回 `TotalCount`、`CommentCount`（观点数）、`DialogueCount`（对话数），可用于提交前的数据量预检。参见 [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md)。

### 任务结果（GetEnterpriseVocAnalysisTask）

`Data.Status` 取值：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）。失败原因见 `ErrorMessage`。

`StatisticsOverview` 包含 `Count`（总分析条数）、`TagDimensionStatistics`（内容标签统计）、`FilterDimensionStatistics`（筛选标签统计），两者内部均为 `TagValueCountStatistic[]`（`TagName` / `TagTaskType` / `ValueCount`）。`Usage.InputTokens` / `Usage.OutputTokens` 用于计费核对。

### 明细与分类

[ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) 返回逐条记录：`Id`、`TaskId`、`TagTaskType`、`Content`，以及 `ContentTags[]`（`TagName`、`SummaryOverview`、`Tags[]`）。支持 `Categories[]` 分类筛选。

[GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) 返回两级分类树：`Category`、`Children[].Category`、`Count`（该分类下的 VOC 数量）。分类名可直接作为 List/Export 的 `Categories` 入参。

## 使用方式

典型调用链：

```text
1. ValidateUploadTemplate(TemplateType=Content, FileKey=...)   # 预检数据量
2. SubmitEnterpriseVocAnalysisTask(ModelId=qwen-max,
       MaterialType=shortContent, FileKey=..., ContentTags=[...])
   -> Data.TaskId
3. 轮询 GetEnterpriseVocAnalysisTask(TaskId)
   直到 Status ∈ {SUCCESSED, FAILED, CANCELED}
4. GetCategoriesByTaskId(TaskId)                # 拿到分类树
5. ListAnalysisTagDetailByTaskId(TaskId, Categories=[...])  # 分页读明细
   或 ExportAnalysisTagDetailByTaskId(TaskId)   # 一次性导出 xlsx
```

统一响应包装为 `PlainResult`：`Code`、`HttpStatusCode`、`Message`、`RequestId`、`Success`、`Data`。判断成功请以 `Success` / `HttpStatusCode` 为准。

> **注意**：官方示例中 `Success: true` 与 `Code: "NoData"` 同时出现，`Code` 并非稳定的成功标识，不要用 `Code == "NoData"` 判定失败。

分页参数存在两套写法：游标式 `NextToken` + `MaxResults`（响应回传 `NextToken`、`MaxResults`、`TotalCount`），以及页码式 `Current` + `Size`。

> **注意**：List 接口同时暴露上述四个分页参数，文档未说明优先级与混用行为。建议固定使用一种模式（推荐 `NextToken` + `MaxResults`，因为响应中只回传游标字段），并在联调时验证实际生效的分页方式。

## 限制和注意事项

- **异步语义**：提交接口只返回 `TaskId`，不返回分析结果；必须轮询 `GetEnterpriseVocAnalysisTask`。文档未给出轮询间隔与任务超时上限，建议自行设置退避策略与最大等待时间。
- **导出链接有效期**：`ExportAnalysisTagDetailByTaskId` 返回的 `Data` 是临时可访问 URL，**1 小时后过期**，需及时下载或转存，不要长期缓存该链接。
- **TaskId 复用语义**：相同 `TaskId` 的多次提交被视为同一组对话，跨批次误用会导致结果混在一起；独立批次请让系统自动生成。
- **权限**：6 个接口均只支持「全部资源」级授权，无法按 Workspace 做资源级隔离，RAM 策略需在业务层自行约束。
- **字段命名不一致**：`ContentTags` 中标签任务类型字段名为 `TagTaskType`，而 `FilterTags` 中为 `TagType`，构造请求体时容易写错。
- **文档笔误**：多处描述写作「总结概括人物」，应为「总结概括任务」；`TaskType` 的 `lightAppSass` 疑为 `lightAppSaas` 的拼写遗留，但**枚举值须按文档原样传 `lightAppSass`**。
- **错误码**：各接口未内联错误码表，统一查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)


