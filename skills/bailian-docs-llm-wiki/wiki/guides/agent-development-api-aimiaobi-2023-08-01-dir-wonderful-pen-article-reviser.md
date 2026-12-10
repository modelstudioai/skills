# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

本页汇总百炼「全妙」解决方案中 **妙笔-文章审校** 相关的 AiMiaoBi 2023-08-01 版本 OpenAPI，包括提交审校任务、查询审校结果、获取审校维度列表和导出审校报告四个接口。审校能力覆盖内容准确性、格式规范、政治性、安全合规、法律、事实性、图片、自定义词库/规则库以及英文审校等维度，采用「提交任务 → 轮询结果 → 导出报告」的异步调用模式。

## 接口清单

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) | 提交智能审核，返回 `TaskId` | `aimiaobi:SubmitSmartAudit` / create |
| [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) | 按 `TaskId` 查询任务状态与错误明细 | `aimiaobi:GetSmartAuditResult` / get |
| [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) | 分页获取主/子审校维度编码，用于构造 `SubCodes` | `aimiaobi:ListAuditContentErrorTypes` / list |
| [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) | 导出 .docx 报告的临时下载 URL | `aimiaobi:ExportAuditContentResult` / create |

四个接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字和关联操作。目录索引见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)。

## 支持的审校维度与子编码

`SubCodes` 传入的是**子审核编码**。以下为 SubmitSmartAudit 文档给出的取值列表（可通过 ListAuditContentErrorTypes 动态获取，以接口返回为准）。

| 审校大类 | 子编码（code） |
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

主维度编码（`MajorCode` / `MajorClassCode`）在文档示例中仅出现 `ContentAccuracy`（内容准确性），其余大类编码请通过 ListAuditContentErrorTypes 获取，不要硬编码推断。

## 关键参数

### SubmitSmartAudit（提交）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 业务空间 ID |
| `Text` | string | 待审核文本内容 |
| `SubCodes` | array\<string\> | 子审核编码列表，如 `["PunctuationError"]`；不传则按默认维度审校 |
| `ImageUrlList` | array\<object\> | 图片审核参数，元素含 `Url`（链接或 base64）、`Id`（图片唯一标识） |
| `imageUrls` | array\<object\> | 同上，**已弃用**，元素字段为小写 `url` / `id` |
| `NoteId` | string | 规则库审校使用的规则库 ID，默认 `Default` |
| `TermsName` | string | 词库审校使用的词库名称，默认 `Default` |

返回：`Data.TaskId`，用于后续查询与导出。

> **注意**：`imageUrls`（小写字段）已标记弃用，新接入请统一使用 `ImageUrlList`（`Url` / `Id`）。两者语义相同但字段大小写不同，混用会导致图片参数不生效。

### GetSmartAuditResult（查询）

请求：`WorkspaceId`、`TaskId`。

返回 `Data` 主要字段：

- `Status`：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。
- `ErrorMessage`：当最终状态不是 `SUCCESSED` 时读取此字段判断失败原因（如「审核被取消」）。
- `ErrorItemDetails[]`：错误明细，单项字段如下。

| 字段 | 说明 |
| --- | --- |
| `CheckId` | 审核项唯一标识 |
| `MajorCode` / `MajorCodeDesc` | 主错误码 / 描述，如 `ContentAccuracy` / 内容准确性 |
| `SubClassCode` / `SubClassDesc` | 子错误码 / 描述，如 `PunctuationError` / 标点符号错误 |
| `ErrorWord` / `RightWord` | 错误词 / 推荐修改词 |
| `Context` | 命中的原文片段 |
| `Offset` / `ContextOffset` | 错误词在**全文** / 在 `Context` 中的偏移索引 |
| `Reason` | 错误说明 |
| `ErrorLevel` | 1-严重、2-警告、3-提示、4-建议 |
| `Url` | 图片审核场景下命中图片的公网可访问地址 |

> **注意**：成功状态的字面量是 `SUCCESSED`（非标准拼写 `SUCCESS`/`SUCCEEDED`），做状态判断时请按原文枚举值匹配。

### ListAuditContentErrorTypes（维度列表）

