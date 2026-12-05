# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔文章审校（AiMiaoBi `2023-08-01`）提供文本与图片的智能审核能力，覆盖内容准确性、政治性风险、安全合规、法律引用、英文审校等 12 个审校大类。接口采用「提交任务 → 轮询结果 → 导出报告」的异步模式，共 4 个 API：`SubmitSmartAudit`、`GetSmartAuditResult`、`ListAuditContentErrorTypes`、`ExportAuditContentResult`。本页汇总各接口的参数、审校编码取值与调用注意事项，便于快速集成。

## 接口总览

| API | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| SubmitSmartAudit | 提交智能审核任务，返回 `TaskId` | `aimiaobi:SubmitSmartAudit` / create |
| GetSmartAuditResult | 按 `TaskId` 查询任务状态与错误明细 | `aimiaobi:GetSmartAuditResult` / get |
| ListAuditContentErrorTypes | 获取主/子审校维度列表（分页） | `aimiaobi:ListAuditContentErrorTypes` / list |
| ExportAuditContentResult | 导出 `.docx` 审校报告下载链接 | `aimiaobi:ExportAuditContentResult` / create |

四个接口均不支持资源级授权（资源类型为「全部资源 `*`」），无条件关键字与关联操作。接口清单见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)。

## 支持的审校维度

审校分为「主维度（MajorClassCode）」与「子维度（ClassCode / SubCodes）」两层。提交任务时通过 `SubCodes` 指定需要执行的子维度；不传则按平台默认策略执行。完整取值以 [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) 中的编码表为准，也可运行时调用 `ListAuditContentErrorTypes` 动态获取。

| 审校大类 | 子维度 code |
| --- | --- |
| 内容准确性 | `PhoneticSimilarError`（音/形相似）、`PunctuationError`（标点）、`ParticleUsageError`（的地得）、`WordError`（用词/语法）、`PersonNameError`、`LocationError`、`ReferenceError`、`NounItemError` |
| 格式规范问题 | `CapitalizationError`、`NumberError`、`UnitError`、`TraditionalChineseError` |
| 内容结构问题 | `WordRedundancy`、`DuplicateError`、`LogicContradiction`、`PlaceholderNotFilled` |
| 政治性问题 | `SensitiveContentRisk`、`NameOrderError`、`ConventionalExpressionError`、`DepartmentNameError`、`ImportantSpeechError`、`FallenOfficialError`、`LeaderTitleMatchError`、`TitleError` |
| 安全合规问题 | `ViolenceTerrorismError`、`PornographyError`、`ProhibitedContentError`、`InsultError`、`DisgracedArtistError`、`PersonalPrivacyError`、`ReportingStandardError` |
| 法律错误 | `LegalReferenceError`、`LegalProvisionsError` |
| 其他专业知识错误 | `AdvertisingProhibitedWordsError`、`FinancialInformationError`、`TechnicalTermError` |
| 事实性检查 | `CorrectFact`（正确项）、`WrongFactError`（错误项） |
| 图片审核 | `ImageAudit` |
| 自定义词库 | `WordLibrary` |
| 规则库审核 | `WrongQuestionBook` |
| 英文审校 | `TerminologyNormalisation`、`VerbTenseAccuracy`、`PunctuationAndQuotationMarks`、`SpellingAndLanguageVariety`、`SentenceStructureAndClarity`、`NumericAndPercentageStyle`、`Others` |

> **注意**：`ListAuditContentErrorTypes` 返回示例中主维度 code 为 `ContentAccuracy`，而 `SubmitSmartAudit` 文档只给出子维度编码表，未列出主维度 code 映射。若需按大类批量开启，建议先调用 `ListAuditContentErrorTypes` 拉取实际 `MajorClassCode` 与 `SubClasses`，不要硬编码。

## 关键参数

### SubmitSmartAudit（提交）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 业务空间 ID |
| `Text` | string | 待审核文本内容 |
| `SubCodes` | array\<string\> | 子审核编码列表，如 `["PunctuationError"]` |
| `ImageUrlList` | array\<object\> | 图片审核参数，元素含 `Url`（链接或 base64）、`Id`（图片唯一标识） |
| `imageUrls` | array\<object\> | 旧版图片参数（`url` / `id`），**已弃用** |
| `NoteId` | string | 规则库审校的规则库 ID，默认 `Default` |
| `TermsName` | string | 词库审校的词库名称，默认 `Default` |

