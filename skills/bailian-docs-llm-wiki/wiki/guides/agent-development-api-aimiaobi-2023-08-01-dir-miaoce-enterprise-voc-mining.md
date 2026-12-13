# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策-企业 VOC 挖掘是百炼（Model Studio）AiMiaoBi `2023-08-01` 版本 OpenAPI 中的一个接口分组，用于对评论、工单、对话等企业客户之声（VOC）素材做异步的标签挖掘与总结概括。整组接口共 6 个，覆盖「模板校验 → 提交任务 → 轮询状态 → 查询分类/明细 → 导出结果」的完整链路。本文按调用顺序梳理各接口的关键参数、返回结构与已知文档歧义，接口清单见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)。

## 接口总览

| 接口 | 作用 | 关键入参 | 关键出参 |
| --- | --- | --- | --- |
| `ValidateUploadTemplate` | 校验上传模板，预统计数据量 | `TemplateType`、`FileKey` | `TotalCount`、`CommentCount`、`DialogueCount` |
| `SubmitEnterpriseVocAnalysisTask` | 提交异步分析任务 | `ModelId`、`ContentTags`、`FileKey`/`Contents` | `Data.TaskId` |
| `GetEnterpriseVocAnalysisTask` | 查询任务状态与统计概览 | `TaskId` | `Status`、`StatisticsOverview`、`Usage` |
| `GetCategoriesByTaskId` | 获取结果分类树 | `TaskId` | `Category`、`Children`、`Count` |
| `ListAnalysisTagDetailByTaskId` | 分页获取标签明细 | `TaskId`、`Categories`、分页参数 | `Data[]`、`NextToken`、`TotalCount` |
| `ExportAnalysisTagDetailByTaskId` | 导出明细为 Excel | `TaskId`、`Categories` | `Data`（临时下载 URL） |

所有接口均需 `WorkspaceId`（百炼业务空间 ID），且 RAM 授权资源类型均为「全部资源」，不支持资源级授权，Action 形如 `aimiaobi:SubmitEnterpriseVocAnalysisTask`。

## 支持的模型与任务类型

- **模型**：`SubmitEnterpriseVocAnalysisTask` 的 `ModelId` 为必填，文档示例值为 `qwen-max`。原文未给出可选模型白名单，实际可用模型需以控制台/业务空间开通情况为准。
- **素材类型 `MaterialType`**：`shortContent`（长短评论或工单）、`dialogue`（对话）。
- **标签任务类型 `TagTaskType`**：
  - `singleTagValue`：单标签分类
  - `multiTagValues`：多标签分类
  - `summaryAndOverview`：总结概括
  - `filter`：筛选（仅在提交接口中出现）
- **调用来源 `TaskType`**：`lightAppSass`（SaaS 页面调用）、`sdkBatchTask`（SDK 批量任务）。`ValidateUploadTemplate` 与 `SubmitEnterpriseVocAnalysisTask` 均支持该字段，建议两处保持一致。

> **注意**：`filter` 只在 [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) 的枚举中列出，而 `GetEnterpriseVocAnalysisTask` 与 `ListAnalysisTagDetailByTaskId` 的返回字段说明只列了三种类型。筛选类标签的统计结果单独放在 `FilterDimensionStatistics` 中，解析返回值时不要只按三种类型做穷举判断。

## 关键参数

### 标签定义（ContentTags / FilterTags）

两者结构基本一致，用于向模型描述「要挖什么」：

| 字段 | 说明 |
| --- | --- |
| `TagName` | 标签名称，示例采用 `一级标签-二级标签` 的层级写法 |
| `TagDefinePrompt` | 标签定义的 Prompt |
| `TagValueDefinePrompt` | 标签值定义：标签挖掘任务填**逗号分隔的枚举值**（如 `是,否`）；总结概括任务填总结要求 Prompt |
| `TagTaskType` / `TagType` | 任务类型枚举，见上文 |

> **注意**：`ContentTags[]` 中字段名为 `TagTaskType`，而 `FilterTags[]` 中同义字段名为 `TagType`。这是接口层面的命名不一致，构造请求体时不能复用同一个序列化模型。

### 素材输入的两种方式

1. **文件方式**：`FileKey`，形如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName`；正面样本用 `PositiveSampleFileKey`（如 `oss://.../xxx.xlsx`）。
2. **内联方式**：`Contents[]`，每项含 `Text`（待挖掘素材）与 `ExtraInfo`（额外补充信息，直接透传给大模型）。

正面样本也可用 `PositiveSample` 直接传文本。`FileKey` 与 `Contents` 在文档中均标为非必填，但至少需提供其一，否则任务无输入。

### 模板校验

`ValidateUploadTemplate` 的 `TemplateType` 取值：`Content`（内容素材模板）、`PositiveSample`（正面样本模板）；返回 `TotalCount` / `CommentCount` / `DialogueCount` 可用于提交前的数据量预检。详见 [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md)。

