# agent development api aimiaobi 2023 08 01 dir tender generation

AiMiaoBi（全妙）`2023-08-01` 版本下的标书生成 API 目录，提供从招标文档解析、异步标书写作到内容编辑与文件下载的完整链路。所有接口均为异步任务模型：先提交任务获取 `TaskId`，再轮询结果或执行后续操作。本页汇总各接口的职责、关键参数与调用顺序，便于开发者快速集成。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| AsyncUploadTenderDoc | 上传并解析招标文档，返回 TaskId | `aimiaobi:AsyncUploadTenderDoc` / create |
| AsyncWritingBiddingDoc | 基于已解析任务发起标书写作 | `aimiaobi:AsyncWritingBiddingDoc` / create |
| GetBiddingDocInfo | 查询任务状态与标书内容 | `aimiaobi:GetBiddingDocInfo` / get |
| EditBiddingDoc | 覆写大纲/正文内容 | `aimiaobi:EditBiddingDoc` / update |
| DownloadBiddingDoc | 获取标书文件下载 URL | `aimiaobi:DownloadBiddingDoc` / get |
| ListBiddingDoc | 分页列出写作任务 | `aimiaobi:ListBiddingDoc` / list |
| GetBiddingRemainLimitNum | 查询剩余额度 | `aimiaobi:GetBiddingRemainLimitNum` / get |

完整目录见 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md)。所有接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。

## 典型调用流程

1. **额度检查**：调用 `GetBiddingRemainLimitNum`，传入 `ApiName`（如 `asyncUploadTenderDoc`），读取 `Data.RemainNum`。
2. **上传招标书**：调用 `AsyncUploadTenderDoc`，传入 `FileKey`（OSS key）与 `TenderDocName`，拿到 `Data.TaskId`。
3. **等待解析完成**：轮询 `GetBiddingDocInfo`，直到 `Step` 进入 `writing` 阶段且 `Status=2`。
4. **发起写作**：调用 `AsyncWritingBiddingDoc`，复用同一 `TaskId`，可附加 `Prompt`（自定义观点）与 `CompanyKeyword`（投标公司名称）。
5. **获取结果**：继续轮询 `GetBiddingDocInfo`，读取 `Content`（配合 `ContentType`、`ContentFormat`）。
6. **可选编辑**：调用 `EditBiddingDoc` 覆写内容。
7. **导出文件**：调用 `DownloadBiddingDoc` 获取 `Data.Url`（示例为 `.docx`）。

## 关键参数说明

### 公共参数

- `WorkspaceId`（string）：业务空间 ID，形如 `llm-az2gglkjauwnnhpq`。虽然文档标注为「非必填」，但缺失或错误会直接返回 `403 NoPermission`，实际应视为必填。
- `TaskId`（string）：贯穿整条链路的任务标识，由 `AsyncUploadTenderDoc` 首次生成。

### 上传与写作

[AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) 的入参：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| TenderDocName | string | 招标书文件名，如 `tender.pdf` |
| FileKey | string | 文件的 OSS key，形如 `oss://default/aimiaobi-service-prod/...docx` |

[AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) 的入参：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| TaskId | string | 解析阶段返回的任务 ID |
| Prompt | string | 自定义观点输入提示词 |
| CompanyKeyword | string | 投标公司名称 |

### 结果字段枚举

`GetBiddingDocInfo` 返回的核心字段取值：

- `Step`：`analysis`（解析中）、`writing`（写作中）
- `Status`：`0` waiting、`1` running、`2` success、`3` pause、`4` fail
- `ContentType`：`outline`（大纲）、`bidding`（标书正文）
- `ContentFormat`：`markdown`、`html`
- `TenderFileType`：`pdf`、`docx`

> **注意**：原始文档的 JSON 示例中把枚举值写成 `"analysis\nwriting"`、`"outline\nbidding"` 这类换行拼接形式，这是文档表格「可选值列表」被误渲染进示例的结果，并非真实返回值。实际每次调用只会返回其中一个值，解析时不要按多值字符串处理。

### 编辑与下载

`EditBiddingDoc` 需同时传 `TaskId`、`Content`、`ContentType`（`outline`/`bidding`）、`ContentFormat`（`html`/`markdown`），用于整体覆写对应类型的内容，而非增量修改。

`DownloadBiddingDoc` 仅需 `WorkspaceId` + `TaskId`，返回 `Data.Url` 指向可下载文件；该 URL 的有效期文档未说明，建议获取后立即下载，不要长期缓存。

### 任务列表分页

[ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) 支持按 `TaskName`、`TaskStatus`、`CreateTimeStart`/`CreateTimeEnd` 过滤，使用 `Current`（页码，从 1 开始）+ `Size`（默认 10）分页，总数读 `Total`。

> **注意**：`Skip`、`MaxResults`、`NextToken` 三个请求参数以及响应中的 `MaxResults`、`NextToken`、`TotalCount` 均已标记为**废弃**，新接入请统一使用 `Current`/`Size`/`Total`，不要依赖游标式分页。另外时间参数描述写作「时间戳形式」，但示例与格式说明均为 `yyyy-MM-dd HH:mm:ss` 字符串，应以字符串格式为准。

## 返回结构与错误处理

所有接口共享统一外层结构：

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

判断成功建议以 `Success == true` 为准。

> **注意**：`Code` 字段在不同接口示例中不一致——多数接口为 `successful`，而 `ListBiddingDoc` 为 `success`；`EditBiddingDoc` 的 `Message` 也返回 `successful` 而非 `success`。请勿对 `Code`/`Message` 做精确字符串匹配。

已知错误码：

| HTTP | 错误码 | 含义 | 排查方向 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action. | 检查 `WorkspaceId` 是否正确、RAM 是否授予对应 `aimiaobi:*` Action |

更多错误码参见 AiMiaoBi 2023-08-01 错误中心。

## 限制与注意事项

- **异步语义**：`AsyncUploadTenderDoc` 与 `AsyncWritingBiddingDoc` 立即返回 `TaskId`，不代表内容已生成，必须通过 `GetBiddingDocInfo` 轮询 `Status`。建议采用退避轮询，避免高频请求。
- **额度约束**：写作类操作受额度限制，`GetBiddingRemainLimitNum` 的 `ApiName` 需与实际要调用的接口名对应（示例为小驼峰 `asyncUploadTenderDoc`），额度耗尽前应提前拦截。
- **失败与暂停态**：`Status=3`（pause）与 `Status=4`（fail）需要区别处理，文档未提供恢复/重试接口，失败任务通常需重新走上传流程。
- **文件格式**：招标书支持 `pdf`、`docx`；导出示例为 `.docx`。上传前需自行将文件放入 OSS 并取得 `FileKey`，本目录不含文件上传接口。
- **调试方式**：所有接口可在 OpenAPI Explorer（产品 `AiMiaoBi`，版本 `2023-08-01`）直接运行并自动生成 SDK 示例，免去手工签名。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


