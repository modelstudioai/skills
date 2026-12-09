# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页面汇总百炼平台 AiMiaoBi（妙笔）`2023-08-01` 版本中「文章审校 - 词库管理」目录下的全部 OpenAPI。这组接口用于维护文章审校时使用的自定义词库：单条记录的增删改查，以及基于文件的批量导入/导出任务。所有接口均以 `WorkspaceId`（业务空间 ID）为必填参数，可通过 OpenAPI Explorer 在线调试并生成 SDK 示例代码。

## 接口总览

根据 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)，该目录共包含 8 个接口，分为两类：

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| ListAuditTerms | 获取词库记录列表（分页） | `aimiaobi:ListAuditTerms` | list |
| AddAuditTerms | 添加词库记录 | `aimiaobi:AddAuditTerms` | create |
| EditAuditTerms | 编辑词库记录 | `aimiaobi:EditAuditTerms` | update |
| DeleteAuditTerms | 删除指定词库记录 | `aimiaobi:DeleteAuditTerms` | delete |
| SubmitImportTermsTask | 提交导入词库任务 | `aimiaobi:SubmitImportTermsTask` | none |
| FetchImportTermsTask | 查询导入任务结果 | `aimiaobi:FetchImportTermsTask` | none |
| SubmitExportTermsTask | 提交导出词库任务 | `aimiaobi:SubmitExportTermsTask` | none |
| FetchExportTermsTask | 查询导出任务结果 | `aimiaobi:FetchExportTermsTask` | none |

所有接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字和关联操作。RAM 用户/角色需在权限策略的 `Action` 元素中授予对应权限点。

## 核心数据模型：词库记录

一条词库记录由以下字段构成（以 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) 为例）：

| 字段 | 类型 | 说明 | 示例 |
| --- | --- | --- | --- |
| Keyword | string | 待审校的关键词 | `龘` |
| SuggestWord | string | 建议替换/修正词 | `龘(dá)` |
| TermsDesc | string | 审核依据说明 | 龙行龘龘出自四库本《玉篇》…… |
| ExceptionWord | array\<string\> | 例外语句（命中这些语句时不触发审校） | — |
| TermsName | string | 词典名称，不填默认 `Default` | `Default` |

支持多词典：通过 `TermsName` 区分不同词库，List / Add / Import / Export 接口均接受该参数。

## 单条记录 CRUD

### 查询：ListAuditTerms

详见 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)。采用 Token 分页：

- 请求：`WorkspaceId`（必填）、`NextToken`、`MaxResults`、`TermsName`（可选，默认 Default）。
- 返回：`Data` 为记录数组（含 `Id`、`Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`、`TermsName`），外层附带 `NextToken`、`MaxResults`、`TotalCount`。翻页时将上一次返回的 `NextToken` 传入下一次请求。

### 新增：AddAuditTerms

传入词条字段即可创建记录，返回主键 ID 供后续编辑/删除使用。

> **注意**：AddAuditTerms 的返回字段 `Data`（boolean，表示是否成功）**已弃用**，官方推荐改用 `DataV1.Id` 获取新记录的主键 ID。另外文档中 `DataV1.Id` 声明类型为 `long`，但示例值却是 32 位十六进制字符串（`562fe4163a59d7bcb44bfdde4e3d5046`），实际解析时建议按字符串处理并以线上返回为准。

### 编辑：EditAuditTerms

按 [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md)，通过 `Id`（主键）定位记录，可更新 `Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`。返回 `Data`（boolean）表示是否成功。

> **注意**：EditAuditTerms 的请求参数中没有 `TermsName` 字段，与 Add/List 不一致——即无法通过该接口把记录移动到其他词典；如需变更所属词典，需删除后重新添加。此外除 `WorkspaceId` 外所有参数均标注为"否"（非必填），但实际调用时 `Id` 是定位记录的必要字段，请勿省略。

### 删除：DeleteAuditTerms

[DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) 支持批量删除：传入 `IdList`（array\<long\>，规则 ID 列表），返回 `Data`（boolean）。

## 批量导入 / 导出（异步任务）

导入导出均为「提交任务 → 轮询结果」的两段式异步模式。

### 导入流程

1. **上传文件**：先调用通用接口 `GenerateUploadConfig`（生成上传配置）上传词库文件，获得 `FileKey`（形如 `oss://default/oss-bucket-name/aimiaobi/.../1.docx`）。
2. **提交任务**：调用 [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md)，必填 `WorkspaceId` + `FileKey`，可选 `TermsName`（默认 Default）。返回 `Data.TaskId`。
3. **轮询结果**：用 `TaskId` 调用 [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md)，读取 `Data.Status` 直至终态。

> **注意**：FetchImportTermsTask 文档中 `TaskId` 参数的描述和示例值误写为"文件 FileKey"及 OSS 路径，属于文档错误。应传入 SubmitImportTermsTask 返回的任务 ID（如 `3f7045e099474ba28ceca1b4eb6d6e21`），而非 FileKey。

### 导出流程

1. 调用 [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md)，仅需 `WorkspaceId`，可选 `TermsName` 指定要导出的词典。返回 `Data.TaskId`。
2. 调用 [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) 轮询，成功后从 `Data.FileUrl` 下载导出文件。

### 任务状态枚举

导入/导出任务的 `Status` 取值一致：

| 状态 | 含义 |
| --- | --- |
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELLED` | 取消 |

> **注意**：成功状态的拼写是 `SUCCESSED`（非标准英文 `SUCCEEDED`），编写状态判断逻辑时请以接口实际返回值为准，避免拼写不匹配导致轮询无法退出。

## 通用返回结构与错误处理

所有接口共享统一响应外壳：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": ...
}
```

- 以 `Success` / `HttpStatusCode` 判断请求成败，`Code` + `Message` 提供错误详情。
- 完整错误码见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：各接口文档的"正常返回示例"中 `Code` 字段均为 `DataNotExists`，这是示例占位值而非成功码，不要将其作为成功判断依据。

## 使用方式与注意事项

- **调试**：每个接口均可在 OpenAPI Explorer 直接运行（如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListAuditTerms`），免去手工签名，并可自动生成 SDK 代码。
- **WorkspaceId**：所有接口必填，取值为百炼业务空间唯一标识（形如 `llm-xx`），获取方式参见百炼「业务空间 ID（Workspace ID）」文档。
- **版本变更**：ListAuditTerms、AddAuditTerms、SubmitImportTermsTask、SubmitExportTermsTask 于 **2025-11-11** 发生过入参/返回结构变更（如 AddAuditTerms 新增 `DataV1`、ListAuditTerms 返回结构调整）。使用旧版 SDK 的开发者应升级依赖并核对字段，避免解析失败。
- **权限最小化**：只读场景仅授予 `aimiaobi:ListAuditTerms`；写入类操作按需授予 create/update/delete 权限点；四个任务类接口的访问级别标注为 `none`，但仍需在 RAM 策略中显式允许对应 Action。

## 来源文档

- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)