请求：`WorkspaceId`、`MaxResults`（最大记录数，示例 100）、`NextToken`（分页游标）。
返回：`Data[]`，每项含 `MajorClassCode`、`MajorClassName` 与 `SubClasses[]`（`ClassCode`、`ClassName`）；分页字段为 `NextToken`、`TotalCount`、`MaxResults`。`NextToken` 为空即表示取完。

> **注意**：文档中 `MajorClassName` 的字段描述写作「子审核维度名称」，但示例值为「内容准确性」，实际应为**主审核维度名称**，属文档描述笔误。

### ExportAuditContentResult（导出）

请求：`WorkspaceId`、`TaskId`。返回 `Data` 为字符串，即 .docx 报告的公网可访问 URL，**有效期 1 小时**。

## 使用方式

典型异步调用流程：

1. （可选）调用 ListAuditContentErrorTypes 拉取审校维度，缓存 `ClassCode` 列表，按业务需要选择子集。
2. 调用 SubmitSmartAudit，传入 `WorkspaceId` + `Text`（图片审核额外传 `ImageUrlList`），拿到 `Data.TaskId`。
3. 轮询 GetSmartAuditResult：`PENDING`/`RUNNING` 继续等待；`SUCCESSED` 读取 `ErrorItemDetails`；其他终态读取 `ErrorMessage` 做失败处理。
4. 需要人工复核或归档时调用 ExportAuditContentResult，及时下载 .docx（URL 1 小时过期）。

```json
// SubmitSmartAudit 返回
{
  "RequestId": "xxxxx",
  "Success": true,
  "Data": { "TaskId": "xxxx" }
}
```

```json
// GetSmartAuditResult 返回（节选）
{
  "Success": true,
  "Data": {
    "Status": "SUCCESSED",
    "ErrorItemDetails": [
      {
        "Context": "原文片段",
        "MajorCode": "ContentAccuracy",
        "MajorCodeDesc": "内容准确性",
        "SubClassCode": "PunctuationError",
        "SubClassDesc": "标点符号错误",
        "ErrorWord": "”xxx“",
        "RightWord": "“xxx”",
        "Reason": "中文双引号应成对正确使用，先左双引号，后右双引号",
        "Offset": 0,
        "ContextOffset": 0,
        "ErrorLevel": 2
      }
    ]
  }
}
```

调试建议：在 OpenAPI Explorer 中直接运行接口（免签名），成功后可自动生成 SDK 示例代码。错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 限制和注意事项

- **必填标注不可照搬**：文档中所有请求参数的「必填」列均为「否」，但从语义看 `Text`（提交）、`TaskId`（查询/导出）实际是业务必需参数，缺失会导致调用无意义或报错。
- **示例响应不代表成功语义**：多个接口示例中同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`，这是文档占位值。

> **注意**：判断调用结果请以 `Success` + `HttpStatusCode` + `Code` 综合判断，不要以示例中的字段组合为准；任务级失败还需检查 `Data.Status` 与 `Data.ErrorMessage`。

- **导出链接时效**：ExportAuditContentResult 返回的 URL 1 小时后失效，需立即下载或转存，不要作为长期地址入库。
- **图片入参形式**：`Url` 可为 HTTP 链接或 base64；`Id` 用于把审核结果与输入图片对应，建议自行保证唯一。
- **词库/规则库依赖**：`TermsName`、`NoteId` 默认值为 `Default`，使用自定义词库或规则库前需先在控制台完成配置，否则对应维度（`WordLibrary` / `WrongQuestionBook`）不会产生有效命中。
- **偏移量语义区分**：`Offset` 基于提交的全文，`ContextOffset` 基于返回的 `Context` 片段；做高亮替换时不要混用，且需考虑替换后文本长度变化导致的偏移漂移（建议从后往前替换）。
- **iframe 集成**：全妙产品支持 iframe 嵌入，若走前端嵌入而非纯 API 集成，参考「客户对接_全妙公有云 iframe 定制方案」文档。
- **权限**：四个接口均不支持资源级授权，RAM 策略中 `Resource` 需写 `*`。

## 来源文档

- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)


