# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本页汇总百炼「妙读」（AiMiaoBi，API 版本 `2023-08-01`）基础操作类接口的调用方式与参数约定。该目录覆盖文档/书籍的上传、查询、字数统计与批量删除，是妙读摘要、脑图、问答等上层能力的前置数据准备环节。所有接口均以 `WorkspaceId`（业务空间 ID）为必填项，通过阿里云 OpenAPI 体系调用。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| UploadDoc | 文档上传（异步） | `aimiaobi:UploadDoc` | create |
| UploadBook | 书籍上传（批量） | `aimiaobi:UploadBook` | create |
| GetDocInfo | 获取单个文档信息与处理状态 | `aimiaobi:GetDocInfo` | get |
| GetFileContentLength | 获取文件字数 | `aimiaobi:GetFileContentLength` | get |
| ListDocs | 分页获取文档列表 | `aimiaobi:ListDocs` | list |
| DeleteDocs | 批量删除文档 | `aimiaobi:DeleteDocs` | delete |

完整目录见 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)。上述接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xxxxxxxx`。所有接口共用，赋值错误会直接返回 403 `NoPermission`。
- `CategoryId`（string，可选）：文档所在目录，缺省值为 `default`。上传、查询、列表接口需保持同一目录语义，否则可能查不到目标文档。

### 上传类

[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 接收 `Docs`（array&lt;object&gt;），每个元素包含：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| DocName | string | 是 | 文档名称，如 `文档1.pdf` |
| FileUrl | string | 是 | 可访问的文件 URL |
| CategoryId | string | 否 | 目录 ID，默认 `default` |

返回 `Data.DocIds`（成功入库的文档 ID 数组）与 `Data.ExistedIds`（因已存在而未能上传的文档 ID）。**去重是按文档维度进行的，重复提交不会覆盖旧文档**，需要更新内容时应先删除再上传。

[UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) 的请求结构与 UploadDoc 一致，同样返回 `DocIds` / `ExistedIds`。

> **注意**：UploadBook 文档中 `DocName`、`FileUrl` 标注为「否」（非必填），而 UploadDoc 中同名字段标注为「是」。两者请求结构相同，建议统一按必填处理，避免空值导致上传失败。此外 UploadBook 将 `ExistedIds` 描述为「错误文档 Id」，UploadDoc 描述为「因为已经存在无法上传的文档 Id」，实际语义应以后者为准。

### 查询类

[GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 入参为 `WorkspaceId` + `DocId`（均必填）+ `CategoryId`（可选）。返回体核心字段：

- `Status`（integer）：文档处理状态，**取值为 1 时表示解析完成**，方可进行摘要、脑图等后续操作；0 表示尚未就绪。
- `StatusMessage`：状态文案，如「导入成功」。
- `DocName` / `DocType` / `FileUrl` / `CategoryId`：文档元信息。
- `VideoContents`（array&lt;string&gt;）：视频类文件的语音转写文本数组。
- `PageInfo.Width` / `PageInfo.Height`：页面尺寸信息。

> **注意**：GetDocInfo 的参数表说明「状态为 1 时表示获取文档成功」，但同页 JSON 示例给出 `"Status": 0` 且 `StatusMessage` 为「导入成功」；ListDocs 示例同样是 `Status: 0` 配「导入完成」。示例与文字描述不一致，判断就绪状态请以 `Status == 1` 为准，不要依赖 `StatusMessage` 文案。

[ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) 支持按 `DocName`、`DocType`、`CategoryId`、`Statuses`（integer 数组）过滤，分页参数为 `Skip`、`MaxResults`、`NextToken`；响应返回 `Data` 列表、`TotalCount`、`MaxResults` 与下一页 `NextToken`。列表项含 `CreateTime`、`DocId`、`DocName`、`DocType`、`Status`、`StatusMessage`、`CategoryId`。

> **注意**：ListDocs 中 `CreateTime` 声明为 `long`，但示例值写作 `2024-01-04 11:46:07`（字符串形式），JSON 示例又给出 `0`；`DocId` 声明为 string 而示例中为数字 `12345`。反序列化时建议对这两个字段做宽松兼容处理。

### 其他

- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md)：入参 `WorkspaceId`（必填）、`DocName`、`FileUrl`（均可选），返回 `Data.WordNum`（long，文件字数）。该接口按文件 URL 统计，不依赖已入库的 `DocId`，可在上传前预估文本规模。
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md)：入参 `WorkspaceId` + `DocIds`（string 数组，必填），响应仅含通用字段，无逐条删除结果，需自行调用 ListDocs 校验。

## 使用方式

### 典型流程

```text
UploadDoc / UploadBook  →  拿到 DocIds
        ↓
轮询 GetDocInfo(DocId)  →  Status == 1 ?
        ↓ 是
调用摘要 / 全文脑图 / 问答总结 / 关键词抽取 / 改写等能力
        ↓
ListDocs 管理库存，DeleteDocs 清理
```

上传为**异步**接口：调用返回成功仅代表任务受理，必须循环调用 GetDocInfo 检查 `Status`，等到 1 之后再触发下游生成类接口，否则会因文档未解析完成而失败。建议采用退避轮询（如初始 2s、逐步拉长间隔）并设置超时上限。

### 调用与调试

- 各接口均可在 OpenAPI Explorer 中直接运行，免去手工计算签名，运行成功后可自动生成 SDK 代码示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/UploadDoc`。
- 生产环境建议使用对应语言的 AiMiaoBi SDK，产品代号 `AiMiaoBi`，版本 `2023-08-01`。
- RAM 用户/角色需在权限策略的 `Action` 中授予对应的 `aimiaobi:*` 权限点。

### 响应约定

所有接口返回统一信封：`RequestId`、`Code`（成功为 `successful`）、`HttpStatusCode`、`Message`、`Success`（boolean），业务数据置于 `Data`。判断成功应同时检查 `Success == true` 与 `Code == "successful"`，而非仅看 HTTP 200。

## 限制与注意事项

1. **权限错误**：全部接口共有错误码 403 `NoPermission`（`You are not authorized to perform this action.`），官方排查提示为「请检查 workspaceId 的赋值」。遇到该错误优先核对 WorkspaceId 与 RAM 授权，其余错误码参见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
2. **重复上传不覆盖**：命中已存在文档时其 ID 落入 `ExistedIds`，不会进入 `DocIds`，需显式删除后重传。
3. **目录一致性**：`CategoryId` 在上传、GetDocInfo、ListDocs 中均为可选且默认 `default`；跨目录查询时务必显式传入。
4. **分页方式混用**：ListDocs 同时提供 `Skip`/`MaxResults` 与 `NextToken` 两套分页参数，建议统一使用 `NextToken` 游标翻页，避免深翻页时 `Skip` 带来的性能与一致性问题。
5. **文件可达性**：上传与字数统计均通过 `FileUrl` 拉取文件，需保证 URL 在调用期间公网可访问且未过期。
6. **文档未给出的约束**：原始文档未说明支持的文件格式清单、单文件大小上限、批量上传条数上限及 QPS 限制，接入前建议以控制台实测或工单确认，不要按经验值硬编码。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)


