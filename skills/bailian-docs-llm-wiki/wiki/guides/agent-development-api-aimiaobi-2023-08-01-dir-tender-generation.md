# agent development api aimiaobi 2023 08 01 dir tender generation

标书生成是 AiMiaoBi（`2023-08-01`）API 下的一组接口，用于将招标文件解析为结构化信息，并异步生成、编辑和下载投标标书。整条链路由「上传解析 → 发起写作 → 轮询结果 → 编辑/下载」构成，所有接口均以 `WorkspaceId` 作为业务空间隔离维度，并通过 RAM Action `aimiaobi:<ApiName>` 授权。完整接口清单见 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md)。

## 接口总览

| 接口 | 作用 | RAM 访问级别 |
| --- | --- | --- |
| `AsyncUploadTenderDoc` | 上传并异步解析招标文档 | create |
| `GetBiddingRemainLimitNum` | 查询指定 API 的剩余调用额度 | get |
| `AsyncWritingBiddingDoc` | 基于解析结果异步发起标书写作 | create |
| `GetBiddingDocInfo` | 查询单个任务的阶段、状态与内容 | get |
| `EditBiddingDoc` | 覆盖写入大纲或标书正文 | update |
| `DownloadBiddingDoc` | 获取标书文件的下载 URL | get |
| `ListBiddingDoc` | 分页列出标书写作任务 | list |

所有接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 典型调用流程

1. **额度检查（可选）**：调用 `GetBiddingRemainLimitNum`，传入 `ApiName`（如 `asyncUploadTenderDoc`），返回 `Data.RemainNum` 表示剩余可用次数。建议在批量任务前先做校验。
2. **上传招标文档**：调用 [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md)，传入 `FileKey`（OSS Key）与 `TenderDocName`，返回 `Data.TaskId`。该 TaskId 贯穿后续所有接口。
3. **等待解析完成**：轮询 `GetBiddingDocInfo`，直到 `Step` 从 `analysis` 进入可写作阶段、`Status` 为 `2`（success）。
4. **发起写作**：调用 [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md)，携带同一 `TaskId`、`CompanyKeyword`（投标公司名称）和可选 `Prompt`（自定义观点输入）。
5. **获取结果**：继续轮询 `GetBiddingDocInfo`，读取 `Content` / `ContentType` / `ContentFormat`。
6. **人工修订**：用 `EditBiddingDoc` 提交修改后的 `Content`，需同时指定 `ContentType` 与 `ContentFormat`。
7. **导出**：调用 `DownloadBiddingDoc` 获取 `Data.Url`（示例为 `.docx` 文件链接）。

## 关键参数

### 公共参数

- `WorkspaceId`（string）：业务空间 ID，形如 `llm-az2gglkjauwnnhpq`。虽然文档标注为「非必填」，但缺失或错误会触发 `403 NoPermission`。
- `TaskId`（string）：任务唯一标识，由 `AsyncUploadTenderDoc` 首次返回。

> **注意**：各接口对 `TaskId` 的示例值格式不一致——`AsyncUploadTenderDoc` / `AsyncWritingBiddingDoc` 返回 32 位十六进制串（`3f7045e099474ba28ceca1b4eb6d6e21`），而 `GetBiddingDocInfo` / `DownloadBiddingDoc` 的请求示例使用 UUID（`7AA2AE16-D873-5C5F-9708-15396C382EB1`），`DownloadBiddingDoc` 的响应示例又为 `111_Default_20250708142918`。实现时应把 `TaskId` 当作不透明字符串原样透传，不要做格式校验或自行拼接。

### 任务状态与阶段

`GetBiddingDocInfo` 与 `ListBiddingDoc` 共用同一套枚举：

| 字段 | 取值 |
| --- | --- |
| `Status` / `TaskStatus` | `0` waiting、`1` running、`2` success、`3` pause、`4` fail |
| `Step` / `TaskStep` | `analysis`（解析）、`writing`（写作） |
| `ContentType` | `outline`（大纲）、`bidding`（标书正文） |
| `ContentFormat` | `markdown`、`html` |
| `TenderFileType` | `pdf`、`docx` |

