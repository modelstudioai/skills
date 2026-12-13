# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔-文章审校是 AiMiaoBi（2023-08-01 版本）OpenAPI 下的一个接口分组，提供文本与图片的智能审校能力，覆盖内容准确性、政治性、安全合规、英文审校等 12 个审校大类。整体采用「提交任务 → 轮询结果 → 导出报告」的异步调用模式，另有一个维度查询接口用于获取可用的审校子编码。本文汇总该分组下 4 个接口的参数、编码取值与调用注意事项。

## 接口总览

| 接口 | 作用 | RAM Action（访问级别） |
| --- | --- | --- |
| SubmitSmartAudit | 提交智能审校任务，返回 `TaskId` | `aimiaobi:SubmitSmartAudit`（create） |
| GetSmartAuditResult | 按 `TaskId` 查询任务状态与错误明细 | `aimiaobi:GetSmartAuditResult`（get） |
| ListAuditContentErrorTypes | 获取审校维度（大类 + 子类）列表 | `aimiaobi:ListAuditContentErrorTypes`（list） |
| ExportAuditContentResult | 导出 Word 格式审校报告 | `aimiaobi:ExportAuditContentResult`（create） |

接口清单见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)。四个接口均不支持资源级授权，资源类型为「全部资源（`*`）」，无条件关键字与关联操作。所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 支持的审校维度与子编码

`SubCodes` 传入的是**子审核编码**（如 `PunctuationError`），返回结果中 `MajorCode` 为大类编码（如 `ContentAccuracy`），`SubClassCode` 为子类编码。完整取值如下（摘自 [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md)）：

| 审校大类 | 子编码 |
| --- | --- |
| 内容准确性 | `PhoneticSimilarError`（音/形相似）、`PunctuationError`（标点）、`ParticleUsageError`（的地得）、`WordError`（用词/语法）、`PersonNameError`（人名）、`LocationError`（地名）、`ReferenceError`（引用）、`NounItemError`（专有名称/术语） |
| 格式规范问题 | `CapitalizationError`、`NumberError`、`UnitError`、`TraditionalChineseError` |
| 内容结构问题 | `WordRedundancy`（冗余）、`DuplicateError`（片段重复）、`LogicContradiction`（逻辑矛盾）、`PlaceholderNotFilled`（占位符未填充） |
| 政治性问题 | `SensitiveContentRisk`、`NameOrderError`、`ConventionalExpressionError`、`DepartmentNameError`、`ImportantSpeechError`、`FallenOfficialError`、`LeaderTitleMatchError`、`TitleError` |
| 安全合规问题 | `ViolenceTerrorismError`、`PornographyError`、`ProhibitedContentError`、`InsultError`、`DisgracedArtistError`、`PersonalPrivacyError`、`ReportingStandardError` |
| 法律错误 | `LegalReferenceError`、`LegalProvisionsError` |
| 其他专业知识错误 | `AdvertisingProhibitedWordsError`（广告法）、`FinancialInformationError`、`TechnicalTermError` |
| 事实性检查 | `CorrectFact`（正确项）、`WrongFactError`（错误项） |
| 图片审核 | `ImageAudit` |
| 自定义词库 | `WordLibrary` |
| 规则库审核 | `WrongQuestionBook` |
| 英文审校 | `TerminologyNormalisation`、`VerbTenseAccuracy`、`PunctuationAndQuotationMarks`、`SpellingAndLanguageVariety`、`SentenceStructureAndClarity`、`NumericAndPercentageStyle`、`Others` |

运行时可通过 [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) 动态获取，避免硬编码：

- 请求：`WorkspaceId`、`MaxResults`（如 100）、`NextToken`（分页游标）。
- 返回：`Data[]`，每项含 `MajorClassCode` / `MajorClassName` 与 `SubClasses[]`（`ClassCode` / `ClassName`）；分页字段为 `NextToken`、`TotalCount`、`MaxResults`。`NextToken` 非空时继续翻页。

## 关键参数

### SubmitSmartAudit 请求

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 业务空间 ID |
| `Text` | string | 待审校文本 |
| `SubCodes` | array\<string\> | 子审核编码列表，决定启用哪些审校维度 |
| `ImageUrlList` | array\<object\> | 图片审核参数，元素含 `Url`（链接或 base64）、`Id`（图片唯一标识） |
| `imageUrls` | array\<object\> | 同上，**已弃用**，元素字段为小写 `url` / `id` |
| `NoteId` | string | 规则库审校使用的规则库 ID，默认 `Default` |
| `TermsName` | string | 词库审校使用的词库名称，默认 `Default` |

