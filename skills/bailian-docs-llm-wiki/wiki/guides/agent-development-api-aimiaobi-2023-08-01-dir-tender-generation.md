# agent development api aimiaobi 2023 08 01 dir tender generation

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中「标书生成」目录下的 7 个接口，覆盖招标文档解析、标书异步写作、结果查询、内容编辑、文件下载、任务列表与额度查询。整条链路为**异步任务模型**：先上传招标书获得 `TaskId`，再触发写作，随后轮询结果并可编辑/导出。接口清单见 [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md)。

## 功能与接口清单

产品名 `AiMiaoBi`，API 版本 `2023-08-01`，RAM 权限前缀 `aimiaobi:`。所有接口均**不支持资源级授权**（资源类型为「全部资源」），无条件关键字与关联操作。

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| AsyncUploadTenderDoc | 招标文档解析（异步） | `aimiaobi:AsyncUploadTenderDoc` | create |
| AsyncWritingBiddingDoc | 标书写作（异步） | `aimiaobi:AsyncWritingBiddingDoc` | create |
| GetBiddingDocInfo | 查询写作结果与任务状态 | `aimiaobi:GetBiddingDocInfo` | get |
| EditBiddingDoc | 覆盖/编辑标书内容 | `aimiaobi:EditBiddingDoc` | update |
| DownloadBiddingDoc | 获取标书文件下载 URL | `aimiaobi:DownloadBiddingDoc` | get |
| ListBiddingDoc | 分页列出写作任务 | `aimiaobi:ListBiddingDoc` | list |
| GetBiddingRemainLimitNum | 查询剩余额度 | `aimiaobi:GetBiddingRemainLimitNum` | get |

> **注意**：原始文档的授权说明章节将访问级别定义为「写入（Write）/读取（Read）/列出（List）」，但各接口表格实际取值为 `create`/`get`/`update`/`list`。编写 RAM 策略时以表格中的 Action 名称为准，访问级别字段仅作分类参考。

文档未暴露模型选择参数（无 `ModelId`、温度等），模型与生成策略由服务端内部编排，调用方只能通过 `Prompt`、`CompanyKeyword` 影响输出。

## 典型调用流程

```text
1. AsyncUploadTenderDoc(FileKey, TenderDocName)  ->  TaskId
2. GetBiddingDocInfo(TaskId)  轮询 Step=analysis 完成
3. AsyncWritingBiddingDoc(TaskId, Prompt, CompanyKeyword)
4. GetBiddingDocInfo(TaskId)  轮询 Status=2(success)，取 Content
5. EditBiddingDoc(TaskId, Content, ContentType, ContentFormat)   # 可选
6. DownloadBiddingDoc(TaskId)  ->  Data.Url（.docx）
```

要点：

- **同一个 `TaskId` 贯穿全链路**，解析、写作、查询、编辑、下载都以它为主键，不要为写作阶段另建任务。
- 上传前需先把招标书放到 OSS，`FileKey` 传 `oss://...` 形式的对象 key，而不是公网 URL。参见 [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md)。
- 写作前建议用 `GetBiddingRemainLimitNum` 检查额度，`ApiName` 传对应接口名（示例值为 `asyncUploadTenderDoc`，首字母小写）。
- 批量管理任务用 `ListBiddingDoc` 按状态/时间筛选，再对单个 `TaskId` 调 `GetBiddingDocInfo`。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 业务空间 ID，形如 `llm-az2gglkjauwnnhpq`；所有接口都有该参数 |
| TaskId | string | 任务唯一 ID，除上传/列表/额度接口外均需传入 |

> **注意**：所有接口的请求参数在原文中「必填」一列均标为「否」，但 `WorkspaceId` 缺失或错误会直接返回 403 `NoPermission`（错误描述明确为「请检查 workspaceId 的赋值」），`TaskId` 同理是查询/编辑/下载的定位键。实际集成时应把这两个参数当作必填处理。

