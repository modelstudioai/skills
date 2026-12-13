# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页汇总百炼「妙笔 - 文章审校 - 词库管理」目录下 AiMiaoBi 2023-08-01 版本的 8 个 OpenAPI，用于维护文章审校所使用的自定义词库（关键词、建议词、审核依据、例外语句）。接口分为两类：单条记录的增删改查（CRUD），以及基于文件的异步批量导入/导出任务。所有接口均以 `WorkspaceId`（百炼业务空间 ID）为必填参数，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 接口清单

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| ListAuditTerms | 分页获取词库记录 | `aimiaobi:ListAuditTerms` | list |
| AddAuditTerms | 新增词库记录 | `aimiaobi:AddAuditTerms` | create |
| EditAuditTerms | 编辑词库记录 | `aimiaobi:EditAuditTerms` | update |
| DeleteAuditTerms | 按 ID 列表批量删除 | `aimiaobi:DeleteAuditTerms` | delete |
| SubmitImportTermsTask | 提交导入任务 | `aimiaobi:SubmitImportTermsTask` | none |
| FetchImportTermsTask | 查询导入任务状态 | `aimiaobi:FetchImportTermsTask` | none |
| SubmitExportTermsTask | 提交导出任务 | `aimiaobi:SubmitExportTermsTask` | none |
| FetchExportTermsTask | 查询导出任务状态与下载地址 | `aimiaobi:FetchExportTermsTask` | none |

完整目录见 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)。上述接口均不支持资源级授权，资源类型为「全部资源（`*`）」，无条件关键字与关联操作。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xx`。
- `TermsName`（string，可选）：词典名称，不填默认为 `Default`。用于隔离多套词库。

### 词库记录字段

| 字段 | 类型 | 说明 | 示例 |
| --- | --- | --- | --- |
| `Keyword` | string | 关键词（被审校命中的词） | 龘 |
| `SuggestWord` | string | 建议词（替换/提示文案） | 龘(dá) |
| `TermsDesc` | string | 审核依据说明 | 龙行龘龘出自四库本《玉篇》…… |
| `ExceptionWord` | array\<string\> | 例外语句，命中时不触发审校 | — |
| `Id` | string / long | 记录主键 ID | 20103 |

### 各接口差异

- **ListAuditTerms**：分页参数 `NextToken` + `MaxResults`；返回 `Data`（记录数组）、`TotalCount`、`NextToken`、`MaxResults`。详见 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)。
- **AddAuditTerms**：除 `WorkspaceId` 外全部字段可选；返回 `Data`（boolean，已弃用）与 `DataV1.Id`（新记录主键）。
- **EditAuditTerms**：通过 `Id` 定位记录，可更新 `Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`；返回 `Data`（boolean）。请求参数中**不包含** `TermsName`。
- **DeleteAuditTerms**：`IdList`（array\<long\>）批量删除，返回 `Data`（boolean）。
- **SubmitImportTermsTask**：`FileKey`（string，必填），形如 `oss://default/oss-bucket-name/aimiaobi/2021/07/01/1625126400000/1.docx`；返回 `Data.TaskId`。
- **SubmitExportTermsTask**：仅需 `WorkspaceId`（可选 `TermsName`）；返回 `Data.TaskId`。
- **FetchImportTermsTask**：入参 `TaskId`；返回 `Data.Status`。
- **FetchExportTermsTask**：入参 `TaskId`；返回 `Data.Status` 与 `Data.FileUrl`（导出文件下载地址）。

### 统一响应结构

所有接口返回 `RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode` 与业务字段 `Data`。判断成功应以 `Success` / `HttpStatusCode` 为准，`Code` 示例值 `DataNotExists` 仅为文档占位示例，不代表成功响应的固定取值。

## 使用方式

### 单条记录维护

1. 调用 `AddAuditTerms` 写入词条，从 `DataV1.Id` 取回主键并落库保存。参见 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)。
2. 用 `ListAuditTerms` 按 `TermsName` 分页拉取，循环携带上一次返回的 `NextToken` 直至为空。
3. 需要修改时用 `EditAuditTerms` + `Id`；批量清理用 `DeleteAuditTerms` + `IdList`。

### 批量导入

1. 先通过「通用接口 - 文件上传下载」的 `GenerateUploadConfig` 生成上传配置并上传词库文件，得到 `FileKey`。
2. 调用 `SubmitImportTermsTask`（传 `FileKey`、可选 `TermsName`），拿到 `TaskId`。
3. 轮询 `FetchImportTermsTask`，直到 `Status` 进入终态。

### 批量导出

1. 调用 `SubmitExportTermsTask`（可选 `TermsName`）获取 `TaskId`。
2. 轮询 [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md)，`Status` 为 `SUCCESSED` 后从 `FileUrl` 下载文件。

### 任务状态枚举

`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。

建议以 `SUCCESSED` / `FAILED` / `CANCELLED` 作为轮询终止条件，`SUSPENDED` 需人工介入或继续等待；轮询应设置间隔与超时上限。

## 限制和注意事项

- **主键类型不一致**：`AddAuditTerms` 返回 `DataV1.Id` 为 long（示例为 32 位十六进制串），`EditAuditTerms` 的 `Id` 为 string（示例 `20103`），`DeleteAuditTerms` 的 `IdList` 元素为 long（示例 `4463`），`ListAuditTerms` 的 `Id` 为 string（示例 `1`）。跨接口传递 ID 时建议统一按字符串保存、按目标接口要求转换，避免精度丢失。
- **`TermsName` 覆盖不全**：`EditAuditTerms` 与 `DeleteAuditTerms` 未提供 `TermsName` 参数，只能按 `Id` 操作；多词典场景需自行维护 ID 与词典的映射关系。
- **异步任务无同步返回**：导入/导出必须「Submit + Fetch」两步，Submit 只返回 `TaskId`，不代表导入完成；导入结果需通过 `ListAuditTerms` 复核。
- **导入文件依赖 OSS FileKey**：不能直接上传文件流，必须先走 `GenerateUploadConfig` 流程，详见 [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md)。
- **权限策略**：四个任务类接口的访问级别标注为 `none`，但仍需在 RAM 策略中显式授予对应 `aimiaobi:*` Action 才能调用。
- **错误码**：统一查阅 AiMiaoBi 2023-08-01 错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`）。

> **注意**：`AddAuditTerms` 的 `Data`（boolean）字段已标注「已弃用」，请改用 `DataV1.Id` 获取新记录主键；旧代码若依赖 `Data == true` 判断成功，应迁移到 `Success` + `DataV1`。

> **注意**：[FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) 中 `TaskId` 的描述与示例被误写为「文件 FileKey / oss://...docx」，与 `SubmitImportTermsTask` 返回的 `TaskId`（如 `3f7045e099474ba28ceca1b4eb6d6e21`）不符。实际应传入 Submit 接口返回的任务 ID，而非 OSS 路径。

> **注意**：`FetchExportTermsTask` 返回的 `FileUrl` 字段描述被误写为「任务 ID」，其实际含义是导出文件的下载 URL（示例 `https//xxxx` 亦为占位值）。

> **注意**：`ListAuditTerms`、`AddAuditTerms`、`SubmitImportTermsTask`、`SubmitExportTermsTask` 在 2025-11-11 发生了入参/返回结构变更（`ListAuditTerms` 同时变更了返回结构）。使用早期生成的 SDK 或缓存的接口定义时，请重新核对参数并升级 SDK；`EditAuditTerms`、`DeleteAuditTerms` 及两个 Fetch 接口暂无变更历史。

## 来源文档

- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)


