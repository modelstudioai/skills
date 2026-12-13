# rag api rag api data import

数据导入（Data Import）是百炼 Knowledge API（原 RAG API）中负责"把数据放进数据中心"的一组接口，覆盖数据集（Connector）、类目（Category）、文件（File）三层对象的管理，以及本地上传、OSS 批量导入、标签与 ACL 权限维护。所有接口均为 POST，统一路径前缀 `/api/v1/connector/dash/`，与其他 Knowledge API 共用 Base URL 与鉴权方式。本页汇总接口清单、关键参数、调用流程与易踩坑点，完整字段定义见各接口原文。

## 接口总览

完整目录见 [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md)。

| 分组 | 接口路径（POST，前缀 `/api/v1/connector/dash/`） | 用途 |
| --- | --- | --- |
| 数据集 | `addConnector` / `getConnector` / `updateConnector` | 创建数据集、查询详情、开关 ACL |
| 类目 | `addCategory` / `listCategory` / `deleteCategory` | 创建、查询、删除类目 |
| 上传 | `applyFileUploadLease` → PUT OSS → `addFile` | 本地文件三步上传 |
| 批量导入 | `addFilesFromAuthorizedOss` | 从已授权 OSS Bucket 批量导入 |
| 文件查询 | `listFile` / `describeFile` | 列表查询、单文件详情 |
| 文件维护 | `deleteFile` / `batchUpdateFileTag` / `batchUpdateFileAcl` | 删除、批量改标签、批量改 ACL |

## 通用约定

- **Base URL**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- **鉴权**：请求头 `Authorization: Bearer $BAILIAN_API_KEY`，`Content-Type: application/json`。
- **响应结构**：`code`（成功为 `Success`）、`message`、`requestId`、`data`、业务状态字段。
- **错误判定**：业务失败时 **HTTP 状态码仍为 200**，必须读取响应体中的业务状态字段与 `code`。常见错误码：`InvalidParameter`（参数无效，业务状态 400）、`InvalidApiKey`（鉴权失败，401）。
- **分页**：`nextToken` 游标 + `maxResult`（默认 20）。首次不传 `nextToken`，翻页时回传上一页返回的 `nextToken`；`hasNext` 表示是否还有下一页。

> **注意**：分页参数名为 `maxResult`（单数）。传入 `maxResults`（复数）会被**静默忽略**并回落到默认值 20，不会报错，详见 [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) 与 [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md)。

> **注意**：各接口文档的响应示例与响应字段表存在不一致——部分示例（`deleteFile`、`addFile`、`addConnector`、`batchUpdateFileTag`、`batchUpdateFileAcl`、`addFilesFromAuthorizedOss`、`updateConnector`）使用 `status_code` 字段，而字段表统一描述为 `status`。客户端建议同时兼容 `status` 与 `status_code`，并以 `code == "Success"` 作为主要成功判据。

## 数据集（Connector）

- `addConnector`：`connectorType` 当前**仅支持 `FILE`**；`connectorName` 1~20 字符，`description` 1~200 字符（必填）。`fileConnectorConfig.storeType` 取 `PLATFORM`（平台托管）或 `CUSTOM`（自定义 OSS），后者需额外传 `regionId` 与 `bucketName`。`aclEnabled` 默认 `false`，**只接受 JSON 布尔值**，字符串和显式 `null` 均无效。
- `getConnector`：`connectorId` 与 `connectorName` 至少传一个，同时传入时以 `connectorId` 为准。返回 `connectorSubType`、`gmtCreate`/`gmtModified`（`YYYY-MM-DD HH:mm:ss`）、`aclEnabled`。
- `updateConnector`：仅用于开关 ACL。`aclEnabled=false` 时服务端会检查知识库引用情况，**关闭成功后会清空数据集内文件的当前权限**。

开启/关闭 ACL 的典型失败 `message`：`当前工作空间没有符合条件的企业级知识库，无法开启 ACL`、`数据集已被知识库引用，无法关闭 ACL`、`暂时无法查询开启资格/知识库引用，请稍后重试`。参数细节见 [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) 与 [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md)。

## 类目（Category）

| 接口 | 必填参数 | 说明 |
| --- | --- | --- |
| `addCategory` | `categoryName`（1~20 字符）、`categoryType`（仅 `UNSTRUCTURED`） | 可选 `parentCategoryId`、`connectorId` |
| `listCategory` | `type`（仅 `UNSTRUCTURED`） | 可选 `parentId`、`categoryName`（精确匹配）、`connectorId` |
| `deleteCategory` | `categoryId` | 不可逆；类目下文件变为未归类，原关联关系无法恢复 |

> **注意**：同一语义在不同接口中的字段名不同——创建用 `categoryType` / `parentCategoryId`，查询用 `type` / `parentId`。跨接口复用请求体时容易报 `InvalidParameter`。

