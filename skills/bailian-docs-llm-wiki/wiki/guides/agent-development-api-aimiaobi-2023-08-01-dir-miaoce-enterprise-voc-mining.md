# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策-企业VOC挖掘是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组 OpenAPI，用于对企业客户之声（评论、工单、对话等素材）做异步标签挖掘与统计分析。整组接口共 6 个，覆盖「模板校验 → 提交任务 → 轮询状态 → 查询分类/明细 → 导出结果」的完整链路，详见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)。

## 接口总览

| 接口 | 用途 | RAM Action |
| --- | --- | --- |
| ValidateUploadTemplate | 校验 VOC 上传模板，返回条数统计 | `aimiaobi:ValidateUploadTemplate` |
| SubmitEnterpriseVocAnalysisTask | 提交异步 VOC 分析任务，返回 TaskId | `aimiaobi:SubmitEnterpriseVocAnalysisTask` |
| GetEnterpriseVocAnalysisTask | 查询任务状态、统计概览与 token 消耗 | `aimiaobi:GetEnterpriseVocAnalysisTask` |
| GetCategoriesByTaskId | 获取挖掘结果的分类树及各类 VOC 数量 | `aimiaobi:GetCategoriesByTaskId` |
| ListAnalysisTagDetailByTaskId | 分页获取标签分析明细 | `aimiaobi:ListAnalysisTagDetailByTaskId` |
| ExportAnalysisTagDetailByTaskId | 导出明细为 Excel，返回临时下载 URL | `aimiaobi:ExportAnalysisTagDetailByTaskId` |

所有接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 支持的模型与任务类型

### 模型

`SubmitEnterpriseVocAnalysisTask` 通过必填参数 `ModelId` 指定推理模型，文档示例值为 `qwen-max`。原始文档未给出可选模型的完整枚举列表，建议以业务空间实际可用模型为准。

### 素材类型（MaterialType）

| 取值 | 含义 |
| --- | --- |
| `shortContent` | 长短评论或工单 |
| `dialogue` | 对话 |

### 标签任务类型（TagTaskType / TagType）

| 取值 | 含义 | TagValueDefinePrompt 写法 |
| --- | --- | --- |
| `singleTagValue` | 单标签 | 逗号分隔的枚举值，如 `是,否` |
| `multiTagValues` | 多标签 | 逗号分隔的枚举值 |
| `summaryAndOverview` | 总结概括 | 总结概括用的 Prompt 文本 |
| `filter` | 筛选 | 逗号分隔的枚举值 |

> **注意**：`filter` 仅在 [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) 的请求参数中出现；[GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) 与 ListAnalysisTagDetailByTaskId 的返回字段说明只列了前三种。筛选类标签的结果需从 `FilterDimensionStatistics` 中读取，不要按内容标签的枚举去匹配。

### 调用来源（TaskType）

`lightAppSass`（SaaS 页调用）、`sdkBatchTask`（SDK 批量调用任务）。该参数在 ValidateUploadTemplate 与 SubmitEnterpriseVocAnalysisTask 中均可传，非必填。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，所有接口都需要。
- `TaskId`（string）：任务唯一 ID。提交任务时由系统生成并在响应 `Data.TaskId` 中返回；查询类接口必填。

> **注意**：多个查询接口对 `TaskId` 标注为「必填」，但描述文字沿用了「TaskId 默认无需填写，系统将自动生成。当后续任务填写的 TaskId 相同时，表示这些任务属于同一组对话」。这段说明属于提交场景的语义，查询时应始终传入提交接口返回的 TaskId。

### 提交任务（SubmitEnterpriseVocAnalysisTask）

必填：`WorkspaceId`、`ModelId`、`ContentTags`。

素材输入有两种方式：

1. **文件方式**：传 `FileKey`，格式形如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName`，配合 `MaterialType` 说明素材形态。
2. **内联方式**：传 `Contents` 数组，每项含 `Text`（待挖掘素材）与 `ExtraInfo`（额外补充信息，直接透传给大模型）。

标签定义：

- `ContentTags[]`：内容标签，字段为 `TagName`、`TagDefinePrompt`（标签定义）、`TagValueDefinePrompt`（标签值定义）、`TagTaskType`。
- `FilterTags[]`：过滤标签，字段结构相同，但任务类型字段名为 **`TagType`**（不是 `TagTaskType`），构造请求时容易写错。

正面样本：`PositiveSample`（文本）或 `PositiveSampleFileKey`（OSS 文件，如 `oss://default/bucket-name/path/xxx.xlsx`）。

鉴权：可选 `ApiKey`，用于集成接入场景。

### 模板校验（ValidateUploadTemplate）