### 任务状态与阶段

`GetBiddingDocInfo` 与 `ListBiddingDoc` 共用同一套枚举：

- `Status` / `TaskStatus`（integer）：`0` waiting、`1` running、`2` success、`3` pause、`4` fail。
- `Step` / `TaskStep`（string）：`analysis`（招标书解析）、`writing`（标书写作）。

轮询逻辑建议：`Status=1` 继续等待，`Status=2` 且 `Step=writing` 才视为写作完成，`Status=3`（pause）需人工介入，`Status=4` 走失败重试。字段定义见 [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md)。

> **注意**：`GetBiddingDocInfo` 返回示例中 `Step` 为 `"analysis\nwriting"`、`ContentType` 为 `"outline\nbidding"`、`ContentFormat` 为 `"markdown\nhtml"`、`TenderFileType` 为 `"pdf\ndocx"`。这些换行是文档把**候选枚举值**塞进示例值造成的，不是真实返回内容。实际返回为单个值，解析时不要按换行拆分处理。

### 内容与格式

| 参数 | 取值 | 出现位置 |
| --- | --- | --- |
| ContentType | `outline`（大纲）/ `bidding`（标书正文） | GetBiddingDocInfo 返回、EditBiddingDoc 请求 |
| ContentFormat | `markdown` / `html` | 同上 |
| TenderFileType | `pdf` / `docx` | GetBiddingDocInfo 返回（招标书原始文件类型） |
| Content | string，标书文本 | GetBiddingDocInfo 返回、EditBiddingDoc 请求 |

`EditBiddingDoc` 是**整段内容提交**语义：传入 `Content` + `ContentType` + `ContentFormat`，返回仅含 `TaskId`，无版本号或差异信息。编辑大纲与编辑正文需分别用 `ContentType=outline` / `bidding` 调用。详见 [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md)。

### 写作输入

`AsyncWritingBiddingDoc` 除 `WorkspaceId`、`TaskId` 外提供两个可选输入：

- `Prompt`：自定义观点/要求的提示词。
- `CompanyKeyword`：投标公司名称，用于在标书中代入主体信息。

### 列表分页

`ListBiddingDoc` 使用**页码分页**：请求 `Current`（当前页，默认从 1 起）、`Size`（每页条数，默认 10）；返回 `Current`、`Size`、`Total`（总记录数）与 `Data` 数组。筛选项为 `TaskName`、`TaskStatus`、`CreateTimeStart`、`CreateTimeEnd`。

> **注意**：`Skip`、`MaxResults`、`NextToken`（请求）以及 `MaxResults`、`NextToken`、`TotalCount`（返回）在原文中已明确标注**废弃**，新代码不要使用 Token 分页逻辑，统一用 `Current`/`Size`/`Total`。

> **注意**：`CreateTimeStart` / `CreateTimeEnd` 的描述写的是「时间戳形式」，但示例值与返回格式均为 `yyyy-MM-dd HH:mm:ss`（如 `2023-03-18 02:00:00`）。以示例的日期时间字符串格式为准；另外返回体中的 `CreateTimeStart` 被描述为「创建时间-开始范围」，与请求侧的筛选条件同名，语义存在混淆，建议实测确认后再依赖该字段。

## 返回结构与错误处理

所有接口返回统一信封：`RequestId`、`HttpStatusCode`、`Code`、`Message`、`Success`、`Data`。判定成功应以 `Success == true` 为主，不要字符串匹配 `Code`。

> **注意**：`Code` 的示例值在不同接口间不一致——多数接口为 `successful`，而 `ListBiddingDoc` 为 `success`；`EditBiddingDoc` 的 `Message` 示例也是 `successful` 而非 `success`。这些是文档示例的不统一，业务判断请依赖 `Success` 与 `HttpStatusCode`。

已列出的错误码只有一个：