## 文件上传流程（本地文件）

三步流程，缺一不可（详见 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) 与 [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)）：

1. **申请租约** `applyFileUploadLease`：传 `category`、`fileName`（含扩展名）、`sizeBytes`、`contentMd5`（Base64 编码，1~64 字符）；返回 `leaseId` 与 `param.url` / `param.method`（固定 `PUT`）/ `param.headers`。
2. **PUT 上传到 OSS**：使用返回的 `param.url`，并**原样携带 `param.headers`**（含 `x-bailian-extra`、`Content-Type`）上传文件二进制。
3. **注册文件** `addFile`：传 `leaseId`、`category`、`parser`，可选 `tags`、`aclScope`、`originalFileUrl`、`parserConfig`；返回 `fileId`。

关键坑点：

- `sizeBytes` 在申请租约时**必须为字符串**（如 `"1048576"`），传数字会失败；而查询接口返回的 `sizeBytes` 是整型。
- 类目字段在 `applyFileUploadLease` / `addFile` 中叫 **`category`**，在 `listFile` / `addFilesFromAuthorizedOss` 中叫 **`categoryId`**。`addFile` 可传 `default` 使用系统默认类目。
- `categoryType`：`UNSTRUCTURED`（默认，用于构建知识库）或 `SESSION_FILE`（智能体会话文件）。两处（租约与注册）必须一致；`SESSION_FILE` 仅当前会话有效，关闭会话后过期，**最长 7 天**，不支持长期保存，且解析方式不可更改。
- `originalFileUrl` 仅在智能体应用开启知识库并启用"展示回答来源"时生效，召回结果通过 `docUrl` 返回。

### 解析器与视觉模型

`parser` 取值（`addFile` 与 OSS 导入共用）：

| 取值 | 说明 |
| --- | --- |
| `AUTO_SELECT` | 自动选择解析器（OSS 导入默认值） |
| `DOCMIND` | 智能文档解析 |
| `DOCMIND_DIGITAL` | 电子文档解析 |
| `DOCMIND_LLM_VERSION` | 大模型文档解析 |
| `DOCMIND_LLM_VERSION_MEDIA` | 音视频解析 |
| `DASH_QWEN_VL_PARSER` | Qwen VL 视觉解析，**必须同时传 `parserConfig`** |

`parserConfig`：`modelName` 当前枚举仅 `qwen3-vl-plus`；`modelPrompt` 长度 1~1500 字符。其他解析器无需传该字段。

> **注意**：查询类接口返回的 `parser` 值与写入时的枚举不完全对齐——[查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) 示例中出现 `DASHSCOPE_DOCMIND`、字段说明提到 `DOCUMENT_PARSE_LLM`，而 [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) 示例为 `DOCMIND_DIGITAL`。返回值应视为服务端实际使用的解析器标识，不要直接与请求枚举做等值比较。

## 从 OSS 批量导入

接口 `addFilesFromAuthorizedOss`，参数见 [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md)。

- **前置授权**：需在 RAM 控制台确认已创建服务关联角色 `AliyunServiceRoleForBailian`，否则返回权限错误。
- 必填：`categoryId`、`categoryType`、`ossBucket`、`ossRegionId`、`fileDetails`（**1~10 个元素**）。
- `fileDetails` 元素：`fileName`（1~500 字符）、`ossKey`（1~256 字符）、可选 `parser` / `parserConfig`。
- 可选：`tags`（**最多 10 个**）、`aclScope`（本次请求所有文件共用）、`overWriteFileByOssKey`（默认 `false`，同 `ossKey` 是否覆盖）。

> **注意**：OSS 导入的 `tags` 上限为 10 个，而 `addFile` / `batchUpdateFileTag` 的上限为 100 个（总长 ≤700、单标签 ≤64）。批量导入后如需补齐标签，请改用 `batchUpdateFileTag`。

> **注意**：该接口响应示例中 `data` 为 `{}`，但字段表说明包含 `fileIds`（导入成功的文件 ID 列表）。建议对 `fileIds` 做缺失兜底，必要时用 `listFile` 按类目核对导入结果。

## 文件查询与删除

- `listFile`：`categoryId` 必填；`fileName` 为**不含扩展名**的精确匹配（`a.md` 传 `a`）；`fileIds` 批量查询**单次最多 20 个**。返回 `status`、`sizeBytes`、`parser`、`uploadTime`、`aclEnabled`、`aclStatus`、`sourcePlatform` 等。
- `describeFile`：`fileId` 必填，额外返回 `tags`、`aclScope`、`aclSyncTime`（ISO 8601 UTC）。文件状态枚举：`INIT`、`PARSING`、`PARSE_SUCCESS`、`FAIL`；解析失败原因见 `parseErrorMessage`。
- `deleteFile`：**不可逆**。仅删除数据管理（数据集）中的文件，**不会删除已导入知识库的文档及其切片索引**，需另行调用删除文档接口。

