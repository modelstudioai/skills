# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后的文件可通过 `file_id` 在模型调优、内容分析、Batch 任务等多个场景中复用。接口基于 DashScope 原生 HTTP 协议（`https://dashscope.aliyuncs.com/api/v1/files`），使用 API Key 进行 Bearer 鉴权。

> **注意**：根据 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的说明，当前 DashScope 原生接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 功能概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传文件 | `POST /api/v1/files` | multipart/form-data，支持多文件上传 |
| 获取指定文件信息 | `GET /api/v1/files/{file_id}` | 返回文件属性及下载链接 |
| 列举文件 | `GET /api/v1/files` | 分页列举当前账号下的所有文件 |
| 删除文件 | `DELETE /api/v1/files/{file_id}` | 按 `file_id` 删除 |

整体接口目录参见 [文件管理](../../raw/model-api-reference/file-management-api.md)。

## 文件用途（purpose）

上传时通过 `purpose` 字段声明文件用途，不同用途对应不同的使用场景和大小限制：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 通过 `file_id` 进行模型调优；控制台模型调优页面与 API 均可见可用 | 300 MB |
| `file-extract` | 通过 `file_id` 进行内容分析 | 150 MB |
| `batch` | 通过 `file_id` 创建 Batch 任务 | 500 MB |

- 视频/图像生成模型微调的训练数据需以 `.zip` 格式上传（单个 zip 包不超过 1 GB）；也可通过 OSS 挂载方式加载未压缩的数据集文件夹（不支持 zip）。
- `purpose` 非必填，不传时文件仍可上传成功，但建议明确指定以便按用途管理。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中"使用限制"一节写明 fine-tune 单文件最大 300 MB，而参数说明中又允许视频/图像微调的 zip 包不超过 1 GB，两处口径不一致。涉及大体积训练数据时请以实际接口校验结果或最新官方文档为准。

## 关键参数

### 上传文件

请求：`POST https://dashscope.aliyuncs.com/api/v1/files`，`Content-type: multipart/form-data`

| 字段 | 类型 | 必选 | 描述 |
| --- | --- | --- | --- |
| files | 文件流 | 是 | 待上传文件，支持多文件 |
| purpose | String | 否 | 文件用途，见上表 |
| descriptions | String | 否 | 文件描述 |

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/your/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"'
```

返回中 `data.uploaded_files` 为成功列表（含 `file_id`、`name`），`data.failed_uploads` 为失败列表（含 `name`、`code`、`message`，如 `BadRequest.TooLarge`、`BadRequest.TooMany`）。多文件上传时可能部分成功、部分失败，需逐一检查。

### 查询与列举

- 获取指定文件：`GET /api/v1/files/{file_id}`，`file_id` 为 path 参数，来自上传或列举接口的返回。
- 列举文件：`GET /api/v1/files?page_no=1&page_size=20`
  - `page_no`：当前页，最小 1，默认 1
  - `page_size`：分页大小，1–100，默认 10

```bash
curl --location --request GET "https://dashscope.aliyuncs.com/api/v1/files/123" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

### 删除文件

`DELETE /api/v1/files/{file_id}`，成功时仅返回 `request_id`。

### 文件对象属性

查询和列举接口返回的文件对象主要字段（完整定义见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)）：

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| file_id | String | 文件 ID，用于后续查询、删除及任务引用 |
| name | String | 文件名 |
| description | String | 文件描述 |
| size | Number | 文件大小（字节） |
| md5 | String | 文件 MD5 |
| url | String | 文件下载链接（带签名的临时 OSS 链接） |
| gmt_create | Date | 上传时间 |
| purpose | String | 文件用途 |
| region | String | 文件所在地域 |

此外还包含 `id`（内部 ID）、`user_id`、`api_key_id` 等字段。所有响应均携带 `request_id` 用于问题排查。

## 限制和注意事项

- **配额**：有效文件（未删除）总空间 100 GB，总数量 10000 个；超限上传会返回 `BadRequest.TooLarge` / `BadRequest.TooMany`。
- **地域**：文件管理 API 仅在北京 Region 开放；其他 Region 请通过当地百炼控制台完成文件管理操作。
- **鉴权**：所有请求需携带 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 请求头。
- **错误处理**：HTTP 状态码非 200 表示请求失败，响应体包含 `code`（错误码）、`message`（错误信息）和 `request_id`。
- **下载链接时效**：返回的 `url` 为带过期时间的签名链接，不应长期缓存，需要时重新调用查询接口获取。
- **接口选型**：历史项目可继续使用本文所述 DashScope 原生接口；新集成建议使用 OpenAI 兼容 File 接口，便于复用 OpenAI SDK 生态。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)


