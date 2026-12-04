# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后的文件可通过 `file_id` 在模型调优、内容分析、Batch 任务等场景中复用。本文档介绍 DashScope 原生接口的使用方式与限制。

> **注意**：当前 DashScope 原生文件管理接口主要用于兼容历史场景，官方推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。详见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 和 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 中的说明。

## 支持的功能与用途

通过 `purpose` 参数指定文件用途，不同用途对应不同的下游任务：

| purpose | 用途 | 单文件大小上限 |
|---|---|---|
| `fine-tune` | 模型调优训练数据 | 300 MB（视频/图像生成模型微调需 .zip 格式，单个 zip 包不超过 1 GB） |
| `file-extract` | 内容分析 | 150 MB |
| `batch` | 创建 Batch 任务 | 500 MB |

不传 `purpose` 时文件仍可上传成功，但建议明确指定以便按用途管理。

## 关键参数

### 上传文件

```http
POST https://dashscope.aliyuncs.com/api/v1/files
Content-type: multipart/form-data
Authorization: Bearer ${DASHSCOPE_API_KEY}
```

| 字段 | 类型 | 必选 | 描述 |
|---|---|---|---|
| files | 文件流 | 是 | 支持多文件上传 |
| purpose | String | 否 | 文件用途：`fine-tune` / `file-extract` / `batch` |
| descriptions | String | 否 | 文件描述 |

返回中 `data.uploaded_files` 包含成功文件的 `file_id` 和 `name`；`data.failed_uploads` 包含失败文件的错误码和信息。

### 查询指定文件

```http
GET https://dashscope.aliyuncs.com/api/v1/files/{file_id}
```

返回文件对象，包含 `file_id`、`name`、`size`、`md5`、`url`（下载链接）、`gmt_create`、`purpose` 等属性。完整字段定义参见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

### 列举文件

```http
GET https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20
```

| 字段 | 类型 | 必选 | 描述 |
|---|---|---|---|
| page_no | Number | 是 | 当前页，最小值 1，默认 1 |
| page_size | Number | 是 | 分页大小，范围 1–100，默认 10 |

### 删除文件

```http
DELETE https://dashscope.aliyuncs.com/api/v1/files/{file_id}
```

成功时仅返回 `request_id`，无额外 data 字段。

## 使用示例

```bash
# 上传文件
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/data.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="training data for qwen"'

# 查询文件详情
curl --request GET "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 删除文件
curl --request DELETE "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

## 限制与注意事项

- **存储配额**：有效文件（未删除）总空间上限 100 GB，总数量上限 10,000 个。
- **Region 限制**：当前文件管理 API 仅在北京 Region 开放。其他 Region 请通过百炼控制台操作。
- **fine-tune 文件可见性**：通过 `fine-tune` purpose 上传的文件在百炼控制台模型调优页面与 API 调用中均可见可用。
- **视频/图像微调数据**：需以 .zip 格式上传（≤1 GB），也可通过 OSS 挂载方式加载未压缩的数据集文件夹（不支持 zip）。
- **错误处理**：HTTP 状态码非 200 时返回 `code` + `message` 结构，常见错误码包括 `BadRequest.TooLarge`（超容量）、`BadRequest.TooMany`（超数量）、`InvalidParameter` 等。

> **注意**：[文件管理](../../raw/model-api-reference/file-management-api.md) 原始文档内容为空，具体接口细节以子页面为准。如后续该页面补充了新的接口或变更说明，请以最新内容为准。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)



