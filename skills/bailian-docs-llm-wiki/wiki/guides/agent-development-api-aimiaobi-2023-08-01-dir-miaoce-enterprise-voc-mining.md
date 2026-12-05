# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策-企业 VOC 挖掘是百炼 AiMiaoBi（API 版本 `2023-08-01`）下的一组 OpenAPI，用于对企业评论、工单、对话等客户声音（Voice of Customer）数据做批量标签挖掘与总结概括。整体流程为「校验上传模板 → 提交异步分析任务 → 轮询任务状态 → 查询分类/明细或导出 Excel」，共 6 个接口，详见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)。

## 接口总览

| 接口 | 作用 | 关键入参 |
| --- | --- | --- |
| ValidateUploadTemplate | 校验 VOC 上传模板，返回条数统计 | `TemplateType`、`FileKey` |
| SubmitEnterpriseVocAnalysisTask | 提交异步分析任务，返回 `TaskId` | `ModelId`、`ContentTags` |
| GetEnterpriseVocAnalysisTask | 查询任务状态、统计概览与 token 消耗 | `TaskId` |
| GetCategoriesByTaskId | 获取结果的分类树及各分类 VOC 数量 | `TaskId` |
| ListAnalysisTagDetailByTaskId | 分页获取标签明细 | `TaskId`、分页参数 |
| ExportAnalysisTagDetailByTaskId | 导出明细为 xlsx 下载链接 | `TaskId`、`Categories` |

所有接口均需传 `WorkspaceId`（百炼业务空间 ID），RAM 授权 Action 形如 `aimiaobi:<接口名>`，资源类型为「全部资源」，不支持资源级授权。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 支持的模型与素材类型

- **模型**：通过 `ModelId` 指定，文档示例为 `qwen-max`；该参数在提交任务时为必填。
- **素材类型 `MaterialType`**：
  - `shortContent`：长短评论或工单
  - `dialogue`：对话
- **数据来源**：二选一或组合使用
  - `FileKey`：OSS 文件路径，如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName`
  - `Contents`：内联素材数组，每项含 `Text`（正文）与 `ExtraInfo`（额外补充信息，直接透传给大模型）
- **正面样本**：`PositiveSample`（文本）或 `PositiveSampleFileKey`（xlsx 文件）。
- **任务来源 `TaskType`**：`lightAppSass`（SaaS 页调用）、`sdkBatchTask`（SDK 批量调用）。

## 关键参数：标签定义

`ContentTags`（必填）与 `FilterTags`（可选）均为对象数组，字段结构基本一致：

| 字段 | 说明 |
| --- | --- |
| `TagName` | 标签名称，支持层级写法，如 `一级标签-二级标签` |
| `TagDefinePrompt` | 标签定义 Prompt |
| `TagValueDefinePrompt` | 标签值定义：标签挖掘任务填逗号分隔的枚举值（如 `是,否`）；总结概括任务填总结 Prompt |
| `TagTaskType` / `TagType` | 任务类型：`singleTagValue`（单标签）、`multiTagValues`（多标签）、`summaryAndOverview`（总结概括）、`filter`（筛选） |

> **注意**：同一语义的字段在两个数组中命名不一致——`ContentTags` 用 `TagTaskType`，`FilterTags` 用 `TagType`，序列化时不要写错。另外 `filter` 仅在提交接口的枚举中出现，[GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) 与明细接口的返回值枚举只列出前三种，筛选类标签的结果需从 `FilterDimensionStatistics` 中读取。

`ApiKey` 为可选参数，用于集成接入场景传入百炼 API Key。

## 使用方式

### 1. 校验模板

调用 [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md)，传入 `TemplateType`（`Content` 内容素材 / `PositiveSample` 正面样本）与 `FileKey`，返回 `TotalCount`、`CommentCount`、`DialogueCount`，用于在正式提交前确认解析条数是否符合预期。

### 2. 提交任务

调用 [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md)，返回体仅含 `Data.TaskId`，任务异步执行。

```json
{
  "Code": "NoData",
  "Data": { "TaskId": "xxxxx" },
  "HttpStatusCode": 200,
  "Success": true
}
```

### 3. 轮询状态

用 `TaskId` 调用 GetEnterpriseVocAnalysisTask，`Status` 取值：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）。失败时读 `ErrorMessage`。成功后可获取：

- `StatisticsOverview.Count`：总分析条数
- `TagDimensionStatistics` / `FilterDimensionStatistics`：按 `TagName` + `TagTaskType` 聚合的 `ValueCount`
- `Usage.InputTokens` / `Usage.OutputTokens`：token 消耗，可用于成本核算

> **注意**：成功状态的字面量是 `SUCCESSED`（非标准拼写 `SUCCESS`/`SUCCEEDED`），判断分支请严格按此字符串匹配。

### 4. 消费结果

- **分类树**：GetCategoriesByTaskId 返回 `Category`、`Children[].Category` 与 `Count`（该分类下 VOC 数量），适合先渲染分布再下钻。
- **明细分页**：ListAnalysisTagDetailByTaskId 返回每条记录的 `Id`、`Content`、`TagTaskType` 及 `ContentTags[]`（含 `TagName`、`SummaryOverview`、`Tags[]`）。可用 `Categories` 数组按分类过滤。
- **导出**：ExportAnalysisTagDetailByTaskId 返回 `Data` 为一个临时 xlsx URL，**有效期 1 小时**，需在拿到后立即下载或转存，不要持久化该链接。

> **注意**：明细接口同时暴露了游标分页（`NextToken` + `MaxResults`）和页码分页（`Current` + `Size`）两套参数，返回体只回传 `NextToken`/`MaxResults`/`TotalCount`。建议统一使用游标分页，避免混用导致行为不确定。

## 限制与注意事项

- **TaskId 语义冲突**：多个查询接口对 `TaskId` 的描述沿用了通用文案「默认无需填写，系统将自动生成；相同 TaskId 表示同一组对话」，但在这些接口中 `TaskId` 均为**必填**且来源于提交接口的返回值。以「必填 + 提交返回」为准。
- **访问级别标注**：包括 Submit、Export 在内的所有接口，授权表中访问级别都标为 `get`，与实际写入/导出语义不符，配置 RAM 策略时按 Action 名称授权即可。
- **响应外层 `Code`**：正常示例中 `Code` 为 `NoData` 而 `Success` 为 `true`，判断成败请以 `Success` / `HttpStatusCode` 为准，不要用 `Code` 做成功判定。
- **文件依赖**：`FileKey`、`PositiveSampleFileKey` 均为 OSS 路径，需保证对应文件已上传且百炼侧可读；正面样本文件格式为 `.xlsx`。
- **错误码**：统一参见 AiMiaoBi 2023-08-01 的错误中心。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)


