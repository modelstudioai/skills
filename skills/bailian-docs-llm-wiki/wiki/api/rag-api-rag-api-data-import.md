# rag api rag api data import

数据导入（Data Import）是百炼 Knowledge（原 RAG）API 中负责"数据管理"层的一组接口，用于创建数据集与类目、上传/导入文件、维护文件标签与 ACL 权限。所有接口均为 `POST`，路径前缀统一为 `/api/v1/connector/dash/`，与其他 Knowledge API 共用 Base URL 和 API Key 鉴权方式。本页汇总接口清单、易错参数、典型调用流程与限制，接口级细节见各原始文档。

## 接口总览

完整清单见 [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md)。

| 分组 | 接口路径（省略前缀） | 说明 |
| --- | --- | --- |
| 数据集 | `addConnector` / `getConnector` / `updateConnector` | 创建、查询数据集，开关文件 ACL |
| 类目 | `addCategory` / `listCategory` / `deleteCategory` | 组织文件的类目树 |
| 文件上传 | `applyFileUploadLease` → PUT OSS → `addFile` | 本地文件三步上传 |
| 批量导入 | `addFilesFromAuthorizedOss` | 从已授权 OSS Bucket 导入 |
| 文件查询 | `listFile` / `describeFile` | 列表与详情（含标签、ACL） |
| 文件维护 | `deleteFile` / `batchUpdateFileTag` / `batchUpdateFileAcl` | 删除、批量改标签、批量改权限 |

### 通用请求与响应约定

- Base URL：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 请求头：`Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`。
- 响应外层字段：`code`（成功为 `Success`）、`message`、`requestId`、`data`、`status`（业务状态码）。
- **业务失败时 HTTP 状态码仍为 200**，必须依据响应体的 `status` 与 `code` 判断结果；常见错误码为 `InvalidParameter`（400）与 `InvalidApiKey`（401）。

> **注意**：部分接口的响应示例使用 `status_code` 字段（如 [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md)、[注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)、[从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md)），而响应字段表统一描述为 `status`。客户端解析时建议同时兼容两种字段名，并以 `code == "Success"` 作为主判据。

## 关键参数与易错点

### 参数命名不一致

| 场景 | 正确参数名 |
| --- | --- |
| `applyFileUploadLease`、`addFile` 的类目 ID | `category`（**不是** `categoryId`） |
| `listFile`、`deleteCategory`、`addFilesFromAuthorizedOss` 的类目 ID | `categoryId` |
| `addCategory` 的类目类型 | `categoryType` |
| `listCategory` 的类目类型 | `type` |
| 分页每页条数 | `maxResult`（单数，默认 20；传 `maxResults` 会被静默忽略） |

详见 [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) 与 [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md)。

### 类型与取值

- `sizeBytes`（申请租约）必须以**字符串**传入，如 `"1048576"`；`contentMd5` 为文件内容 MD5 的 Base64 编码，长度 1~64。
- `aclEnabled` 只接受 JSON 布尔值，字符串与显式 `null` 均无效。
- `categoryType`：`UNSTRUCTURED`（构建知识库）或 `SESSION_FILE`（会话临时文件）。租约与注册两步的 `categoryType` 必须一致。
- `connectorType` 当前仅支持 `FILE`；`fileConnectorConfig.storeType` 为 `CUSTOM` 时必须补 `regionId` 与 `bucketName`。
- `getConnector` 的 `connectorId` 与 `connectorName` 至少传一个，同时传入以 `connectorId` 为准。
- `listFile.fileName` 为**不含扩展名**的精确匹配（`a.md` 传 `a`）；`fileIds` 单次最多 20 个。

### 解析器（parser）

`AUTO_SELECT`、`DOCMIND`、`DOCMIND_DIGITAL`、`DOCMIND_LLM_VERSION`、`DASH_QWEN_VL_PARSER`、`DOCMIND_LLM_VERSION_MEDIA`。

- 选择 `DASH_QWEN_VL_PARSER` 时必须传 `parserConfig`：`modelName` 枚举 `qwen3-vl-plus`，`modelPrompt` 长度 1~1500 字符。
- `categoryType` 为 `SESSION_FILE` 时系统使用默认解析方式，不支持更改。

> **注意**：`addFile` / `addFilesFromAuthorizedOss` 的入参枚举为 `DOCMIND*` 系列，而 `listFile` 响应示例中的 `parser` 为 `DASHSCOPE_DOCMIND`、`describeFile` 示例为 `DOCMIND_DIGITAL`。响应中的解析器名称与请求枚举不完全对齐，请勿用响应值直接回填请求参数。

## 使用方式

### 1. 本地文件三步上传

参见 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)。

1. `applyFileUploadLease`：传 `category`、`fileName`（含扩展名）、`sizeBytes`（字符串）、`contentMd5`，返回 `leaseId` 与 `data.param`（`url`、`method=PUT`、`headers`）。
2. 用返回的 `param.url` 发起 HTTP `PUT`，**原样携带 `param.headers`**（含 `x-bailian-extra`、`Content-Type`）上传文件二进制。
3. `addFile`：传 `leaseId`、`category`、`parser`，可选 `tags`、`aclScope`、`originalFileUrl`，返回 `fileId`。

