# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策-企业 VOC（Voice of Customer）挖掘是百炼 AiMiaoBi `2023-08-01` 版本下的一组 OpenAPI，用于把评论、工单、对话等客户声音素材交给大模型做标签挖掘、总结概括与筛选。整组接口采用「校验模板 → 提交异步任务 → 轮询状态 → 查询/导出明细」的异步工作流，共 6 个 API。本页汇总各接口的职责、关键参数与调用顺序，便于开发者快速集成。

## 接口总览

| 接口 | 作用 | 阶段 |
| --- | --- | --- |
| ValidateUploadTemplate | 校验上传模板，返回条数统计 | 准备 |
| SubmitEnterpriseVocAnalysisTask | 提交异步分析任务，返回 TaskId | 提交 |
| GetEnterpriseVocAnalysisTask | 查询任务状态、统计概览与 token 消耗 | 轮询 |
| GetCategoriesByTaskId | 获取结果的分类树及各类 VOC 数量 | 结果 |
| ListAnalysisTagDetailByTaskId | 分页获取标签明细 | 结果 |
| ExportAnalysisTagDetailByTaskId | 导出明细为 xlsx 下载链接 | 结果 |

完整目录见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)。所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 通用约定

- **WorkspaceId**：所有接口必填，百炼业务空间唯一标识。
- **RAM 授权**：Action 形如 `aimiaobi:<接口名>`，资源类型为「全部资源」（不支持资源级授权），无条件关键字与关联操作。
- **统一响应结构**（PlainResult）：`Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。判断成功请以 `Success` / `HttpStatusCode` 为准。

> **注意**：文档中所有正常返回示例的 `Code` 均为 `"NoData"`，同时 `Success: true`、`Message: "success"`。该示例值疑似占位符，不要将 `Code == "NoData"` 作为成功判据。

## 使用方式（推荐调用链）

### 1. 校验上传模板

[ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md)

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| TemplateType | string | 是 | `Content`（内容素材模板）、`PositiveSample`（正面样本） |
| FileKey | string | 是 | 已上传文件的 key |
| TaskType | string | 否 | `lightAppSass`（SaaS 页调用）、`sdkBatchTask`（SDK 批量任务） |

返回 `Data.TotalCount`（总数）、`CommentCount`（观点数）、`DialogueCount`（对话数），可用于提交前的数据量预检。

### 2. 提交分析任务

[SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md)

必填：`WorkspaceId`、`ModelId`、`ContentTags`。素材来源二选一：

- **文件方式**：`FileKey`（如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName`）+ `MaterialType`（`shortContent` 长短评论/工单，`dialogue` 对话）。
- **内联方式**：`Contents[]`，每项含 `Text`（素材文本）与 `ExtraInfo`（额外补充信息，直接透传给大模型）。

其他可选参数：`PositiveSample` / `PositiveSampleFileKey`（正面样本，用于对齐判定口径）、`FilterTags[]`（过滤标签）、`TaskType`、`ApiKey`（集成接入密钥）。

返回 `Data.TaskId`，后续所有查询接口均以此为主键。

### 3. 轮询任务状态

[GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md)

入参仅 `WorkspaceId` + `TaskId`。返回：

- `Status`：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED`；失败时读 `ErrorMessage`。
- `StatisticsOverview.Count`：总分析条数；`TagDimensionStatistics` 与 `FilterDimensionStatistics` 分别给出内容标签、筛选标签的 `TagName` / `TagTaskType` / `ValueCount`。
- `Usage.InputTokens` / `OutputTokens`：token 消耗，可用于成本核算。

建议以固定间隔轮询直到 `SUCCESSED` 或终态失败，再拉取明细。

### 4. 查询与导出结果

- **分类树**：`GetCategoriesByTaskId` 返回 `Data[]`，每项含 `Category`、`Children[]`（子分类）、`Count`（该分类下 VOC 数量）。分类名可直接作为下一步的筛选值。
- **分页明细**：`ListAnalysisTagDetailByTaskId` 支持 `Categories[]` 筛选，返回每条记录的 `Id`、`Content`、`TagTaskType` 及 `ContentTags[]`（`TagName`、`Tags[]` 标签值、`SummaryOverview` 总结文本）。
- **导出**：`ExportAnalysisTagDetailByTaskId` 同样支持 `Categories[]`，返回 `Data` 为临时下载 URL（xlsx）。

## 关键参数：标签定义

`ContentTags[]` / `FilterTags[]` 是本组 API 的核心配置，决定模型输出形态：

| 字段 | 说明 |
| --- | --- |
| TagName | 标签名称，示例采用 `一级标签-二级标签` 层级写法 |
| TagDefinePrompt | 标签定义（告诉模型这个标签是什么） |
| TagValueDefinePrompt | 标签值定义：挖掘类任务填**逗号分隔的枚举值**（如 `是,否`）；总结概括类任务填总结 Prompt |
| TagTaskType / TagType | `singleTagValue` 单标签、`multiTagValues` 多标签、`summaryAndOverview` 总结概括、`filter` 筛选 |

> **注意**：同一语义字段在提交接口中命名不一致——`ContentTags` 用 `TagTaskType`，`FilterTags` 用 `TagType`；且查询类接口（List / Get）的 `TagTaskType` 枚举说明只列出三种，缺少提交接口中的 `filter`。构造请求时请按所在结构体的字段名填写，解析响应时对 `filter` 做兜底处理。

## 限制与注意事项

- **导出链接有效期 1 小时**：`ExportAnalysisTagDetailByTaskId` 返回的 URL 为临时地址，需在过期前完成下载，不要持久化存储该链接。
- **分页参数混用**：`ListAnalysisTagDetailByTaskId` 同时暴露 `NextToken` + `MaxResults`（游标式）与 `Current` + `Size`（页码式）两套参数，文档未说明优先级。建议只选一套使用，并以响应中的 `NextToken` / `TotalCount` 驱动翻页。
- **TaskId 语义**：多个查询接口对 `TaskId` 的描述沿用了「默认无需填写，系统自动生成；相同 TaskId 表示同一组对话」的模板文案，但这些接口中 `TaskId` 均为**必填**，实际应传入提交任务返回的 ID。
- **状态拼写**：成功状态为 `SUCCESSED`（非 `SUCCESS` / `SUCCEEDED`），字符串比较时勿写错。
- **模型选择**：`ModelId` 必填，文档示例为 `qwen-max`；未给出可选模型清单，需结合业务空间的模型开通情况确认。
- **错误码**：各接口共用 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)


