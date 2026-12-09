# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后的文件可通过 `file_id` 在模型调优、内容分析、Batch 批量推理等多个任务中复用。本文档基于 DashScope 原生接口（`/api/v1/files`）整理，面向需要直接调用 HTTP API 的开发者。

> **注意**：根据 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的说明，当前原生接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 功能概览

| 操作 | 方法与路径 |
| --- | --- |
| 上传文件（支持多文件） | `POST https://dashscope.aliyuncs.com/api/v1/files` |
| 获取指定文件信息 | `GET https://dashscope.aliyuncs.com/api/v1/files/{file_id}` |
| 列举所有文件（分页） | `GET https://dashscope.aliyuncs.com/api/v1/files` |
| 删除文件 | `DELETE https://dashscope.aliyuncs.com/api/v1/files/{file_id}` |

所有请求需携带鉴权头：`Authorization: Bearer ${DASHSCOPE_API_KEY}`。

## 文件用途（purpose）

上传时通过 `purpose` 字段声明文件用途，决定后续可用的下游任务：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 模型调优训练数据；上传后在控制台模型调优页面与 API 中均可见可用 | 300 MB |
| `file-extract` | 文档内容分析 | 150 MB |
| `batch` | 创建 Batch 批量推理任务 | 500 MB |

不传 `purpose` 时文件仍可上传成功，但建议明确指定以便按用途管理。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中"使用限制"一节写明 fine-tune 文件最大 300 MB，但 `purpose` 参数说明中又提到视频/图像生成模型微调的训练数据以 .zip 格式上传时单个 zip 包不超过 1 GB，两处口径不一致。涉及多模态微调场景时请以实际接口校验结果或最新官方说明为准；此类数据也可通过 OSS 挂载方式加载（上传未压缩的数据集文件夹，不支持 zip）。

## 关键参数

### 上传文件

请求体为 `multipart/form-data`：

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `files` | 文件流 | 是 | 待上传文件，支持一次上传多个 |
| `purpose` | String | 否 | 文件用途，见上表 |
| `descriptions` | String | 否 | 文件描述 |

返回中 `data.uploaded_files` 为成功列表（含 `file_id`、`name`），`data.failed_uploads` 为失败列表（含 `code`、`message`，如 `BadRequest.TooLarge`、`BadRequest.TooMany`）。部分文件失败不影响其他文件上传成功，需逐项检查。

### 列举文件

| 字段 | 传参方式 | 说明 |
| --- | --- | --- |
| `page_no` | Query | 当前页，最小 1，默认 1 |
| `page_size` | Query | 分页大小，1–100，默认 10 |

### 查询 / 删除文件

`file_id` 通过 path 传入，可从上传返回或列举接口获取。查询接口额外返回带签名的临时下载链接 `url`。

### 文件对象属性

主要字段：`file_id`、`name`、`description`、`size`、`md5`、`url`（下载链接）、`gmt_create`（上传时间）、`purpose`、`region`，以及内部字段 `id`、`user_id`、`api_key_id`。完整定义见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的"文件对象"小节。

## 使用示例

上传（多文件）：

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

列举：

```bash
curl --request GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

查询详情 / 删除：

```bash
curl --request GET "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"

curl --request DELETE "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

## 限制与注意事项

- **配额**：有效文件（未删除）总空间 100 GB，总数量 10000 个；超限上传会在 `failed_uploads` 中返回对应错误码。
- **地域限制**：当前文件管理 API 仅在北京 Region 开放；其他 Region 请通过当地百炼控制台完成文件管理操作。
- **错误处理**：HTTP 状态码非 200 时返回 `code`、`message`、`request_id`；删除接口成功时仅返回 `request_id`。
- **下载链接时效**：查询接口返回的 `url` 为带过期时间的 OSS 签名链接，不应长期缓存。
- **接口选型**：新接入建议使用 OpenAI 兼容 File 接口，原生接口保留用于历史兼容，详见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中的重要提示。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)
- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)


