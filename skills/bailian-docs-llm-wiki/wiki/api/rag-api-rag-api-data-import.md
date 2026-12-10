# rag api rag api data import

数据导入（Data Import）是百炼 Knowledge API（原 RAG API）中负责数据中心资源管理的接口集合，涵盖数据集（Connector）、类目（Category）、文件（File）的增删查改，以及标签与 ACL 权限维护。所有接口均为 POST 请求，路径前缀统一为 `/api/v1/connector/dash/`，与其他 Knowledge API 共用 Base URL 和鉴权方式。本页汇总各接口的用途、关键参数与易错点，便于开发者快速集成。

## 通用约定

- **Base URL**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，其中 `{workspace_id}` 为业务空间 ID。
- **鉴权**：请求头携带 `Authorization: Bearer $BAILIAN_API_KEY`，API Key 从[控制台 API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key)获取。
- **结果判断**：业务失败时 HTTP 状态码仍可能为 200，必须根据响应体中的 `status`（成功为 `200`）与 `code`（成功为 `Success`）判断结果；排查问题时提供 `requestId`。
- **常见错误码**：`InvalidParameter`（400，参数无效）、`InvalidApiKey`（401，鉴权失败）。

> **注意**：部分接口（如 [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md)、[注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)、批量更新类接口）的响应示例使用 `status_code` 字段且 `data` 为空对象，而响应字段表描述的是 `status` 字段及非空 `data`（如 `fileId`、`results`）。示例与字段说明存在不一致，建议以实际返回为准，并同时兼容两种字段名做解析。

## 接口总览

| 分组 | 接口 | 路径（省略前缀） | 说明 |
| --- | --- | --- | --- |
| 数据集 | addConnector | `addConnector` | 创建数据集，仅支持 `FILE` 类型 |
| 数据集 | getConnector | `getConnector` | 按 ID 或名称查询数据集详情 |
| 数据集 | updateConnector | `updateConnector` | 开启/关闭数据集 ACL |
| 类目 | listCategory | `listCategory` | 查询类目列表，支持过滤与分页 |
| 类目 | addCategory | `addCategory` | 新增类目，名称 1~20 字符 |
| 类目 | deleteCategory | `deleteCategory` | 删除类目（不可逆） |
| 文件 | applyFileUploadLease | `applyFileUploadLease` | 申请上传租约，返回 OSS 预签名 URL |
| 文件 | addFile | `addFile` | 用租约注册文件到数据中心 |
| 文件 | addFilesFromAuthorizedOss | `addFilesFromAuthorizedOss` | 从已授权 OSS Bucket 批量导入 |
| 文件 | listFile | `listFile` | 查询文件列表，支持过滤与分页 |
| 文件 | describeFile | `describeFile` | 查询文件详情（含标签、ACL） |
| 文件 | deleteFile | `deleteFile` | 永久删除文件（不可逆） |
| 元数据 | batchUpdateFileTag | `batchUpdateFileTag` | 批量覆盖/追加文件标签 |
| 元数据 | batchUpdateFileAcl | `batchUpdateFileAcl` | 批量覆盖/追加文件 ACL 标签 |

完整接口目录见 [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md)。

## 数据集管理

### 新增数据集（addConnector）

关键参数：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `connectorType` | 是 | 当前仅支持 `FILE` |
| `connectorName` | 是 | 1~20 字符 |
| `description` | 是 | 1~200 字符 |
| `fileConnectorConfig.storeType` | 是 | `PLATFORM`（平台托管）或 `CUSTOM`（自定义 OSS） |
| `fileConnectorConfig.regionId` / `bucketName` | 条件 | `storeType=CUSTOM` 时必填 |
| `aclEnabled` | 否 | 默认 `false`；只接受 JSON 布尔值，字符串和 `null` 均无效 |

开启 ACL 时服务端会校验工作空间资格，失败时 `message` 可能为「当前工作空间没有符合条件的企业级知识库，无法开启 ACL」。详见 [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md)。

### 查询数据集（getConnector）

`connectorId` 与 `connectorName` 至少传一个，两者都传时以 `connectorId` 为准。响应包含 `connectorSubType`（如 `UNSTRUCTURED`）、`gmtCreate`/`gmtModified`（格式 `YYYY-MM-DD HH:mm:ss`）和 `aclEnabled` 开关状态。

### 更新数据集 ACL（updateConnector）