| HTTP | 错误码 | 错误信息 | 排查方向 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action. | 检查 `WorkspaceId` 是否正确、RAM 是否授予对应 `aimiaobi:*` Action |

更多错误码见 AiMiaoBi 2023-08-01 错误中心。

## 使用方式

- **在线调试**：每个接口都可在 OpenAPI Explorer 直接运行（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ApiName>`），免手工签名，并可自动生成 SDK 示例代码。
- **SDK 调用**：按产品 `AiMiaoBi`、版本 `2023-08-01` 选择对应语言 SDK；异步接口返回后立即拿 `Data.TaskId`，不要阻塞等待内容。
- **额度前置校验**：`GetBiddingRemainLimitNum` 返回 `Data.RemainNum`（integer）。额度不足时应在触发解析/写作前拦截，避免产生失败任务。接口语义见 [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md)。
- **文件导出**：`DownloadBiddingDoc` 返回 `Data.Url`（示例为 `https://www.example.com/aaa.docx`）与 `Data.TaskId`（示例形如 `111_Default_20250708142918`）。该接口只给链接、不返回文件流，需自行发起 HTTP GET 下载；文档未说明链接有效期，建议获取后立即下载，不要长期缓存。参见 [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md)。

## 限制与注意事项

1. **异步 + 轮询**：解析与写作均为异步，无回调/Webhook 参数，需自行实现轮询与退避；文档未给出轮询间隔与超时上限，建议指数退避并设置总超时。
2. **额度受限**：写作/解析消耗额度，`RemainNum` 为 0 时应停止提交；额度粒度（按次/按文档）文档未说明。
3. **输入依赖 OSS**：`FileKey` 必须是平台可访问的 osskey，`TenderDocName` 建议带正确扩展名（`pdf`/`docx`），与 `TenderFileType` 枚举保持一致。
4. **编辑无并发保护**：`EditBiddingDoc` 无版本号/If-Match 参数，多端同时编辑会互相覆盖，需在应用层加锁。
5. **废弃字段勿用**：`ListBiddingDoc` 的 Token 分页相关字段已废弃（见上文注意）。
6. **权限最小化**：由于不支持资源级授权，RAM 策略只能按 Action 粒度控制（如只给 `GetBiddingDocInfo`/`DownloadBiddingDoc` 做只读角色），无法按 `WorkspaceId` 做资源隔离，跨空间隔离需在业务层实现。
7. **文档未覆盖的内容**：招标书大小/页数上限、支持的语言、写作耗时区间、`Status=3`（pause）的恢复方式均未在这批文档中定义，集成前需实测或另行确认。

## 来源文档

- [标书生成](../../raw/_short/api-aimiaobi-2023-08-01-dir-tender-generation-ca1e7a54275d01f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tender-generation)
- [GetBiddingRemainLimitNum - 获得标书写作剩余额度](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingremainlimitnum-3d1bd6af4806959d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingremainlimitnum)
- [GetBiddingDocInfo - 获得标书写作结果](../../raw/_short/api-aimiaobi-2023-08-01-getbiddingdocinfo-2fba9aa02ef96557.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getbiddingdocinfo)
- [AsyncUploadTenderDoc - 招标文档解析](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadtenderdoc-c44972bda9d77b18.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadtenderdoc)
- [DownloadBiddingDoc - 下载标书文件](../../raw/_short/api-aimiaobi-2023-08-01-downloadbiddingdoc-635cd728381c2cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-downloadbiddingdoc)
- [EditBiddingDoc - 编辑标书内容](../../raw/_short/api-aimiaobi-2023-08-01-editbiddingdoc-8f9a8217921fd807.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editbiddingdoc)
- [AsyncWritingBiddingDoc - 标书写作](../../raw/_short/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc-2448bdba888d3b83.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncwritingbiddingdoc)
- [ListBiddingDoc - 列出标书写作任务](../../raw/_short/api-aimiaobi-2023-08-01-listbiddingdoc-ca714519e77804be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc)


