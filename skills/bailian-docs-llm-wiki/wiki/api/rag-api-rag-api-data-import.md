# rag api rag api data import

百炼平台 Knowledge（原 RAG）API 的数据导入模块提供了一组 RESTful 接口，用于管理知识库中的类目、文件和数据集。开发者可通过这些接口完成文件的上传注册、OSS 批量导入、类目组织、标签管理及 ACL 权限控制等操作，所有接口统一使用 `POST` 方法，路径前缀为 `/api/v1/connector/dash/`。

## 鉴权与基础配置

所有数据导入接口共享相同的 Base URL 和鉴权方式：

- **Base URL**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID）
- **鉴权**：请求头携带 `Authorization: Bearer $BAILIAN_API_KEY`
- **Content-Type**：`application/json`

> **注意**：业务失败时 HTTP 状态码仍可能返回 200，需根据响应体中的 `status` 字段（200 成功 / 400 失败）与 `code` 字段（`Success` / `InvalidParameter` 等）判断实际结果。详见 [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) 中的错误码说明。

## 接口总览

数据导入模块包含以下接口，按功能分为四组：

| 功能分组 | 接口 | 路径 | 说明 |
|---------|------|------|------|
| **类目管理** | listCategory | `/listCategory` | 查询类目列表，支持按类型、名称、父类目过滤 |
| | addCategory | `/addCategory` | 创建新类目，名称 1~20 字符 |
| | deleteCategory | `/deleteCategory` | 删除类目（不可逆，文件变为未归类） |
| **文件上传** | applyFileUploadLease | `/applyFileUploadLease` | 申请 OSS 预签名上传租约 |
| | addFile | `/addFile` | 注册已上传的文件到数据中心 |
| | addFilesFromAuthorizedOss | `/addFilesFromAuthorizedOss` | 从已授权 OSS Bucket 批量导入 |
| **文件管理** | listFile | `/listFile` | 查询文件列表，支持分页 |
| | describeFile | `/describeFile` | 查询文件详情（含 ACL 信息） |
| | deleteFile | `/deleteFile` | 永久删除文件（不可逆） |
| | batchUpdateFileTag | `/batchUpdateFileTag` | 批量更新文件标签 |
| | batchUpdateFileAcl | `/batchUpdateFileAcl` | 批量更新文件 ACL 权限 |
| **数据集管理** | addConnector | `/addConnector` | 创建数据集 |
| | getConnector | `/getConnector` | 查询数据集详情 |
| | updateConnector | `/updateConnector` | 开启/关闭数据集 ACL |

完整接口目录参见 [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md)。

## 文件上传流程

### 三步上传（单文件）

单文件上传需依次调用三个步骤，详见 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md)：

1. **申请租约** — 调用 `applyFileUploadLease`，获取 OSS 预签名 URL 和 `leaseId`
2. **PUT 上传到 OSS** — 使用返回的 `param.url` 和 `param.headers` 通过 HTTP PUT 上传文件二进制内容
3. **注册文件** — 调用 `addFile`，传入 `leaseId` 将文件注册到数据中心

关键参数注意事项：

- `sizeBytes` 必须以**字符串格式**传入（如 `"1048576"`），不能传数字
- `contentMd5` 为文件内容的 MD5 值（Base64 编码）
- `category` 字段名在 `applyFileUploadLease` 和 `addFile` 中均为 `category`，**不是** `categoryId`

> **注意**：`category` 与 `categoryId` 的命名不一致是已知的接口设计差异。[注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) 和 `applyFileUploadLease` 使用 `category`，而 `listFile`、`addFilesFromAuthorizedOss` 等接口使用 `categoryId`，开发时请注意区分。

### OSS 批量导入

通过 `addFilesFromAuthorizedOss` 可从已授权的阿里云 OSS Bucket 批量导入文件，单次最多 10 个文件。使用前需通过服务关联角色（SLR）`AliyunServiceRoleForBailian` 授权百炼平台访问 OSS。

```bash
curl -X POST "$BASE_URL/api/v1/connector/dash/addFilesFromAuthorizedOss" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "categoryId": "cate_abc123",
    "categoryType": "UNSTRUCTURED",
    "ossBucket": "my-docs-bucket",
    "ossRegionId": "cn-beijing",
    "fileDetails": [
      {"fileName": "guide.pdf", "ossKey": "docs/guide.pdf"}
    ]
  }'
```

