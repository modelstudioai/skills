# rag api rag api data import

百炼 Knowledge（原 RAG）API 的数据导入模块提供了一组 RESTful 接口，用于管理知识库的底层数据资产：数据集（Connector）、类目（Category）和文件（File）。所有接口统一使用 `POST` 方法，路径前缀为 `/api/v1/connector/dash/`，Base URL 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权方式为 Bearer Token（百炼 API Key）。本页汇总各接口的功能、关键参数和使用注意事项，帮助开发者快速完成数据导入集成。

---

## 接口总览

数据导入模块包含以下 14 个接口，按功能分为四组：

| 分组 | 接口 | 路径 | 说明 |
|------|------|------|------|
| **数据集管理** | [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) | `addConnector` | 创建 FILE 类型数据集 |
| | [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) | `getConnector` | 按 ID 或名称查询数据集详情 |
| | [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) | `updateConnector` | 开启/关闭数据集 ACL 权限 |
| **类目管理** | [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) | `addCategory` | 创建类目，支持父子层级 |
| | [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) | `listCategory` | 分页查询类目，支持过滤 |
| | [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) | `deleteCategory` | 删除类目（不可逆） |
| **文件上传与导入** | [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) | `applyFileUploadLease` | 获取 OSS 预签名 URL |
| | [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) | `addFile` | 将已上传的文件注册到数据中心 |
| | [OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) | `addFilesFromAuthorizedOss` | 从已授权 OSS Bucket 批量导入 |
| **文件查询与维护** | [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) | `listFile` | 分页查询文件，支持按类目/ID 过滤 |
| | [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) | `describeFile` | 查询单个文件的详细信息及 ACL |
| | [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) | `deleteFile` | 永久删除文件（不可逆） |
| | [批量更新标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) | `batchUpdateFileTag` | 覆盖或追加文件标签 |
| | [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) | `batchUpdateFileAcl` | 覆盖或追加文件 ACL 身份标签 |

---

## 核心概念与数据模型

### 数据集（Connector）

数据集是数据管理的顶层容器。当前仅支持 `FILE` 类型，子类型为 `UNSTRUCTURED`。存储方式分两种：

- **`PLATFORM`**：平台托管存储，无需额外配置。
- **`CUSTOM`**：自定义 OSS 存储，需传入 `regionId` 和 `bucketName`。

创建数据集时可通过 `aclEnabled: true` 开启文件级 ACL 权限控制，前提是工作空间具备企业级知识库资格。详见 [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md)。

### 类目（Category）

类目用于组织文件，支持父子层级结构。当前仅支持 `UNSTRUCTURED` 类型。类目名称长度限制 1~20 字符。可通过 `connectorId` 将类目关联到指定数据集。

### 文件（File）

文件是知识库的最小数据单元。文件状态流转：`INIT` → `PARSING` → `PARSE_SUCCESS` / `FAIL`。每个文件归属于一个类目，可携带标签（tags）和 ACL 身份标签（aclScope）。

---

## 文件上传流程

单文件上传采用三步式流程，详见 [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) 和 [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md)：

```
1. applyFileUploadLease  →  获取 leaseId + OSS 预签名 URL
2. HTTP PUT              →  使用返回的 url 和 headers 上传文件二进制内容到 OSS
3. addFile               →  使用 leaseId 将文件注册到数据中心
```

### 关键参数注意

> **注意**：`applyFileUploadLease` 和 `addFile` 中类目 ID 的参数名为 **`category`**，而 `listFile`、`addFilesFromAuthorizedOss` 等接口使用的是 **`categoryId`**。两者含义相同但字段名不同，混用会导致参数校验失败。

> **注意**：`applyFileUploadLease` 的 `sizeBytes` 必须以**字符串格式**传入（如 `"1048576"`），传数字类型会报错。

### 解析器选项

`addFile` 和 `addFilesFromAuthorizedOss` 均支持以下解析器：

| parser 值 | 说明 |
|-----------|------|
| `AUTO_SELECT` | 自动选择解析器（默认） |
| `DOCMIND` | 智能文档解析 |
| `DOCMIND_DIGITAL` | 电子文档解析 |
| `DOCMIND_LLM_VERSION` | 大模型文档解析 |
| `DASH_QWEN_VL_PARSER` | Qwen VL 视觉解析，需同时传 `parserConfig`（含 `modelName` 和 `modelPrompt`） |
| `DOCMIND_LLM_VERSION_MEDIA` | 音视频解析 |

使用 `DASH_QWEN_VL_PARSER` 时，`parserConfig.modelName` 当前枚举值为 `qwen3-vl-plus`，`modelPrompt` 长度 1~1500 字符。

### categoryType 说明

- **`UNSTRUCTURED`**（默认）：用于构建知识库的常规文件。
- **`SESSION_FILE`**：用于智能体应用会话交互的临时文件，关闭会话后过期（最长 7 天），不支持长期保存。使用此类型时，`applyFileUploadLease` 和 `addFile` 的 `categoryType` 须保持一致。

---

## OSS 批量导入

通过 [OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) 接口可从已授权的阿里云 OSS Bucket 一次性导入最多 **10 个文件**。

前提条件：需在 RAM 控制台创建 `AliyunServiceRoleForBailian` 服务关联角色（SLR），授权百炼平台访问目标 Bucket。

