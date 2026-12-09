# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔文章审校（AiMiaoBi `2023-08-01`）提供一组异步 API，用于对文本和图片进行智能审校，覆盖内容准确性、政治性风险、安全合规、法律引用、英文规范等 12 个大类。典型调用链为：提交任务 → 轮询结果 → 导出报告，另有一个辅助接口用于查询可用的审校维度编码。本文汇总各接口的参数、返回结构与使用约束，便于开发者快速集成。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| SubmitSmartAudit | 提交智能审校任务，返回 TaskId | `aimiaobi:SubmitSmartAudit` / create |
| GetSmartAuditResult | 按 TaskId 查询任务状态与错误明细 | `aimiaobi:GetSmartAuditResult` / get |
| ListAuditContentErrorTypes | 获取主/子审校维度编码列表 | `aimiaobi:ListAuditContentErrorTypes` / list |
| ExportAuditContentResult | 导出 Word 格式审校报告 | `aimiaobi:ExportAuditContentResult` / create |

接口目录见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)。四个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。所有接口可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 支持的审校类型

[SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) 文档给出了完整的审校大类与子编码，通过 `SubCodes` 指定需要执行的检查项：

| 大类 | 子编码示例 |
| --- | --- |
| 内容准确性 | `PhoneticSimilarError`（音/形相似）、`PunctuationError`（标点）、`ParticleUsageError`（的地得）、`WordError`（用词/语法）、`PersonNameError`、`LocationError`、`ReferenceError`、`NounItemError` |
| 格式规范问题 | `CapitalizationError`、`NumberError`、`UnitError`、`TraditionalChineseError` |
| 内容结构问题 | `WordRedundancy`、`DuplicateError`、`LogicContradiction`、`PlaceholderNotFilled` |
| 政治性问题 | `SensitiveContentRisk`、`NameOrderError`、`ConventionalExpressionError`、`DepartmentNameError`、`ImportantSpeechError`、`FallenOfficialError`、`LeaderTitleMatchError`、`TitleError` |
| 安全合规问题 | `ViolenceTerrorismError`、`PornographyError`、`ProhibitedContentError`、`InsultError`、`DisgracedArtistError`、`PersonalPrivacyError`、`ReportingStandardError` |
| 法律错误 | `LegalReferenceError`、`LegalProvisionsError` |
| 其他专业知识错误 | `AdvertisingProhibitedWordsError`、`FinancialInformationError`、`TechnicalTermError` |
| 事实性检查 | `CorrectFact`、`WrongFactError` |
| 图片审核 | `ImageAudit` |
| 自定义词库 | `WordLibrary` |
| 规则库审核 | `WrongQuestionBook` |
| 英文审校 | `TerminologyNormalisation`、`VerbTenseAccuracy`、`PunctuationAndQuotationMarks`、`SpellingAndLanguageVariety`、`SentenceStructureAndClarity`、`NumericAndPercentageStyle`、`Others` |

运行时可通过 [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) 动态拉取当前生效的维度树，避免硬编码。该接口支持分页（`MaxResults` + `NextToken`），返回 `Data[]`，每项包含 `MajorClassCode` / `MajorClassName` 及 `SubClasses[]`（`ClassCode` / `ClassName`），并附带 `TotalCount`。

> **注意**：`ListAuditContentErrorTypes` 返回参数表中 `MajorClassName` 的描述被写为「子审核维度名称」，但示例值为主类名「内容准确性」，应以字段语义（主审核维度名称）为准。此外静态编码表与线上维度可能存在差异，建议以接口实际返回为准。

## 关键参数

### SubmitSmartAudit 请求

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 业务空间 ID，如 `llm-xx` |
| `Text` | string | 待审校的文本内容 |
| `SubCodes` | array\<string\> | 子审校编码列表，取值见上表或 `ListAuditContentErrorTypes` |
| `ImageUrlList` | array\<object\> | 图片审核入参，元素含 `Url`（链接或 base64）与 `Id`（图片唯一标识） |
| `imageUrls` | array\<object\> | 旧版图片入参（`url` / `id`），已弃用 |
| `NoteId` | string | 规则库审校使用的规则库 ID，默认 `Default` |
| `TermsName` | string | 词库审校使用的词库名称，默认 `Default` |

