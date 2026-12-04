# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后获得的 `file_id` 可在模型调优、内容分析、Batch 任务等多个场景中复用。接口基于 DashScope 原生 REST 风格（`https://dashscope.aliyuncs.com/api/v1/files`），使用 API Key 进行 Bearer 鉴权。本文汇总 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 两篇文档的核心内容。

> **注意**：两篇原始文档均标注该组接口"主要用于兼容历史场景"，官方推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。新项目建议直接采用兼容接口，本文所述原生接口适用于存量集成维护。

## 功能概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传文件 | `POST /api/v1/files` | `multipart/form-data`，支持一次请求上传多个文件 |
| 获取指定文件信息 | `GET /api/v1/files/{file_id}` | 返回文件属性及下载链接 |
| 列举文件 | `GET /api/v1/files` | 分页返回当前账号下的文件列表 |
| 删除文件 | `DELETE /api/v1/files/{file_id}` | 按 `file_id` 删除 |

所有请求均需携带请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。

## 文件用途（purpose）

上传时通过 `purpose` 字段声明文件用途，决定后续可用的下游能力。根据 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)，支持以下取值：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 用 `file_id` 发起模型调优；上传后在控制台模型调优页面与 API 中均可见可用 | 300 MB |
| `file-extract` | 用 `file_id` 进行内容分析 | 150 MB |
| `batch` | 用 `file_id` 创建 Batch 任务 | 500 MB |

- `purpose` 为可选参数，不传也能上传成功，但建议明确指定以便按用途管理文件。
- 视频/图像生成模型微调的训练数据需以 `.zip` 格式上传（单个 zip 包不超过 1 GB）；也可将未压缩的数据集文件夹整体上传到 OSS 后挂载加载，OSS 方式不支持 zip 文件。

> **注意**：文档"使用限制"一节写明 fine-tune 文件最大 300 MB，而 `purpose` 参数说明中又允许视频/图像微调的单个 zip 包达 1 GB，两处口径不一致。涉及大体积训练数据时请以实际接口校验结果或最新官方说明为准。

## 关键参数

### 上传文件

请求体为 `multipart/form-data`：

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `files` | 文件流 | 是 | 待上传文件，可重复传入实现多文件上传 |
| `purpose` | 字符串 | 否 | 文件用途，见上表 |
| `descriptions` | 字符串 | 否 | 文件描述，与 `files` 一一对应 |

响应中 `data.uploaded_files` 为成功列表（含 `file_id`、`name`），`data.failed_uploads` 为失败列表（含 `name`、`code`、`message`）。部分文件失败不影响其他文件上传成功，需逐项检查。常见失败码：

- `BadRequest.TooLarge`：超出存储空间配额
- `BadRequest.TooMany`：超出文件数量配额

### 列举文件

| 字段 | 传参方式 | 说明 |
| --- | --- | --- |
| `page_no` | Query | 当前页，最小 1，默认 1 |
| `page_size` | Query | 分页大小，1–100，默认 10 |

响应包含 `data.total`、`data.page_no`、`data.page_size` 和 `data.files` 数组。

### 文件对象

查询与列举接口返回的文件对象字段（详见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `file_id` | String | 文件 ID，用于查询、删除及下游任务 |
| `name` | String | 文件名 |
| `description` | String | 文件描述 |
| `size` | Number | 文件大小（字节） |
| `md5` | String | 文件 MD5 |
| `url` | String | 文件下载链接（带签名的 OSS 临时链接，注意有效期） |
| `gmt_create` | Date | 上传时间 |
| `purpose` | String | 文件用途 |
| `id` / `region` / `user_id` / `api_key_id` | String | 内部 ID、所在地域、用户 ID、API Key ID |

> **注意**：`purpose` 字段出现在列举接口的返回示例和文件对象定义中，但"获取指定文件信息"的返回参数表未列出该字段，两处文档不完全一致，解析单文件详情时不要强依赖 `purpose` 存在。

## 使用方式

上传（多文件 + 用途声明）：

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"' \
  --form 'files=@"/path/to/file2.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"'
```

查询、列举与删除：

```bash
# 获取指定文件信息
curl --request GET "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 分页列举文件
curl --request GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 删除文件
curl --request DELETE "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

`file_id` 从上传响应的 `data.uploaded_files[].file_id` 或列举接口获取。删除成功时仅返回 `request_id`。

### 错误处理

HTTP 状态码非 200 表示请求失败，响应结构为：

```json
{
    "request_id": "8f25f57c-5cc0-9881-9c83-62bc173dc9ad",
    "code": "InvalidParameter",
    "message": "File not found."
}
```

排查问题时请记录 `request_id`（每次请求的系统唯一码）。

## 限制和注意事项

- **配额**：有效文件（未删除）总空间 100 GB，总数量 10000 个；单文件大小上限随 `purpose` 而异（见上文）。删除不再使用的文件可释放配额。
- **地域**：据 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)，当前文件管理 API 仅在北京 Region 开放；其他 Region 请通过当地百炼控制台完成文件管理操作。
- **下载链接时效**：文件详情返回的 `url` 为带 `Expires` 签名的 OSS 链接，过期后需重新调用查询接口获取，不应持久化缓存。
- **兼容性定位**：如 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 所述，本组接口面向历史场景兼容，OpenAI SDK 生态或新接入项目请使用 `/compatible-mode/v1/files` 兼容接口。
- **多文件上传的部分失败**：务必解析 `failed_uploads`，不能仅凭 HTTP 200 判定全部文件上传成功。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)