关键参数：
- `ossBucket` / `ossRegionId`：指定来源 Bucket 和地域。
- `fileDetails`：文件列表，每项包含 `fileName`（1~500 字符）、`ossKey`（1~256 字符）及可选的 `parser` / `parserConfig`。
- `overWriteFileByOssKey`：设为 `true` 时覆盖同 ossKey 的已有文件，默认 `false`。
- `tags`：批量导入时最多 10 个标签（注意与 `addFile` 的 100 个上限不同）。

---

## 标签管理

通过 [批量更新标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) 接口可一次更新 1~20 个文件的标签。

标签限制：
- 单文件最多 **100** 个标签
- 单个标签最多 **64** 字符
- 所有标签字符长度总和不超过 **700**

更新模式：
- `OVERWRITE`：替换全部现有标签
- `APPEND`：在现有标签基础上追加

> **注意**：标签更新的 `updateMode` 取值为 `OVERWRITE` / `APPEND`，而 ACL 更新的 `updateMode` 取值为 `REPLACE` / `APPEND`。两个接口的覆盖模式命名不同，请勿混淆。

---

## ACL 权限管理

ACL（Access Control List）用于控制文件的读取范围，需在数据集级别先开启。

### 数据集 ACL 开关

通过 [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) 接口开启或关闭：
- 开启（`aclEnabled: true`）：需工作空间具备企业级知识库资格。
- 关闭（`aclEnabled: false`）：服务端会检查知识库引用情况，**关闭成功后清空数据集内所有文件的当前权限**。

### 文件 ACL 标签格式

身份标签（`aclScope`）格式为 `类型:来源:主体ID`：

| 示例 | 含义 |
|------|------|
| `u:bailian:10086` | 允许指定用户读取 |
| `d:bailian:4521` | 允许指定部门读取 |
| `g:bailian:group123` | 允许指定群组读取 |
| `s:public` | 显式公开 |
| `[]` | 空标签（无权限记录） |

限制：每次最多 **2000** 个标签，每个标签最长 **512** 字符，主体 ID 不能含空白或冒号。

### 批量更新文件 ACL

[批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) 接口单次处理 1~100 个文件，仅处理 `LOCAL` 和 `OSS` 来源的文件，只读来源（飞书、钉钉、SharePoint、语雀等）直接跳过。

- `REPLACE` 模式：用本次标签覆盖原权限；传 `[]` 清空。
- `APPEND` 模式：追加标签并去重；传 `[]` 保留原值。追加后超过 2000 个标签的文件返回单项失败。

### 权限状态枚举（aclStatus）

| 取值 | 含义 |
|------|------|
| `UNSET` | 尚未设置权限或已清空 |
| `EXPLICIT` | 已显式设置权限 |
| `FAILED` | 源端权限读取/解析失败 |
| `OVERFLOW` | 标签数量或长度超限 |
| `UNSUPPORTED` | 采集结果无法转换为支持的标签 |
| `NOT_SUPPORTED` | 语雀文件不支持 ACL |

详细字段说明见 [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md)。

---

## 通用约定与注意事项

### 响应结构

所有接口返回统一的 JSON 结构：

```json
{
  "code": "Success",
  "message": "",
  "requestId": "xxx",
  "data": { ... },
  "status": 200
}
```

> **注意**：业务失败时 HTTP 状态码仍可能为 200，必须根据响应体中的 `status` 和 `code` 字段判断实际结果。`status: 400` + `code: "InvalidParameter"` 表示参数错误。

### 分页机制

`listCategory` 和 `listFile` 使用游标分页：
- 首次查询不传 `nextToken`。
- 翻页时传入上一页响应中的 `nextToken` 值。
- 每页条数参数名为 **`maxResult`**（单数），默认 20。

> **注意**：传入 `maxResults`（复数形式）会被静默忽略，不会报错但也不生效。

### 删除操作

- **删除类目**：不可逆，类目下文件变为未归类状态，不会删除文件本身。
- **删除文件**：不可逆，仅删除数据管理中的文件，**不会删除已导入知识库的文档及其切片索引**。如需从知识库移除，须另行调用删除文档接口。

### 常见错误码

| code | 说明 |
|------|------|
| `InvalidParameter` | 请求参数无效或缺失 |
| `InvalidApiKey` | API Key 无效或缺失（HTTP 401） |

排查问题时请提供响应中的 `requestId`。

## 来源文档

- [数据导入](../../raw/application-api-reference/rag-api/rag-api-data-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-data-import)
- [查询类目列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-category)
- [新增类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-category)
- [查询文件列表](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-list-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-file)
- [查询文件详情](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-describe-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-describe-file)
- [删除类目](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-category.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-category)
- [删除文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-delete-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-file)
- [批量更新文件 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-file-acl.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-file-acl)
- [申请上传租约](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-upload-lease.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-upload-lease)
- [注册文件](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-file.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-file)
- [批量更新文件标签](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-batch-update-tag.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-batch-update-tag)
- [从 OSS 批量导入](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-oss-import.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-oss-import)
- [查询数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-get-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-connector)
- [新增数据集](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-add-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-connector)
- [更新数据集 ACL](../../raw/application-api-reference/rag-api/rag-api-data-import/rag-api-update-connector.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-connector)


