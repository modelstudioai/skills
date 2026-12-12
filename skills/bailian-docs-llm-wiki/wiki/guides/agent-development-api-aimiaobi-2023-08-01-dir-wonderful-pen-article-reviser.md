# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔「文章审校」是 AiMiaoBi 2023-08-01 版本 OpenAPI 下的一组智能审校接口，用于对文本（及图片）内容做差错检测、合规审核并导出报告。整体采用**异步任务模型**：提交审校任务拿到 `TaskId`，轮询查询结果，最后可选导出 Word 报告。审校维度覆盖内容准确性、格式规范、政治性、安全合规、法律、事实性、图片、自定义词库/规则库以及英文审校等 12 个大类。

## 接口总览

目录页见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)，共 4 个接口：

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitSmartAudit | 提交智能审核任务，返回 `TaskId` | `aimiaobi:SubmitSmartAudit` | create |
| GetSmartAuditResult | 按 `TaskId` 查询任务状态与错误明细 | `aimiaobi:GetSmartAuditResult` | get |
| ListAuditContentErrorTypes | 获取可用的审校维度（大类 + 子类 Code） | `aimiaobi:ListAuditContentErrorTypes` | list |
| ExportAuditContentResult | 导出 `.docx` 审校报告，返回临时 URL | `aimiaobi:ExportAuditContentResult` | create |

四个接口均**不支持资源级授权**（资源类型为「全部资源」`*`），无条件关键字与关联操作。可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ApiName>`）直接调试并生成 SDK 示例。

## 支持的审校维度

`SubCodes` 传入的是**子维度 Code**。下表汇总自 [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) 的编码列表：

| 大类 | 子维度（Code） |
| --- | --- |
| 内容准确性 | 音/形相似差错 `PhoneticSimilarError`；标点符号错误 `PunctuationError`；的地得错误 `ParticleUsageError`；用词不当/语法错误 `WordError`；人名错误 `PersonNameError`；地名错误 `LocationError`；引用错误 `ReferenceError`；专有名称/术语错误 `NounItemError` |
| 格式规范问题 | 大小写不规范 `CapitalizationError`；数字错误 `NumberError`；计量单位不规范 `UnitError`；繁体字 `TraditionalChineseError` |
| 内容结构问题 | 文字冗余 `WordRedundancy`；片段重复 `DuplicateError`；逻辑矛盾 `LogicContradiction`；占位符未填充 `PlaceholderNotFilled` |
| 政治性问题 | 敏感和内容导向风险 `SensitiveContentRisk`；姓名或排序差错 `NameOrderError`；固有表述差错 `ConventionalExpressionError`；机构名称不规范 `DepartmentNameError`；重要讲话引用差错 `ImportantSpeechError`；落马官员 `FallenOfficialError`；姓名职务搭配错误 `LeaderTitleMatchError`；职务表述错误 `TitleError` |
| 安全合规问题 | 暴恐 `ViolenceTerrorismError`；色情 `PornographyError`；违禁 `ProhibitedContentError`；侮辱 `InsultError`；劣迹艺人 `DisgracedArtistError`；个人隐私 `PersonalPrivacyError`；报道规范 `ReportingStandardError` |
| 法律错误 | 法律法规引用 `LegalReferenceError`；法律条文错误 `LegalProvisionsError` |
| 其他专业知识错误 | 违反广告法 `AdvertisingProhibitedWordsError`；金融类信息 `FinancialInformationError`；科技名词 `TechnicalTermError` |
| 事实性检查 | 正确项 `CorrectFact`；错误项 `WrongFactError` |
| 图片审核 | `ImageAudit` |
| 自定义词库 | `WordLibrary` |
| 规则库审核 | `WrongQuestionBook` |
| 英文审校 | 术语标准化 `TerminologyNormalisation`；动词时态准确性 `VerbTenseAccuracy`；标点与引号 `PunctuationAndQuotationMarks`；拼写与语言变体 `SpellingAndLanguageVariety`；句子结构与清晰度 `SentenceStructureAndClarity`；数字与百分比格式 `NumericAndPercentageStyle`；其他规范用语 `Others` |

> **注意**：上表为文档中的静态快照，实际可用维度会随业务空间配置（词库、规则库、开通能力）变化。运行时请以 [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) 的返回为准，避免硬编码 Code 导致提交失败或维度被忽略。

## 关键参数

### SubmitSmartAudit（提交）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 业务空间 ID，如 `llm-xx` |
| `Text` | string | 待审核文本内容 |
| `SubCodes` | array\<string\> | 子审核编码列表，如 `["PunctuationError"]` |
| `ImageUrlList` | array\<object\> | 图片审核入参，元素含 `Url`（链接或 base64）、`Id`（图片唯一标识） |
| `imageUrls` | array\<object\> | 同上，元素为小写 `url` / `id`，**已弃用** |
| `NoteId` | string | 规则库审校使用的规则库 ID，默认 `Default` |
| `TermsName` | string | 词库审校使用的词库名称，默认 `Default` |

返回 `Data.TaskId`，用于后续查询与导出。

> **注意**：`imageUrls`（小写字段）在原文中已明确标注弃用，新接入请统一使用 `ImageUrlList`（`Url` / `Id` 首字母大写）。两者字段大小写不同，混用会导致图片参数解析不到。

### GetSmartAuditResult（查询）

请求：`WorkspaceId`、`TaskId`。响应核心为 `Data.Status` 与 `Data.ErrorItemDetails`：

- `Status`：`PENDING` 待执行、`RUNNING` 执行中、`SUCCESSED` 成功、`SUSPENDED` 暂停、`FAILED` 失败、`CANCELLED` 取消。
- `ErrorMessage`：当最终状态**不是** `SUCCESSED` 时读取该字段判断失败原因（如「审核被取消」）。

`ErrorItemDetails` 单条错误明细字段：

| 字段 | 说明 |
| --- | --- |
| `CheckId` | 审核项唯一标识 |
| `MajorCode` / `MajorCodeDesc` | 主错误码 / 描述，如 `ContentAccuracy` / 内容准确性 |
| `SubClassCode` / `SubClassDesc` | 子错误码 / 描述，如 `PunctuationError` / 标点符号错误 |
| `ErrorWord` / `RightWord` | 错误词 / 推荐修改词 |
| `Context` | 命中的原文片段 |
| `Offset` / `ContextOffset` | 错误词在**全文** / 在 `Context` 中的偏移索引 |
| `Reason` | 错误说明 |
| `ErrorLevel` | 错误等级：1 严重、2 警告、3 提示、4 建议 |
| `Url` | 图片审核场景下命中图片的公网可访问地址 |

字段语义与示例详见 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

### ListAuditContentErrorTypes（维度列表）

分页参数 `MaxResults`（示例 100）、`NextToken`；响应为 `Data[]`，每项含 `MajorClassCode`、`MajorClassName` 与 `SubClasses[]`（`ClassCode` / `ClassName`），外层返回 `NextToken`、`TotalCount`、`MaxResults`。`NextToken` 非空即继续翻页。

> **注意**：原文返回参数表把 `MajorClassName` 的描述写成「子审核维度名称」，但示例值为主维度名「内容准确性」，属文档笔误，按**主维度名称**理解。

### ExportAuditContentResult（导出）

请求 `WorkspaceId`、`TaskId`；`Data` 为字符串，即 `.docx` 报告的公网可访问 URL，**1 小时后失效**。详见 [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md)。

## 使用方式

典型调用链：

1. （可选，建议首次或定期）`ListAuditContentErrorTypes` 拉取当前业务空间可用维度，缓存 Code 列表。
2. `SubmitSmartAudit` 提交 `Text` + `SubCodes`（图片审核额外传 `ImageUrlList`；词库/规则库审校传 `TermsName` / `NoteId`），拿到 `TaskId`。
3. 轮询 `GetSmartAuditResult`，直到 `Status` 进入终态（`SUCCESSED` / `FAILED` / `CANCELLED`）。
4. 成功后消费 `ErrorItemDetails` 做高亮/批注，或调用 `ExportAuditContentResult` 下载报告。

提交请求示意（字段名以 OpenAPI 定义为准）：

```json
{
  "WorkspaceId": "llm-xx",
  "Text": "“你好呀”",
  "SubCodes": ["PunctuationError", "WordError", "SensitiveContentRisk"],
  "ImageUrlList": [{ "Url": "http://www.example.com/xxx.png", "Id": "img-1" }],
  "TermsName": "Default",
  "NoteId": "Default"
}
```

结果消费示意（伪代码）：

```python
task_id = submit_smart_audit(...)["Data"]["TaskId"]
while True:
    data = get_smart_audit_result(WorkspaceId, task_id)["Data"]
    if data["Status"] in ("SUCCESSED", "FAILED", "CANCELLED", "SUSPENDED"):
        break
    sleep(2)
