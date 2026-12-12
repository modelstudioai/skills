# agent development api aimiaobi 2023 08 01 dir wonderful reading 0831ee89eee20e06

本页汇总 AiMiaoBi（2023-08-01 版本）「妙读-基础操作类」目录下的 6 个 OpenAPI 接口，覆盖文档/书籍上传、文档信息查询、字数统计、列表查询与批量删除。这些接口是妙读能力（摘要、全文脑图、问答总结、关键词抽取、改写等）的前置数据准备层：先把文件导入业务空间并等待解析完成，再调用上层能力接口。

## 接口清单

依据 [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md)，该目录包含：

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| UploadDoc | 文档上传（异步） | `aimiaobi:UploadDoc` | create |
| UploadBook | 书籍上传 | `aimiaobi:UploadBook` | create |
| GetDocInfo | 查询单个文档信息与解析状态 | `aimiaobi:GetDocInfo` | get |
| GetFileContentLength | 获取文件字数 | `aimiaobi:GetFileContentLength` | get |
| ListDocs | 分页获取文档列表 | `aimiaobi:ListDocs` | list |
| DeleteDocs | 批量删除文档 | `aimiaobi:DeleteDocs` | delete |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-2setzb9x4ewsd`。所有接口都必须传入，传错会直接返回 403 `NoPermission`。
- `CategoryId`（string，选填）：文档所在目录，不传时默认 `default`。上传、查询、列表接口需保持同一目录语义，否则可能查不到文档。
- 公共返回字段：`Code`（内部错误码，成功为 `successful`）、`HttpStatusCode`、`Message`、`RequestId`、`Success`。判断成功建议同时校验 `Success == true` 与 `Code == "successful"`。

### UploadDoc / UploadBook

请求体核心是 `Docs`（array&lt;object&gt;，必填），每个元素包含：

| 字段 | 类型 | UploadDoc | UploadBook | 说明 |
| --- | --- | --- | --- | --- |
| DocName | string | 必填 | 选填 | 文档名称，如 `文档1.pdf` |
| FileUrl | string | 必填 | 选填 | 可公网访问的文件 URL |
| CategoryId | string | 选填 | 选填 | 目录 ID，默认 `default` |

返回 `Data.DocIds`（成功导入的文档 ID 数组）与 `Data.ExistedIds`（未能上传的文档 ID 数组）。

> **注意**：[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 将 `ExistedIds` 定义为「因为已经存在无法上传的文档 Id」，而 [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) 将其笼统描述为「错误文档 Id」。实现时按「重复/已存在导致跳过」处理，并对该数组做告警而非直接失败；同时注意 UploadBook 的 `DocName`/`FileUrl` 标注为选填，但实际缺失将无法定位文件，建议按必填传入。

### GetDocInfo

请求：`WorkspaceId`（必填）、`DocId`（必填）、`CategoryId`（选填）。

返回 `Data` 主要字段：

- `DocName` / `DocType`（如 `pdf`）/ `FileUrl` / `CategoryId`
- `Status`（integer）：解析任务状态
- `StatusMessage`：状态描述，如「导入成功」
- `VideoContents`（array&lt;string&gt;）：视频文件中的语音转写文本
- `PageInfo.Width` / `PageInfo.Height`：页面尺寸

> **注意**：`Status` 的文字说明为「1 和 0，当状态为 1 时表示获取文档成功」，但 [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) 与 ListDocs 的返回示例中 `Status` 均为 `0` 且 `StatusMessage` 为「导入成功/导入完成」，示例与语义描述不一致。以接口说明中的「`Status == 1` 才可进行后续操作」为准，示例值不要作为判断依据；联调时建议打印实际返回值确认。

### GetFileContentLength

请求：`WorkspaceId`（必填）、`DocName`（选填）、`FileUrl`（选填）；返回 `Data.WordNum`（long，文件字数，如 `1024`）。

> **注意**：`DocName` 与 `FileUrl` 在文档中均标为「否」，但接口需要据此定位文件，实际调用应至少提供 `FileUrl`。该接口用于上传前预估篇幅，不依赖 `DocId`。

### ListDocs

请求过滤与分页参数：`DocName`、`DocType`、`CategoryId`、`Statuses`（array&lt;integer&gt;，按状态过滤）、`Skip`（跳过条数）、`MaxResults`（单页最大条数）、`NextToken`（下一页令牌）。

返回：`Data`（文档数组，含 `DocId`、`DocName`、`DocType`、`Status`、`StatusMessage`、`CategoryId`、`CreateTime`）、`MaxResults`、`NextToken`、`TotalCount`。

> **注意**：ListDocs 同时提供 `Skip` 偏移分页与 `NextToken` 游标分页两套机制，文档未说明二者能否混用，建议二选一（推荐 `MaxResults` + `NextToken` 循环直到 `NextToken` 为空）。另外 `CreateTime` 声明为 `long`，但示例值写成 `2024-01-04 11:46:07` 字符串、示例中 `CreateTime` 又为 `0`；`DocId` 声明为 `string` 而示例为数字 `12345`。解析时请做宽松类型兼容。

### DeleteDocs

请求：`WorkspaceId`（必填）、`DocIds`（array&lt;string&gt;，必填）。返回不含 `Data`，仅公共字段，删除结果以 `Success` 判断。

## 使用方式

### 典型调用链

1. （可选）调用 `GetFileContentLength` 预估文件字数，判断是否超出业务处理规模。
2. 调用 `UploadDoc`（普通文档）或 `UploadBook`（书籍），从 `Data.DocIds` 取得文档 ID；对 `ExistedIds` 做去重处理。
3. 轮询 `GetDocInfo`，直到 `Status == 1`。
4. 状态就绪后调用妙读上层能力接口（文档摘要、全文脑图、问答内容总结、关键词抽取、改写等）。
5. 用 `ListDocs` 做批量状态巡检，用 `DeleteDocs` 清理过期文档。

### 异步上传与轮询

[UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) 明确说明：上传为异步调用，返回成功仅代表受理，必须循环调用 `GetDocInfo` 检查状态，`Status == 1` 后才能执行摘要、脑图、问答总结、关键词抽取、改写等操作。建议采用指数退避轮询（如 2s 起、上限 30s）并设置总超时，避免高频打点。

伪代码：

```text
resp = UploadDoc(WorkspaceId, Docs=[{DocName, FileUrl, CategoryId}])
docId = resp.Data.DocIds[0]
while timeout_not_reached:
    info = GetDocInfo(WorkspaceId, DocId=docId, CategoryId=CategoryId)
    if info.Data.Status == 1: break
    sleep(backoff())
