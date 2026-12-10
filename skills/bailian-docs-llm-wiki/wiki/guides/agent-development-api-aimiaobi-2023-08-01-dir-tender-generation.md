# agent development api aimiaobi 2023 08 01 dir tender generation

本页汇总百炼「全妙」解决方案中 **AiMiaoBi 2023-08-01** 版本下的标书生成（Tender Generation）API 目录，覆盖招标文档解析、标书异步写作、内容编辑、结果查询、文件下载与额度查询共 7 个接口。整体流程为「上传招标书 → 异步解析 → 异步写作 → 轮询结果 → 编辑/下载」，所有写操作均为异步任务，需通过 `TaskId` 轮询状态。接口清单见 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md)。

## 接口清单

| 接口 | RAM Action | 访问级别 | 用途 |
| --- | --- | --- | --- |
| AsyncUploadTenderDoc | `aimiaobi:AsyncUploadTenderDoc` | create | 提交招标书 OSS 文件，异步解析，返回 `TaskId` |
| AsyncWritingBiddingDoc | `aimiaobi:AsyncWritingBiddingDoc` | create | 触发标书写作（可带 Prompt、投标公司名） |
| GetBiddingDocInfo | `aimiaobi:GetBiddingDocInfo` | get | 查询任务状态、阶段与标书正文 |
| EditBiddingDoc | `aimiaobi:EditBiddingDoc` | update | 覆写大纲/标书内容 |
| DownloadBiddingDoc | `aimiaobi:DownloadBiddingDoc` | get | 获取标书文件下载 URL（docx） |
| ListBiddingDoc | `aimiaobi:ListBiddingDoc` | list | 分页列出写作任务 |
| GetBiddingRemainLimitNum | `aimiaobi:GetBiddingRemainLimitNum` | get | 查询指定 API 的剩余调用额度 |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 典型调用流程

1. **准备文件**：将招标书上传至 OSS，取得 `FileKey`（形如 `oss://default/aimiaobi-service-prod/.../xxx.docx`）。
2. **解析**：调用 [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md)，传入 `WorkspaceId`、`TenderDocName`、`FileKey`，返回 `Data.TaskId`。
3. **额度校验（可选）**：调用 `GetBiddingRemainLimitNum`，`ApiName` 传目标接口名（文档示例为 `asyncUploadTenderDoc`），读取 `Data.RemainNum`。
4. **写作**：调用 [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md)，传入 `TaskId`、`Prompt`（自定义观点）、`CompanyKeyword`（投标公司名称）。
5. **轮询**：调用 `GetBiddingDocInfo`，直到 `Status=2`（success）；期间可依据 `Step`（`analysis` / `writing`）与 `ContentType`（`outline` / `bidding`）判断当前产出是大纲还是正文。
6. **编辑**：对生成结果不满意时，用 `EditBiddingDoc` 提交修改后的 `Content`，并显式指定 `ContentType` 与 `ContentFormat`。
7. **下载**：调用 `DownloadBiddingDoc` 获取 `Data.Url`（示例为 `.docx` 链接）。

## 关键参数

### 公共参数

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 业务空间 ID，形如 `llm-az2gglkjauwnnhpq`。文档标注为「非必填」，但缺失或错误会返回 403 `NoPermission` |
| `TaskId` | 任务唯一 ID，贯穿解析、写作、查询、编辑、下载全链路 |

### 任务状态与内容标识

`Status` / `TaskStatus` 取值统一为：

| 值 | 含义 |
| --- | --- |
| 0 | waiting |
| 1 | running |
| 2 | success |
| 3 | pause |
| 4 | fail |

- `Step` / `TaskStep`：`analysis`（解析阶段）、`writing`（写作阶段）。
- `ContentType`：`outline`（大纲）、`bidding`（标书正文）。
- `ContentFormat`：`markdown`、`html`。
- `TenderFileType`：`pdf`、`docx`；`TenderDocUrl` 为原始招标书地址。

详见 [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md)。

### 列表分页

`ListBiddingDoc` 使用页码分页：请求传 `Current`（当前页，从 1 开始）、`Size`（每页条数，默认 10）；响应返回 `Current`、`Size`、`Total`。可叠加 `TaskName`、`TaskStatus`、`CreateTimeStart`、`CreateTimeEnd` 过滤。

> **注意**：`Skip`、`MaxResults`、`NextToken`（请求）与 `MaxResults`、`NextToken`、`TotalCount`（响应）在 [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) 中已明确标注「废弃」，新接入请勿使用游标式分页。

> **注意**：`CreateTimeStart` / `CreateTimeEnd` 的文字描述为「时间戳形式」，但示例值与响应字段说明均为 `yyyy-MM-dd HH:mm:ss`（如 `2023-03-18 02:00:00`）。以示例格式为准，描述属过时文案。

## 使用方式

- **调试**：各接口均可在 OpenAPI Explorer 直接运行（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ApiName>`），免去签名计算，并可自动生成 SDK 示例代码。
- **授权**：为 RAM 用户/角色授予对应 `aimiaobi:<ApiName>` 权限点；因不支持资源级授权，`Resource` 需写 `*`。
- **响应约定**：统一返回 `RequestId`、`Code`、`HttpStatusCode`、`Message`、`Success`、`Data`。判断成功建议以 `Success == true` 为准，而非字符串比较 `Code`。
- **异步轮询**：`AsyncUploadTenderDoc` 与 `AsyncWritingBiddingDoc` 仅返回 `TaskId`，不返回内容；必须通过 `GetBiddingDocInfo` 轮询，建议设置退避与超时上限，并对 `Status=3`（pause）、`Status=4`（fail）做分支处理。

> **注意**：`Code` 字段在多数接口示例中为 `successful`，而 `ListBiddingDoc` 示例为 `success`，取值不一致，不要硬编码该字符串做成功判定。

## 限制和注意事项

- **额度限制**：标书写作按次计量，`GetBiddingRemainLimitNum` 返回 `Data.RemainNum`。建议在触发写作前查询，避免任务因额度耗尽失败。参见 [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md)。
- **文件格式**：招标书支持 `pdf`、`docx`；下载产物示例为 `.docx`。下载 URL 为临时地址，应及时转存。
- **参数必填性**：全部接口参数在文档中均标为「否」，但实际调用中 `WorkspaceId` 与 `TaskId`（除上传接口外）不可省略。

> **注意**：`AsyncWritingBiddingDoc` 的 `TaskId` 同时出现在请求与响应中，文档未说明其与 `AsyncUploadTenderDoc` 返回的 `TaskId` 是复用还是新建。集成时应以写作接口响应中的 `Data.TaskId` 作为后续查询/编辑/下载的依据。

- **错误处理**：目录内 7 个接口目前均只列出一种错误码——HTTP 403 / `NoPermission` / `You are not authorized to perform this action.`，排查方向为 `WorkspaceId` 赋值与 RAM 授权。其余错误码需查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **编辑语义**：`EditBiddingDoc` 为内容提交型接口（`Content` 全量文本），文档未提供增量/局部编辑能力，调用前应先用 `GetBiddingDocInfo` 取回完整内容再修改回写，避免覆盖丢失。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


