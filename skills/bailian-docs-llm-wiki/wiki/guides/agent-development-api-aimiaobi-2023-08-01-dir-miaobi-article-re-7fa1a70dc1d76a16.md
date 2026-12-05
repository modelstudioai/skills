# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页面汇总百炼平台 AiMiaoBi（妙笔）`2023-08-01` 版本中「文章审校 - 词库管理」目录下的全部 API。这组接口用于维护文章审校时使用的自定义词库：每条记录由关键词、建议词、审核依据和例外语句组成，支持单条增删改查以及基于文件的批量导入/导出。所有接口均以 `WorkspaceId`（业务空间 ID）为必填参数，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 接口总览

根据 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)，该目录共包含 8 个接口，分为两类：

### 词库记录 CRUD

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| ListAuditTerms | 分页获取词库记录列表 | `aimiaobi:ListAuditTerms` | list |
| AddAuditTerms | 添加一条词库记录 | `aimiaobi:AddAuditTerms` | create |
| EditAuditTerms | 按主键 Id 编辑记录 | `aimiaobi:EditAuditTerms` | update |
| DeleteAuditTerms | 按 Id 列表批量删除记录 | `aimiaobi:DeleteAuditTerms` | delete |

### 批量导入 / 导出（异步任务）

| 接口 | 功能 | RAM Action |
| --- | --- | --- |
| SubmitImportTermsTask | 提交导入词库任务，返回 TaskId | `aimiaobi:SubmitImportTermsTask` |
| FetchImportTermsTask | 轮询导入任务状态 | `aimiaobi:FetchImportTermsTask` |
| SubmitExportTermsTask | 提交导出词库任务，返回 TaskId | `aimiaobi:SubmitExportTermsTask` |
| FetchExportTermsTask | 轮询导出任务状态，成功后返回 FileUrl | `aimiaobi:FetchExportTermsTask` |

> **注意**：四个任务类接口的授权信息中访问级别标注为 `none`，但资源类型仍为必选的「全部资源」。配置 RAM 策略时请按上表中的 Action 名称授权，不要依赖访问级别字段推断读写属性。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xx`。
- `TermsName`（string，可选）：词典名称，不填默认为 `Default`。Add、List、SubmitImport、SubmitExport 均支持该参数，可用于隔离多套词库。

### 词库记录字段

一条词库记录的核心结构（见 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)）：

| 字段 | 类型 | 说明 | 示例 |
| --- | --- | --- | --- |
| Keyword | string | 待审校的关键词 | `龘` |
| SuggestWord | string | 建议替换/提示词 | `龘(dá)` |
| TermsDesc | string | 审核依据说明 | 词条出处与释义 |
| ExceptionWord | array\<string\> | 例外语句，命中时不触发审校 | — |

### 各接口特有参数

- **ListAuditTerms**：`NextToken` + `MaxResults` 游标分页；返回 `Data`（记录数组）、`TotalCount`、`NextToken`。详见 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)。
- **EditAuditTerms**：通过 `Id`（主键）定位记录，其余字段按需传入更新。
- **DeleteAuditTerms**：`IdList`（array\<long\>）支持一次删除多条记录。
- **SubmitImportTermsTask**：`FileKey`（必填），OSS 文件路径，形如 `oss://default/oss-bucket-name/aimiaobi/.../1.docx`。FileKey 需先通过通用接口 `GenerateUploadConfig`（生成上传配置）上传文件后获得。

> **注意**：[AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) 的返回字段 `Data`（boolean）已标记弃用，新代码应改用 `DataV1.Id` 获取新建记录的主键 ID，供后续 Edit/Delete 使用。另外该字段文档声明类型为 `long`，但示例值给出的是 32 位十六进制字符串（`562fe4163a59d7bcb44bfdde4e3d5046`），实际解析时建议按字符串处理并与线上返回核对。

## 使用方式

### 单条记录管理流程

1. 调用 `AddAuditTerms` 创建记录，从 `DataV1.Id` 取得主键。
2. 调用 `ListAuditTerms`（可带 `TermsName` 过滤）分页浏览词库；首次请求不传 `NextToken`，后续将上一次返回的 `NextToken` 回传直至取完。
3. 需要修改时调用 `EditAuditTerms` 传入 `Id` 与待更新字段；删除时调用 `DeleteAuditTerms` 传入 `IdList`。

### 批量导入流程

```text
GenerateUploadConfig → 上传文件到 OSS → 得到 FileKey
        ↓
SubmitImportTermsTask(WorkspaceId, FileKey[, TermsName]) → TaskId
        ↓
FetchImportTermsTask(WorkspaceId, TaskId) → 轮询 Data.Status
```

### 批量导出流程

```text
SubmitExportTermsTask(WorkspaceId[, TermsName]) → TaskId
        ↓
FetchExportTermsTask(WorkspaceId, TaskId) → Data.Status / Data.FileUrl
```

任务状态枚举（导入与导出一致）：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。导出任务成功后，从 [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) 返回的 `Data.FileUrl` 下载导出文件；导入任务的 Fetch 接口仅返回状态，不返回文件地址。

### 通用响应结构

所有接口返回统一外层结构：`RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode`、`Data`。判断业务成败应以 `Success` 为准，而非 HTTP 状态码。

## 限制和注意事项

- **分页方式**：ListAuditTerms 采用 NextToken 游标分页，不支持页码跳转；`MaxResults` 控制单页条数。
- **默认词典**：不传 `TermsName` 时所有操作作用于 `Default` 词典。多词典场景下务必在增删改查与导入导出中保持 `TermsName` 一致，否则可能误操作默认词库。
- **文档勘误**：

> **注意**：[FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) 中 `TaskId` 参数的描述与示例值误写为「文件 FileKey / oss://...」，实际应传入 SubmitImportTermsTask 返回的任务 ID（如 `3f7045e099474ba28ceca1b4eb6d6e21`），可与 FetchExportTermsTask 的同名参数对照确认。

> **注意**：多个接口的正常返回示例中出现 `"Code": "DataNotExists"` 与 `"Success": true` 并存的情况，这是文档示例占位值，不代表真实语义；集成时请以 `Success` 字段和实际错误码为准，完整错误码见 AiMiaoBi 2023-08-01 错误中心。

- **接口变更**：ListAuditTerms、AddAuditTerms、SubmitImportTermsTask、SubmitExportTermsTask 于 2025-11-11 发生过入参/返回结构变更。若你的 SDK 或序列化模型基于旧版定义生成，升级前请核对变更详情，避免字段缺失或类型不匹配。
- **权限粒度**：所有接口均不支持资源级授权（资源类型为「全部资源」），无法按 WorkspaceId 或词典粒度做 RAM 细粒度隔离，需在应用层自行控制。

## 来源文档

- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)


