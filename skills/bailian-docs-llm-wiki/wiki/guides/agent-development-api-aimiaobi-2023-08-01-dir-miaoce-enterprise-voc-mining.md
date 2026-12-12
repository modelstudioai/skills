# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策-企业 VOC 挖掘是百炼 AiMiaoBi（API 版本 `2023-08-01`）下的一组 OpenAPI，用于把企业侧的评论、工单、对话等素材（VOC，Voice of Customer）按自定义标签体系交给大模型做批量打标、总结概括与筛选，并输出统计概览与明细。整体为**异步任务模型**：先校验上传模板 → 提交分析任务拿到 `TaskId` → 轮询任务状态 → 拉取分类/明细或导出 Excel。本文汇总该目录下 6 个接口的参数、调用顺序与开发注意事项。

## 接口总览

目录索引见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)。

| 接口 | 作用 | 关键入参 | 关键出参 |
| --- | --- | --- | --- |
| `ValidateUploadTemplate` | 校验 VOC 上传模板 | `TemplateType`、`FileKey` | `TotalCount`、`CommentCount`、`DialogueCount` |
| `SubmitEnterpriseVocAnalysisTask` | 提交异步分析任务 | `ModelId`、`ContentTags`、素材来源 | `Data.TaskId` |
| `GetEnterpriseVocAnalysisTask` | 查询任务状态与统计 | `TaskId` | `Status`、`StatisticsOverview`、`Usage` |
| `GetCategoriesByTaskId` | 获取结果分类树 | `TaskId` | `Category`、`Children`、`Count` |
| `ListAnalysisTagDetailByTaskId` | 分页获取标签明细 | `TaskId`、分页参数、`Categories` | `Data[]`、`NextToken`、`TotalCount` |
| `ExportAnalysisTagDetailByTaskId` | 导出明细为 Excel | `TaskId`、`Categories` | `Data`（临时下载 URL） |

所有接口均需 `WorkspaceId`（百炼业务空间 ID），RAM 授权动作形如 `aimiaobi:<接口名>`，资源类型为「全部资源」，不支持资源级授权。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 典型调用流程

```text
ValidateUploadTemplate(FileKey, TemplateType=Content)
        ↓ 校验通过，确认条数
SubmitEnterpriseVocAnalysisTask(ModelId, ContentTags, FileKey | Contents)
        ↓ 返回 TaskId
GetEnterpriseVocAnalysisTask(TaskId)   # 轮询直到 Status = SUCCESSED / FAILED / CANCELED
        ↓
GetCategoriesByTaskId(TaskId)          # 可选：拿到分类用于筛选
ListAnalysisTagDetailByTaskId(TaskId, Categories, 分页)
ExportAnalysisTagDetailByTaskId(TaskId, Categories)  # 可选：导出 xlsx
```

## 关键参数

### 1. 素材输入（二选一）

`SubmitEnterpriseVocAnalysisTask` 支持两种素材来源，详见 [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md)：

