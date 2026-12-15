# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本文档汇总了阿里云百炼平台“妙笔”产品中文章审校功能的自定义词库管理 API。开发者可通过这些接口实现词库记录的增删改查，以及批量导入导出词库文件，从而提升 AI 写作或内容审核的准确性与个性化程度。所有接口均基于 `AiMiaoBi/2023-08-01` 版本，需配合有效的 Workspace ID 使用。

## 核心功能概览

该模块主要包含两类操作：
1. **单条记录管理**：支持对自定义审核词（关键词、建议词、例外语句等）进行列表查询、添加、编辑和删除。
2. **批量任务处理**：支持通过异步任务方式提交词库文件的导入与导出请求，并轮询获取任务状态及结果。

详细的功能列表可参考 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)。

## 关键参数说明

所有接口调用时，以下参数为通用必填项：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 阿里云百炼业务空间唯一标识。需确保当前 RAM 用户拥有该空间的访问权限。 |

### 词库记录字段
在涉及具体词条的操作中（如 Add/Edit/List），通常包含以下业务字段：
*   `Keyword`: 需要审核或替换的关键词。
*   `SuggestWord`: 系统给出的建议修正词。
*   `TermsDesc`: 审核依据或备注信息。
*   `ExceptionWord`: 例外语句数组，用于排除特定上下文中的误报。
*   `TermsName`: 词典名称，若不指定则默认归入 "Default" 词典。

## API 使用指南

### 1. 词库记录 CRUD

#### 获取词库列表 (ListAuditTerms)
用于分页查询现有词库记录。支持通过 `NextToken` 和 `MaxResults` 控制分页。
> **注意**：根据 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) 文档，返回结构中包含 `TotalCount` 和 `NextToken`，请妥善保存 Token 以获取后续页数据。

#### 添加词库记录 (AddAuditTerms)
创建新的审核规则。
*   **重要变更提示**：旧版接口返回 `Data` 为 boolean 值表示成功与否。新版推荐关注 `DataV1.Id` 字段以获取新建词条的主键 ID，便于后续编辑或删除。详见 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)。

#### 编辑与删除
*   **EditAuditTerms**: 通过传入 `Id` 更新指定词条的内容。
*   **DeleteAuditTerms**: 通过传入 `IdList`（ID 数组）批量删除词条。

### 2. 批量导入导出任务

由于词库可能包含大量条目，系统采用异步任务机制处理文件上传下载。

#### 导入流程
1.  **生成上传配置**：首先调用通用接口 `GenerateUploadConfig` 获取 OSS 上传凭证。
2.  **上传文件**：将本地词库文件（如 .docx, .csv 等）上传至指定的 OSS Bucket。
3.  **提交任务**：调用 `SubmitImportTermsTask`，传入 `FileKey`（OSS 路径）。
    *   参考文档：[SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md)
4.  **轮询状态**：调用 `FetchImportTermsTask`，传入上一步返回的 `TaskId`，检查 `Status` 字段直至变为 `SUCCESSED`。

#### 导出流程
1.  **提交任务**：调用 `SubmitExportTermsTask`，指定要导出的 `TermsName`。
2.  **轮询结果**：调用 `FetchExportTermsTask`，传入 `TaskId`。当状态为 `SUCCESSED` 时，从返回的 `FileUrl` 下载生成的词库文件。

## 限制与注意事项

1.  **RAM 权限配置**：
    每个 API 对应独立的 Action 权限点（如 `aimiaobi:ListAuditTerms`, `aimiaobi:AddAuditTerms` 等）。若调用失败且提示权限不足，请检查 RAM 策略是否已授予相应操作权限。所有资源类型均为 `*全部资源`，不支持资源级细粒度授权。

2.  **API 版本兼容性**：
    部分接口（如 ListAuditTerms, AddAuditTerms, SubmitImportTermsTask）在 2025-11-11 有入参或返回结构的变更记录。建议开发者查阅最新的 OpenAPI Explorer 调试页面确认参数格式，避免使用已弃用的字段（如 AddAuditTerms 中的旧版 `Data` 布尔返回值）。

3.  **文件处理限制**：
    导入导出任务依赖 OSS 存储。请确保 `FileKey` 格式正确且文件未过期。导入文件格式需符合妙笔产品规范，否则任务状态可能直接变为 `FAILED`。

4.  **错误码排查**：
    遇到非 200 状态码或 `Success: false` 时，请参考各接口文档末尾链接至 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode) 查看具体错误原因。常见错误包括 `DataNotExists`（数据不存在）或签名验证失败。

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


