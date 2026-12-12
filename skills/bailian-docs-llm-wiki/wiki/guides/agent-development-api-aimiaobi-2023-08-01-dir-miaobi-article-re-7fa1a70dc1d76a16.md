# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「文章审校 - 词库管理」目录下的 8 个 OpenAPI 接口，用于维护文章审校时使用的自定义词库（关键词、建议词、审核依据、例外语句）。接口分为两类：单条记录的增删改查（同步）与词库整体的导入/导出（异步任务 + 轮询）。所有接口均以 `WorkspaceId`（百炼业务空间 ID）作为必填的租户隔离参数。

## 接口清单与能力

目录定义见 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)。

| 接口 | 作用 | 调用模式 | RAM Action | 访问级别 |
| --- | --- | --- | --- | --- |
| ListAuditTerms | 分页获取词库记录 | 同步 | `aimiaobi:ListAuditTerms` | list |
| AddAuditTerms | 新增词条 | 同步 | `aimiaobi:AddAuditTerms` | create |
| EditAuditTerms | 修改词条 | 同步 | `aimiaobi:EditAuditTerms` | update |
| DeleteAuditTerms | 批量删除词条 | 同步 | `aimiaobi:DeleteAuditTerms` | delete |
| SubmitImportTermsTask | 提交导入任务 | 异步提交 | `aimiaobi:SubmitImportTermsTask` | none |
| FetchImportTermsTask | 查询导入任务状态 | 轮询 | `aimiaobi:FetchImportTermsTask` | none |
| SubmitExportTermsTask | 提交导出任务 | 异步提交 | `aimiaobi:SubmitExportTermsTask` | none |
| FetchExportTermsTask | 查询导出任务状态与下载地址 | 轮询 | `aimiaobi:FetchExportTermsTask` | none |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 数据模型与关键参数

### 词条字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Id` | string / long | 词条主键，新增时由服务端返回，编辑/删除时作为入参 |
| `Keyword` | string | 关键词，如 `龘` |
| `SuggestWord` | string | 建议词，如 `龘(dá)` |
| `TermsDesc` | string | 审核依据（命中时给出的解释文本） |
| `ExceptionWord` | array\<string\> | 例外语句，命中这些语句时不触发审校 |
| `TermsName` | string | 词典名称，不填默认 `Default` |

### 各接口入参要点

- **ListAuditTerms**：`WorkspaceId`（必填）、`TermsName`（可选，默认 `Default`）、`MaxResults`、`NextToken`。返回 `Data` 数组 + `MaxResults` / `NextToken` / `TotalCount`，使用 **NextToken 游标分页**，不是页码分页。详见 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)。
- **AddAuditTerms**：除 `WorkspaceId` 外全部可选（`Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`、`TermsName`）。返回 `DataV1.Id` 为新词条主键。
- **EditAuditTerms**：`WorkspaceId` + `Id` 定位记录，可更新 `Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`。**入参中没有 `TermsName`**，无法通过该接口把词条迁移到其他词典。
- **DeleteAuditTerms**：`WorkspaceId` + `IdList`（array\<long\>），支持一次删除多条。
- **SubmitImportTermsTask**：`WorkspaceId`、`FileKey`（必填，形如 `oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx`）、`TermsName`（可选）。`FileKey` 需先通过「通用接口-文件上传下载」的 `GenerateUploadConfig - 生成上传配置` 上传文件后获得，见 [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md)。
- **SubmitExportTermsTask**：`WorkspaceId`、`TermsName`（可选，默认 `Default`），即按词典粒度导出。
- **FetchImportTermsTask / FetchExportTermsTask**：`WorkspaceId` + `TaskId`（必填）。

### 公共返回结构

所有接口返回 `RequestId`、`Success`(boolean)、`Code`(string)、`Message`(string)、`HttpStatusCode`(integer)，业务数据在 `Data` 中：

- 编辑/删除：`Data` 为 boolean。
- 新增：`Data` 为 boolean（已弃用），`DataV1.Id` 为主键。
- 列表：`Data` 为对象数组。
- 提交任务：`Data.TaskId`。
- 查询任务：`Data.Status`；导出额外返回 `Data.FileUrl`。

