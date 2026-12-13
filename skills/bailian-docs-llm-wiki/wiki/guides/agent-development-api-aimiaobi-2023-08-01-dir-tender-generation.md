# agent development api aimiaobi 2023 08 01 dir tender generation

标书生成是 AiMiaoBi（`2023-08-01` 版本）OpenAPI 下的一个接口目录，提供从招标文档解析、标书异步写作、结果查询与编辑，到文件下载的完整链路。所有接口均为异步任务模型：提交类接口返回 `TaskId`，随后通过查询接口轮询任务状态与内容。本文汇总该目录下 7 个接口的职责、关键参数、调用顺序与已知文档问题。

## 接口清单与能力

目录定义见 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md)。

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| AsyncUploadTenderDoc | 解析上传的招标文档，创建任务 | `aimiaobi:AsyncUploadTenderDoc` | create |
| AsyncWritingBiddingDoc | 基于任务触发标书写作 | `aimiaobi:AsyncWritingBiddingDoc` | create |
| GetBiddingDocInfo | 查询任务阶段、状态与标书内容 | `aimiaobi:GetBiddingDocInfo` | get |
| EditBiddingDoc | 覆盖写入大纲/标书内容 | `aimiaobi:EditBiddingDoc` | update |
| DownloadBiddingDoc | 获取标书文件下载 URL | `aimiaobi:DownloadBiddingDoc` | get |
| ListBiddingDoc | 分页列出写作任务 | `aimiaobi:ListBiddingDoc` | list |
| GetBiddingRemainLimitNum | 查询写作剩余额度 | `aimiaobi:GetBiddingRemainLimitNum` | get |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：各接口文档的授权说明段落称访问级别取值为 Write/Read/List，但表格实际给出的是 `create`/`get`/`update`/`list`。编写 RAM 策略时以 Action 名称为准，不要依赖访问级别文案。

原始文档未暴露底层模型名称或模型选择参数，写作能力由服务端封装，调用方只能通过 `Prompt` 影响生成内容。

## 关键参数

### 公共参数

- `WorkspaceId`（string）：业务空间 ID，形如 `llm-az2gglkjauwnnhpq`。所有接口都带该参数，且是 403 `NoPermission` 的首要排查点。
- `TaskId`（string）：任务唯一标识，由 `AsyncUploadTenderDoc` 返回，后续写作、查询、编辑、下载均复用同一个 ID。

### 提交类接口

| 接口 | 参数 | 说明 |
| --- | --- | --- |
| AsyncUploadTenderDoc | `TenderDocName` | 招标书名称，如 `tender.pdf` |
| AsyncUploadTenderDoc | `FileKey` | 招标文件的 OSS Key，如 `oss://default/aimiaobi-service-prod/.../xxx.docx` |
| AsyncWritingBiddingDoc | `Prompt` | 自定义观点的输入提示词 |
| AsyncWritingBiddingDoc | `CompanyKeyword` | 投标公司名称 |
| EditBiddingDoc | `Content` / `ContentType` / `ContentFormat` | 文本内容、内容类型（`outline`/`bidding`）、格式（`markdown`/`html`） |

详见 [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) 与 [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md)。

### 查询结果字段（GetBiddingDocInfo）

| 字段 | 取值 | 含义 |
| --- | --- | --- |
| `Step` | `analysis` / `writing` | 当前阶段：招标解析 / 标书写作 |
| `Status` | 0 / 1 / 2 / 3 / 4 | waiting / running / success / pause / fail |
| `ContentType` | `outline` / `bidding` | 返回内容是大纲还是标书正文 |
| `ContentFormat` | `markdown` / `html` | 内容格式 |
| `Content` | string | 标书/大纲文本 |
| `TenderDocUrl` / `TenderFileType` | string | 招标书地址与类型（`pdf` / `docx`） |

`DownloadBiddingDoc` 返回 `Data.Url`（示例为 `.docx` 链接）；`GetBiddingRemainLimitNum` 返回 `Data.RemainNum`，其请求参数 `ApiName` 用于指定要查询额度的接口（示例值 `asyncUploadTenderDoc`）。

### 列表分页（ListBiddingDoc）

