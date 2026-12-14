# agent development api aimiaobi 2023 08 01 dir wonderful pen article reviser

本文档介绍百炼平台“妙笔”产品中的文章智能审校 API，涵盖提交审核任务、查询结果、获取审校维度及导出报告等核心接口。该功能支持对文本和图片进行多维度的合规性、准确性及规范性检查，适用于内容发布前的自动化质量控制场景。开发者可通过异步任务模式调用相关接口，实现从提交到结果导出的完整工作流。

## 核心功能与审校维度

妙笔文章审校服务提供丰富的审校大类，覆盖从基础语法到政治安全的多个层面。具体支持的审校维度包括：

*   **内容准确性**：音/形相似差错、标点符号、的地得用法、用词不当、人名/地名错误、引用及专有名词错误。
*   **格式规范问题**：大小写、数字格式、计量单位、繁体字使用。
*   **内容结构问题**：文字冗余、片段重复、逻辑矛盾、占位符未填充。
*   **政治性与安全合规**：敏感内容导向、姓名排序、机构名称、落马官员、暴恐、色情、违禁品、个人隐私等。
*   **法律与专业知识**：法律法规引用、广告法违规词、金融信息、科技名词。
*   **事实性与图片审核**：事实正确/错误项校验、图片内容审核。
*   **自定义与规则库**：支持基于自定义词库和特定规则库的审核。
*   **英文审校**：术语标准化、时态、标点、拼写、句式结构及数字格式。

详细的子审核编码（Code）映射关系可参考 [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) 文档中的“子审核编码取值列表”。若需动态获取当前可用的审校维度及其 Code，建议调用 `ListAuditContentErrorTypes` 接口。

## 关键 API 接口说明

### 1. 提交智能审核 (SubmitSmartAudit)

这是发起审校任务的入口接口。由于审校过程可能耗时较长，该接口采用异步模式，返回一个 `TaskId` 用于后续查询。

**主要请求参数：**
*   `WorkspaceId`: 业务空间 ID。
*   `Text`: 待审核的文本内容。
*   `SubCodes`: 指定需要执行的子审核类型编码数组（如 `PunctuationError`, `SensitiveContentRisk`）。若不传则执行默认全量或配置好的策略。
*   `ImageUrlList`: 图片审核参数列表，包含 `Url`（链接或 Base64）和 `Id`。
    > **注意**：旧版参数 `imageUrls` 已弃用，请务必使用 `ImageUrlList` 进行图片审核传参。
*   `NoteId`: 基于规则库审校的规则库 ID（默认 Default）。
*   `TermsName`: 基于词库审校的词库名称（默认 Default）。

**响应示例：**
```json
{
  "RequestId": "xxxxx",
  "Success": true,
  "Data": {
    "TaskId": "xxxx"
  }
}
```

### 2. 查询智能审校结果 (GetSmartAuditResult)

使用 `SubmitSmartAudit` 返回的 `TaskId` 轮询此接口以获取最终结果。

**主要请求参数：**
*   `TaskId`: 任务 ID。

**响应关键字段：**
*   `Status`: 任务状态 (`PENDING`, `RUNNING`, `SUCCESSED`, `FAILED`, `CANCELLED`)。
*   `ErrorItemDetails`: 错误明细列表，包含：
    *   `Context`: 原文片段。
    *   `ErrorWord`: 命中的错误单词/短语。
    *   `RightWord`: 推荐修改后的内容。
    *   `Reason`: 错误原因说明。
    *   `ErrorLevel`: 错误等级（1-严重，2-警告，3-提示，4-建议）。
    *   `Offset`: 错误在全文中的偏移索引。

详细字段定义请参考 [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md)。

### 3. 获取审校维度列表 (ListAuditContentErrorTypes)

用于程序化地获取所有支持的审校大类及其对应的子项 Code，便于前端展示筛选条件或后端动态配置审核策略。

**响应结构：**
返回 `Data` 数组，每个元素包含 `MajorClassCode`（主类代码）、`MajorClassName`（主类名称）以及 `SubClasses`（子类列表，含 `ClassCode` 和 `ClassName`）。

更多信息见 [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md)。

### 4. 导出智能审校报告 (ExportAuditContentResult)

将审校结果生成 Word (.docx) 格式的报告文件，并返回下载 URL。

**主要请求参数：**
*   `TaskId`: 已完成的任务 ID。

**响应说明：**
*   `Data`: 返回一个可公开访问的 `.docx` 文件 URL。
    > **注意**：该 URL 有效期为 **1 小时**，请在获取后立即下载或处理，避免链接失效。

## 使用流程与注意事项

1.  **权限配置**：确保 RAM 用户或角色拥有 `aimiaobi:SubmitSmartAudit`、`aimiaobi:GetSmartAuditResult` 等相关 Action 的权限。
2.  **异步轮询**：调用 `SubmitSmartAudit` 后，需通过 `GetSmartAuditResult` 轮询 `Status` 字段。建议设置合理的轮询间隔（如 2-5 秒），直到状态变为 `SUCCESSED` 或 `FAILED`。
3.  **图片审核**：若涉及图片审核，需在 `SubmitSmartAudit` 中传入 `ImageUrlList`。图片 URL 必须公网可访问或使用合法的 Base64 编码。
4.  **错误处理**：当 `GetSmartAuditResult` 返回的状态不为 `SUCCESSED` 时，请检查 `ErrorMessage` 字段以定位失败原因（如审核被取消、内部错误等）。
5.  **iframe 嵌入**：全妙产品也支持 iframe 方式嵌入，具体对接方案可参考官方文档中的 iframe 定制章节，适合快速集成前端界面。

## 来源文档

- [妙笔-文章审校](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-articl-00686ce96867099f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-article-reviser)
- [SubmitSmartAudit](../../raw/_short/api-aimiaobi-2023-08-01-submitsmartaudit-1b12b5a3618bb1cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitsmartaudit)
- [ListAuditContentErrorTypes - 获取审校维度列表](../../raw/_short/api-aimiaobi-2023-08-01-listauditcontenterrortyp-dc8a1e855346739b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditcontenterrortypes)
- [GetSmartAuditResult - 查询智能审校结果](../../raw/_short/api-aimiaobi-2023-08-01-getsmartauditresult-d5d51df64c9a539b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getsmartauditresult)
- [ExportAuditContentResult - 导出智能审校报告](../../raw/_short/api-aimiaobi-2023-08-01-exportauditcontentresult-12ec62cdb9103ee9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exportauditcontentresult)


