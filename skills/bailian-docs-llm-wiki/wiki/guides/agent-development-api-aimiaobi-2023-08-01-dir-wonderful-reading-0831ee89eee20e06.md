# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本页汇总百炼「妙读」（AiMiaoBi，API 版本 `2023-08-01`）**基础操作类** 目录下的 6 个 OpenAPI 接口，覆盖文档/书籍的上传、查询、字数统计与批量删除。这些接口是妙读上层能力（文档摘要、全文脑图、问答总结、关键词抽取、改写等）的前置数据准备环节：先把文件导入业务空间并等待解析完成，再调用生成类接口。完整接口目录见 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)。

## 接口清单与能力

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| `UploadDoc` | 上传文档（异步解析） | `aimiaobi:UploadDoc` | create |
| `UploadBook` | 上传书籍（批量文档） | `aimiaobi:UploadBook` | create |
| `GetDocInfo` | 查询单个文档信息与解析状态 | `aimiaobi:GetDocInfo` | get |
| `GetFileContentLength` | 获取文件字数（无需先入库） | `aimiaobi:GetFileContentLength` | get |
| `ListDocs` | 分页/条件查询文档列表 | `aimiaobi:ListDocs` | list |
| `DeleteDocs` | 批量删除文档 | `aimiaobi:DeleteDocs` | delete |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共参数

- `WorkspaceId`（string，**必填**）：百炼业务空间唯一标识，形如 `llm-2setzb9x4ewsd`。所有接口都必须传，取值错误会直接返回 403 `NoPermission`。
- `CategoryId`（string，选填）：文档所在目录，缺省为 `default`。上传、查询、列表接口需保持同一目录语义，否则可能查不到目标文档。

### 上传类：UploadDoc / UploadBook

两者请求结构一致：`WorkspaceId` + `Docs`（`array<object>`，必填），数组元素字段为 `DocName`、`FileUrl`、`CategoryId`。

- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 中 `DocName`、`FileUrl` 均为**必填**。
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) 中这两个字段标注为**选填**。

> **注意**：`UploadBook` 与 `UploadDoc` 对 `DocName`/`FileUrl` 的必填性描述不一致。工程实践中建议两者都按必填处理（文件名需带扩展名，如 `文档1.pdf`；`FileUrl` 需为可公网访问的下载地址），以避免服务端解析失败。

返回体统一包含：

- `Data.DocIds`：成功入库的文档 ID 数组，后续 `GetDocInfo`/`DeleteDocs` 使用。
- `Data.ExistedIds`：因文档已存在而未重复入库的 ID 数组。

> **注意**：`UploadBook` 文档把 `ExistedIds` 描述为「错误文档 Id」，而 `UploadDoc` 明确为「因为已经存在无法上传的文档 Id」。应以「已存在（去重）」语义理解，不要把它当作解析失败列表；重复上传同一文件不会报错，但也不会产生新 DocId。

### 查询类：GetDocInfo

请求：`WorkspaceId`、`DocId`（必填）、`CategoryId`（选填）。返回 `Data` 主要字段：

| 字段 | 说明 |
| --- | --- |
| `DocName` / `DocType` / `FileUrl` | 文档名、类型（如 `pdf`）、源文件地址 |
| `Status` | 解析状态，`1` 表示解析完成，可执行摘要/脑图等操作 |
| `StatusMessage` | 状态文案，如「导入成功」 |
| `VideoContents` | 视频类文件的语音转写文本数组 |
| `PageInfo.Width` / `Height` | 页面尺寸信息 |