> **注意**：该文档中 `FileKey` 的示例值被写成了 `Content`，与 `TemplateType` 示例重复，属文档笔误；`FileKey` 应填 OSS 文件路径。

### 任务状态与统计

`GetEnterpriseVocAnalysisTask` 返回：

- `Status`：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED`（注意成功态拼写为 `SUCCESSED`，非 `SUCCESS`）。
- `ErrorMessage`：失败原因。
- `StatisticsOverview.Count`：总分析条数；`TagDimensionStatistics` 与 `FilterDimensionStatistics` 分别给出内容标签、筛选标签的 `TagName` / `TagTaskType` / `ValueCount`。
- `Usage.InputTokens` / `Usage.OutputTokens`：token 消耗，可用于成本核算。

字段定义见 [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md)。

### 明细与分页

`ListAnalysisTagDetailByTaskId` 的每条明细包含 `Id`、`TaskId`、`TagTaskType`、`Content`，以及 `ContentTags[]`（`TagName`、`SummaryOverview`、`Tags[]`）。可用 `Categories`（字符串数组）按分类过滤，分类取值来自 `GetCategoriesByTaskId`。

> **注意**：该接口同时暴露了两套分页参数——游标式 `NextToken` + `MaxResults`，以及页码式 `Current` + `Size`，原文未说明二者优先级与混用行为。建议只选一种（推荐 `NextToken` + `MaxResults`，配合返回的 `NextToken`、`TotalCount` 翻页），并在联调时验证实际生效的分页方式。参见 [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md)。

## 使用方式

典型集成流程：

1. 上传素材文件到 OSS，拿到 `FileKey`；调用 `ValidateUploadTemplate`（`TemplateType=Content`）确认模板合法、数据量符合预期。
2. 调用 `SubmitEnterpriseVocAnalysisTask`，传入 `WorkspaceId`、`ModelId`、`MaterialType`、`ContentTags`（必要时 `FilterTags`、正面样本），保存返回的 `Data.TaskId`。
3. 轮询 `GetEnterpriseVocAnalysisTask`，直到 `Status` 为 `SUCCESSED`；`FAILED` 时读取 `ErrorMessage`，`CANCELED` 需重新提交。
4. 用 `GetCategoriesByTaskId` 拉取分类树（`Category` + `Children` + `Count`）构建筛选面板。
5. 用 `ListAnalysisTagDetailByTaskId` 分页展示明细；需要落盘分析时调用 `ExportAnalysisTagDetailByTaskId` 获取 Excel 下载链接。

调试与鉴权：

- 所有接口可在 OpenAPI Explorer 中直接运行（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ActionName>`），免去手工签名，并自动生成 SDK 示例代码。
- RAM 用户/角色需授予对应 `aimiaobi:<ActionName>` 权限；由于资源类型为「全部资源」，策略中 `Resource` 只能写 `*`。
- `SubmitEnterpriseVocAnalysisTask` 另有可选 `ApiKey`（百炼 API-KEY，形如 `sk-xxx`），用于集成接入场景。
- 错误码统一查阅错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制和注意事项

- **导出链接有效期 1 小时**：`ExportAnalysisTagDetailByTaskId` 返回的 `Data` 是临时可访问 URL，过期需重新调用导出，不要持久化该链接。
- **异步语义**：提交接口只返回 `TaskId`，不返回分析结果；必须轮询状态接口，避免提交后立即查明细导致空数据。
- **`TaskId` 语义冲突**：查询类接口（Get/List/Export/GetCategories）中 `TaskId` 标为必填，但描述沿用了「默认无需填写，系统将自动生成，相同 TaskId 表示同一组对话」的提交侧说明。实际调用时这些接口必须传入 Submit 返回的 `TaskId`。
- **`Code` 示例值不可作为判断依据**：所有文档的正常返回示例中 `Code` 均为 `NoData`，同时 `Success=true`、`Message=success`。判断成功请以 `Success` / `HttpStatusCode` 为准，不要硬编码 `Code`。
- **分类 `Count` 层级歧义**：`GetCategoriesByTaskId` 的参数表把 `Count`（该分类下 VOC 数量）列在 `Children` 子对象下，但 JSON 示例中 `Count` 出现在父分类层级。解析时建议对两层都做兼容读取。
- **返回结构描述笔误**：`SubmitEnterpriseVocAnalysisTask` 的 `Data` 描述写作「模板校验结果」，实际内容为 `{ "TaskId": "..." }`，属文档复制残留。
- **访问级别标注**：包括提交任务在内的所有接口，授权表中访问级别均标为 `get`，与「写入类操作」的直觉不符；以实际 Action 名称配置策略即可，不要依赖访问级别做权限分级设计。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)