## 解析器类型

文件注册和 OSS 导入时可通过 `parser` 参数指定解析方式：

| 解析器 | 说明 |
|--------|------|
| `AUTO_SELECT` | 自动选择解析器（默认） |
| `DOCMIND` | 智能文档解析 |
| `DOCMIND_DIGITAL` | 电子文档解析 |
| `DOCMIND_LLM_VERSION` | 大模型文档解析 |
| `DASH_QWEN_VL_PARSER` | Qwen VL 视觉解析，需同时传 `parserConfig`（`modelName`: `qwen3-vl-plus`，`modelPrompt`: 1~1500 字符） |
| `DOCMIND_LLM_VERSION_MEDIA` | 音视频解析 |

当 `categoryType` 为 `SESSION_FILE` 时，系统使用默认解析方式，不支持更改。`SESSION_FILE` 类型文件仅当前会话有效，关闭会话后过期（最长 7 天）。

## 类目与数据集管理

### 类目

- 当前仅支持 `UNSTRUCTURED`（非结构化数据）类型
- 支持父子类目层级结构，创建子类目时传入 `parentCategoryId`
- 删除类目后文件变为未归类状态，操作不可逆

### 数据集

- 当前 `connectorType` 仅支持 `FILE`
- 存储类型 `storeType`：`PLATFORM`（平台托管）或 `CUSTOM`（自定义 OSS，需额外传 `regionId` 和 `bucketName`）
- 可通过 `aclEnabled` 开启文件级 ACL 权限控制，开启需工作空间具备企业级知识库资格

## 标签与 ACL 权限

### 文件标签

通过 `batchUpdateFileTag` 批量管理文件标签：

- 单次处理 1~20 个文件
- 每个文件最多 100 个标签，单个标签最长 64 字符，所有标签总长度不超过 700
- 更新模式：`OVERWRITE`（覆盖）或 `APPEND`（追加）

### ACL 身份标签

通过 `batchUpdateFileAcl` 管理文件读取权限，仅处理手动上传和 OSS 来源的文件（飞书、钉钉等同步来源为只读，直接跳过）。

标签格式示例：

| 格式 | 含义 |
|------|------|
| `u:bailian:10086` | 指定用户 |
| `d:bailian:4521` | 指定部门 |
| `g:bailian:group123` | 指定群组 |
| `s:public` | 显式公开 |
| `[]` | 空标签（无权限记录） |

限制：每次最多 2000 个标签，每个标签最长 512 字符，主体 ID 不能含空白或冒号。

ACL 权限状态（`aclStatus`）枚举：`UNSET`、`EXPLICIT`、`FAILED`、`OVERFLOW`、`UNSUPPORTED`、`NOT_SUPPORTED`。

> **注意**：关闭数据集 ACL（`updateConnector` 传 `aclEnabled: false`）会清空数据集内所有文件的当前权限。若数据集已被知识库引用，则无法关闭 ACL。

## 分页查询

`listCategory` 和 `listFile` 均支持游标分页：

- 首次查询不传 `nextToken`
- 翻页时传入上一页响应中的 `nextToken` 值
- 每页条数参数名为 `maxResult`（**单数**），默认 20

> **注意**：传入 `maxResults`（复数形式）会被静默忽略，不会报错但也不会生效。

## 限制与注意事项

1. **删除操作不可逆**：`deleteFile` 永久删除文件数据；`deleteCategory` 删除类目后文件变为未归类。`deleteFile` 仅删除数据管理中的文件，不会删除已导入知识库的文档及切片索引，需另行调用删除文档接口。
2. **参数命名不一致**：上传相关接口使用 `category`，查询和 OSS 导入接口使用 `categoryId`，务必按各接口文档传参。
3. **OSS 导入前置条件**：需在 RAM 控制台确认已创建 `AliyunServiceRoleForBailian` 服务关联角色。
4. **ACL 开关资格**：开启 ACL 需要工作空间具备符合条件的企业级知识库，否则返回错误。
5. **文件状态流转**：文件注册后经历 `INIT` → `PARSING` → `PARSE_SUCCESS` / `FAIL` 状态，可通过 `describeFile` 或 `listFile` 查询。

## 来源文档

- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)


