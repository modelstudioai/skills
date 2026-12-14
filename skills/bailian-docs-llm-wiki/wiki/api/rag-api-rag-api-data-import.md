# rag api rag api data import

百炼平台的数据导入 API 提供了一套完整的接口，用于管理非结构化数据的类目、文件及数据集。开发者可以通过这些接口实现文件的上传注册、批量标签更新、ACL 权限控制以及从 OSS 批量导入数据等功能，从而构建和维护知识库所需的数据基础。所有接口均使用统一的 Base URL 和鉴权方式，路径前缀为 `/api/v1/connector/dash/`。

## 核心功能与接口概览

数据导入模块主要包含以下三类操作：
1. **类目管理**：创建、查询和删除用于组织文件的类目。
2. **文件管理**：包括申请上传租约、注册文件、查询文件列表/详情、删除文件以及批量更新标签。
3. **数据集与 ACL 管理**：创建数据集、查询数据集信息、开启或关闭数据集级别的 ACL 权限，以及批量更新文件级的 ACL 身份标签。

详细的功能列表可参考 [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) 中的子文档索引。

## 关键参数与使用方式

### 1. 通用请求规范
*   **Method**: 所有接口均为 `POST`。
*   **Headers**: 需携带 `Authorization: Bearer <API_KEY>` 和 `Content-Type: application/json`。
*   **Base URL**: `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。
*   **响应判断**: 业务成功时 HTTP 状态码通常为 200，但需检查响应体中的 `code` 字段是否为 `Success` 以及 `status` 字段是否为 `200`。若失败，HTTP 状态码可能仍为 200，需根据 `code` 和 `message` 排查错误。

### 2. 文件上传流程（三步走）
手动上传文件需严格遵循以下顺序：
1.  **申请租约**：调用 `applyFileUploadLease` 获取 `leaseId` 和 OSS 预签名 URL。注意 `sizeBytes` 必须以**字符串格式**传入。
2.  **上传至 OSS**：使用返回的 `param.url` 和 `param.headers` 通过 HTTP PUT 上传文件二进制内容。
3.  **注册文件**：调用 `addFile`，传入 `leaseId` 将文件正式注册到数据中心。

> **注意**：在 [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) 接口中，类目 ID 的参数名为 `category`，而在 [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) 等其他接口中通常使用 `categoryId`。请务必区分不同接口的参数命名差异，避免传参错误。

### 3. 分页查询
查询类目列表 (`listCategory`) 和文件列表 (`listFile`) 时支持分页：
*   首次请求不传 `nextToken`。
*   翻页时传入上一页响应中的 `nextToken`。
*   每页数量由 `maxResult` 控制（默认 20）。
*   **易错点**：参数名是 `maxResult`（单数），如果误传 `maxResults`（复数），该参数会被静默忽略，导致返回默认条数。

### 4. ACL 权限管理
*   **数据集级开关**：通过 `updateConnector` 接口设置 `aclEnabled` 为 `true` 或 `false`。关闭 ACL 会清空数据集内文件的当前权限。
*   **文件级标签**：通过 `batchUpdateFileAcl` 接口批量设置文件的 `aclScope`。
    *   `REPLACE` 模式：覆盖原有标签。
    *   `APPEND` 模式：追加标签并去重。
    *   仅支持手动上传（LOCAL）和 OSS 来源的文件进行批量编辑；飞书、钉钉等同步来源的文件不支持直接编辑 ACL。

## 限制与注意事项

1.  **不可逆操作警告**：
    *   调用 `deleteCategory` 删除类目后，该类目下的文件将变为“未归类”状态，且原有的类目关联关系无法恢复。
    *   调用 `deleteFile` 永久删除文件数据，无法恢复。注意此操作仅删除数据管理中的源文件，不会自动删除已导入知识库的切片索引，如需移除知识库文档需另行调用文档删除接口。

2.  **参数约束**：
    *   **类目名称**：长度 1~20 个字符。
    *   **文件名过滤**：在 `listFile` 中按名称过滤时，需去掉扩展名（如查 `a.md` 应传 `a`）。
    *   **批量限制**：
        *   `listFile` 中 `fileIds` 单次最多传入 20 个。
        *   `batchUpdateFileTag` 中 `fileInfos` 数组长度为 1~20。
        *   `batchUpdateFileAcl` 中 `codeList` 数组长度为 1~100。
        *   `addFilesFromAuthorizedOss` 中 `fileDetails` 数组长度为 1~10。
    *   **标签限制**：单个文件最多 100 个标签，总字符长度不超过 700，单个标签最长 64 字符。ACL 标签每个文件最多 2000 个，单个标签最长 512 字符。

3.  **OSS 导入前提**：
    *   使用 `addFilesFromAuthorizedOss` 前，必须在阿里云 RAM 控制台确认已创建 `AliyunServiceRoleForBailian` 服务关联角色，否则将因权限不足报错。

4.  **解析器配置**：
    *   在 `addFile` 中，若选择 `DASH_QWEN_VL_PARSER`（Qwen VL 解析），必须同时传入 `parserConfig` 对象，指定 `modelName` 和 `modelPrompt`。其他解析器类型无需此配置。

## 来源文档

- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)


