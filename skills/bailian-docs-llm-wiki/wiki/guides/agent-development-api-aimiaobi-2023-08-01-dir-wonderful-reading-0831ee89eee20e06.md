# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本页汇总 AiMiaoBi（`2023-08-01`）「妙读 - 基础操作类」目录下的全部 API，覆盖文档/书籍上传、文档信息查询、字数统计、列表分页与批量删除。这些接口是妙读能力（摘要、全文脑图、问答总结、关键词抽取、改写等）的前置数据准备层：先把文件导入业务空间并等待解析完成，再调用上层生成类接口。完整目录见 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)。

## 接口总览

| API | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| UploadDoc | 异步上传文档（支持批量） | `aimiaobi:UploadDoc` | create |
| UploadBook | 上传书籍（支持批量） | `aimiaobi:UploadBook` | create |
| GetDocInfo | 查询单个文档的解析状态与元信息 | `aimiaobi:GetDocInfo` | get |
| GetFileContentLength | 获取文件字数 | `aimiaobi:GetFileContentLength` | get |
| ListDocs | 分页获取文档列表 | `aimiaobi:ListDocs` | list |
| DeleteDocs | 批量删除文档 | `aimiaobi:DeleteDocs` | delete |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 公共约定

- **WorkspaceId**：所有接口必填，取值为百炼业务空间 ID（形如 `llm-xxxxxxxx`）。取值错误会直接返回 `403 NoPermission`。
- **CategoryId**：文档所在目录，不传时默认为 `default`。上传、查询、列表三处需保持一致，否则可能查不到目标文档。
- **统一响应结构**：`RequestId`、`Code`（成功为 `successful`）、`Message`、`HttpStatusCode`、`Success`、`Data`。判断成功建议同时校验 `Success == true` 与 `Code == "successful"`。
- **调试方式**：可在 OpenAPI Explorer 中直接运行，免签名计算并自动生成 SDK 示例代码，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/UploadDoc`。

## 核心流程：上传 → 轮询 → 使用

[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 明确说明：**上传是异步调用**，返回成功仅代表任务已受理。必须用 `GetDocInfo` 循环检查 `Status`，当 `Status == 1` 时才表示文档解析完成，方可进行摘要、全文脑图、问答内容总结、关键词抽取、改写等后续操作。

推荐调用顺序：

1. （可选）`GetFileContentLength` 预估字数，做长度/成本前置校验。
2. `UploadDoc` 或 `UploadBook` 提交文件 URL，拿到 `Data.DocIds`。
3. 对每个 `DocId` 轮询 `GetDocInfo`，直到 `Status == 1`；失败时读取 `StatusMessage`。
4. 调用上层妙读生成类接口。
5. 用 `ListDocs` 做资产盘点，用 `DeleteDocs` 清理。

### 上传参数对比

| 参数 | UploadDoc | UploadBook |
| --- | --- | --- |
| WorkspaceId | 必填 | 必填 |
| Docs | 必填，`array<object>` | 必填，`array<object>` |
| Docs[].DocName | **必填** | 非必填 |
| Docs[].FileUrl | **必填** | 非必填 |
| Docs[].CategoryId | 非必填，默认 `default` | 非必填 |

两者返回结构一致：

```json
{
  "Code": "successful",
  "Data": {
    "DocIds": ["aaaxxx"],
    "ExistedIds": ["ccccc"]
  },
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

- `DocIds`：本次成功受理的文档 ID。
- `ExistedIds`：因已存在而无法重复上传的文档 ID。批量上传时应逐个比对这两个数组，不要仅凭 `Success` 判定全部入库。

> **注意**：`UploadBook` 的返回字段说明把 `ExistedIds` 写作「错误文档 Id」，而 [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 定义为「因为已经存在无法上传的文档 Id」。二者语义不同，按 UploadDoc 的「重复文档」理解更贴合字段名，实际以联调结果为准。

## 关键参数与返回字段

### GetDocInfo

请求：`WorkspaceId`（必填）、`DocId`（必填）、`CategoryId`（可选）。

返回 `Data` 主要字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| DocName / DocType | string | 文档名称、类型（如 `pdf`） |
| FileUrl | string | 文件地址 |
| Status | integer | 解析状态，`1` 表示可进入后续生成操作 |
| StatusMessage | string | 状态描述，如「导入成功」 |
| VideoContents | array\<string\> | 视频中的语音转写文本数组 |
| CategoryId | string | 所在目录 |
| PageInfo.Width / Height | integer | 页面宽高 |

`VideoContents` 的存在说明妙读输入不限于纯文本文档，音视频文件的语音内容也会被提取。

> **注意**：[GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 的字段描述称「状态为 1 时表示获取文档成功」，但同页 JSON 示例给出的是 `"Status": 0` 且 `StatusMessage` 为「导入成功」；`ListDocs` 示例同样是 `Status: 0` + 「导入完成」。示例与文字描述互相矛盾，**请以 `Status == 1` 作为就绪判据**，不要依赖 `StatusMessage` 文案。

### GetFileContentLength

请求：`WorkspaceId`（必填）、`DocName`（可选）、`FileUrl`（可选）。返回 `Data.WordNum`（long），即文件字数。

该接口按文件名/文件 URL 取数，而非 `DocId`，因此可在上传前调用。两个业务参数在文档中均标为非必填，实际至少需要提供可定位文件的 `FileUrl`。

### ListDocs

请求参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 必填 |
| DocName / DocType | string | 按名称、类型过滤 |
| CategoryId | string | 按目录过滤 |
| Statuses | array\<integer\> | 按状态集合过滤 |
| Skip | integer | 跳过 n 条，偏移分页 |
| MaxResults | integer | 单页最大条数 |
| NextToken | string | 游标分页 token |

返回：`Data`（文档对象数组，含 `CreateTime`、`DocId`、`DocName`、`DocType`、`Status`、`StatusMessage`、`CategoryId`）、`TotalCount`、`MaxResults`、`NextToken`。

分页建议优先使用 `NextToken` 游标方式：首次不传，后续把上一次响应的 `NextToken` 回传，直到其为空；`Skip` 适合固定偏移的场景，深翻页时性能与一致性较差。

> **注意**：`ListDocs` 中 `CreateTime` 声明为 `long`，但示例值写成 `2024-01-04 11:46:07`（字符串日期），JSON 示例又给出 `0`；`DocId` 声明为 `string`，示例中却是数字 `12345`。反序列化时请对这两个字段做兼容处理（时间戳/日期字符串、数字/字符串），避免强类型 SDK 报错。

### DeleteDocs

请求：`WorkspaceId`（必填）、`DocIds`（必填，`array<string>`）。响应不含 `Data`，仅返回通用状态字段。删除为不可逆操作，批量调用前建议先用 `ListDocs` 确认 ID 集合。

## 限制与注意事项

- **异步就绪门槛**：未完成解析（`Status != 1`）就调用摘要/脑图/问答等接口会失败，务必实现带超时与退避的轮询逻辑。
- **去重语义**：同一文件重复上传会落入 `ExistedIds` 而非报错，需要业务侧自行处理幂等。
- **权限粒度粗**：全部接口只支持「全部资源」级授权，无法按文档或目录做 RAM 隔离；多租户场景需在应用层用 `WorkspaceId` + `CategoryId` 自行隔离。
- **错误码**：文档中各接口仅列出 `403 NoPermission`（提示检查 `workspaceId`），其余错误需查阅 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **文件规格未定义**：本组文档未给出支持的格式清单、单文件大小上限与批量条数上限，示例仅出现 `pdf`。生产接入前请通过实测或小批量灰度确认边界。
- **版本稳定性**：接口变更以官方[变更历史](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/GetDocInfo#workbench-doc-change-demo)为准，字段新增时保持宽松解析。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)