```bash
curl -X POST "$BASE_URL/api/v1/connector/dash/addFile" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"leaseId":"lease_abc123","category":"cate_abc123","parser":"AUTO_SELECT"}'
```

可选参数 `useInternalEndpoint=true` 使用安全存储空间内网 Endpoint 上传；`category` 可传 `default` 使用系统默认类目。

### 2. OSS 批量导入

`addFilesFromAuthorizedOss` 单次导入 1~10 个文件，需先在 RAM 中确认已创建服务关联角色 `AliyunServiceRoleForBailian`，否则返回权限错误。关键参数：`categoryId`、`categoryType`、`ossBucket`、`ossRegionId`、`fileDetails[]`（`fileName` 1~500 字符、`ossKey` 1~256 字符、可选 `parser`/`parserConfig`）、`overWriteFileByOssKey`（默认 false）。

### 3. 标签与 ACL 维护

- `batchUpdateFileTag`：`fileInfos` 1~20 项，`updateMode` 取 `OVERWRITE` / `APPEND`。
- `batchUpdateFileAcl`：需目标 FILE 数据集已开启 ACL；`codeList` 1~100 个 `fileId`，`updateMode` 默认 `REPLACE`，另可 `APPEND`（追加去重）。`aclScope` 必须提供，显式 `null` 按 `[]` 处理；`REPLACE` + `[]` 清空权限，`APPEND` + `[]` 保留原值。
- 身份标签格式：`u:bailian:{userId}`、`d:bailian:{deptId}`、`g:bailian:{groupId}`、`s:public`（显式公开）。手动设置统一使用 `bailian` 来源。
- 逐文件结果在 `data.results[]`：整批校验失败读外层 `code`/`message`；单文件失败读该项的 `errorCode`/`errorMessage`。只读来源（飞书、钉钉、SharePoint、语雀等）会被直接跳过，结果中无对应项，全部跳过时返回 `[]`。

> **注意**：两个批量接口的覆盖模式关键字不同——标签用 `OVERWRITE`，ACL 用 `REPLACE`，且取值区分大小写，不可互换。

### 4. 数据集 ACL 开关

`addConnector` 时可通过 `aclEnabled=true` 开启，之后用 `updateConnector` 切换。开启需工作空间具备资格（失败提示如"当前工作空间没有符合条件的企业级知识库，无法开启 ACL"）；关闭前服务端会校验知识库引用情况（被引用时提示"数据集已被知识库引用，无法关闭 ACL"），**关闭成功后会清空数据集内文件的当前权限**。详见 [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md)。

## 限制与注意事项

**容量与长度**

| 项 | 限制 |
| --- | --- |
| 类目名称 / 数据集名称 | 1~20 字符 |
| 数据集描述 | 1~200 字符 |
| `listFile.fileIds` | ≤ 20 个 |
| `batchUpdateFileTag.fileInfos` | 1~20 项 |
| `batchUpdateFileAcl.codeList` | 1~100 个，重复只处理一次 |
| OSS 导入 `fileDetails` | 1~10 项 |
| 单文件标签（`addFile` / `batchUpdateFileTag`） | ≤ 100 个，单标签 ≤ 64 字符，总长 ≤ 700 |
| ACL 标签 | ≤ 2000 个，单标签 ≤ 512 字符，主体 ID 不含空白或冒号 |

> **注意**：`addFilesFromAuthorizedOss` 的 `tags` 上限为 **10 个**，与 `addFile`、`batchUpdateFileTag` 的 100 个不一致，批量导入时请按 10 个控制。

**不可逆操作**

- `deleteCategory`：删除后类目下文件变为未归类，原关联关系无法恢复。
- `deleteFile`：永久删除数据管理中的文件；**不会**删除已导入知识库的文档及切片索引，需另行调用删除文档接口。
- `updateConnector` 关闭 ACL：清空数据集内文件当前权限。

**其他**

- `SESSION_FILE` 类文件仅当前会话有效，关闭会话后过期（最长 7 天），不支持长期保存。
- `originalFileUrl` 仅在智能体应用开启知识库并启用"展示回答来源"时生效，通过召回结果的 `docUrl` 返回。
- 文件状态枚举：`INIT`、`PARSING`、`PARSE_SUCCESS`、`FAIL`；解析失败原因见 `parseErrorMessage`。注册接口返回的 `status` 为 `SUCCESS`，与文件解析状态不是同一语义。
- ACL 状态 `aclStatus`：`UNSET`、`EXPLICIT`、`FAILED`、`OVERFLOW`、`UNSUPPORTED`、`NOT_SUPPORTED`（语雀文件不支持 ACL）。`aclScope` 为 `[]` 表示无权限记录或已清空，`["s:public"]` 表示显式公开。
- 仅 `LOCAL`、`OSS` 来源的文件可批量编辑 ACL；`FEISHU`、`DINGDING`、`SHAREPOINT`、`YUQUE`、`DASH`、`UNKNOWN` 均不可。
- 分页统一使用 `nextToken` 游标：首次不传，翻页回传上一页响应中的 `nextToken`，配合 `hasNext` 判断终止。
- 排查问题时请提供响应中的 `requestId`。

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
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)