> **注意**：原始文档中这些字段的示例值以换行分隔多个候选值（如 `"analysis\nwriting"`、`"markdown\nhtml"`），这是枚举说明的排版方式，并非实际返回内容。真实响应只会返回其中一个值。

### 内容读写

`GetBiddingDocInfo` 返回的 `Content` 为纯文本正文，配合 `ContentFormat` 决定渲染方式；`TenderDocUrl` 指向原始招标书。`EditBiddingDoc` 的 `Content` 为整体覆盖式写入，需明确区分是在改 `outline` 还是 `bidding`，避免把大纲写进正文。

### 列表分页

[ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) 支持按 `TaskName`、`TaskStatus`、`CreateTimeStart` / `CreateTimeEnd` 过滤，使用 `Current`（页码，从 1 起）+ `Size`（默认 10）分页，响应中以 `Total` 表示总记录数。

> **注意**：`Skip`、`MaxResults`、`NextToken`（请求）以及 `MaxResults`、`NextToken`、`TotalCount`（响应）均已标记为**废弃**，请勿使用游标式分页逻辑，统一改用 `Current` / `Size` / `Total`。

> **注意**：时间参数描述为「时间戳形式」，但示例值与响应格式均为 `yyyy-MM-dd HH:mm:ss`（如 `2023-03-18 02:00:00`）。以示例的日期字符串格式为准。此外响应中的创建时间字段名为 `CreateTimeStart`，与请求侧的「起始范围」语义重名，读取时应理解为该任务的创建时间。

## 返回结构与错误处理

除 `ListBiddingDoc` 外，各接口返回结构统一为：

```json
{
  "RequestId": "...",
  "HttpStatusCode": 200,
  "Message": "success",
  "Success": true,
  "Code": "successful",
  "Data": { "TaskId": "..." }
}
```

判断成功应同时检查 `Success == true` 与 `HttpStatusCode == 200`，不要仅依赖 `Code`。

> **注意**：`Code` 的成功取值在不同接口间不一致——多数接口为 `successful`，而 `ListBiddingDoc` 为 `success`；`EditBiddingDoc` 的 `Message` 成功值也是 `successful` 而非 `success`。硬编码字符串比较会导致误判。

已知错误码：

| HTTP | 错误码 | 说明 |
| --- | --- | --- |
| 403 | `NoPermission` | 无权限，优先检查 `WorkspaceId` 赋值及 RAM 策略中是否授予对应 `aimiaobi:*` Action |

更多错误码参见 AiMiaoBi `2023-08-01` 的错误中心。

## 限制与注意事项

- **异步语义**：`AsyncUploadTenderDoc` 与 `AsyncWritingBiddingDoc` 立即返回 `TaskId`，不代表任务完成。必须通过 `GetBiddingDocInfo` 轮询 `Status`，并对 `3`（pause）、`4`（fail）做分支处理，建议采用退避轮询而非固定高频请求。
- **额度约束**：写作类接口受配额限制，`GetBiddingRemainLimitNum` 的 `ApiName` 需与实际要调用的接口名对应（示例采用首字母小写的驼峰形式 `asyncUploadTenderDoc`，与 OpenAPI 的 `AsyncUploadTenderDoc` 大小写不同）。
- **文件来源**：`FileKey` 为 OSS Key（形如 `oss://default/aimiaobi-service-prod/...`），需先将招标文件上传至平台指定的 OSS 路径，接口本身不接受二进制流。
- **下载链接时效**：`DownloadBiddingDoc` 返回的是文件 URL，应在获取后尽快下载，不要长期缓存。
- **参数必填性**：文档中所有请求参数均标注「否」，但从错误码与业务语义看，`WorkspaceId`、`TaskId`、`FileKey` 在实际调用中是必需的，不应据此省略。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


