# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

妙笔文章审校 API 提供了一套完整的智能内容审核能力，涵盖从提交审核任务、查询结果到导出报告的完整工作流。该模块支持多维度的审校场景，包括内容准确性、格式规范、政治安全合规及英文语法等，适用于需要自动化质量控制的内容生产平台。开发者可通过异步任务机制调用接口，获取详细的错误定位与修改建议。

## 核心功能与审校维度

文章审校服务基于预定义的审校大类和子编码进行工作。系统支持中文及英文内容的深度检查，具体维度如下：

*   **基础质量**：包括音/形相似差错、标点符号、的地得用法、用词不当、人名地名错误等 [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md)。
*   **合规与安全**：涵盖敏感内容导向、暴恐色情违禁、个人隐私泄露、法律法规引用错误等高风险项。
*   **结构与逻辑**：检测文字冗余、片段重复、逻辑矛盾及占位符未填充等问题。
*   **专业领域**：支持金融信息、科技名词、广告法违规词以及自定义词库和规则库的审核。
*   **英文审校**：针对术语标准化、动词时态、拼写变体及句子结构清晰度进行检查。

> **注意**：在 `SubmitSmartAudit` 接口中，参数 `imageUrls` 已被标记为弃用（Deprecated），开发者应统一使用 `ImageUrlList` 参数传递图片审核数据，以避免后续版本兼容性问题。

## API 接口详解

该模块主要包含四个核心接口，构成“提交-查询-列表-导出”的标准流程。

### 1. SubmitSmartAudit (提交智能审核)

这是发起审校任务的入口接口。由于审校过程可能耗时较长，该接口采用异步模式，返回一个 `TaskId` 供后续查询。

*   **关键请求参数**：
    *   `Text`: 待审核的文本内容。
    *   `SubCodes`: 指定具体的子审核编码列表（如 `PunctuationError`）。若不传则执行默认全量或配置好的策略。
    *   `ImageUrlList`: 图片审核对象数组，包含 `Url` (链接或 Base64) 和 `Id`。
    *   `NoteId` / `TermsName`: 分别用于指定规则库 ID 和自定义词库名称，默认为 `Default`。
*   **响应**：成功时返回 `Data.TaskId`，失败时返回错误码。

### 2. GetSmartAuditResult (查询智能审校结果)

通过 `TaskId` 轮询获取审核进度和详细结果。

*   **状态流转**：`Status` 字段指示任务状态，包括 `PENDING` (待执行)、`RUNNING` (执行中)、`SUCCESSED` (成功)、`FAILED` (失败) 等。
*   **结果解析**：当状态为 `SUCCESSED` 时，`ErrorItemDetails` 数组包含所有命中的错误项。每个错误项包含：
    *   `Context`: 原文片段上下文。
    *   `ErrorWord` & `RightWord`: 错误单词及推荐修改词。
    *   `Offset` & `ContextOffset`: 错误在全文及上下文中的索引位置，便于前端高亮展示。
    *   `ErrorLevel`: 严重等级（1-严重, 2-警告, 3-提示, 4-建议）。
    *   `Reason`: 具体的错误说明文案。

### 3. ListAuditContentErrorTypes (获取审校维度列表)

用于动态获取当前支持的审校维度及其对应的 Code，方便前端构建筛选器或配置界面。

*   **分页支持**：通过 `MaxResults` 和 `NextToken` 实现分页查询。
*   **数据结构**：返回主审核维度 (`MajorClassCode`) 及其下属的子审核维度 (`SubClasses`) 列表 [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md)。

### 4. ExportAuditContentResult (导出智能审校报告)

将审核结果生成 Word 文档 (.docx) 并返回下载链接。

*   **输入**：仅需 `TaskId`。
*   **输出**：返回一个可公开访问的 URL。
*   **时效性**：生成的报告链接有效期为 **1 小时**，过期后需重新调用接口生成 [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md)。

## 开发集成指南

### 权限配置
所有接口均需在 RAM 权限策略中授予相应的 Action 权限：
*   `aimiaobi:SubmitSmartAudit` (Create)
*   `aimiaobi:GetSmartAuditResult` (Get)
*   `aimiaobi:ListAuditContentErrorTypes` (List)
*   `aimiaobi:ExportAuditContentResult` (Create)

### 典型调用流程
1.  **准备阶段**：调用 `ListAuditContentErrorTypes` 获取可用的 `SubCodes`，根据业务需求选择需要开启的审校维度。
2.  **提交任务**：调用 `SubmitSmartAudit`，传入文本、图片列表及选定的 `SubCodes`，获取 `TaskId`。
3.  **轮询结果**：每隔一定时间（建议 2-5 秒）调用 `GetSmartAuditResult`，直到 `Status` 变为 `SUCCESSED` 或 `FAILED`。
4.  **处理结果**：
    *   若成功，解析 `ErrorItemDetails` 并在编辑器中高亮显示错误或应用自动修正。
    *   若需存档，调用 `ExportAuditContentResult` 获取报告下载地址。

### 注意事项
*   **WorkspaceId**: 虽然部分参数标记为非必填，但在多租户环境下，务必正确传递 `WorkspaceId` 以确保数据隔离和计费准确。
*   **图片审核**: 图片 URL 支持公网链接或 Base64 编码。若使用 Base64，请注意请求体大小限制。
*   **错误处理**: 当 `GetSmartAuditResult` 返回的状态不为 `SUCCESSED` 时，请检查 `ErrorMessage` 字段以获取具体的失败原因（如“审核被取消”）。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)


