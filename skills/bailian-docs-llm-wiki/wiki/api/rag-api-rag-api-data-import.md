# rag api rag api data import

数据导入（Data Import）是百炼 Knowledge（原 RAG）API 中负责“把数据放进数据中心”的一组接口，覆盖数据集（Connector）、类目（Category）、文件（File）三层对象的生命周期管理，以及标签与 ACL 权限的批量维护。所有接口均为 `POST`，统一路径前缀 `/api/v1/connector/dash/`，与其他 Knowledge API 共用 Base URL 与鉴权方式。典型链路为：创建数据集 → 创建类目 → 上传/导入文件 → 查询解析状态 → 打标签与设置 ACL → 供知识库索引使用。

## 接口总览

完整接口清单见 [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md)。

| 分组 | 接口路径（前缀 `/api/v1/connector/dash/`） | 用途 |
| --- | --- | --- |
| 数据集 | `addConnector` / `getConnector` / `updateConnector` | 创建数据集、查询详情、开关 ACL |
| 类目 | `addCategory` / `listCategory` / `deleteCategory` | 类目的增删查 |
| 文件上传 | `applyFileUploadLease` / `addFile` | 申请租约 + 注册文件（配合 OSS PUT） |
| 批量导入 | `addFilesFromAuthorizedOss` | 从已授权 OSS Bucket 批量导入 |
| 文件查询 | `listFile` / `describeFile` | 列表查询、单文件详情 |
| 文件维护 | `deleteFile` / `batchUpdateFileTag` / `batchUpdateFileAcl` | 删除、批量标签、批量 ACL |

## 通用约定

- **Base URL**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- **鉴权**：请求头 `Authorization: Bearer $BAILIAN_API_KEY`，`Content-Type: application/json`。
- **响应结构**：`code`（成功为 `Success`）、`message`、`requestId`、`data`、业务状态码。
- **错误判定**：业务失败时 **HTTP 状态码仍为 200**，必须读取响应体的业务状态码与 `code` 判断结果。常见错误码：`InvalidParameter`（400，参数无效）、`InvalidApiKey`（401，鉴权失败）。

> **注意**：业务状态码字段名在不同接口文档中不一致——类目/文件查询类接口示例为 `status`，而 `addFile`、`batchUpdateFileTag`、`batchUpdateFileAcl`、`addConnector`、`updateConnector`、`deleteFile` 等示例为 `status_code`。客户端建议同时兼容两个字段，不要只判断 HTTP 状态码。

## 数据集（Connector）

数据集是文件与 ACL 的容器，ACL 只能在数据集层面开启。

**新增数据集** `addConnector`（详见 [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md)）：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `connectorType` | 是 | 当前仅支持 `FILE` |
| `connectorName` | 是 | 1~20 字符 |
| `description` | 是 | 1~200 字符 |
| `fileConnectorConfig.storeType` | 是 | `PLATFORM`（平台托管）或 `CUSTOM`（自定义 OSS） |
| `fileConnectorConfig.regionId` / `bucketName` | 条件必填 | `storeType=CUSTOM` 时必填 |
| `aclEnabled` | 否 | 默认 `false`，只接受 JSON 布尔值，字符串与显式 `null` 无效 |

返回 `data.connectorId`。

**查询数据集** `getConnector`：`connectorId` 与 `connectorName` 至少传一个，同时传入以 `connectorId` 为准。返回 `connectorType`、`connectorSubType`（如 `UNSTRUCTURED`）、`gmtCreate`/`gmtModified`（`YYYY-MM-DD HH:mm:ss`）、`aclEnabled`。

**更新 ACL** `updateConnector`：传 `connectorId` + `aclEnabled`。关闭 ACL 时服务端会检查知识库引用情况，**关闭成功后会清空数据集内文件的当前权限**。失败提示示例：`当前工作空间没有符合条件的企业级知识库，无法开启 ACL`、`数据集已被知识库引用，无法关闭 ACL`。

## 类目（Category）

| 接口 | 关键参数 |
| --- | --- |
| `addCategory` | `categoryName`（1~20 字符，必填）、`categoryType`（必填，仅 `UNSTRUCTURED`）、`parentCategoryId`（可选，建子类目）、`connectorId`（可选，关联数据集） |
| `listCategory` | `type`（必填，仅 `UNSTRUCTURED`）、`parentId`、`categoryName`（精确匹配）、`connectorId`、`nextToken`、`maxResult`（默认 20） |
| `deleteCategory` | `categoryId`（必填） |

> **注意**：新增类目用 `categoryType` + `parentCategoryId`，查询类目用 `type` + `parentId`，字段名不对称，勿混用。分页参数为 **`maxResult`（单数）**，传入 `maxResults` 会被静默忽略（`listFile` 同理）。

