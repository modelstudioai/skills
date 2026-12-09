# agent development api aimiaobi 2023 08 01 dir miaoce enterprise voc mining

妙策-企业 VOC 挖掘是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组异步分析接口，用于对企业客户之声（评论、工单、对话等素材）进行标签挖掘、总结概括与筛选。整体流程为：校验上传模板 → 提交异步分析任务 → 轮询任务状态 → 查询分类/明细或导出结果。所有接口均需传入 `WorkspaceId`，并通过 RAM 授权对应的 `aimiaobi:*` Action。

## API 总览

完整接口清单见 [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md)，共 6 个接口：

| 接口 | 作用 | 关键入参 |
| --- | --- | --- |
| ValidateUploadTemplate | 校验 VOC 上传模板 | `TemplateType`、`FileKey` |
| SubmitEnterpriseVocAnalysisTask | 提交异步分析任务 | `ModelId`、`ContentTags` |
| GetEnterpriseVocAnalysisTask | 查询任务状态与统计结果 | `TaskId` |
| GetCategoriesByTaskId | 获取结果分类树 | `TaskId` |
| ListAnalysisTagDetailByTaskId | 分页获取标签明细 | `TaskId`、分页参数 |
| ExportAnalysisTagDetailByTaskId | 导出明细为 Excel | `TaskId`、`Categories` |

所有接口的 RAM 访问级别均为 `get`，资源类型为全部资源（不支持资源级授权），无条件关键字和关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 典型调用流程

### 1. 校验上传模板

调用 [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) 检查 OSS 文件格式是否合法：

- `TemplateType`（必填）：`Content`（内容素材模板）或 `PositiveSample`（正面样本）。
- `FileKey`（必填）：OSS 文件 key。
- `TaskType`（可选）：`lightAppSass`（SaaS 页调用）或 `sdkBatchTask`（SDK 批量调用）。

返回 `TotalCount`（总数）、`CommentCount`（观点数）、`DialogueCount`（对话数量），可用于提交前确认数据量。

### 2. 提交分析任务

调用 [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) 创建异步任务，成功后返回 `Data.TaskId`，后续所有查询均以此 ID 为准。

关键参数：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 百炼业务空间 ID |
| `ModelId` | 是 | 模型 ID，示例值 `qwen-max` |
| `ContentTags` | 是 | 内容标签定义数组，见下文 |
| `FilterTags` | 否 | 过滤标签数组，结构与 `ContentTags` 类似 |
| `MaterialType` | 否 | `shortContent`（长短评论/工单）或 `dialogue`（对话） |
| `FileKey` | 否 | 素材文件 OSS 路径，如 `oss://default/bucket-name/materialDocument/tenant_agent/fileName` |
| `Contents` | 否 | 直接传入素材列表，每项含 `Text`（素材文本）和 `ExtraInfo`（补充给大模型的额外信息） |
| `PositiveSample` / `PositiveSampleFileKey` | 否 | 正面样本文本或文件 |
| `ApiKey` | 否 | 集成接入的 API Key |

素材可通过 `FileKey`（文件方式）或 `Contents`（内联文本方式）提供。

**标签对象结构**（`ContentTags` 元素）：

- `TagName`：标签名称，支持层级写法如 `一级标签-二级标签`。
- `TagDefinePrompt`：标签定义的 Prompt。
- `TagValueDefinePrompt`：标签值定义——标签挖掘任务时为逗号分隔的枚举值（如 `是,否`）；总结概括任务时为概括要求的 Prompt。
- `TagTaskType`：任务类型，取值：
  - `singleTagValue`：单标签
  - `multiTagValues`：多标签
  - `summaryAndOverview`：总结概括
  - `filter`：筛选

> **注意**：`FilterTags` 中同语义的任务类型字段名为 `TagType`（而非 `TagTaskType`），构造请求时勿混用。另外，查询类接口返回的 `TagTaskType` 枚举仅列出三种类型（不含 `filter`），筛选维度的统计在结果中单独放在 `FilterDimensionStatistics` 下。

### 3. 轮询任务状态

调用 [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md)，入参仅需 `WorkspaceId` + `TaskId`。

`Data.Status` 取值：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）。失败时可读取 `ErrorMessage`。

任务成功后返回：

- `StatisticsOverview.Count`：总分析条数。
- `StatisticsOverview.TagDimensionStatistics` / `FilterDimensionStatistics`：内容标签与筛选标签的各标签值数量统计（`TagName`、`TagTaskType`、`ValueCount`）。
- `Usage.InputTokens` / `Usage.OutputTokens`：token 消耗，可用于成本核算。

