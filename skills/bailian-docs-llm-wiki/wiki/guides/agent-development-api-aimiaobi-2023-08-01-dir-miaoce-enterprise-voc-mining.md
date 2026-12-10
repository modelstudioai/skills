# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

本页汇总 AiMiaoBi（2023-08-01 版本）中「妙策-企业 VOC 挖掘」目录下的 6 个 OpenAPI 接口，覆盖模板校验、异步分析任务提交、任务状态与统计查询、标签明细查询与导出。典型链路为：校验上传模板 → 提交异步分析任务拿到 `TaskId` → 轮询任务状态 → 拉取分类/明细或导出 Excel。所有接口均以 `WorkspaceId` 标识百炼业务空间，返回统一的 `PlainResult` 结构。

## 接口清单与职责

| 接口 | 作用 | 关键返回 |
| --- | --- | --- |
| `ValidateUploadTemplate` | 校验 VOC 上传模板（内容素材 / 正面样本） | `TotalCount`、`CommentCount`、`DialogueCount` |
| `SubmitEnterpriseVocAnalysisTask` | 提交 VOC 异步分析任务 | `Data.TaskId` |
| `GetEnterpriseVocAnalysisTask` | 查询任务状态、统计概览与 token 消耗 | `Status`、`StatisticsOverview`、`Usage` |
| `GetCategoriesByTaskId` | 获取该次挖掘结果的分类树 | `Category`、`Children`、`Count` |
| `ListAnalysisTagDetailByTaskId` | 分页获取标签挖掘明细 | `Data[]`、`NextToken`、`TotalCount` |
| `ExportAnalysisTagDetailByTaskId` | 导出明细为 Excel | `Data`：临时下载 URL |

接口目录见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，所有接口都需要。
- `TaskId`（string）：任务唯一 ID，由 `SubmitEnterpriseVocAnalysisTask` 返回；除提交接口外，其余查询/导出接口均必填。
- `TaskType`（string，可选）：`lightAppSass`（SaaS 页调用）、`sdkBatchTask`（SDK 批量调用任务）。

### 提交任务：SubmitEnterpriseVocAnalysisTask

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ModelId` | string | 是 | 模型 ID，示例 `qwen-max` |
| `ContentTags` | array\<object\> | 是 | 内容标签定义列表 |
| `FilterTags` | array\<object\> | 否 | 筛选（过滤）标签定义列表 |
| `MaterialType` | string | 否 | `shortContent`（长短评论/工单）、`dialogue`（对话） |
| `FileKey` | string | 否 | OSS 文件 key，如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName` |
| `Contents` | array\<object\> | 否 | 直接传入素材：`Text`（素材文本）、`ExtraInfo`（补充信息，直接给到大模型） |
| `PositiveSample` / `PositiveSampleFileKey` | string | 否 | 正面样本文本 / 正面样本文件 key |
| `ApiKey` | string | 否 | 集成接入用的百炼 API Key（`sk-...`） |

标签对象字段：

- `TagName`：标签名称，示例采用「一级标签-二级标签」的层级写法。
- `TagDefinePrompt`：标签定义 Prompt。
- `TagValueDefinePrompt`：标签值定义。标签挖掘类任务填**逗号分隔的枚举值**（如 `是,否`）；总结概括类任务填总结概括的 Prompt。
- 任务类型字段：`ContentTags` 中为 `TagTaskType`，`FilterTags` 中为 `TagType`，取值 `singleTagValue`（单标签）、`multiTagValues`（多标签）、`summaryAndOverview`（总结概括）、`filter`（筛选）。

> **注意**：字段名在两个标签数组中不一致（`TagTaskType` vs `TagType`），且查询类接口（[GetEnterpriseVocAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md)、ListAnalysisTagDetailByTaskId）的枚举说明只列出前三种，未包含 `filter`。以提交接口文档的四种取值为准，并严格按所在数组使用对应字段名。

### 模板校验：ValidateUploadTemplate

- `TemplateType`（必填）：`Content`（内容素材模板）、`PositiveSample`（正面样本）。
- `FileKey`（必填）：待校验文件的 OSS key。
- 返回 `TotalCount`（总数）、`CommentCount`（观点数）、`DialogueCount`（对话数），可用于提交前确认数据量与素材形态。