任务状态枚举：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELLED`（取消）。注意成功态拼写为 `SUCCESSED`。

## 使用方式

### 调试与 SDK

每个接口都可在 OpenAPI Explorer 中直接调试并生成 SDK 代码，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListAuditTerms`。错误码统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

### 单条维护流程

1. `AddAuditTerms` 写入词条 → 记录返回的 `DataV1.Id`。
2. `ListAuditTerms`（按 `TermsName` 过滤 + `NextToken` 翻页）核对写入结果。
3. `EditAuditTerms` 按 `Id` 更新字段。
4. `DeleteAuditTerms` 用 `IdList` 批量清理。

### 批量导入流程

1. 调用 `GenerateUploadConfig` 获取上传配置并上传词库文件，得到 `FileKey`。
2. `SubmitImportTermsTask(WorkspaceId, FileKey, TermsName)` → 得到 `TaskId`。
3. 轮询 `FetchImportTermsTask(WorkspaceId, TaskId)`，直到 `Status` 进入 `SUCCESSED` / `FAILED` / `CANCELLED` 等终态。

### 批量导出流程

1. `SubmitExportTermsTask(WorkspaceId, TermsName)` → 得到 `TaskId`。
2. 轮询 [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md)，`Status=SUCCESSED` 后从 `Data.FileUrl` 下载文件。

## 限制和注意事项

- **权限**：调用前需为 RAM 用户/角色授予对应的 `aimiaobi:*AuditTerms` / `aimiaobi:*TermsTask` Action；四个任务类接口的访问级别标注为 `none`，仍需显式授权该 Action。
- **词典隔离**：`TermsName` 缺省即 `Default`，导入、导出、查询都按词典维度生效；跨词典操作需分别调用。
- **异步任务无回调**：文档未提供回调机制，只能轮询 `Fetch*` 接口，建议设置退避与超时上限。
- **导入文件依赖 OSS**：`FileKey` 必须是平台上传接口返回的 OSS 路径，不能直接传任意公网 URL。

> **注意**：`AddAuditTerms` 的 `Data`(boolean) 字段已标注「已弃用」，请改用 `DataV1.Id` 获取主键；但 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) 中 `DataV1.Id` 的类型标为 `long`、示例值却是 32 位十六进制字符串 `562fe4163a59d7bcb44bfdde4e3d5046`，而 JSON 示例又写作 `0`。同时 `ListAuditTerms`/`EditAuditTerms` 的 `Id` 为 string，`DeleteAuditTerms.IdList` 为 long。建议客户端统一按**字符串**接收和透传 ID，避免精度丢失或类型转换失败。

> **注意**：`FetchImportTermsTask` 的 `TaskId` 参数描述误写为「文件 FileKey」，示例值也是 `oss://...docx`；实际应传入 `SubmitImportTermsTask` 返回的 `TaskId`（如 `3f7045e099474ba28ceca1b4eb6d6e21`）。同理 `FetchExportTermsTask` 的 `FileUrl` 描述误写为「任务 ID」，实际为下载地址。

> **注意**：各接口 JSON 示例中的 `Status` 直接填入了整串枚举说明文本（`"PENDING-待执行、RUNNING-执行中、..."`），`Code` 恒为 `DataNotExists` 且 `Message` 为 `success`、`Success` 为 `true`，这些均为文档占位示例，不代表真实返回。判断成功请以 `Success` / `HttpStatusCode` 为准，`Status` 只取枚举英文值。

> **注意**：`ListAuditTerms`、`AddAuditTerms`、`SubmitImportTermsTask`、`SubmitExportTermsTask` 的变更历史均记录 2025-11-11「OpenAPI 入参/返回结构发生变更」，而 `EditAuditTerms` 暂无变更历史、其余接口无变更记录。集成前建议以 OpenAPI Explorer 中的最新元数据为准，尤其是 `EditAuditTerms` 是否已支持 `TermsName`。

## 来源文档

- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)