- `aclEnabled=true`：资格校验与创建数据集时相同。
- `aclEnabled=false`：服务端先向 RAG 查询知识库引用情况；**关闭成功后会清空数据集内文件的当前权限**。若数据集已被知识库引用则无法关闭，`message` 为「数据集已被知识库引用，无法关闭 ACL」。

## 类目管理

- **[查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md)**（listCategory）：`type` 必填且仅支持 `UNSTRUCTURED`；可选 `parentId`、`categoryName`（精确匹配）、`connectorId` 过滤。
- **新增类目**（addCategory）：`categoryName`（1~20 字符）、`categoryType=UNSTRUCTURED` 必填；可选 `parentCategoryId` 创建子类目、`connectorId` 关联数据集。
- **删除类目**（deleteCategory）：仅需 `categoryId`。**操作不可逆**，删除后该类目下文件变为未归类状态，无法恢复原有关联，调用前请确认无业务依赖。

> **注意**：分页参数名为 `maxResult`（单数，默认 20），传入 `maxResults`（复数）会被**静默忽略**而不报错。翻页时将上一页响应的 `nextToken` 原样传入即可，配合 `hasNext` 判断是否继续。此规则同样适用于 listFile。

另外注意类目相关接口的字段命名不统一：listCategory 用 `type`/`parentId`，addCategory 用 `categoryType`/`parentCategoryId`，请勿混用。

## 文件上传与导入

### 三步上传流程（本地文件）

1. **申请租约**：调用 `applyFileUploadLease`，获取 `leaseId` 与 OSS 预签名上传参数（`param.url`、`param.method=PUT`、`param.headers`）。
2. **PUT 上传到 OSS**：使用返回的 URL 和 headers（含 `x-bailian-extra`、`Content-Type`）通过 HTTP PUT 上传文件二进制内容。
3. **注册文件**：调用 `addFile`，传入 `leaseId` 完成注册，返回 `fileId`。

[申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) 的关键参数与易错点：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `category` | 是 | 类目 ID。**字段名是 `category`，不是 `categoryId`** |
| `fileName` | 是 | 含扩展名 |
| `sizeBytes` | 是 | **必须以字符串传入**（如 `"1048576"`），传数字会失败 |
| `contentMd5` | 是 | 文件内容 MD5（Base64 编码），1~64 字符 |
| `categoryType` | 否 | 默认 `UNSTRUCTURED`；`SESSION_FILE` 用于智能体会话文件 |
| `useInternalEndpoint` | 否 | 是否走内网 Endpoint，默认 false |

> **注意**：`category` vs `categoryId` 是最常见的踩坑点——`applyFileUploadLease` 和 `addFile` 使用 `category`，而 `listFile`、`addFilesFromAuthorizedOss` 使用 `categoryId`。此外，`SESSION_FILE` 类型要求租约与注册两步的 `categoryType` 一致，此类文件仅当前会话有效，关闭会话后过期（最长 7 天），不支持长期保存。

### 注册文件（addFile）解析器选择

`parser` 为必填，可选值：

| 取值 | 说明 |
| --- | --- |
| `AUTO_SELECT` | 自动选择解析器 |
| `DOCMIND` | 智能文档解析 |
| `DOCMIND_DIGITAL` | 电子文档解析 |
| `DOCMIND_LLM_VERSION` | 大模型文档解析 |
| `DASH_QWEN_VL_PARSER` | Qwen VL 视觉解析，须同时传 `parserConfig`（`modelName` 枚举 `qwen3-vl-plus`，`modelPrompt` 1~1500 字符） |
| `DOCMIND_LLM_VERSION_MEDIA` | 音视频解析 |

其他可选参数：`tags`（最多 100 个，单标签 ≤64 字符，总长 ≤700）、`aclScope`（初始读取范围，ACL 关闭时请省略，传 `[]` 也会校验失败）、`originalFileUrl`（关联外链，随召回结果通过 `docUrl` 返回，需应用开启知识库并启用「展示回答来源」）。`categoryType=SESSION_FILE` 时系统使用默认解析方式，不支持更改。

### OSS 批量导入（addFilesFromAuthorizedOss）

前提：需在 RAM 控制台创建服务关联角色 `AliyunServiceRoleForBailian`，授权百炼访问您的 OSS Bucket，否则返回权限错误。

关键参数：`categoryId`、`categoryType`、`ossBucket`、`ossRegionId` 必填；`fileDetails` 为 1~10 个元素（每项含 `fileName` 1~500 字符、`ossKey` 1~256 字符，可单独指定 `parser`/`parserConfig`）；`overWriteFileByOssKey=true` 时覆盖同 ossKey 的已有文件。