if data["Status"] != "SUCCESSED":
    raise RuntimeError(data.get("ErrorMessage"))
for item in data["ErrorItemDetails"]:
    highlight(item["Offset"], item["ErrorWord"], item["RightWord"], item["ErrorLevel"])
```

若只需前端集成而不做后端编排，全妙产品支持 iframe 嵌入，参见 SubmitSmartAudit 原文「接口说明」中引用的《客户对接_全妙公有云 iframe 定制方案》。

## 限制和注意事项

- **异步与轮询**：提交接口只返回 `TaskId`，不返回审校结论；必须轮询查询接口。建议退避轮询并对 `PENDING`/`RUNNING` 设置超时上限。
- **成功判定**：以 `Success` 与 `Data.Status` 为准，不要依赖 `Code` / `HttpStatusCode` 的示例值。

> **注意**：多篇原文的「正常返回示例」中同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`（SubmitSmartAudit、GetSmartAuditResult），这是文档占位示例的内部矛盾，不代表真实成功响应；`ExportAuditContentResult` 示例则为 `Code: "successful"` / `200`。解析时请以 `Success` 字段 + HTTP 实际状态码判断，错误码语义查阅错误中心。

- **必填标记不可信**：所有接口的请求参数在原文中均标为「否」（非必填），但业务上 `WorkspaceId` 与 `Text`（提交）、`TaskId`（查询/导出）缺失将无法完成任务，接入时按必填处理。
- **报告链接时效**：导出 URL 1 小时失效，需及时下载转存，不要作为长期链接下发给终端用户。
- **图片入参**：`Url` 可为公网链接或 base64；base64 会显著增大请求体，注意网关体积限制。图片审核结果通过明细中的 `Url` 回传命中图片地址。
- **偏移量语义**：`Offset` 是全文索引、`ContextOffset` 是片段内索引，二者不可混用；含多字节字符时按接口返回的索引口径处理，避免自行按字节重算。
- **权限**：RAM 策略需分别授予 4 个 Action；导出接口访问级别为 `create`（不是 read），只读策略会导致导出失败。
- **词库/规则库**：`TermsName`、`NoteId` 默认 `Default`；使用自定义词库/规则库审校（`WordLibrary`、`WrongQuestionBook`）时需传入对应名称/ID，且该资源需在业务空间中已配置。
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`；SubmitSmartAudit 的接口变更以官方变更历史为准。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)


