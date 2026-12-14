# agent development api aimiaobi 2023 08 01 dir miaobi article re 7fa1a70dc1d76a16

本文档介绍阿里云百炼平台“妙笔”产品中文章审校功能的自定义词库管理 API。开发者可通过这些接口实现词库记录的增删改查，以及批量导入导出词库文件，从而提升 AI 文本生成或审校过程中的术语准确性与规范性。

## 核心功能概览

该模块主要包含两类操作：
1. **单条记录管理**：支持对自定义审核词库进行添加、编辑、删除和列表查询。
2. **批量任务处理**：支持通过异步任务方式提交词库文件的导入与导出请求，并查询任务状态及结果。

所有接口均归属于 `AiMiaoBi` 服务，版本号为 `2023-08-01`。详细的功能列表可参考 [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md)。

## 关键参数说明

调用所有相关 API 时，必须提供以下基础参数：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 阿里云百炼业务空间唯一标识（例如 `llm-xx`）。需确保当前账号拥有该空间的权限。 |

此外，不同接口还有特定的业务参数，如 `Keyword`（关键词）、`SuggestWord`（建议词）、`TermsName`（词典名称，默认值为 `Default`）等。

## API 使用指南

### 1. 词库记录 CRUD 操作

#### 添加词库记录 (AddAuditTerms)
用于新增一条自定义审核规则。
*   **RAM Action**: `aimiaobi:AddAuditTerms`
*   **关键输入**: `Keyword`, `SuggestWord`, `TermsDesc`, `ExceptionWord` (数组), `TermsName`。
*   **返回数据**: 成功时返回 `DataV1.Id`，这是后续编辑或删除该记录所需的主键 ID。
*   **注意**: 旧版字段 `Data` (boolean) 已弃用，建议使用 `DataV1` 获取主键。详见 [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md)。

#### 编辑词库记录 (EditAuditTerms)
用于修改已有的词库记录。
*   **RAM Action**: `aimiaobi:EditAuditTerms`
*   **关键输入**: 必须提供 `Id` (主键)，以及需要更新的字段如 `Keyword`, `SuggestWord` 等。
*   **返回数据**: `Data` (boolean) 表示更新是否成功。

#### 删除词库记录 (DeleteAuditTerms)
用于批量删除指定的词库记录。
*   **RAM Action**: `aimiaobi:DeleteAuditTerms`
*   **关键输入**: `IdList` (array of long)，指定要删除的记录 ID 列表。
*   **返回数据**: `Data` (boolean) 表示删除是否成功。

#### 获取词库列表 (ListAuditTerms)
用于分页查询自定义词库记录。
*   **RAM Action**: `aimiaobi:ListAuditTerms`
*   **关键输入**: `NextToken` (分页令牌), `MaxResults` (每页最大记录数), `TermsName`。
*   **返回数据**: `Data` 数组包含具体的词库对象（含 `Id`, `Keyword`, `SuggestWord` 等），以及分页信息 `TotalCount` 和 `NextToken`。
*   **变更提示**: 该接口的入参和返回结构在 2025-11-11 有过变更，请检查最新 SDK 定义。详见 [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md)。

### 2. 批量导入/导出任务

由于词库可能包含大量条目，系统采用异步任务机制处理文件导入导出。

#### 提交导入任务 (SubmitImportTermsTask)
上传词库文件以批量创建记录。
*   **前置步骤**: 需先调用通用文件上传接口 (`GenerateUploadConfig`) 获取 `FileKey`。
*   **关键输入**: `FileKey` (OSS 路径字符串), `TermsName`。
*   **返回数据**: `TaskId`，用于后续轮询任务状态。
*   **参考**: [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md)。

#### 查询导入结果 (FetchImportTermsTask)
*   **关键输入**: `TaskId`。
*   **返回数据**: `Status` 字段指示任务状态。
    *   `PENDING`: 待执行
    *   `RUNNING`: 执行中
    *   `SUCCESSED`: 成功
    *   `FAILED`: 失败
    *   `CANCELLED`: 取消
    *   `SUSPENDED`: 暂停

#### 提交导出任务 (SubmitExportTermsTask)
将现有词库导出为文件。
*   **关键输入**: `TermsName`。
*   **返回数据**: `TaskId`。

#### 查询导出结果 (FetchExportTermsTask)
*   **关键输入**: `TaskId`。
*   **返回数据**: 
    *   `Status`: 同上。
    *   `FileUrl`: 当状态为 `SUCCESSED` 时，返回下载链接。

## 限制与注意事项

> **注意**：
> 1. **API 版本变更**：部分接口（如 `AddAuditTerms`, `ListAuditTerms`, `SubmitImportTermsTask` 等）在 2025-11-11 有入参或返回结构的变更记录。集成前请务必核对 OpenAPI Explorer 中的最新定义，避免使用已弃用的字段（如 `AddAuditTerms` 中的 `Data` boolean 字段）。
> 2. **权限配置**：调用这些 API 需要在 RAM 策略中授予对应的 `aimiaobi:*` 权限点。若使用子账号，请确保其具备目标 `WorkspaceId` 的访问权限。
> 3. **异步任务轮询**：导入和导出均为异步操作，客户端应实现合理的轮询逻辑（建议间隔几秒查询一次 `Fetch...Task` 接口），直到状态变为 `SUCCESSED` 或 `FAILED`。不要假设提交后立即完成。
> 4. **文件上传依赖**：使用 `SubmitImportTermsTask` 前，必须先通过通用的文件上传接口获取有效的 `FileKey`，直接传入本地路径或无效 Key 会导致任务失败。

## 来源文档

- [妙笔-文章审校-词库管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-5fae5895088bd492.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-thesaurus-management)
- [AddAuditTerms - 添加自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-addauditterms-c2e7e65e3718af44.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-addauditterms)
- [EditAuditTerms - 编辑自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-editauditterms-ce093d7e95e2db64.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-editauditterms)
- [ListAuditTerms - 获取自定义词库记录](../../raw/_short/api-aimiaobi-2023-08-01-listauditterms-1cf5da35bc82f01e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listauditterms)
- [FetchImportTermsTask - 获取导入词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimporttermstask-12ad325ce266ad04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimporttermstask)
- [SubmitImportTermsTask - 提交导入词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitimporttermstask-a5e8e8627cfa2b43.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitimporttermstask)
- [DeleteAuditTerms - 删除指定词库记录](../../raw/_short/api-aimiaobi-2023-08-01-deleteauditterms-dcec0441ef3384b0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deleteauditterms)
- [FetchExportTermsTask - 获取导出词库任务结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchexporttermstask-029fa7b5f8e826dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchexporttermstask)
- [SubmitExportTermsTask - 提交导出词库任务](../../raw/_short/api-aimiaobi-2023-08-01-submitexporttermstask-ded711ad9a7779f9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitexporttermstask)


