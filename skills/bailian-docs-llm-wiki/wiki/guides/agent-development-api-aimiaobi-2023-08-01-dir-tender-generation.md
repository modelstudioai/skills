# agent development api aimiaobi 2023 08 01 dir tender generation

标书生成是 AiMiaoBi（AI 妙笔）`2023-08-01` 版本 OpenAPI 下的一个接口分组，提供从招标文档解析、标书异步写作到内容编辑与文件下载的完整链路。开发者通过上传招标文件获取 `TaskId`，再围绕该任务 ID 轮询状态、修改内容并导出成品。本页面汇总该分组下 7 个接口的职责、关键参数与调用顺序，便于快速集成。

## 接口总览

完整接口清单见 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md)。

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| AsyncUploadTenderDoc | 上传并异步解析招标文档 | `aimiaobi:AsyncUploadTenderDoc` | create |
| GetBiddingRemainLimitNum | 查询标书写作剩余额度 | `aimiaobi:GetBiddingRemainLimitNum` | get |
| AsyncWritingBiddingDoc | 触发标书异步写作 | `aimiaobi:AsyncWritingBiddingDoc` | create |
| GetBiddingDocInfo | 查询任务状态与标书内容 | `aimiaobi:GetBiddingDocInfo` | get |
| EditBiddingDoc | 覆盖式编辑大纲/正文 | `aimiaobi:EditBiddingDoc` | update |
| DownloadBiddingDoc | 获取标书文件下载 URL | `aimiaobi:DownloadBiddingDoc` | get |
| ListBiddingDoc | 分页列出写作任务 | `aimiaobi:ListBiddingDoc` | list |

所有接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 典型调用流程

1. **额度检查（可选）**：调用 `GetBiddingRemainLimitNum`，传入 `WorkspaceId` 与 `ApiName`（如 `asyncUploadTenderDoc`），返回 `Data.RemainNum` 表示剩余可用次数。建议在发起写作前校验，避免额度耗尽导致失败。
2. **上传招标文件**：调用 [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md)，传入 `FileKey`（OSS 路径）与 `TenderDocName`，返回 `Data.TaskId`。后续所有操作均以该 `TaskId` 为主键。
3. **轮询解析结果**：用 `GetBiddingDocInfo` 查询 `Step`（`analysis` / `writing`）与 `Status`，等待解析完成。
4. **发起写作**：调用 [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md)，携带同一 `TaskId`、`CompanyKeyword`（投标公司名称）和可选的 `Prompt`（自定义观点输入）。
5. **获取内容**：继续用 `GetBiddingDocInfo` 轮询，`Status=2` 时读取 `Content`，其类型由 `ContentType`（`outline` 大纲 / `bidding` 标书正文）与 `ContentFormat`（`markdown` / `html`）标识。
6. **人工修订**：通过 `EditBiddingDoc` 提交修改后的 `Content`，需同时指定 `ContentType` 与 `ContentFormat`。
7. **导出文件**：调用 `DownloadBiddingDoc` 获取 `Data.Url`（示例为 `.docx` 链接）。
8. **任务管理**：`ListBiddingDoc` 支持按 `TaskName`、`TaskStatus`、创建时间区间过滤，使用 `Current` + `Size` 分页。

## 关键参数说明

### 公共参数

- `WorkspaceId`（string）：业务空间 ID，所有接口共用。虽然文档标注为「否」（非必填），但缺失或错误会直接返回 `403 NoPermission`，实际应视为必传。
- `TaskId`（string）：任务唯一标识，由 `AsyncUploadTenderDoc` 生成，贯穿写作、查询、编辑、下载全流程。

### 任务状态枚举

`GetBiddingDocInfo.Status` 与 `ListBiddingDoc.TaskStatus` 使用同一套取值：

| 值 | 含义 |
| --- | --- |
| 0 | waiting（等待中） |
| 1 | running（执行中） |
| 2 | success（成功） |
| 3 | pause（暂停） |
| 4 | fail（失败） |

