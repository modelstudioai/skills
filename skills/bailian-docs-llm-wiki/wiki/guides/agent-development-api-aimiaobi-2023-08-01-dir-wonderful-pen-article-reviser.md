# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔-文章审校是 AiMiaoBi（API 版本 `2023-08-01`）下的智能审核能力，面向文本与图片提供内容准确性、政治性、安全合规、法律、事实性等多维度审校。该目录包含 4 个接口：提交审核任务、查询结果、获取审校维度列表、导出报告，典型调用链为「提交 → 轮询 → 导出」。本文汇总各接口的参数、审核编码与使用约束，便于开发者快速集成。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| SubmitSmartAudit | 提交智能审核任务，返回 TaskId | `aimiaobi:SubmitSmartAudit` / create |
| GetSmartAuditResult | 按 TaskId 查询审核状态与错误明细 | `aimiaobi:GetSmartAuditResult` / get |
| ListAuditContentErrorTypes | 获取主/子审校维度及编码 | `aimiaobi:ListAuditContentErrorTypes` / list |
| ExportAuditContentResult | 导出 Word 格式审校报告 | `aimiaobi:ExportAuditContentResult` / create |

四个接口均不支持资源级授权（资源类型为「全部资源 `*`」），无条件关键字与关联操作。接口清单见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)。

所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码，无需手工计算签名。

## 支持的审校维度

共 12 个大类，每个大类下含若干子编码（`SubCodes` 取值）。完整定义见 [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md)。

| 大类 | 子编码（code） |
| --- | --- |
| 内容准确性 | PhoneticSimilarError（音/形相似）、PunctuationError（标点）、ParticleUsageError（的地得）、WordError（用词/语法）、PersonNameError、LocationError、ReferenceError、NounItemError |
| 格式规范问题 | CapitalizationError、NumberError、UnitError、TraditionalChineseError |
| 内容结构问题 | WordRedundancy、DuplicateError、LogicContradiction、PlaceholderNotFilled |
| 政治性问题 | SensitiveContentRisk、NameOrderError、ConventionalExpressionError、DepartmentNameError、ImportantSpeechError、FallenOfficialError、LeaderTitleMatchError、TitleError |
| 安全合规问题 | ViolenceTerrorismError、PornographyError、ProhibitedContentError、InsultError、DisgracedArtistError、PersonalPrivacyError、ReportingStandardError |
| 法律错误 | LegalReferenceError、LegalProvisionsError |
| 其他专业知识错误 | AdvertisingProhibitedWordsError、FinancialInformationError、TechnicalTermError |
| 事实性检查 | CorrectFact（正确项）、WrongFactError（错误项） |
| 图片审核 | ImageAudit |
| 自定义词库 | WordLibrary |
| 规则库审核 | WrongQuestionBook |
| 英文审校 | TerminologyNormalisation、VerbTenseAccuracy、PunctuationAndQuotationMarks、SpellingAndLanguageVariety、SentenceStructureAndClarity、NumericAndPercentageStyle、Others |

> **注意**：SubmitSmartAudit 文档中英文审校的最后一项写作「其他规范用语」，而大类概览表中写作「规范用语」，两处描述不一致，但 code 均为 `Others`。以 code 为准。

运行时可通过 [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) 动态拉取维度树，避免硬编码。该接口支持分页（`MaxResults`、`NextToken`），返回结构为 `Data[].MajorClassCode / MajorClassName / SubClasses[].ClassCode / ClassName`，并附带 `TotalCount`。

## 关键参数

### SubmitSmartAudit（提交）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 业务空间 ID |
| Text | string | 待审核文本 |
| SubCodes | array\<string\> | 需启用的子审核编码；不传时按平台默认策略执行 |
| ImageUrlList | array\<object\> | 图片审核入参，元素含 `Url`（链接或 base64）、`Id`（图片唯一标识） |
| imageUrls | array\<object\> | **已弃用**，字段名为小写 `url` / `id`，请改用 `ImageUrlList` |
| NoteId | string | 规则库审校使用的规则库 ID，默认 `Default` |
| TermsName | string | 词库审校使用的词库名称，默认 `Default` |