返回体核心为 `Data.TaskId`，后续查询与导出均依赖该 ID。

> **注意**：`imageUrls`（小写字段名）在原文中明确标注「已弃用，请使用 ImageUrlList」。新接入请统一使用 `ImageUrlList`（`Url` / `Id` 首字母大写），不要混用两套字段。

### GetSmartAuditResult 请求与返回

请求仅需 `WorkspaceId` 与 `TaskId`。返回 `Data.Status` 表示任务状态：

`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。

`Data.ErrorItemDetails[]` 为错误明细，主要字段：

| 字段 | 含义 |
| --- | --- |
| `CheckId` | 审核项唯一标识 |
| `MajorCode` / `MajorCodeDesc` | 主错误码与描述，如 `ContentAccuracy` / 内容准确性 |
| `SubClassCode` / `SubClassDesc` | 子错误码与描述，如 `PunctuationError` / 标点符号错误 |
| `ErrorWord` / `RightWord` | 错误词与推荐修改词 |
| `Context` | 命中的原文片段 |
| `Offset` / `ContextOffset` | 错误词在全文 / 在 `Context` 中的偏移索引 |
| `Reason` | 错误说明 |
| `ErrorLevel` | 错误等级：1 严重、2 警告、3 提示、4 建议 |
| `Url` | 图片审核场景下命中项的可公网访问图片地址 |

完整字段定义见 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

### ExportAuditContentResult

请求同样为 `WorkspaceId` + `TaskId`；返回 `Data` 为一个字符串 URL，指向 `.docx` 格式的审校报告。详见 [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md)。

## 使用方式

标准集成流程：

1. （可选）调用 `ListAuditContentErrorTypes` 获取维度树，按业务需要挑选 `SubCodes`；使用规则库/词库时先确认 `NoteId`、`TermsName`。
2. 调用 `SubmitSmartAudit` 传入 `Text`（或 `ImageUrlList`）与 `SubCodes`，保存返回的 `Data.TaskId`。
3. 以固定间隔轮询 `GetSmartAuditResult`，直到 `Status` 进入终态（`SUCCESSED` / `FAILED` / `CANCELLED`）。
4. 成功后遍历 `ErrorItemDetails`，用 `Offset` / `ContextOffset` 在原文中定位并高亮，用 `RightWord` 提供修改建议，按 `ErrorLevel` 分级展示。
5. 需要离线交付时调用 `ExportAuditContentResult`，及时下载返回的 docx 链接。

除 API 外，全妙产品还支持 iframe 嵌入方式对接，适合希望直接复用现成审校 UI 的场景，具体参见 SubmitSmartAudit 文档「接口说明」中引用的《客户对接_全妙公有云 iframe 定制方案》。

## 限制与注意事项

- **异步模型**：提交接口只返回 TaskId，不返回审校结论，必须轮询查询接口；不要在提交后立即导出报告。
- **报告链接时效**：`ExportAuditContentResult` 返回的 docx URL 为公开可访问地址，**1 小时后失效**，需在有效期内下载或转存。
- **失败信息读取**：当 `Status` 最终不为 `SUCCESSED` 时，应读取 `Data.ErrorMessage`（如「审核被取消」）判断原因，而非仅依赖外层 `Code` / `Message`。
- **图片入参**：`Url` 既可为公网链接也可为 base64；`Id` 用于将审核结果回关联到具体图片。
- **权限配置**：RAM 策略中需分别授予 `aimiaobi:SubmitSmartAudit`、`aimiaobi:GetSmartAuditResult`、`aimiaobi:ListAuditContentErrorTypes`、`aimiaobi:ExportAuditContentResult`，四者均为全部资源级别。
- **必填标记**：原文各接口的 `WorkspaceId`、`TaskId`、`Text` 等均标为「否」，但从语义上 `TaskId`（查询/导出）与 `Text` 或 `ImageUrlList`（提交）实际不可缺省。

> **注意**：多个接口的「正常返回示例」中同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`，这是文档示例拼装遗留的不一致，不能作为成功响应的判据。实际集成请以 `Success` 与 `HttpStatusCode` 组合判断，错误码含义参考 AiMiaoBi 错误中心。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)