- **文件方式**：`FileKey`，OSS 路径形式，如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName`；配合 `MaterialType` 声明素材形态：
  - `shortContent`：长短评论或工单
  - `dialogue`：对话
- **直传方式**：`Contents` 数组，每项含 `Text`（待挖掘文本）与 `ExtraInfo`（额外补充信息，会直接拼给大模型）。

正面样本可通过 `PositiveSample`（文本）或 `PositiveSampleFileKey`（xlsx 文件）传入，用于对齐打标口径。

`TaskType` 区分调用来源：`lightAppSass`（SaaS 页调用）、`sdkBatchTask`（SDK 批量任务）。`ApiKey` 为集成接入用的百炼 API Key（`sk-...`）。

### 2. 模型

`ModelId` 必填，文档示例为 `qwen-max`。原始文档未给出该接口的完整可选模型清单，实际可用模型以控制台/业务空间开通情况为准。

### 3. 标签体系（核心）

`ContentTags`（必填，内容标签）与 `FilterTags`（可选，过滤标签）均为对象数组，字段语义一致：

| 字段 | 说明 |
| --- | --- |
| `TagName` | 标签名称，支持层级写法，如 `一级标签-二级标签` |
| `TagDefinePrompt` | 标签定义（给模型的解释性 Prompt） |
| `TagValueDefinePrompt` | 标签值定义：打标任务填**逗号分隔的枚举值**（如 `是,否`）；总结概括任务填总结要求 Prompt |
| `TagTaskType` / `TagType` | 任务类型枚举，见下 |

任务类型枚举：

- `singleTagValue`：单标签（单选）
- `multiTagValues`：多标签（多选）
- `summaryAndOverview`：总结概括
- `filter`：筛选

> **注意**：`ContentTags` 中该字段名为 `TagTaskType`，而 `FilterTags` 中为 `TagType`，取值枚举相同，序列化时不要写混。另外 `filter` 仅出现在提交接口的枚举说明中，[GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) 与明细接口的返回说明只列了前三种，解析返回值时应对未知枚举做兜底。

### 4. 模板校验参数

`ValidateUploadTemplate` 的 `TemplateType` 取值：`Content`（内容素材模板）、`PositiveSample`（正面样本模板）；`FileKey` 为待校验文件 key。返回 `TotalCount`（总条数）、`CommentCount`（观点数）、`DialogueCount`（对话数），可用于提交前的数据量预检。

> **注意**：该接口文档中 `FileKey` 的示例值被写成了 `Content`，与字段语义不符，应为文件 key/OSS 路径，属文档示例笔误。

### 5. 分页与筛选

`ListAnalysisTagDetailByTaskId` 同时暴露了两套分页参数：`NextToken` + `MaxResults`（游标式）与 `Current` + `Size`（页码式）。返回体给出 `NextToken`、`MaxResults`、`TotalCount`。

> **注意**：两套分页语义未在文档中说明优先级，建议统一使用 `NextToken` + `MaxResults` 游标翻页（返回体已带 `NextToken`），避免混用导致重复或漏读。

`Categories`（string 数组）在 List 与 Export 两个接口中均支持，取值来自 `GetCategoriesByTaskId` 返回的分类名。

## 返回结果结构

### 任务状态与统计

`GetEnterpriseVocAnalysisTask` 的 `Data` 包含：

- `Status`：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）；失败时读 `ErrorMessage`。
- `StatisticsOverview.Count`：总分析条数。
- `StatisticsOverview.TagDimensionStatistics.TagValueCountStatistic[]`：内容标签维度统计，元素含 `TagName`、`TagTaskType`、`ValueCount`。
- `StatisticsOverview.FilterDimensionStatistics.TagValueCountStatistic[]`：筛选标签维度统计，结构同上。
- `Usage.InputTokens` / `Usage.OutputTokens`：token 消耗，可用于成本核算。

注意成功状态拼写为 `SUCCESSED`（非 `SUCCESS`/`SUCCEEDED`），字符串比较时不要写错。

### 分类树

`GetCategoriesByTaskId` 返回 `Data[]`，每项含 `Category`（分类名）、`Count`（该分类下 VOC 数量）、`Children[]`（子分类，元素含 `Category`）。文档示例中子分类未返回 `Count`，消费端需容忍缺失。

### 明细

`ListAnalysisTagDetailByTaskId` 的 `Data[]` 每项：`Id`（long 主键）、`TaskId`、`TagTaskType`、`Content`（原始素材内容）、`ContentTags[]`（`TagName`、`SummaryOverview`、`Tags[]`）。总结概括类结果读 `SummaryOverview`，打标类结果读 `Tags`。

### 导出

`ExportAnalysisTagDetailByTaskId` 的 `Data` 是一个 **临时可访问 URL，有效期 1 小时**，指向 xlsx 文件。需在拿到后立即触发下载或转存，不要持久化该链接。参见 [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md)。

### 公共响应字段

所有接口统一返回 `Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`（boolean）。业务判定应以 `Success` / `HttpStatusCode` 为准。

> **注意**：全部 6 篇文档的「正常返回示例」中 `Code` 均为 `NoData` 且 `Success: true`，示例值自相矛盾，不要把 `Code == "NoData"` 当作成功或无数据的判据。

## 限制与注意事项

- **异步语义**：提交接口只返回 `TaskId`，不返回分析结果；必须轮询 `GetEnterpriseVocAnalysisTask` 直到终态。建议指数退避轮询，避免高频空转。
- **TaskId 说明存在文档复用错误**：查询类接口（Get/List/Export/GetCategories）中 `TaskId` 标为**必填**，但描述文字沿用了「默认无需填写，系统将自动生成；相同 TaskId 表示同一组对话」——该说明属于任务创建/对话场景，查询时必须传入提交接口返回的 `TaskId`。
- **返回字段描述复用**：`SubmitEnterpriseVocAnalysisTask` 的 `Data` 描述写作「模板校验结果」，实际内容为 `{ "TaskId": "..." }`，以示例为准。
- **RAM 访问级别标注**：所有接口的授权表中访问级别一律标为 `get`，包括写入性质的 `SubmitEnterpriseVocAnalysisTask`；配置最小权限策略时按 `aimiaobi:<接口名>` 逐个授权即可，不要依赖访问级别做读写分离。
- **不支持资源级授权**：资源类型均为「全部资源」，无法按 `WorkspaceId` 或 `TaskId` 做资源级隔离，需在应用层自行做租户/空间校验。
- **导出链接时效**：1 小时过期，且为明文 HTTP 示例链接，落库或转发前注意脱敏与及时消费。
- **素材与标签匹配**：`MaterialType` 需与实际素材形态一致（评论/工单用 `shortContent`，对话用 `dialogue`），否则统计中的 `CommentCount` / `DialogueCount` 口径会失真。
- **错误码**：统一查阅 AiMiaoBi 2023-08-01 的错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`），各接口文档未单独列举业务错误码。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)