> **注意**：OSS 批量导入的 `tags` 上限为 **10 个**，与 addFile / batchUpdateFileTag 的 100 个上限不同，批量打标建议改用 batchUpdateFileTag。

## 文件查询与删除

- **listFile**：`categoryId` 必填；`fileName` 按**不含扩展名**精确匹配（文件 `a.md` 应传 `a`）；`fileIds` 批量查询单次最多 20 个。响应含 `status`（`INIT`/`PARSING`/`PARSE_SUCCESS`/`FAIL`）、`parser`、`sizeBytes`、`parseErrorMessage`、ACL 相关字段等。
- **describeFile**：传 `fileId`，额外返回 `tags`、`aclScope`、`aclSyncTime`（ISO 8601 UTC）等详情。
- **deleteFile**：传 `fileId`，**永久删除且不可恢复**。注意本接口仅删除数据管理（数据集）中的文件，**不会删除已导入知识库的文档及其切片索引**；如需从知识库移除，须另行调用删除文档接口（`rag-api-delete-document`）。

## 标签与 ACL 批量维护

### 批量更新标签（batchUpdateFileTag）

- `fileInfos`：1~20 个元素，每项含 `fileId` 与 `tags`（≤100 个标签，单标签 ≤64 字符，总长 ≤700）。
- `updateMode`：`OVERWRITE` 替换全部现有标签；`APPEND` 追加。
- 响应 `data.results[]` 逐文件返回 `success`，需逐项检查。

### 批量更新文件 ACL（batchUpdateFileAcl）

前提：工作空间支持 ACL 且目标 FILE 数据集已开启 ACL。**仅处理手动上传（LOCAL）和 OSS 文件**，只读来源（飞书、钉钉、SharePoint、语雀等）直接跳过，结果中无对应项。

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `connectorId` | 是 | 目标文件数据集 ID |
| `codeList` | 是 | 1~100 个文件 ID，重复只处理一次 |
| `updateMode` | 否 | 默认 `REPLACE`（覆盖）；`APPEND` 追加去重。**区分大小写** |
| `aclScope` | 是 | 显式 `null` 按 `[]` 处理；`REPLACE` 传 `[]` 清空，`APPEND` 传 `[]` 保留原值 |

标签格式（手动设置统一使用 `bailian` 来源）：`u:bailian:{用户ID}`、`d:bailian:{部门ID}`、`g:bailian:{群组ID}`、`s:public`（显式公开）。每文件最多 2000 个标签，单标签 ≤512 字符，主体 ID 不能含空白或冒号；追加后超限的文件返回单项失败。

错误处理分两层：整批校验失败读外层 `code`/`message`；单文件失败读 `data.results[]` 中对应项的 `errorCode`/`errorMessage`（文件不存在、已删除或属于其他数据集时该项 `success=false`，其余文件继续处理）。

ACL 状态枚举（describeFile 返回的 `aclStatus`）：`UNSET`（未设置/已清空）、`EXPLICIT`（已设置）、`FAILED`（源端读取失败）、`OVERFLOW`（超限）、`UNSUPPORTED`（无法转换）、`NOT_SUPPORTED`（语雀文件不支持）。完整取值见 [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)。

> **注意**：两个批量接口的覆盖模式命名不一致——batchUpdateFileTag 用 `OVERWRITE`，batchUpdateFileAcl 用 `REPLACE`，且后者区分大小写，请勿套用。

## 限制速查

| 项目 | 限制 |
| --- | --- |
| 类目/数据集名称 | 1~20 字符 |
| 数据集描述 | 1~200 字符 |
| 分页每页条数 | `maxResult` 默认 20 |
| listFile 批量 fileIds | ≤20 个 |
| batchUpdateFileTag 文件数 | 1~20 个 |
| 文件标签（addFile / batchUpdateFileTag） | ≤100 个，单个 ≤64 字符，总长 ≤700 |
| 文件标签（OSS 导入） | ≤10 个 |
| batchUpdateFileAcl 文件数 | 1~100 个 |
| ACL 标签 | ≤2000 个/文件，单个 ≤512 字符 |
| OSS 导入 fileDetails | 1~10 个 |
| SESSION_FILE 有效期 | 会话关闭后过期，最长 7 天 |
| 类目类型 | 仅 `UNSTRUCTURED`（会话文件走 `SESSION_FILE` categoryType） |
| 数据集类型 | 仅 `FILE` |

## 来源文档

- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)