> **注意**：`deleteFile` 的响应示例 `data` 为 `{}`，字段表却描述返回 `fileId` 与 `status: DELETED`。不要依赖返回体判断删除对象，请以请求参数与 `code` 为准。

## 标签与 ACL 批量更新

### 批量更新标签 `batchUpdateFileTag`

- `fileInfos`：1~20 个元素，每项含 `fileId` 与 `tags`（≤100 个标签，总字符长度 ≤700，单标签 ≤64 字符）。
- `updateMode`：`OVERWRITE`（覆盖全部现有标签）/ `APPEND`（追加）。
- 返回 `data.results[]`，逐项 `fileId` + `success`。

### 批量更新文件 ACL `batchUpdateFileAcl`

详见 [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md)。

- 前提：工作空间支持 ACL，且目标 `FILE` 数据集已开启 ACL。
- `connectorId` 必填；`codeList` 传 1~100 个 `fileId`，重复只处理一次。
- `updateMode` 默认 **`REPLACE`**（覆盖），`APPEND` 追加并去重，**取值区分大小写**。
- `aclScope` 必须提供该字段：显式 `null` 按 `[]` 处理；`REPLACE` + `[]` 清空权限，`APPEND` + `[]` 保留原值。
- **仅处理 `LOCAL` / `OSS` 来源**；只读来源（飞书、钉钉、SharePoint、语雀、DASH 等）直接跳过，结果中无对应项，全部跳过时返回 `[]`。
- 错误分层：整批校验失败读外层 `code` / `message`；单文件失败读 `data.results[].errorCode` / `errorMessage`，其余文件继续处理。

> **注意**：标签接口用 `OVERWRITE`，ACL 接口用 `REPLACE`，两者语义相同但取值不通用，混用会触发参数错误。

### ACL 标签格式与状态

标签格式（手动设置时来源统一为 `bailian`）：`u:bailian:{userId}`、`d:bailian:{deptId}`、`g:bailian:{groupId}`、`s:public`（显式公开）、`[]`（空标签）。单次最多 **2000 个标签**，单标签最长 **512 字符**，主体 ID 不得含空白或冒号；`APPEND` 后超过 2000 个标签的文件返回单项失败。

| `aclStatus` | 含义 |
| --- | --- |
| `UNSET` | 未设置权限或已清空 |
| `EXPLICIT` | 已设置权限 |
| `FAILED` | 源端权限读取/解析失败 |
| `OVERFLOW` | 标签数量或长度超限 |
| `UNSUPPORTED` | 采集结果无法转换为支持的标签 |
| `NOT_SUPPORTED` | 语雀文件不支持 ACL |

`sourcePlatform` 可批量编辑性：`LOCAL`、`OSS` 可编辑；`FEISHU`、`DINGDING`、`SHAREPOINT`、`YUQUE`、`DASH`、`UNKNOWN` 不可编辑。

## 限制速查

| 项 | 限制 |
| --- | --- |
| 类目名称 / 数据集名称 | 1~20 字符 |
| 数据集描述 | 1~200 字符（必填） |
| 分页 `maxResult` | 默认 20（单数形式，复数被忽略） |
| `listFile.fileIds` | ≤20 个 |
| `batchUpdateFileTag.fileInfos` | 1~20 个 |
| 文件标签（addFile / batchUpdateFileTag） | ≤100 个，总长 ≤700，单标签 ≤64 字符 |
| 文件标签（OSS 导入） | ≤10 个 |
| `batchUpdateFileAcl.codeList` | 1~100 个 |
| ACL 标签 | ≤2000 个，单标签 ≤512 字符 |
| OSS 导入 `fileDetails` | 1~10 个；`fileName` ≤500，`ossKey` ≤256 字符 |
| `modelPrompt` | 1~1500 字符 |
| `SESSION_FILE` 有效期 | 会话关闭即过期，最长 7 天 |

## 其他注意事项

- `aclScope` 在上传/导入接口中的行为依赖数据集开关：**ACL 已开启**时省略或传 `[]` 均保存为空标签；**ACL 已关闭**时必须省略，传 `[]` 也会校验失败。
- 类目类型与数据集类型当前均只支持非结构化：`categoryType`/`type` 仅 `UNSTRUCTURED`（会话文件除外），`connectorType` 仅 `FILE`。
- 删除类目与删除文件均不可逆，调用前确认无业务依赖；删除文件不等于从知识库移除文档。
- 排查问题时请保留并提供响应中的 `requestId`。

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
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)


