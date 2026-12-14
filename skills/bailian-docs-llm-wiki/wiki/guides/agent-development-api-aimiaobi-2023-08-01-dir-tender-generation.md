# agent development api aimiaobi 2023 08 01 dir tender generation

百炼平台（Model Studio）的 AI 妙笔（AiMiaoBi）服务提供了一套完整的标书生成 API，支持从招标文档解析、异步标书写作到结果查询与编辑的全流程自动化。该模块主要面向需要批量或程序化生成投标书的企业开发者，通过异步任务机制处理长文本生成需求。

## 核心功能与接口概览

标书生成功能由一组协同工作的 API 组成，覆盖了任务生命周期的各个阶段。根据 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) 目录索引，主要包含以下接口：

| 接口名称 | 功能描述 | 访问级别 |
| :--- | :--- | :--- |
| `AsyncUploadTenderDoc` | 上传并解析招标文件，获取 TaskId | create |
| `AsyncWritingBiddingDoc` | 基于解析结果发起标书写作任务 | create |
| `GetBiddingDocInfo` | 查询标书写作的进度和具体内容 | get |
| `EditBiddingDoc` | 对生成的标书内容进行修改 | update |
| `DownloadBiddingDoc` | 获取最终标书的下载链接 | get |
| `ListBiddingDoc` | 列出历史标书写作任务 | list |
| `GetBiddingRemainLimitNum` | 查询剩余可用的标书写作额度 | get |

## 关键参数说明

所有接口均属于 `AiMiaoBi` 产品，版本为 `2023-08-01`。调用时需遵循阿里云 OpenAPI 标准签名规范。

### 通用参数
*   **WorkspaceId** (string): 业务空间 ID。虽然部分文档标记为非必填，但建议始终传入以确保权限隔离和数据归属正确。若未授权或 ID 错误，通常会返回 `403 NoPermission` 错误。

### 特定接口参数重点

#### 1. 招标文档解析 (`AsyncUploadTenderDoc`)
此步骤是标书生成的前置条件。
*   **FileKey**: 必须提供已上传至 OSS 的文件 Key。格式示例：`oss://default/.../file.docx`。
*   **TenderDocName**: 招标书文件名，用于后续展示。
*   **返回值**: 成功后返回 `TaskId`，该 ID 将贯穿后续的写作、查询和编辑流程。

#### 2. 标书写作 (`AsyncWritingBiddingDoc`)
*   **TaskId**: 来自 `AsyncUploadTenderDoc` 的任务 ID。
*   **Prompt**: 可选，自定义观点的输入提示词，用于引导生成内容风格。
*   **CompanyKeyword**: 投标公司名称，用于在标书中自动填充主体信息。

#### 3. 结果查询 (`GetBiddingDocInfo`)
*   **Status**: 整数类型，表示任务状态。
    *   `0`: waiting (等待中)
    *   `1`: running (运行中)
    *   `2`: success (成功)
    *   `3`: pause (暂停)
    *   `4`: fail (失败)
*   **ContentFormat**: 返回内容的格式，支持 `markdown` 或 `html`。
*   **ContentType**: 内容类型，如 `outline` (大纲) 或 `bidding` (正文)。

> **注意**：在 [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) 中，`Step` 字段可能返回多行字符串（如 "analysis\nwriting"），解析时需注意换行符处理。

#### 4. 任务列表 (`ListBiddingDoc`)
*   **分页参数**: 使用 `Current` (页码) 和 `Size` (每页条数，默认 10) 进行分页。
*   **废弃参数**: `Skip`, `MaxResults`, `NextToken` 在 [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) 中被明确标记为“废弃”，请勿在新代码中使用。
*   **时间筛选**: `CreateTimeStart` 和 `CreateTimeEnd` 支持按创建时间范围过滤，格式为 `yyyy-MM-dd HH:mm:ss`。

## 使用方式与工作流

典型的标书生成工作流如下：

1.  **准备文件**：将招标文件上传至阿里云 OSS，获取 `FileKey`。
2.  **解析文档**：调用 `AsyncUploadTenderDoc`，传入 `FileKey` 和 `WorkspaceId`，获取 `TaskId`。
3.  **发起写作**：调用 `AsyncWritingBiddingDoc`，传入上一步的 `TaskId`，可选传入 `Prompt` 和 `CompanyKeyword`。
4.  **轮询状态**：定期调用 `GetBiddingDocInfo`，检查 `Status` 字段。当状态变为 `2` (success) 时，停止轮询。
5.  **获取内容/下载**：
    *   若需在线预览或编辑，读取 `Content` 字段。
    *   若需保存文件，调用 `DownloadBiddingDoc` 获取临时 URL。
6.  **编辑优化**：如需调整内容，调用 `EditBiddingDoc` 更新指定 `TaskId` 下的 `Content`。

## 限制与注意事项

*   **额度管理**：标书生成消耗特定额度。建议在发起任务前调用 `GetBiddingRemainLimitNum` 检查剩余数量，避免任务因额度不足而失败。
*   **异步特性**：`AsyncUploadTenderDoc` 和 `AsyncWritingBiddingDoc` 均为异步接口，调用成功仅代表任务提交成功，不代表生成完成。必须通过 `GetBiddingDocInfo` 确认最终状态。
*   **权限配置**：所有接口均需 RAM 用户具备对应的 `aimiaobi:*` 权限。常见错误 `403 NoPermission` 通常由 `WorkspaceId` 错误或 RAM 策略缺失导致。
*   **数据一致性**：在 [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) 中，编辑操作会覆盖原有内容。请确保传入的 `Content` 是完整的新版本，而非增量补丁。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


