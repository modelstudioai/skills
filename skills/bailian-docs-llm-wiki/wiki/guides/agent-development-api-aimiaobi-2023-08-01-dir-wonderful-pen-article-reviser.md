# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔文章审校（AiMiaoBi `2023-08-01`）提供一组异步 API，用于对文本和图片进行智能审校，覆盖内容准确性、政治性、安全合规、法律、事实性等多类错误检测。典型调用流程为：提交审校任务 → 轮询结果 → 可选导出报告。本页汇总四个接口的参数、审校维度编码及使用注意事项，面向集成开发者。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| SubmitSmartAudit | 提交智能审核任务，返回 TaskId | `aimiaobi:SubmitSmartAudit` / create |
| GetSmartAuditResult | 按 TaskId 查询审校结果与错误明细 | `aimiaobi:GetSmartAuditResult` / get |
| ListAuditContentErrorTypes | 获取可用的审校维度（大类/子类）列表 | `aimiaobi:ListAuditContentErrorTypes` / list |
| ExportAuditContentResult | 导出 Word(.docx) 格式审校报告 | `aimiaobi:ExportAuditContentResult` / create |

完整目录见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)。所有接口均支持在 OpenAPI Explorer 中调试并自动生成 SDK 示例；资源类型均为「全部资源」，不支持资源级授权。

## 支持的审校维度

[SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) 文档列出了 12 个审校大类及其子编码（`SubCodes` 取值）。常用大类如下：

| 大类 | 说明 | 子编码示例 |
| --- | --- | --- |
| 内容准确性 | 音形相似、标点、的地得、用词/语法、人名地名、引用、术语 | `PunctuationError`、`WordError`、`PersonNameError` |
| 格式规范问题 | 大小写、数字、计量单位、繁体字 | `CapitalizationError`、`NumberError` |
| 内容结构问题 | 冗余、重复、逻辑矛盾、占位符未填充 | `WordRedundancy`、`LogicContradiction` |
| 政治性问题 | 敏感导向、姓名排序、机构名称、职务表述等 | `SensitiveContentRisk`、`TitleError` |
| 安全合规问题 | 暴恐、色情、违禁、侮辱、隐私、报道规范 | `PornographyError`、`PersonalPrivacyError` |
| 法律错误 | 法律法规引用、条文错误 | `LegalReferenceError` |
| 其他专业知识错误 | 广告法、金融信息、科技名词 | `AdvertisingProhibitedWordsError` |
| 事实性检查 | 正确项 / 错误项 | `CorrectFact`、`WrongFactError` |
| 图片审核 | 图片内容审核 | `ImageAudit` |
| 自定义词库 | 基于词库审校 | `WordLibrary` |
| 规则库审核 | 基于规则库审校 | `WrongQuestionBook` |
| 英文审校 | 术语、时态、标点引号、拼写、句式、数字格式等 | `VerbTenseAccuracy`、`SpellingAndLanguageVariety` |

完整子编码清单以 SubmitSmartAudit 文档为准，也可通过 [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) 动态获取。该接口返回结构为 `Data[].MajorClassCode` + `SubClasses[].ClassCode/ClassName`，支持 `MaxResults` / `NextToken` 分页。

## 关键参数

### SubmitSmartAudit（提交）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 业务空间 ID |
| Text | string | 待审核文本内容 |
| SubCodes | array\<string\> | 子审核编码列表，指定要执行的审校维度 |
| ImageUrlList | array\<object\> | 图片审核参数，元素含 `Url`（链接或 base64）、`Id`（图片唯一标识） |
| NoteId | string | 规则库审校的规则库 ID，默认 `Default` |
| TermsName | string | 词库审校的词库名称，默认 `Default` |

返回 `Data.TaskId`，用于后续查询与导出。

> **注意**：旧参数 `imageUrls`（小写、元素字段 `url`/`id`）已弃用，请改用 `ImageUrlList`（元素字段 `Url`/`Id`）。两者大小写不同，迁移时需注意。

### GetSmartAuditResult（查询）

请求参数为 `WorkspaceId` 与 `TaskId`。返回 `Data.Status` 表示任务状态：

`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。

`Data.ErrorItemDetails[]` 为错误明细，关键字段：

| 字段 | 说明 |
| --- | --- |
| Context / ErrorWord / RightWord | 原文片段 / 错误词 / 推荐修改词 |
| MajorCode / SubClassCode | 主错误码 / 子错误码（对应审校维度） |
| Reason | 错误说明 |
| Offset / ContextOffset | 错误词在全文 / 上下文中的偏移索引 |
| ErrorLevel | 错误等级：1-严重，2-警告，3-提示，4-建议 |
| CheckId | 审核项唯一标识 |
| Url | 图片审核场景下命中图片的公网地址 |

当 `Status` 非 `SUCCESSED` 时，读取 `Data.ErrorMessage` 判断失败原因。详见 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

### ExportAuditContentResult（导出）

请求参数为 `WorkspaceId` 与 `TaskId`，返回 `Data` 为可公开访问的 `.docx` 报告 URL。

> **注意**：导出 URL **1 小时后失效**，需及时下载或转存，不可作为长期链接使用。

## 使用方式

1. （可选）调用 ListAuditContentErrorTypes 获取可用维度，确定 `SubCodes`。
2. 调用 SubmitSmartAudit 提交 `Text`（及图片/词库/规则库参数），取得 `TaskId`。
3. 轮询 GetSmartAuditResult，直到 `Status` 进入终态（`SUCCESSED`/`FAILED`/`CANCELLED` 等）。
4. 成功后读取 `ErrorItemDetails` 展示或处理；如需报告，调用 ExportAuditContentResult 获取下载链接。

全妙产品另支持 iframe 嵌入对接，参见 SubmitSmartAudit 文档中的「客户对接_全妙公有云 iframe 定制方案」链接。

## 限制与注意事项

- **异步模型**：提交与结果分离，必须轮询；不要假设提交即返回结果。
- **参数必填性**：原始文档将 `WorkspaceId`、`TaskId`、`Text` 等均标为「否」（非必填），但实际调用中 `TaskId`（查询/导出）与 `Text` 或图片参数（提交）为业务必需，缺失将无法得到有效结果。

> **注意**：各接口「正常返回示例」中混用了 `Code: DataNotExists`、`HttpStatusCode: 400`、`Message: 错误消息` 等错误态字段，与 `Success: true` 并存，属文档示例瑕疵。判断成败应以 `Success` 与 `HttpStatusCode` 为准，勿照搬示例中的错误码值。

- **图片参数迁移**：统一使用 `ImageUrlList`，避免继续使用已弃用的 `imageUrls`。
- **报告时效**：导出链接 1 小时失效。
- **错误码**：完整错误码见各接口对应的[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)


