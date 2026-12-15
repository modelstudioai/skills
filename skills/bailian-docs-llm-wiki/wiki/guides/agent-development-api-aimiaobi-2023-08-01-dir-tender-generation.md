# agent development api aimiaobi 2023 08 01 dir tender generation

百炼平台（Model Studio）的 AI 妙笔（AiMiaoBi）服务提供了一套完整的标书生成 API，支持从招标文档解析、异步写作任务发起、进度查询到最终文件下载的全流程自动化。该模块主要面向需要批量或程序化生成投标书的企业开发者，通过 RESTful 接口实现与业务系统的深度集成。

## 核心功能与工作流

标书生成功能采用**异步任务模式**，典型的工作流包含以下阶段：

1.  **上传与解析**：调用 `AsyncUploadTenderDoc` 上传招标文件并触发解析任务。
2.  **额度检查**：调用 `GetBiddingRemainLimitNum` 确认剩余可用额度。
3.  **发起写作**：调用 `AsyncWritingBiddingDoc` 基于解析结果和自定义 Prompt 启动标书生成任务。
4.  **状态轮询/查询**：通过 `GetBiddingDocInfo` 或 `ListBiddingDoc` 获取任务状态及中间内容。
5.  **编辑与下载**：使用 `EditBiddingDoc` 修正内容，最后通过 `DownloadBiddingDoc` 获取最终文件 URL。

详细接口列表可参考 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md)。

## 关键 API 参数说明

### 1. 招标文档解析 (AsyncUploadTenderDoc)
此接口用于提交待分析的招标文件。
*   **WorkspaceId**: 工作空间 ID，必填项需确保权限正确。
*   **FileKey**: OSS 文件 Key，格式如 `oss://default/.../file.docx`。
*   **返回**: `TaskId`，后续所有操作均依赖此 ID。

参见 [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) 获取完整请求示例。

### 2. 标书写作 (AsyncWritingBiddingDoc)
在文档解析完成后，调用此接口生成标书正文。
*   **TaskId**: 来自上传接口的任务 ID。
*   **Prompt**: 自定义提示词，可用于指定标书风格、重点章节或特定观点。
*   **CompanyKeyword**: 投标公司名称，用于自动填充标书抬头及相关信息。

### 3. 获取结果与状态 (GetBiddingDocInfo / ListBiddingDoc)
*   **Status 枚举值**:
    *   `0`: waiting (等待中)
    *   `1`: running (运行中)
    *   `2`: success (成功)
    *   `3`: pause (暂停)
    *   `4`: fail (失败)
*   **Step**: 指示当前处理阶段，如 `analysis` (分析) 或 `writing` (写作)。
*   **ContentFormat**: 支持 `markdown` 和 `html` 两种格式返回。

> **注意**：在 [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) 中，`Skip`、`MaxResults` 和 `NextToken` 字段已被标记为“废弃”，建议使用 `Current` 和 `Size` 进行分页查询。

### 4. 编辑与下载
*   **EditBiddingDoc**: 允许对生成的 `outline` (大纲) 或 `bidding` (正文) 内容进行修改，支持 HTML 或 Markdown 格式。
*   **DownloadBiddingDoc**: 返回一个临时的文件下载 URL (`Url`)，通常为 `.docx` 格式。

## 权限与错误处理

所有接口均需配置 RAM 权限策略。常见的授权 Action 包括：
*   `aimiaobi:AsyncUploadTenderDoc`
*   `aimiaobi:AsyncWritingBiddingDoc`
*   `aimiaobi:GetBiddingDocInfo`
*   `aimiaobi:DownloadBiddingDoc`

若遇到 HTTP 403 错误且错误码为 `NoPermission`，请优先检查 `WorkspaceId` 是否正确以及当前 RAM 用户是否拥有对应 Action 的执行权限。更多错误码详情可访问阿里云 OpenAPI 错误中心。

## 开发建议

1.  **轮询机制**：由于写作过程耗时较长，建议在客户端实现指数退避轮询 `GetBiddingDocInfo`，避免高频请求导致限流。
2.  **额度管理**：在批量发起任务前，务必调用 `GetBiddingRemainLimitNum` 检查剩余额度，防止因额度不足导致任务创建失败。
3.  **内容校验**：AI 生成的标书内容可能存在事实性错误或格式问题，建议在下载前通过 `EditBiddingDoc` 进行人工或规则引擎校验。

## 来源文档

- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)