> **注意**：成功状态的字面值为 `SUCCESSED`（非标准英文拼写 `SUCCEEDED`），做字符串匹配时请以文档实际枚举为准。

### 4. 获取分类与明细

- **分类树**：[GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) 返回两级分类结构：`Category`（分类名）、`Children`（子分类）、`Count`（该分类下 VOC 数量）。分类名可作为后续明细查询/导出的筛选条件。
- **明细分页**：[ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) 支持 `Categories` 分类筛选，每条明细包含原始 `Content` 及 `ContentTags`（`TagName`、`Tags` 标签值列表、`SummaryOverview` 总结概括文本）。

> **注意**：该接口同时暴露了两套分页参数——游标式（`NextToken` + `MaxResults`）与页码式（`Current` + `Size`），文档未说明二者关系与优先级。建议优先使用返回体中回传的 `NextToken`/`MaxResults`/`TotalCount` 做游标翻页，并在实际联调中验证行为。

### 5. 导出结果

调用 [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md)，可选传 `Categories` 按分类筛选。返回的 `Data` 是一个临时下载 URL（`.xlsx`），**有效期 1 小时**，需及时下载，过期后需重新调用导出。

## 通用返回结构与错误处理

所有接口返回统一的 PlainResult 包装：

```json
{
  "Code": "NoData",
  "Data": { },
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

以 `Success` 判断业务成败，`RequestId` 用于排障溯源。更多错误码见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：多个接口的"正常返回示例"中 `Code` 均为 `NoData` 且 `Success: true`，示例值疑似占位符，不代表真实成功状态码。集成时请以 `Success` 布尔值和 `HttpStatusCode` 为准，不要硬编码匹配 `Code`。

## 限制与注意事项

- **异步模型**：提交任务后必须轮询 `GetEnterpriseVocAnalysisTask` 直到 `Status` 为终态，再拉取明细/导出；文档未给出轮询间隔与任务超时上限，建议自行实现退避重试。
- **TaskId 语义**：各查询接口对 `TaskId` 的描述沿用了"默认无需填写，系统自动生成；相同 TaskId 表示同一组对话"的模板文案，但在这些接口中 `TaskId` 均为**必填**，应填入提交任务时返回的 ID。

> **注意**：上述 `TaskId` 描述与实际必填约束存在矛盾，属于文档复用文案，开发者以"必填、来自 Submit 返回值"理解即可。

- **导出链接时效**：导出 URL 仅 1 小时有效，不要在系统中长期存储该链接。
- **权限**：需为 RAM 用户/角色授予对应 `aimiaobi:<接口名>` Action；当前均不支持资源级授权，授权粒度为全部资源。
- **计费参考**：任务结果中的 `Usage.InputTokens` / `OutputTokens` 反映模型消耗，批量任务（`sdkBatchTask`）建议据此监控用量。

## 来源文档

- [ExportAnalysisTagDetailByTaskId - 导出标签挖掘结果](../../raw/_short/api-aimiaobi-2023-08-01-exportanalysistagdetailb-b8456d8de7d22dff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportanalysistagdetailbytaskid)
- [妙策-企业VOC挖掘](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-vo-a7ab49071e679b62.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaoce-enterprise-voc-mining)
- [SubmitEnterpriseVocAnalysisTask - 提交企业VOC分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitenterprisevocanaly-3dc1a2175631556e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitenterprisevocanalysistask)
- [ListAnalysisTagDetailByTaskId - 根据任务ID获取标签分析明细列表](../../raw/_short/api-aimiaobi-2023-08-01-listanalysistagdetailbyt-e0dcf88e65760df1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listanalysistagdetailbytaskid)
- [GetEnterpriseVocAnalysisTask - 获取企业VOC挖掘任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getenterprisevocanalysis-007980209765d6cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getenterprisevocanalysistask)
- [GetCategoriesByTaskId - 根据任务ID获取分类列表](../../raw/_short/api-aimiaobi-2023-08-01-getcategoriesbytaskid-29e8a5a3ec522b51.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcategoriesbytaskid)
- [ValidateUploadTemplate - 校验VOC上传模板](../../raw/_short/api-aimiaobi-2023-08-01-validateuploadtemplate-66737360c2dfa698.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-validateuploadtemplate)