`Step` / `TaskStep` 取值为 `analysis`（解析阶段）或 `writing`（写作阶段），用于区分同一任务当前处于哪一环节。

### 内容与格式

- `ContentType`：`outline`（大纲）或 `bidding`（标书正文）。编辑时需明确指定要覆盖的是哪一部分。
- `ContentFormat`：`markdown` 或 `html`。读写两侧需保持一致，否则渲染可能异常。
- `TenderFileType`：原始招标文件类型，取值 `pdf` 或 `docx`；`TenderDocUrl` 为招标书地址。

### 分页参数

`ListBiddingDoc` 使用 `Current`（页码，从 1 开始）+ `Size`（每页条数，默认 10），响应中通过 `Total` 返回总记录数。

> **注意**：`ListBiddingDoc` 中的 `Skip`、`MaxResults`、`NextToken`（请求侧）以及 `MaxResults`、`NextToken`、`TotalCount`（响应侧）均已标记为**废弃**，请勿在新代码中使用，统一改用 `Current` / `Size` / `Total`。

## 返回结构与错误处理

所有接口返回统一外层结构：`RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success`、`Data`。判断成功应以 `Success == true` 为准。

已文档化的错误码：

| HTTP status | 错误码 | 错误信息 | 排查方向 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action. | 检查 `WorkspaceId` 赋值是否正确，以及 RAM 用户/角色是否被授予对应 `aimiaobi:*` Action |

更多错误码参见 AiMiaoBi `2023-08-01` 的错误中心。

> **注意**：各接口 `Code` 字段的示例值不一致——多数接口为 `successful`，而 `ListBiddingDoc` 为 `success`；`EditBiddingDoc` 的 `Message` 示例也是 `successful` 而非 `success`。建议以布尔字段 `Success` 和 `HttpStatusCode` 作为判定依据，不要对 `Code` / `Message` 做字符串精确匹配。

## 限制与注意事项

- **异步语义**：`AsyncUploadTenderDoc` 与 `AsyncWritingBiddingDoc` 仅返回 `TaskId`，不返回内容。必须通过 `GetBiddingDocInfo` 轮询 `Status`，不要在收到 200 后立即读取 `Content`。
- **额度约束**：标书写作受剩余额度限制，`GetBiddingRemainLimitNum` 的 `ApiName` 参数用于指定要查询的具体接口额度（示例值 `asyncUploadTenderDoc`），不同接口的额度可能独立计算。
- **文件来源**：`AsyncUploadTenderDoc` 接收的是 OSS Key（形如 `oss://default/aimiaobi-service-prod/aimiaobi/materialDocument/...`），而非文件二进制流。需先将招标文件上传至指定 OSS 位置。
- **编辑为覆盖式**：`EditBiddingDoc` 传入完整 `Content`，无增量补丁语义，修改前应先通过 `GetBiddingDocInfo` 拉取最新内容。
- **下载链接时效**：`DownloadBiddingDoc` 返回的是 URL 而非文件流，示例域名仅为占位（`https://www.example.com/aaa.docx`），实际链接的有效期文档未说明，建议获取后立即下载，不要长期缓存。
- **时间字段格式**：`ListBiddingDoc` 的 `CreateTimeStart` / `CreateTimeEnd` 描述为「时间戳形式」，但示例值与响应格式均为 `yyyy-MM-dd HH:mm:ss` 字符串。

> **注意**：上述时间参数存在描述与示例矛盾，请以示例中的 `yyyy-MM-dd HH:mm:ss` 格式为准并在联调中验证；另外响应示例里 `CreateTimeStart`、`Step`、`ContentType` 等字段带有换行符（如 `"analysis\nwriting"`），这是文档把枚举候选值罗列在同一单元格导致的排版产物，实际返回应为单一枚举值。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