# 此处再调用摘要 / 脑图 / 关键词等能力接口
```

### 调试与 SDK

所有接口均可在 OpenAPI Explorer 中直接运行（免签名计算），运行成功后可自动生成 SDK 代码示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/UploadDoc`。生产集成建议使用官方 SDK 而非手工签名。

## 限制和注意事项

- **权限**：需在 RAM 策略的 `Action` 中授予对应的 `aimiaobi:*` 权限；这些接口不支持资源级授权，只能授权到「全部资源」。
- **403 NoPermission**：所有接口共有的错误码，错误信息为 `You are not authorized to perform this action.`，官方排查建议是「请检查 workspaceId 的赋值」——即先确认业务空间 ID 是否正确、当前账号是否属于该空间，再检查 RAM 授权。更多错误码见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **文件来源**：上传走 `FileUrl` 拉取模式，需保证 URL 可被服务端访问且有效期足够覆盖异步解析过程；文档未给出格式与体积白名单，示例均为 `pdf`，其他格式请先行验证。
- **目录一致性**：`CategoryId` 在上传、`GetDocInfo`、`ListDocs` 中都出现，缺省为 `default`；跨目录查询会查不到文档。
- **幂等与去重**：重复上传相同文件会落入 `ExistedIds` 而不会生成新 `DocId`，批量导入时应据此对账，不要以请求条数等于成功条数为假设。
- **删除不可逆**：`DeleteDocs` 为批量物理删除语义，返回体不含逐条结果，建议删除前用 `ListDocs` 确认目标 ID 集合。
- **变更历史**：接口字段可能随版本调整，联调前参考各接口的变更详情（如 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/GetDocInfo#workbench-doc-change-demo`）。

## 来源文档

- [妙读-基础操作类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ba-5d8a869c59e15d95.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-basic-operation-class)
- [GetDocInfo](../../raw/_short/api-aimiaobi-2023-08-01-getdocinfo-e63b147cceaff4cb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocinfo)
- [UploadDoc - 文档上传](../../raw/_short/api-aimiaobi-2023-08-01-uploaddoc-65330797e2012078.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploaddoc)
- [GetFileContentLength - 获取文件长度](../../raw/_short/api-aimiaobi-2023-08-01-getfilecontentlength-7895970d20b8a70d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfilecontentlength)
- [UploadBook - 书籍上传](../../raw/_short/api-aimiaobi-2023-08-01-uploadbook-70a69960e8a10bde.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-uploadbook)
- [ListDocs - 获取文档列表](../../raw/_short/api-aimiaobi-2023-08-01-listdocs-726e0c28b9af37d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocs)
- [DeleteDocs - 批量删除文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedocs-cde7906f2c831321.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedocs)