删除类目不可逆，类目下文件会变为“未归类”状态，原关联关系无法恢复。

## 文件上传：三步流程

单文件上传必须按顺序完成三步，详见 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) 与 [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)。

1. **申请租约** `applyFileUploadLease`：传 `category`（类目 ID）、`fileName`（含扩展名）、`sizeBytes`、`contentMd5`（Base64 编码的 MD5，1~64 字符）。返回 `data.leaseId` 与 `data.param`（`url`、`method=PUT`、`headers`，含 `x-bailian-extra` 与 `Content-Type`）。
2. **PUT 上传到 OSS**：使用返回的 `param.url`，原样携带 `param.headers`，以 HTTP PUT 上传文件二进制内容。
3. **注册文件** `addFile`：传 `leaseId`、`category`、`parser`，可选 `tags`、`aclScope`、`originalFileUrl`、`parserConfig`。返回 `data.fileId`。

关键约束：

- `sizeBytes` 必须以**字符串**传入（如 `"1048576"`），传数字会失败。
- 类目 ID 字段名为 **`category`**，不是 `categoryId`；可传 `default` 使用系统默认类目。
- `useInternalEndpoint`（租约接口，默认 false）用于走安全存储空间内网 Endpoint。
- `categoryType`：`UNSTRUCTURED`（默认，用于知识库）或 `SESSION_FILE`（智能体会话文件）。两个接口的 `categoryType` 必须一致；`SESSION_FILE` 仅当前会话有效，关闭会话后过期（最长 7 天），不支持长期保存，且解析方式固定不可改。
- `originalFileUrl`：仅在智能体应用开启知识库并启用“展示回答来源”时生效，召回结果通过 `docUrl` 返回。

> **注意**：`applyFileUploadLease` / `addFile` 使用 `category`，而 `listFile` / `addFilesFromAuthorizedOss` 使用 `categoryId`，这是历史命名差异，需按接口区分。

### 解析器（parser）

`addFile` 与 OSS 导入的 `fileDetails[].parser` 支持：

| 取值 | 说明 |
| --- | --- |
| `AUTO_SELECT` | 自动选择解析器（OSS 导入默认值） |
| `DOCMIND` | 智能文档解析 |
| `DOCMIND_DIGITAL` | 电子文档解析 |
| `DOCMIND_LLM_VERSION` | 大模型文档解析 |
| `DASH_QWEN_VL_PARSER` | Qwen VL 视觉解析，**必须同时传 `parserConfig`** |
| `DOCMIND_LLM_VERSION_MEDIA` | 音视频解析 |

`parserConfig`：`modelName`（枚举 `qwen3-vl-plus`）、`modelPrompt`（1~1500 字符）。`categoryType=UNSTRUCTURED` 时按类目的数据解析设置解析文件。

> **注意**：查询类接口返回的 `parser` 值与请求枚举不一致——[查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) 示例返回 `DASHSCOPE_DOCMIND`（字段说明还提到 `DOCUMENT_PARSE_LLM`），[查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) 示例返回 `DOCMIND_DIGITAL`。请勿将查询结果中的 `parser` 直接回填到 `addFile` 请求。

## 从 OSS 批量导入

`addFilesFromAuthorizedOss`，详见 [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md)。前置条件：在 RAM 控制台已创建服务关联角色 `AliyunServiceRoleForBailian`，否则返回权限错误。

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `categoryId` / `categoryType` | 是 | 类目 ID；`UNSTRUCTURED` 或 `SESSION_FILE` |
| `ossBucket` / `ossRegionId` | 是 | Bucket 名称与地域（如 `cn-beijing`） |
| `fileDetails` | 是 | 1~10 个元素；`fileName`（1~500 字符）、`ossKey`（1~256 字符）必填，`parser`、`parserConfig` 可选 |
| `tags` | 否 | 最多 10 个标签 |
| `aclScope` | 否 | 本批文件共用的初始读取范围 |
| `overWriteFileByOssKey` | 否 | 同 `ossKey` 已存在时是否覆盖，默认 false |

> **注意**：标签上限在不同接口不一致——OSS 导入的 `tags` 最多 **10 个**，而 `addFile` 与 `batchUpdateFileTag` 允许 **100 个**（总长 ≤700、单个 ≤64 字符）。批量导入时按 10 个上限设计。

## 文件查询与删除

**`listFile`**：`categoryId` 必填；`fileName` 为**不含扩展名**的精确匹配（`a.md` 应传 `a`）；`fileIds` 单次最多 20 个；分页用 `nextToken` + `maxResult`（默认 20），响应含 `hasNext`、`totalCount`、`nextToken`。列表元素包含 `fileId`、`status`、`fileName`、`fileType`、`parser`、`sizeBytes`、`uploadTime`、`category`、`parseErrorMessage`、`aclEnabled`、`aclStatus`、`sourcePlatform`。