返回 `Data.TaskId`，用于后续查询与导出。

> **注意**：`imageUrls`（小写开头）已标记弃用，新接入请统一使用 `ImageUrlList`（`Url` / `Id` 首字母大写）。两者字段大小写不同，混用会导致图片参数不生效。

### GetSmartAuditResult 返回

请求参数为 `WorkspaceId` + `TaskId`。核心返回字段：

- `Data.Status`：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。
- `Data.ErrorMessage`：终态非 `SUCCESSED` 时读取此字段判断失败原因（如「审核被取消」）。
- `Data.ErrorItemDetails[]`：错误明细
  - `Context` / `ContextOffset`：原文片段及错误词在片段中的偏移；
  - `Offset`：错误词在全文中的偏移索引；
  - `ErrorWord` / `RightWord`：错误词与推荐修改词；
  - `MajorCode` / `MajorCodeDesc` / `SubClassCode` / `SubClassDesc`：大类与子类编码及描述；
  - `Reason`：错误说明；
  - `ErrorLevel`：1-严重、2-警告、3-提示、4-建议；
  - `CheckId`：审核项唯一标识；
  - `Url`：图片审核场景下命中审核的图片公网地址。

字段定义详见 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

> **注意**：成功状态的字面量是 `SUCCESSED`（非标准拼写 `SUCCESS`/`SUCCEEDED`），判断分支时请按原文拼写匹配，勿自行"纠正"。

### ExportAuditContentResult 返回

请求参数为 `WorkspaceId` + `TaskId`；`Data` 为字符串，即 `.docx` 报告的可公开访问 URL。

> **注意**：报告 URL **1 小时后失效**，需在获取后立即下载或转存，不要把该 URL 作为长期链接落库或下发给终端用户。参见 [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md)。

## 使用方式

典型集成流程：

1. **（可选）拉取维度**：调用 `ListAuditContentErrorTypes` 获取当前可用的 `ClassCode`，供前端展示勾选项。
2. **提交任务**：调用 `SubmitSmartAudit`，传入 `WorkspaceId`、`Text`（或 `ImageUrlList`）与 `SubCodes`；使用词库/规则库时指定 `TermsName` / `NoteId`。记录返回的 `TaskId`。
3. **轮询结果**：以 `TaskId` 调用 `GetSmartAuditResult`，直到 `Status` 进入终态。`PENDING` / `RUNNING` 继续轮询（建议退避重试），`SUCCESSED` 读取 `ErrorItemDetails`，其余终态读取 `ErrorMessage`。
4. **（可选）导出报告**：调用 `ExportAuditContentResult` 获取 `.docx` 下载链接并在 1 小时内下载。

渲染修改建议时，用 `Offset` 定位全文位置、用 `ContextOffset` + `Context` 做片段高亮，`RightWord` 作为替换候选，`ErrorLevel` 用于区分强制修改与提示项。

响应外层统一包含 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`，业务数据在 `Data` 中。判断调用是否成功应以 `Success` / `HttpStatusCode` 为准。

> **注意**：文档中「正常返回示例」同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`，这是示例值拼装造成的不一致，不代表真实成功响应；请勿据此示例编写判断逻辑。

## 限制和注意事项

- **必填标记**：4 个接口的请求参数在文档中均标为「否」，但实际调用中 `WorkspaceId` 与 `TaskId`（查询/导出）、`Text` 或 `ImageUrlList`（提交）是业务上必需的，缺失会返回错误。
- **异步语义**：`SubmitSmartAudit` 只返回 `TaskId`，不返回审校结论；不要在提交后立刻同步取结果。
- **图片入参**：`Url` 既可以是公网链接也可以是 base64；结果中的 `Url` 是命中审核图片的公网地址，注意访问权限与有效期管理。
- **词库/规则库**：`TermsName`、`NoteId` 默认值均为 `Default`；只有启用 `WordLibrary` / `WrongQuestionBook` 子编码时相关配置才有意义。
- **iframe 集成**：全妙产品支持 iframe 嵌入，若只需页面级集成而非 API 对接，参考「客户对接_全妙公有云 iframe 定制方案」文档，无需自行实现上述轮询逻辑。
- **错误码**：统一查阅 AiMiaoBi 2023-08-01 的错误中心；`SubmitSmartAudit` 的接口变更以官方变更历史为准。

> **注意**：`ListAuditContentErrorTypes` 返回字段表中 `MajorClassName` 的描述被写为「子审核维度名称」，但示例值与语义均为大类名称（如「内容准确性」），属文档描述笔误，按大类名称使用即可。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)


