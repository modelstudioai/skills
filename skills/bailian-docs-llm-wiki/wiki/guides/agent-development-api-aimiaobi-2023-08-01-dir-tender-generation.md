# agent development api aimiaobi 2023 08 01 dir tender generation

标书生成是 AiMiaoBi（AI 妙笔）`2023-08-01` 版本 API 下的一组接口，用于基于招标文档自动生成投标书。整个流程为异步任务模式：先上传并解析招标文档，再触发标书写作，随后轮询结果、编辑内容并下载成品文件。本页面汇总该目录下全部 7 个接口的参数与调用顺序，供开发者集成参考。

## 接口总览

根据 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) 目录，该能力包含以下接口：

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| AsyncUploadTenderDoc | 招标文档解析（异步） | `aimiaobi:AsyncUploadTenderDoc` | create |
| AsyncWritingBiddingDoc | 标书写作（异步） | `aimiaobi:AsyncWritingBiddingDoc` | create |
| GetBiddingDocInfo | 获取标书写作结果 | `aimiaobi:GetBiddingDocInfo` | get |
| EditBiddingDoc | 编辑标书内容 | `aimiaobi:EditBiddingDoc` | update |
| DownloadBiddingDoc | 下载标书文件 | `aimiaobi:DownloadBiddingDoc` | get |
| ListBiddingDoc | 列出标书写作任务 | `aimiaobi:ListBiddingDoc` | list |
| GetBiddingRemainLimitNum | 查询剩余额度 | `aimiaobi:GetBiddingRemainLimitNum` | get |

所有接口均不支持资源级授权（资源类型为「全部资源」），可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 典型调用流程

1. **查询额度**：调用 `GetBiddingRemainLimitNum`，传入 `ApiName`（如 `asyncUploadTenderDoc`）确认剩余可用次数。
2. **上传解析**：调用 [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md)，传入招标文件的 OSS Key（`FileKey`）和文件名（`TenderDocName`），返回 `Data.TaskId`。
3. **触发写作**：调用 [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md)，传入上一步的 `TaskId`，可选传入 `Prompt`（自定义观点提示词）和 `CompanyKeyword`（投标公司名称）。
4. **轮询结果**：调用 [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md)，根据 `Status` 判断任务是否完成，读取 `Content`。
5. **编辑内容**（可选）：调用 `EditBiddingDoc` 覆盖或修改标书文本。
6. **下载文件**：调用 `DownloadBiddingDoc` 获取成品文件的下载 URL（示例为 `.docx`）。

任务管理可通过 `ListBiddingDoc` 按名称、状态、创建时间范围分页查询历史任务。

## 关键参数说明

### 公共参数

- `WorkspaceId`（string）：业务空间 ID，所有接口均需传入。虽然文档标注为「否」（非必填），但缺失或错误会触发 `403 NoPermission`。

### 任务状态与阶段

`GetBiddingDocInfo` 和 `ListBiddingDoc` 中的状态枚举一致：

| Status / TaskStatus | 含义 |
| --- | --- |
| 0 | waiting（等待中） |
| 1 | running（运行中） |
| 2 | success（成功） |
| 3 | pause（暂停） |
| 4 | fail（失败） |

任务阶段 `Step` / `TaskStep` 取值：`analysis`（解析）、`writing`（写作）。

### 内容与格式

- `ContentType`：`outline`（大纲）或 `bidding`（标书正文）。
- `ContentFormat`：`markdown` 或 `html`。
- `TenderFileType`：招标书文件类型，支持 `pdf`、`docx`。

> **注意**：`GetBiddingDocInfo` 返回示例中 `Step`、`ContentType`、`ContentFormat` 等字段的示例值以换行符罗列多个候选值（如 `"analysis\nwriting"`），这是文档展示枚举的方式，实际返回为单一值，请勿将换行字符串当作合法取值。

### 分页参数（ListBiddingDoc）

使用 `Current`（页码，从 1 开始）+ `Size`（每页条数，默认 10）分页，响应中以 `Total` 表示总记录数。

> **注意**：`Skip`、`MaxResults`、`NextToken`、`TotalCount` 均已标记为**废弃**，新接入请勿使用 Token 分页方式，统一采用 `Current`/`Size`。另外 `CreateTimeStart`/`CreateTimeEnd` 描述为「时间戳形式」，但示例值实际为 `yyyy-MM-dd HH:mm:ss` 格式的日期字符串，建议按示例格式传参。

## 返回结构

所有接口返回统一外层结构：

```json
{
  "RequestId": "...",
  "HttpStatusCode": 200,
  "Message": "success",
  "Success": true,
  "Code": "successful",
  "Data": { }
}
```

各接口 `Data` 差异：

- `AsyncUploadTenderDoc` / `AsyncWritingBiddingDoc` / `EditBiddingDoc`：返回 `TaskId`。
- `GetBiddingDocInfo`：返回 `TaskId`、`Step`、`Status`、`Content`、`ContentType`、`ContentFormat`、`TenderDocUrl`、`TenderFileType`。
- `DownloadBiddingDoc`：返回 `TaskId` 和文件下载 `Url`。
- `GetBiddingRemainLimitNum`：返回 `RemainNum`（剩余次数）。

> **注意**：`Code` 字段在不同文档中示例值不一致（多数为 `successful`，`ListBiddingDoc` 为 `success`），判断请求成败请以 `Success` 布尔值和 `HttpStatusCode` 为准，不要硬编码匹配 `Code` 字符串。

## 限制与注意事项

- **额度限制**：标书写作按次计量，调用前建议通过 `GetBiddingRemainLimitNum` 检查 `RemainNum`，避免额度耗尽导致任务失败。
- **异步轮询**：上传解析与写作均为异步接口，仅返回 `TaskId`，需自行轮询 `GetBiddingDocInfo` 直到 `Status=2`（成功）或 `4`（失败），文档未给出推荐轮询间隔。
- **权限**：所有接口共用错误码 `403 NoPermission`（"You are not authorized to perform this action."），常见原因是 `WorkspaceId` 赋值错误或 RAM 用户缺少对应 `aimiaobi:*` Action 授权。
- **文件来源**：`AsyncUploadTenderDoc` 接收的是 OSS Key（`oss://...` 路径），需先将招标文件上传至指定 OSS 位置，接口本身不接收文件二进制流。
- 更多错误码参见 AiMiaoBi 2023-08-01 的错误中心。

## 来源文档

- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