> **注意**：[ValidateUploadTemplate](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) 中 `FileKey` 的示例值写为 `Content`，与参数语义不符，应参照提交接口的 `oss://...` 形式填写。

### 明细查询与导出

- `Categories`（array\<string\>，可选）：按分类名筛选，分类名可先通过 `GetCategoriesByTaskId` 获取。
- 分页参数：`NextToken` + `MaxResults`（游标式）与 `Current` + `Size`（页码式）同时存在。

> **注意**：[ListAnalysisTagDetailByTaskId](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) 同时暴露两套分页参数，文档未说明优先级。建议统一使用返回体中回传的 `NextToken`/`MaxResults` 做游标翻页，直到 `NextToken` 为空；不要混用两套参数。

## 使用方式

推荐调用顺序：

1. **准备素材**：上传 Excel 到 OSS 得到 `FileKey`，或直接在 `Contents` 中传入文本。
2. **校验模板**：调用 `ValidateUploadTemplate`（`TemplateType=Content`；若使用正面样本再校验一次 `PositiveSample`），确认 `TotalCount` 与预期一致。
3. **提交任务**：调用 `SubmitEnterpriseVocAnalysisTask`，指定 `ModelId`、`MaterialType` 与 `ContentTags`（必要时加 `FilterTags`），从返回中取 `Data.TaskId`。
4. **轮询状态**：调用 `GetEnterpriseVocAnalysisTask`，读取 `Data.Status`：
   - `PENDING` 待执行 / `RUNNING` 执行中 → 继续轮询；
   - `SUCCESSED` 成功 → 读取 `StatisticsOverview`（`Count` 总条数、`TagDimensionStatistics` 内容标签统计、`FilterDimensionStatistics` 筛选标签统计，每项含 `TagName`/`TagTaskType`/`ValueCount`）与 `Usage`（`InputTokens`/`OutputTokens`）；
   - `FAILED` / `CANCELED` → 读取 `ErrorMessage`。
5. **消费结果**：
   - `GetCategoriesByTaskId` 获取分类树（`Category` + `Children` + 该分类下 VOC 数量 `Count`）；
   - `ListAnalysisTagDetailByTaskId` 按分类分页拉明细，单条含 `Id`、`TaskId`、`TagTaskType`、`Content` 及 `ContentTags[]`（`TagName`、`SummaryOverview`、`Tags[]`）；
   - `ExportAnalysisTagDetailByTaskId` 获取 Excel 下载链接批量导出。

所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，错误码统一见 AiMiaoBi 2023-08-01 错误中心。

## 限制与注意事项

- **导出链接有效期 1 小时**：`ExportAnalysisTagDetailByTaskId` 返回的 `Data` 是临时可访问 URL，需及时下载或转存，不要作为长期链接分发。
- **异步语义**：提交接口只返回 `TaskId`，不代表分析完成；必须通过状态接口确认 `SUCCESSED` 后再读取明细，否则可能拿到空数据。
- **RAM 授权**：每个接口对应 `aimiaobi:<ApiName>` 权限点，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。
- **返回结构统一**：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success` 为公共字段；业务成功需同时判断 `Success=true`，示例中的 `Code: "NoData"` 仅为占位示例值，不代表成功码。
- **素材类型与标签类型需匹配**：`MaterialType` 决定素材形态（评论/工单 vs 对话），`summaryAndOverview` 类型标签的 `TagValueDefinePrompt` 是自然语言 Prompt 而非枚举值，混用会影响挖掘结果。

> **注意**：查询类接口（Get/List/Export/GetCategories）的 `TaskId` 标注为「必填」，但描述沿用了提交接口的「默认无需填写，系统将自动生成……属于同一组对话」文案，与实际用法矛盾。查询场景请显式传入提交接口返回的 `TaskId`，该「同一组对话」说明不适用于 VOC 挖掘链路。

> **注意**：`SubmitEnterpriseVocAnalysisTask` 的返回 `Data` 在文档中被描述为「模板校验结果」，但实际字段只有 `TaskId`；同时其 RAM 访问级别标为 `get`，与「提交任务」的写语义不符。以实际返回字段为准，授权时按文档给出的 Action 名配置即可。

## 来源文档

- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)


