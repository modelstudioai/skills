# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本页汇总阿里云百炼「妙笔（AiMiaoBi）」2023-08-01 版本中**文章审校 - 自定义词库管理**相关的 8 个 OpenAPI 接口，覆盖词库记录的增删改查以及批量导入/导出。所有接口均以 `WorkspaceId`（百炼业务空间 ID）为必填参数，导入/导出采用「提交任务 + 轮询结果」的异步模式。适用于需要在文章审校流程中维护自定义关键词、建议词与例外语句的开发者。

## 接口总览

接口分组见 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)。

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| ListAuditTerms | 分页获取词库记录 | `aimiaobi:ListAuditTerms` | list |
| AddAuditTerms | 新增词库记录 | `aimiaobi:AddAuditTerms` | create |
| EditAuditTerms | 编辑词库记录 | `aimiaobi:EditAuditTerms` | update |
| DeleteAuditTerms | 按 ID 列表批量删除 | `aimiaobi:DeleteAuditTerms` | delete |
| SubmitImportTermsTask | 提交导入任务 | `aimiaobi:SubmitImportTermsTask` | none |
| FetchImportTermsTask | 查询导入任务状态 | `aimiaobi:FetchImportTermsTask` | none |
| SubmitExportTermsTask | 提交导出任务 | `aimiaobi:SubmitExportTermsTask` | none |
| FetchExportTermsTask | 查询导出任务状态与文件地址 | `aimiaobi:FetchExportTermsTask` | none |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 数据模型与关键参数

### 词库记录字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Id` | string / long | 记录主键 ID，编辑与删除时使用 |
| `Keyword` | string | 关键词，如 `龘` |
| `SuggestWord` | string | 建议词，如 `龘(dá)` |
| `TermsDesc` | string | 审核依据（说明文本） |
| `ExceptionWord` | array\<string\> | 例外语句，命中这些语句时不触发审校 |
| `TermsName` | string | 词典名称，不填默认 `Default` |

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，示例 `llm-xx`。
- `TermsName`（string，可选）：词典名称，缺省为 `Default`。List / Add / SubmitImport / SubmitExport 均支持该参数，用于按词典隔离数据。
- 分页：`NextToken`（下一页 Token）+ `MaxResults`（单页最大条数），响应返回 `NextToken`、`MaxResults`、`TotalCount`。

### 公共响应结构

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": {}
}
```

判断调用结果应以 `Success` / `HttpStatusCode` 为准；示例中的 `Code: "DataNotExists"` 仅为文档占位示例，不代表成功状态码。

## 使用方式

### 1. 单条记录的增删改查

- **查询**：调用 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)，传 `WorkspaceId`，可选 `TermsName`、`MaxResults`、`NextToken`；`Data` 为记录数组，循环携带返回的 `NextToken` 直至为空。
- **新增**：调用 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)，传 `Keyword`、`SuggestWord`、`TermsDesc`、`ExceptionWord`。**新建记录的主键 ID 从 `DataV1.Id` 获取**，`Data`（boolean）已弃用。
- **编辑**：调用 `EditAuditTerms`，传 `Id` 定位记录，再传需要修改的 `Keyword` / `SuggestWord` / `TermsDesc` / `ExceptionWord`，返回 `Data`（boolean）表示是否更新成功。
- **删除**：调用 `DeleteAuditTerms`，传 `IdList`（long 数组）批量删除，返回 `Data`（boolean）。

> **注意**：`AddAuditTerms` 的 `DataV1.Id` 在参数表中标注为 long 且示例值为 32 位十六进制字符串（`562fe4163a59d7bcb44bfdde4e3d5046`），而 `EditAuditTerms.Id` 为 string（示例 `20103`）、`DeleteAuditTerms.IdList` 元素为 long（示例 `4463`）。三处 ID 类型描述不一致，建议统一按字符串透传，不要做数值转换。

> **注意**：`EditAuditTerms` 的请求参数中**没有** `TermsName`，无法通过该接口迁移记录所属词典；如需换词典，需删除后重新添加。

### 2. 批量导入

1. 先通过「通用接口-文件上传下载」的 `GenerateUploadConfig` 生成上传配置并上传词库文件，得到 `FileKey`（形如 `oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx`）。
2. 调用 [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md)，传 `WorkspaceId` + `FileKey`（必填）+ 可选 `TermsName`，返回 `Data.TaskId`。
3. 用 `TaskId` 轮询 `FetchImportTermsTask`，读取 `Data.Status`。

> **注意**：[FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) 中 `TaskId` 的描述与示例被误写为「文件 FileKey / oss://...」。实际应传入 `SubmitImportTermsTask` 返回的任务 ID（如 `3f7045e099474ba28ceca1b4eb6d6e21`），而非 OSS 路径。

### 3. 批量导出

1. 调用 `SubmitExportTermsTask`，传 `WorkspaceId` 与可选 `TermsName`（不填导出 `Default` 词典），返回 `Data.TaskId`。
2. 用 `TaskId` 轮询 [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md)，当 `Data.Status` 为 `SUCCESSED` 时从 `Data.FileUrl` 下载导出文件。

### 4. 任务状态枚举

导入/导出任务共用同一套状态值：

| 状态 | 含义 |
| --- | --- |
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功（注意拼写为 SUCCESSED，非 SUCCEEDED） |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELLED` | 取消 |

轮询建议：`PENDING` / `RUNNING` 继续轮询，`SUCCESSED` 结束，其余状态视为终止并做失败处理。

## 限制与注意事项

- **权限**：需在 RAM 策略的 `Action` 中授予对应 `aimiaobi:*` 权限；四个任务类接口访问级别标注为 `none`，但仍需显式授权 Action 才能调用。
- **词典隔离**：`TermsName` 缺省为 `Default`，查询、导入、导出务必与写入时使用的词典名保持一致，否则会出现「写入成功但查不到」的现象。
- **异步语义**：Submit 类接口返回成功仅代表任务已受理，不代表词库已生效，必须轮询 Fetch 接口确认终态。
- **导出链接**：`FileUrl` 为带时效的下载地址，建议在任务成功后立即下载，不要长期缓存。
- **调试**：所有接口均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListAuditTerms`；错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

> **注意**：`ListAuditTerms`、`AddAuditTerms`、`SubmitImportTermsTask`、`SubmitExportTermsTask` 在 2025-11-11 均有「OpenAPI 入参/返回结构变更」记录，而 `EditAuditTerms` 暂无变更历史、`DeleteAuditTerms` 与两个 Fetch 接口未列出变更记录。使用旧版 SDK 时请核对参数（尤其是 `TermsName` 与 `DataV1`）是否已同步，避免字段缺失。

> **注意**：`ListAuditTerms` 返回参数表中，`ExceptionWord` 数组子元素 `exceptionWord` 的描述被写为「词典名称」，与请求侧「例外语句」的定义矛盾，应以「例外语句」为准；同一表中 `Data.data` 的描述「是否删除成功」亦为文档残留，实际为词库记录对象。

## 来源文档

- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)