> **注意**：[GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 的参数说明写明「状态为 1 表示获取文档成功」，但同页返回示例中 `Status` 为 `0` 且 `StatusMessage` 为「导入成功」；`ListDocs` 示例同样是 `Status: 0` + 「导入完成」。示例与语义描述存在冲突，判断就绪请以 `Status == 1` 为准（与 `UploadDoc` 接口说明一致），不要依赖 `StatusMessage` 文案。

### 列表类：ListDocs

过滤参数：`DocName`、`DocType`、`CategoryId`、`Statuses`（`array<integer>`，按状态批量筛选）。
分页参数：`Skip`（跳过 n 条）、`MaxResults`、`NextToken`；返回 `Data`（文档数组）、`TotalCount`、`MaxResults`、`NextToken`。

> **注意**：`Skip` 偏移分页与 `NextToken` 游标分页同时存在，文档未说明二者组合规则。建议单次遍历只选用一种方式（推荐 `NextToken` 游标翻页，直到返回为空），避免混用导致漏读或重复。另外 `CreateTime` 声明为 `long`，但参数示例给出的是 `2024-01-04 11:46:07` 字符串、JSON 示例中为 `0`；`DocId` 声明为 `string` 而示例中为数字 `12345`。解析响应时请对这两个字段做兼容处理。

### 字数统计：GetFileContentLength

请求仅需 `WorkspaceId` + `DocName` / `FileUrl`（均选填，实际应至少提供 `FileUrl`），返回 `Data.WordNum`（long）。该接口不依赖 `DocId`，可在入库前预估文档规模。详见 [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md)。

### 删除类：DeleteDocs

请求：`WorkspaceId` + `DocIds`（`array<string>`，必填）。返回体无 `Data`，仅 `Code`/`Success`/`Message` 等公共字段，不返回逐条删除结果，需自行调用 `ListDocs` 复核。

## 使用方式

### 标准调用链

```text
（可选）GetFileContentLength  # 预估字数
        ↓
UploadDoc / UploadBook       # 取 Data.DocIds，注意 ExistedIds
        ↓
GetDocInfo 轮询               # 直到 Status == 1
        ↓
摘要 / 全文脑图 / 问答总结 / 关键词抽取 / 改写等生成类接口
        ↓
ListDocs 盘点 → DeleteDocs 清理
```

`UploadDoc` 为**异步**接口：调用成功仅代表任务受理，必须用 `GetDocInfo` 循环检查状态，`Status == 1` 后才能调用下游生成能力。建议采用退避轮询（如 2s 起、逐步放大间隔并设置总超时），避免高频打点。

### 调试与 SDK

各接口均可在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 示例代码，例如：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/UploadDoc`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFileContentLength`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListDocs`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteDocs`

### 响应判定

统一响应包封为 `RequestId`、`Code`（成功为 `successful`）、`HttpStatusCode`、`Message`、`Success`、`Data`。判定成功建议同时校验 `Success == true` 与 `Code == "successful"`，不要只看 HTTP 200；批量上传还需检查 `ExistedIds` 是否为空以确认全部为新入库文档。

## 限制与注意事项

- **权限**：所有接口不支持资源级授权，需在 RAM 策略中按 `aimiaobi:<Action>` 授予「全部资源」权限。6 个接口共同的错误码为 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`），排查首选项是 `WorkspaceId` 是否写错或跨空间。更多错误码见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **文件来源**：上传走 `FileUrl` 拉取模式，需保证 URL 可被服务端访问且在解析期间有效；`DocName` 建议保留真实扩展名，便于 `DocType` 正确识别。
- **目录隔离**：`CategoryId` 默认 `default`；上传时指定了自定义目录，则 `GetDocInfo`/`ListDocs` 也应带上同一 `CategoryId`。
- **去重语义**：重复文件会落入 `ExistedIds`，不会生成新 `DocId`；需要重新解析时应先 `DeleteDocs` 再上传。
- **删除不可逆**：`DeleteDocs` 为批量硬删除且无逐条结果返回，调用前务必确认 `DocIds` 来源正确。
- **文档未覆盖项**：本目录文档未给出支持的文件格式清单、单文件大小/页数上限、`Docs` 数组长度上限、QPS 与轮询频率限制。这些约束需以控制台说明或实际接口返回为准，压测前建议先小批量验证。
- **版本变更**：`GetDocInfo` 提供[变更历史](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/GetDocInfo#workbench-doc-change-demo)，字段语义（尤其 `Status`）可能随版本调整，升级前请复核。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)