返回 `Data.TaskId`，用于后续查询与导出。

> **注意**：`imageUrls` 与 `ImageUrlList` 同时存在于参数表中，前者已标记弃用且内部字段大小写不同（`url`/`id` vs `Url`/`Id`）。新接入一律使用 `ImageUrlList`。

### GetSmartAuditResult（查询）

入参仅 `WorkspaceId` 与 `TaskId`。核心返回字段：

- `Data.Status`：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。
- `Data.ErrorMessage`：当最终状态不为 `SUCCESSED` 时读取此字段判断失败原因。
- `Data.ErrorItemDetails[]`：错误明细，字段含义如下。

| 字段 | 说明 |
| --- | --- |
| Context / ContextOffset | 原文片段，及错误词在该片段中的偏移 |
| ErrorWord / RightWord | 错误词 / 推荐修改词 |
| Offset | 错误词在全文中的偏移索引 |
| MajorCode / MajorCodeDesc | 主错误码及描述（如 `ContentAccuracy` / 内容准确性） |
| SubClassCode / SubClassDesc | 子错误码及描述（如 `PunctuationError` / 标点符号错误） |
| Reason | 错误说明 |
| ErrorLevel | 1-严重、2-警告、3-提示、4-建议 |
| CheckId | 审核项唯一标识 |
| Url | 图片审核场景下命中项的公网图片地址 |

字段定义详见 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

> **注意**：成功状态的字面量为 `SUCCESSED`（非标准拼写 `SUCCEEDED`），字符串比较时请勿写错。

### ExportAuditContentResult（导出）

入参 `WorkspaceId` + `TaskId`；`Data` 直接返回一个 `.docx` 文件的公开可访问 URL。参见 [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md)。

## 使用方式

典型异步流程：

1. （可选）调用 `ListAuditContentErrorTypes` 获取可用维度，确定需要开启的 `SubCodes`。
2. 调用 `SubmitSmartAudit` 传入 `Text` 或 `ImageUrlList`，拿到 `TaskId`。
3. 轮询 `GetSmartAuditResult`，直到 `Status` 进入终态（`SUCCESSED` / `FAILED` / `CANCELLED`）。
4. 成功后消费 `ErrorItemDetails` 做高亮或自动修订；如需人工留档，调用 `ExportAuditContentResult` 下载报告。

```json
// SubmitSmartAudit 返回
{
  "RequestId": "xxxxx",
  "Success": true,
  "HttpStatusCode": 200,
  "Data": { "TaskId": "xxxx" }
}
```

前端集成场景下，全妙产品支持 iframe 嵌入，可参考「客户对接_全妙公有云 iframe 定制方案」文档，无需自行实现审校 UI。

## 限制与注意事项

- **报告链接有效期 1 小时**：`ExportAuditContentResult` 返回的 docx URL 为临时公开地址，需在 1 小时内下载或转存，不要作为长期存储地址下发给终端用户。
- **参数必填性**：文档中所有请求参数的「必填」列均标注为「否」，但实际调用时 `SubmitSmartAudit` 至少需要 `Text` 或 `ImageUrlList` 之一，查询/导出接口必须携带 `TaskId`。
- **响应示例不可作为成功样例**：多篇文档的「正常返回示例」中出现 `"Code": "DataNotExists"`、`"HttpStatusCode": 400` 与 `"Success": true` 并存的情况。

> **注意**：判断调用是否成功应以 `Success` 和 `HttpStatusCode` 为准，示例中的 `Code`/`Message` 仅为字段占位，不代表真实成功响应。

- **错误码**：统一查阅 AiMiaoBi 2023-08-01 错误中心；SubmitSmartAudit 另有变更历史页面，升级前建议核对。
- **自定义能力**：`TermsName`（词库）与 `NoteId`（规则库）默认值均为 `Default`，使用自建词库/规则库时需先在控制台创建并传入对应标识，同时启用 `WordLibrary` / `WrongQuestionBook` 子编码。

## 来源文档

- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)