- 过滤：`TaskName`、`TaskStatus`（同 Status 枚举）、`CreateTimeStart`、`CreateTimeEnd`。
- 分页：`Current`（页码，从 1 开始）、`Size`（每页条数，默认 10）；响应返回 `Current`、`Size`、`Total` 与 `Data` 数组（含 `TaskId`、`TaskName`、`TaskStatus`、`TaskStep`、`CreateTimeStart`）。
- `Skip`、`MaxResults`、`NextToken`（请求）与 `MaxResults`、`NextToken`、`TotalCount`（响应）已标记**废弃**，新代码请使用 `Current`/`Size`/`Total`。

> **注意**：[ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) 中 `CreateTimeStart`/`CreateTimeEnd` 描述为「时间戳形式」，但示例与响应字段说明均为 `yyyy-MM-dd HH:mm:ss`。按示例的日期字符串格式传参，不要传 Unix 时间戳。

## 使用方式

典型调用链：

1. **查额度**：`GetBiddingRemainLimitNum` 确认 `RemainNum > 0`。
2. **上传解析**：先把招标文件放到 OSS，用 `FileKey` + `TenderDocName` 调 `AsyncUploadTenderDoc`，拿到 `TaskId`。
3. **轮询解析**：`GetBiddingDocInfo(TaskId)`，等待 `Step=analysis` 且 `Status=2`，此时可读取大纲（`ContentType=outline`）。
4. **触发写作**：`AsyncWritingBiddingDoc(TaskId, Prompt, CompanyKeyword)`。
5. **轮询写作**：继续用 `GetBiddingDocInfo` 检查 `Step=writing`、`Status=2`，读取 `Content`（按 `ContentFormat` 渲染）。
6. **可选编辑**：`EditBiddingDoc` 提交修改后的 `Content`，注意 `ContentType`/`ContentFormat` 要与内容一致。
7. **导出**：`DownloadBiddingDoc(TaskId)` 取 `Data.Url` 下载文件。
8. **任务管理**：`ListBiddingDoc` 按名称/状态/创建时间分页检索历史任务。

响应统一结构：`RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success`、`Data`。判断成功建议以 `Success == true` 为准。

```json
{
  "RequestId": "3f7045e099474ba28ceca1b4eb6d6e21",
  "HttpStatusCode": 200,
  "Message": "success",
  "Success": true,
  "Data": { "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21" },
  "Code": "successful"
}
```

调试可在 OpenAPI Explorer 中直接运行（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ApiName>`），免签名并自动生成 SDK 示例。

## 限制和注意事项

- **权限**：唯一列出的错误码是 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`），提示检查 `WorkspaceId` 赋值；同时确认 RAM 用户/角色已被授予对应 `aimiaobi:*` Action。完整错误码见错误中心 `AiMiaoBi/2023-08-01/errorCode`。
- **异步语义**：提交接口返回 200 只代表任务已受理，必须轮询 `Status`；`3-pause` 与 `4-fail` 需要单独处理，不要无限轮询。
- **额度约束**：写作受 `RemainNum` 限制，批量提交前应先查询额度。
- **参数必填性**：所有接口的请求参数在文档中均标注「否」（非必填），但 `WorkspaceId`、`TaskId`、`FileKey` 在业务上是必需的，缺失会导致鉴权失败或任务无法定位。
- **文件类型**：招标书支持 `pdf`/`docx`；导出示例为 `.docx`。内容格式仅 `markdown`/`html` 两种。

> **注意**：`Code` 字段取值在不同接口间不一致——多数接口示例为 `successful`，而 `ListBiddingDoc` 为 `success`；`EditBiddingDoc` 的 `Message` 示例也是 `successful`。不要用 `Code == "successful"` 做统一成功判断，改用 `Success` 布尔值。

> **注意**：[GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) 等文档的 JSON 示例中，`Step`、`ContentType`、`ContentFormat`、`TenderFileType` 出现 `"analysis\nwriting"` 这类换行拼接值，那是枚举候选值的排版产物，实际返回为单个枚举值。

> **注意**：`TaskId` 示例格式不统一（UUID 形式 `7AA2AE16-...`、32 位十六进制 `3f7045e0...`、以及 `111_Default_20250708142918`）。请将其视为不透明字符串原样透传，不要做格式校验或解析。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


