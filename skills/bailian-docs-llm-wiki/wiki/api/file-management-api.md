# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后的文件可通过 `file_id` 在模型调优、内容分析、Batch 任务等多个场景中复用。本文档基于 DashScope 原生接口（`/api/v1/files`）整理，面向需要直接调用 HTTP API 的开发者。

> **注意**：根据 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的说明，当前原生接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 功能概览

| 操作 | 方法与路径 |
| --- | --- |
| 上传文件（支持多文件） | `POST /api/v1/files` |
| 获取指定文件信息 | `GET /api/v1/files/{file_id}` |
| 列举文件（分页） | `GET /api/v1/files` |
| 删除文件 | `DELETE /api/v1/files/{file_id}` |

所有请求均需携带鉴权头：`Authorization: Bearer ${DASHSCOPE_API_KEY}`。完整接口定义参见 [文件管理](../../raw/model-api-reference/file-management-api.md)。

## 文件用途（purpose）

上传时通过 `purpose` 字段声明文件用途，决定后续可用的下游任务：

| purpose | 用途 |
| --- | --- |
| `fine-tune` | 通过 `file_id` 进行模型调优；控制台模型调优页面与 API 均可见可用 |
| `file-extract` | 通过 `file_id` 进行内容分析 |
| `batch` | 通过 `file_id` 创建 Batch 任务 |

不传 `purpose` 时文件仍可上传成功，但建议明确指定以便按用途管理。视频/图像生成模型微调的训练数据需以 `.zip` 格式上传（单个 zip 包不超过 1 GB），也可通过 OSS 挂载方式加载未压缩的数据集文件夹（OSS 方式不支持 zip 文件）。

## 关键参数

### 上传文件

`Content-type: multipart/form-data`，详见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)。

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `files` | 文件流 | 是 | 支持多文件上传 |
| `purpose` | String | 否 | 文件用途，见上表 |
| `descriptions` | String | 否 | 文件描述 |

返回结果分为 `data.uploaded_files`（含 `file_id`、`name`）与 `data.failed_uploads`（含失败原因，如 `BadRequest.TooLarge`、`BadRequest.TooMany`）两部分，多文件上传时需逐一检查。

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/your/file.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"'
```

### 列举文件

| 字段 | 类型 | 传参方式 | 说明 |
| --- | --- | --- | --- |
| `page_no` | Number | Query | 当前页，最小值 1，默认 1 |
| `page_size` | Number | Query | 分页大小，1–100，默认 10 |

### 查询 / 删除文件

`file_id` 通过 path 传入，可从上传接口或列举接口获取。查询接口返回文件下载链接 `url`（带签名的临时 OSS 地址）、`size`、`md5`、`gmt_create` 等属性；删除成功仅返回 `request_id`。

### 文件对象属性

主要字段：`file_id`、`name`、`description`、`size`、`md5`、`url`、`gmt_create`、`purpose`、`region`、`user_id`、`api_key_id`。完整定义见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

## 使用限制

- 单文件大小上限因 `purpose` 而异：`file-extract` 最大 150 MB，`batch` 最大 500 MB，`fine-tune` 最大 300 MB。
- 有效文件（未删除）总空间配额：100 GB。
- 有效文件（未删除）总数量配额：10000 个。
- 超出配额时上传失败，错误码分别为 `BadRequest.TooLarge`（空间不足）和 `BadRequest.TooMany`（数量超限）。

> **注意**：`fine-tune` 通用文件上限为 300 MB，但视频/图像生成模型微调的 zip 训练包允许最大 1 GB，两者限制不同，请按数据类型区分。

## 注意事项

- **地域限制**：当前文件管理 API 仅在北京 Region 开放。其他 Region 用户请通过对应 Region 的百炼控制台完成文件管理操作。
- **错误处理**：HTTP 状态码非 200 时表示请求失败，响应体包含 `code`、`message`、`request_id`，排查问题时请保留 `request_id`。
- **下载链接时效性**：查询接口返回的 `url` 为带过期时间的签名地址，不应长期缓存。
- **迁移建议**：新接入项目建议使用 OpenAI 兼容 File 接口，原生接口仅作历史兼容维护。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)



