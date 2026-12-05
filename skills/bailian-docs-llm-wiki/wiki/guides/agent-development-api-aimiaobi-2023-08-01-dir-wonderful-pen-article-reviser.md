# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔文章审校（AiMiaoBi 2023-08-01）提供一组异步 API，用于对文本和图片进行多维度智能审核，覆盖内容准确性、政治合规、安全审查、英文审校等场景。开发者通过提交审核任务、轮询结果、导出报告三步完成集成，支持自定义词库和规则库扩展。

## API 总览

本模块包含四个接口，详见 [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md)：

| 接口 | 用途 | RAM Action |
|------|------|------------|
| `SubmitSmartAudit` | 提交审核任务，返回 TaskId | `aimiaobi:SubmitSmartAudit` |
| `GetSmartAuditResult` | 根据 TaskId 查询审核结果 | `aimiaobi:GetSmartAuditResult` |
| `ListAuditContentErrorTypes` | 获取可用的审校维度及子编码列表 | `aimiaobi:ListAuditContentErrorTypes` |
| `ExportAuditContentResult` | 导出 Word 格式审校报告 | `aimiaobi:ExportAuditContentResult` |

所有接口的资源类型均为"全部资源"，无条件关键字和关联操作依赖。

## 支持的审校维度

共 12 个大类，每个大类下有若干子编码（SubCode），完整列表可通过 `ListAuditContentErrorTypes` 动态获取：

| 大类 | 典型子编码示例 |
|------|---------------|
| 内容准确性 | `PhoneticSimilarError`, `PunctuationError`, `ParticleUsageError`, `WordError`, `PersonNameError`, `LocationError`, `ReferenceError`, `NounItemError` |
| 格式规范问题 | `CapitalizationError`, `NumberError`, `UnitError`, `TraditionalChineseError` |
| 内容结构问题 | `WordRedundancy`, `DuplicateError`, `LogicContradiction`, `PlaceholderNotFilled` |
| 政治性问题 | `SensitiveContentRisk`, `NameOrderError`, `FallenOfficialError`, `TitleError` 等 |
| 安全合规问题 | `ViolenceTerrorismError`, `PornographyError`, `ProhibitedContentError`, `PersonalPrivacyError` 等 |
| 法律错误 | `LegalReferenceError`, `LegalProvisionsError` |
| 其他专业知识错误 | `AdvertisingProhibitedWordsError`, `FinancialInformationError`, `TechnicalTermError` |
| 事实性检查 | `CorrectFact`, `WrongFactError` |
| 图片审核 | `ImageAudit` |
| 自定义词库 | `WordLibrary` |
| 规则库审核 | `WrongQuestionBook` |
| 英文审校 | `TerminologyNormalisation`, `VerbTenseAccuracy`, `SpellingAndLanguageVariety` 等 |

详细编码定义参见 [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md)。

## 关键参数说明

### SubmitSmartAudit 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 否 | 业务空间 ID |
| `Text` | string | 否 | 待审核的文本内容 |
| `SubCodes` | array\<string\> | 否 | 指定启用的子审核编码列表，不传则使用默认维度 |
| `ImageUrlList` | array\<object\> | 否 | 图片审核参数，每项含 `Url`（链接或 base64）和 `Id`（唯一标识） |
| `NoteId` | string | 否 | 规则库 ID，默认 `Default` |
| `TermsName` | string | 否 | 词库名称，默认 `Default` |

> **注意**：旧参数 `imageUrls`（小写开头）已弃用，请改用 `ImageUrlList`（大写开头）。两者字段名大小写不同（`url`/`id` vs `Url`/`Id`），迁移时需注意。

返回值中核心字段为 `Data.TaskId`，后续查询和导出均依赖此 ID。

### GetSmartAuditResult 返回结构

调用后通过 `Data.Status` 判断任务状态：

| Status 值 | 含义 |
|-----------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELLED` | 取消 |

任务成功后，`Data.ErrorItemDetails` 数组包含每条审核错误的明细：

- `Context` — 原文片段
- `ErrorWord` / `RightWord` — 错误词与推荐修改词
- `Offset` / `ContextOffset` — 全文偏移与上下文内偏移
- `MajorCode` / `SubClassCode` — 主错误码与子错误码
- `ErrorLevel` — 错误等级（1=严重, 2=警告, 3=提示, 4=建议）
- `Reason` — 错误原因说明
- `Url` — 图片审核场景下命中图片的公网地址
- `CheckId` — 审核项唯一标识

非 `SUCCESSED` 状态时需读取 `Data.ErrorMessage` 获取失败原因。详见 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

### ExportAuditContentResult

传入 `TaskId`，返回 `Data` 字段为 `.docx` 格式报告的公网下载 URL。

> **注意**：导出链接有效期仅 **1 小时**，需在有效期内完成下载或转存。

### ListAuditContentErrorTypes

支持分页查询（`MaxResults` + `NextToken`），返回主维度 `MajorClassCode` / `MajorClassName` 及其下属子维度 `ClassCode` / `ClassName` 列表。建议在初始化时调用一次缓存结果，避免硬编码子编码。

## 典型调用流程

```
1. （可选）ListAuditContentErrorTypes → 获取可用 SubCodes
2. SubmitSmartAudit(Text, SubCodes, ...) → 拿到 TaskId
3. 轮询 GetSmartAuditResult(TaskId) → 等待 Status == "SUCCESSED"
4. 读取 ErrorItemDetails 展示/处理审核结果
5. （可选）ExportAuditContentResult(TaskId) → 下载 .docx 报告
```

轮询间隔建议 2-5 秒，具体取决于文本长度和图片数量。

## 限制与注意事项

- **异步模型**：提交与结果查询分离，不要在 `SubmitSmartAudit` 返回后立即期望拿到审核结果。
- **图片参数迁移**：`imageUrls` 已标记弃用，新接入务必使用 `ImageUrlList`。
- **报告时效**：导出的 Word 报告 URL 1 小时后失效，需及时下载。
- **iframe 嵌入**：全妙产品支持 iframe 方式嵌入前端页面，适合需要可视化审校界面的场景，具体方案参考产品文档中的 iframe 定制方案。
- **权限配置**：四个接口的 RAM Action 相互独立，按需授权即可；若只读结果不需要 Submit 权限。
- **错误处理**：所有接口统一返回 `Success`、`Code`、`Message`、`HttpStatusCode`，业务错误码详见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)