**`describeFile`**：传 `fileId`，额外返回 `tags`、`aclScope`、`aclSyncTime`（ISO 8601 UTC，如 `2026-11-30T08:00:00Z`）。文件状态枚举：`INIT`、`PARSING`、`PARSE_SUCCESS`、`FAIL`；解析失败原因见 `parseErrorMessage`。

**`deleteFile`**：传 `fileId`，不可逆。

> **注意**：`deleteFile` **仅删除数据管理（数据集）中的文件**，不会删除已导入知识库的文档及其切片索引。需从知识库移除时，另见 [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) 中指向的“删除文档”接口。

## 标签与 ACL

### 批量更新标签

`batchUpdateFileTag`：`fileInfos` 为 1~20 个 `{fileId, tags}`；`updateMode` 取 `OVERWRITE`（替换全部现有标签）或 `APPEND`（追加）。单文件标签最多 100 个，总字符长度 ≤700，单标签 ≤64 字符。响应 `data.results[]` 逐文件返回 `fileId` 与 `success`。

### 批量更新 ACL

`batchUpdateFileAcl`（详见 [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md)）要求工作空间支持 ACL 且目标 FILE 数据集已开启 ACL。

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `connectorId` | 是 | 目标文件数据集 ID |
| `codeList` | 是 | 1~100 个 `fileId`，重复只处理一次 |
| `updateMode` | 否 | 默认 `REPLACE`（覆盖）；`APPEND` 追加并去重。**区分大小写** |
| `aclScope` | 是 | 必须提供字段；显式 `null` 按 `[]` 处理。`REPLACE` 传 `[]` 清空，`APPEND` 传 `[]` 保留原值 |

- 仅处理 `LOCAL`、`OSS` 来源文件；只读来源（飞书、钉钉、SharePoint、语雀、DASH、UNKNOWN）**直接跳过且结果中无对应项**，全部跳过时 `results` 为 `[]`。
- 追加后超过 2000 个标签的文件返回单项失败；文件不存在/已删除/属于其他数据集时该项 `success=false`，其余继续处理。
- 错误读取分层：整批校验失败读外层 `code`/`message`；单文件失败读 `data.results[].errorCode`/`errorMessage`。

> **注意**：标签接口的覆盖模式名为 `OVERWRITE`，ACL 接口为 `REPLACE`，两者不可互换。

### 身份标签与权限状态

标签格式（手动设置时用户/部门/群组统一使用 `bailian` 来源，每次最多 2000 个、单个最长 512 字符，主体 ID 不含空白或冒号）：

| 示例 | 含义 |
| --- | --- |
| `u:bailian:10086` | 指定用户可读 |
| `d:bailian:4521` | 指定部门可读 |
| `g:bailian:group123` | 指定群组可读 |
| `s:public` | 显式公开 |
| `[]` | 空标签 |

`aclStatus`：`UNSET`（未设置或已清空）、`EXPLICIT`（已设置）、`FAILED`（源端读取/解析失败）、`OVERFLOW`（数量或长度超限）、`UNSUPPORTED`（无法转换）、`NOT_SUPPORTED`（语雀文件不支持 ACL）。

`aclScope` 中的源端标签可包含 `feishu`、`dtalk`、`sharepoint`，而 `sourcePlatform` 枚举为 `FEISHU`、`DINGDING`、`SHAREPOINT`、`YUQUE` 等，两套命名不同，解析时勿直接字符串比对。

## 限制与注意事项速查

- 类目名 1~20 字符；数据集名 1~20 字符、描述 1~200 字符；类型当前仅 `UNSTRUCTURED` / `FILE`。
- `listFile.fileIds` ≤20；`batchUpdateFileTag.fileInfos` 1~20；`batchUpdateFileAcl.codeList` 1~100；OSS `fileDetails` 1~10。
- 分页参数为 `maxResult`（单数），默认 20；翻页依赖响应 `nextToken` 与 `hasNext`。
- `sizeBytes` 传字符串；`aclEnabled` 传 JSON 布尔值。
- ACL 关闭时上传/导入请**省略** `aclScope`，传 `[]` 也会校验失败；ACL 开启时省略或 `[]` 均保存为空标签。
- 关闭数据集 ACL 会清空文件当前权限；删除类目、删除文件均不可逆。
- 所有接口业务失败仍返回 HTTP 200，务必按响应体状态码与 `code` 判定，并保留 `requestId` 便于排查。

## 来源文档

- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)


