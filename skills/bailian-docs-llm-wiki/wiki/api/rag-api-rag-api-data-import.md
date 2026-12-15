# rag api rag api data import

百炼平台 RAG API 的数据导入模块提供了一套完整的接口，用于管理非结构化数据的类目、文件及数据集。开发者可通过该模块实现从本地上传、OSS 批量导入到权限控制（ACL）的全流程数据接入，为构建知识库和智能体应用提供底层数据支撑。

## 核心功能与接口概览

数据导入接口统一使用 Base URL `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，路径前缀为 `/api/v1/connector/dash/`，鉴权方式与其他 Knowledge API 一致 [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md)。主要功能分为以下三类：

### 1. 类目管理 (Category)
类目用于组织和管理数据文件。当前仅支持 `UNSTRUCTURED`（非结构化）类型。
*   **新增类目**：创建新的分类容器。
*   **查询类目列表**：支持按名称、父类目或数据集 ID 过滤，注意分页参数名为 `maxResult`（单数），传入复数形式会被静默忽略 [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md)。
*   **删除类目**：**不可逆操作**。删除后，该类目下的文件将变为“未归类”状态，且无法恢复原有的类目关联关系 [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md)。

### 2. 文件管理 (File)
支持文件的上传、注册、查询、标签管理及权限设置。
*   **手动上传流程**：需严格遵循三步走策略：
    1.  **申请租约** (`applyFileUploadLease`)：获取 OSS 预签名 URL 和 `leaseId`。注意 `sizeBytes` 必须以**字符串格式**传入 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)。
    2.  **PUT 上传**：使用返回的 URL 和 Headers 将文件二进制内容上传至 OSS。
    3.  **注册文件** (`addFile`)：使用 `leaseId` 将文件正式注册到数据中心。
*   **OSS 批量导入**：通过 `addFilesFromAuthorizedOss` 接口直接从已授权的阿里云 OSS Bucket 导入文件，无需经过本地中转，适合大规模数据迁移 [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md)。
*   **查询与删除**：支持查询文件列表（单次最多查 20 个 ID）、详情及永久删除文件。需注意，删除文件仅移除数据管理层面的记录，若需从知识库移除切片索引，需另行调用文档删除接口 [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md)。

### 3. 数据集管理 (Connector)
数据集是文件存储的逻辑容器，支持配置存储类型（平台托管或自定义 OSS）及 ACL 权限开关。
*   **新增/查询数据集**：当前仅支持 `FILE` 类型数据集。
*   **更新 ACL**：开启或关闭数据集的文件级权限控制。关闭 ACL 时，服务端会检查知识库引用情况，若被引用则无法关闭；关闭成功后会清空数据集内所有文件的当前权限 [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md)。

## 关键参数说明

| 参数名 | 适用接口 | 说明 | 注意事项 |
| :--- | :--- | :--- | :--- |
| `category` / `categoryId` | addFile / listFile | 类目 ID | **易错点**：在 `addFile` 中字段名为 `category`，而在 `listFile` 等查询接口中为 `categoryId`，请勿混淆 [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)。 |
| `parser` | addFile / ossImport | 解析器类型 | 可选值包括 `AUTO_SELECT`, `DOCMIND`, `DASH_QWEN_VL_PARSER` 等。若选择 Qwen VL 解析，必须同时传入 `parserConfig`。 |
| `tags` | batchUpdateTag / addFile | 文件标签 | 单个文件最多 100 个标签，总字符长度不超过 700，单个标签最长 64 字符 [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md)。 |
| `aclScope` | batchUpdateAcl / ossImport | 身份标签 | 格式如 `u:bailian:10086` (用户), `d:bailian:4521` (部门)。手动设置时每次最多 2000 个标签 [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md)。 |
| `updateMode` | batchUpdateTag / Acl | 更新模式 | `OVERWRITE`/`REPLACE` 覆盖原有数据；`APPEND` 追加并去重。 |

## 限制与注意事项

> **注意**：
> 1. **HTTP 状态码陷阱**：业务失败时（如参数错误），HTTP 状态码仍可能返回 `200`。开发者必须解析响应体中的 `status` 字段（成功为 200，失败为 400）和 `code` 字段（如 `InvalidParameter`）来判断请求是否真正成功 [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md)。
> 2. **OSS 授权前置条件**：使用 OSS 批量导入前，必须在阿里云 RAM 控制台确认已创建 `AliyunServiceRoleForBailian` 服务关联角色，否则调用将直接返回权限错误 [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md)。
> 3. **会话文件生命周期**：若 `categoryType` 设为 `SESSION_FILE`，文件仅在当前会话有效，关闭会话后过期（最长保留 7 天），不支持长期保存，且此类文件不支持更改解析器 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)。
> 4. **ACL 兼容性**：语雀来源的文件不支持 ACL 功能，其 `aclStatus` 将显示为 `NOT_SUPPORTED` [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)。

## 来源文档

- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)