必填 `WorkspaceId`、`TemplateType`、`FileKey`。`TemplateType` 取 `Content`（内容素材模板）或 `PositiveSample`（正面样本）。返回 `Data.TotalCount` / `CommentCount` / `DialogueCount`，可用于提交前预估数据量。参见 [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md)。

### 明细分页（ListAnalysisTagDetailByTaskId）

支持两套分页参数：游标式 `NextToken` + `MaxResults`，以及页码式 `Current` + `Size`。响应返回 `NextToken`、`MaxResults`、`TotalCount`。可选 `Categories`（字符串数组）按分类筛选。

> **注意**：文档同时暴露游标分页与页码分页参数，但未说明二者优先级与混用行为。建议在一次遍历中固定使用一种方式（推荐 `NextToken` + `MaxResults`），避免重复或漏读记录。

## 使用方式

典型调用顺序：

```text
1. ValidateUploadTemplate        # 校验模板，确认 TotalCount 符合预期
2. SubmitEnterpriseVocAnalysisTask  # 提交，拿到 Data.TaskId
3. GetEnterpriseVocAnalysisTask  # 轮询 Data.Status 直到终态
4. GetCategoriesByTaskId         # 拿到分类树，作为筛选条件
5. ListAnalysisTagDetailByTaskId # 按 Categories 分页拉明细
   或 ExportAnalysisTagDetailByTaskId  # 一次性导出 xlsx
```

任务状态机（`Data.Status`）：`PENDING`（待执行）→ `RUNNING`（执行中）→ `SUCCESSED` / `FAILED` / `CANCELED`。失败时读 `Data.ErrorMessage`。

> **注意**：成功状态的拼写是 `SUCCESSED`（非标准英文 `SUCCEEDED`），硬编码状态判断时请按接口原文匹配。

任务完成后，`GetEnterpriseVocAnalysisTask` 返回：

- `StatisticsOverview.Count`：总分析数据条数。
- `StatisticsOverview.TagDimensionStatistics.TagValueCountStatistic[]`：内容标签维度统计（`TagName` / `TagTaskType` / `ValueCount`）。
- `StatisticsOverview.FilterDimensionStatistics.TagValueCountStatistic[]`：筛选标签维度统计，结构同上。
- `Usage.InputTokens` / `Usage.OutputTokens`：token 消耗，可用于成本核算。

明细项结构（ListAnalysisTagDetailByTaskId 的 `Data[]`）：`Id`、`TaskId`、`TagTaskType`、`Content`，以及 `ContentTags[]`（含 `TagName`、`SummaryOverview`、`Tags[]`）。总结概括类任务读 `SummaryOverview`，单/多标签类任务读 `Tags`。

分类树（GetCategoriesByTaskId 的 `Data[]`）为两级结构：`Category` + `Children[].Category`，`Count` 表示该分类下的 VOC 数量。将 `Category` 值填入明细查询或导出接口的 `Categories` 即可做维度下钻。

## 限制和注意事项

- **导出链接有效期 1 小时**。[ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) 的 `Data` 是临时可访问 URL（xlsx），需在有效期内下载或转存，不要持久化到数据库当作长期地址。
- **异步语义**：提交接口只返回 TaskId，不返回分析结果；必须轮询 `GetEnterpriseVocAnalysisTask`。原始文档未给出轮询间隔、任务超时时长与并发上限，建议采用指数退避并设置客户端超时兜底。
- **`Code` 字段不可单独作为成功判据**。所有接口的正常返回示例中 `Code` 均为 `NoData`，而 `Success` 为 `true`、`Message` 为 `success`。判断成败请以 `Success` 与 `HttpStatusCode` 为准。
- **RAM 访问级别标注不一致**：包括写入型的 `SubmitEnterpriseVocAnalysisTask` 在内，全部 6 个接口的访问级别都标为 `get`，与文档开头声明的 Write/Read/List 取值体系不符。配置最小权限策略时按 Action 名逐个授权，不要依赖访问级别做批量归类。
- **返回字段命名大小写不统一**：数组元素在文档表格中以小写键名（`data`、`contentTags`、`tags`、`children`、`tagValueCountStatistic`）描述，但 JSON 示例中数组元素是匿名对象。以示例 JSON 的实际结构为准编写反序列化逻辑。
- **错误码**：各接口共用 AiMiaoBi 2023-08-01 的错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`），原始文档未列出具体错误码清单。
- **文档未覆盖的内容**：素材文件大小/条数上限、`FileKey` 的上传获取方式、`ModelId` 可选值范围、计费口径均未在这 6 篇文档中说明，接入前需另行确认。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)