返回 `Data.TaskId`，用于后续查询与导出。

> **注意**：`imageUrls`（小写字段 `url`/`id`）已标记弃用，新接入请统一使用 `ImageUrlList`（大写字段 `Url`/`Id`）。两者字段大小写不同，混用会导致图片未被审核。

### GetSmartAuditResult（查询）

请求参数：`WorkspaceId`、`TaskId`。返回 `Data.Status` 与 `Data.ErrorItemDetails`。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。

错误明细字段：

| 字段 | 说明 |
| --- | --- |
| `Context` / `ContextOffset` | 原文片段及错误词在片段内的偏移 |
| `Offset` | 错误词在全文中的偏移索引 |
| `ErrorWord` / `RightWord` | 错误词与推荐修改词 |
| `MajorCode` / `MajorCodeDesc` | 主错误码与描述 |
| `SubClassCode` / `SubClassDesc` | 子错误码与描述 |
| `Reason` | 错误原因说明 |
| `ErrorLevel` | 1-严重、2-警告、3-提示、4-建议 |
| `CheckId` | 审核项唯一标识 |
| `Url` | 图片审核场景下命中项的公网图片地址 |
| `ErrorMessage` | 终态非 `SUCCESSED` 时的失败原因 |

字段定义详见 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

### ListAuditContentErrorTypes（维度列表）

请求：`WorkspaceId`、`MaxResults`（最大记录数）、`NextToken`（翻页 Token）。
返回：`Data[]`（`MajorClassCode`、`MajorClassName`、`SubClasses[].ClassCode/ClassName`）以及 `NextToken`、`TotalCount`、`MaxResults`。`NextToken` 非空时继续翻页。

### ExportAuditContentResult（导出）

请求：`WorkspaceId`、`TaskId`。返回 `Data` 为 `.docx` 报告的公网可访问 URL，**有效期 1 小时**。参见 [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md)。

## 使用方式

典型调用链：

1. （可选）调用 `ListAuditContentErrorTypes` 获取可用审校维度，确定 `SubCodes`。
2. 调用 `SubmitSmartAudit` 传入 `Text`（或 `ImageUrlList`）与 `SubCodes`，拿到 `TaskId`。
3. 轮询 `GetSmartAuditResult`，直到 `Status` 进入终态（`SUCCESSED` / `FAILED` / `CANCELLED`）。
4. `SUCCESSED` 后读取 `ErrorItemDetails` 渲染批注；如需离线报告，调用 `ExportAuditContentResult` 并在 1 小时内下载。

```text
SubmitSmartAudit(Text, SubCodes) -> TaskId
loop: GetSmartAuditResult(TaskId) -> Status in {SUCCESSED, FAILED, CANCELLED}
ExportAuditContentResult(TaskId) -> docx URL (TTL 1h)
```

调试可直接使用 OpenAPI Explorer（免签名并自动生成 SDK 示例），例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetSmartAuditResult`。全妙产品同时支持 iframe 嵌入方式对接前端审校界面，适合不想自建结果展示层的场景。

## 限制与注意事项

- **异步语义**：`SubmitSmartAudit` 只返回 `TaskId`，不含审核结论；必须轮询查询接口。建议设置退避轮询与超时上限，并对 `SUSPENDED` 状态做单独处理（非终态，但不会自行推进到成功）。
- **成功判定**：外层 `Success`/`HttpStatusCode` 表示 HTTP 调用是否成功，业务结果需再看 `Data.Status`。文档示例中出现 `Success: true` 同时 `Code: DataNotExists`、`HttpStatusCode: 400` 的组合，属示例占位值，不要据此实现判断逻辑。
- **报告链接时效**：导出 URL 1 小时后失效，需及时转存；过期后重新调用导出接口。
- **偏移量使用**：`Offset` 基于提交的原始 `Text` 计算，若在提交前对文本做过裁剪或规范化，回写批注位置会错位。
- **图片入参**：`Url` 可为链接或 base64；base64 体积较大时注意请求体上限与超时配置。
- **权限**：四个 Action 均为全部资源级授权，无法按业务空间做资源级隔离，需在应用层自行校验 `WorkspaceId` 归属。
- **错误码**：统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`；`SubmitSmartAudit` 的参数与编码可能随版本调整，集成前对照其变更历史确认。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)


