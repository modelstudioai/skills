# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后的文件可通过 `file_id` 在模型调优、内容分析、Batch 批量推理等多个任务中复用。本文汇总 DashScope 原生文件接口的调用方式、关键参数与使用限制，帮助开发者快速完成文件生命周期管理。

> **注意**：根据 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的说明，当前 DashScope 原生接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 功能概览

文件管理相关能力由 [文件管理](../../raw/model-api-reference/file-management-api.md) 模块统一组织，核心操作如下：

| 操作 | 方法 | 路径 |
| --- | --- | --- |
| 上传文件（支持多文件） | POST | `/api/v1/files` |
| 获取指定文件信息 | GET | `/api/v1/files/{file_id}` |
| 列举当前所有文件 | GET | `/api/v1/files` |
| 删除文件 | DELETE | `/api/v1/files/{file_id}` |

所有请求均需通过 Header 携带鉴权信息：`Authorization: Bearer ${DASHSCOPE_API_KEY}`。

## 文件用途（purpose）

上传时通过 `purpose` 指定文件用途，决定后续可用的任务类型及大小限制：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 通过 `file_id` 进行模型调优 | 300 MB |
| `file-extract` | 通过 `file_id` 进行内容分析 | 150 MB |
| `batch` | 通过 `file_id` 创建 Batch 任务 | 500 MB |

- 不传 `purpose` 时文件仍可上传成功，但建议明确指定以便按用途管理。
- 视频/图像生成模型微调的训练数据需以 `.zip` 格式上传（单个 zip 包不超过 1 GB）；也可通过 OSS 挂载方式加载未压缩的数据集文件夹（此方式不支持 zip）。
- 通过 `fine-tune` 上传的调优文件，在百炼控制台模型调优页面与 API 调用中均可见可用。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中「使用限制」标注 fine-tune 单文件最大 300 MB，而 `purpose` 说明中又提到微调 zip 包可达 1 GB。二者针对的场景不同（普通调优文件 vs. 视频/图像生成微调 zip 包），实际以上传时接口返回为准。

## 使用方式

### 上传文件

`POST /api/v1/files`，`Content-type: multipart/form-data`，支持一次提交多个文件。

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/your/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"'
```

请求参数：

| 字段 | 类型 | 必选 | 描述 |
| --- | --- | --- | --- |
| files | 文件流 | 是 | 待上传文件，支持多文件 |
| purpose | 字符串 | 否 | 文件用途，见上文 |
| descriptions | 字符串 | 否 | 文件描述 |

返回结果分为 `data.uploaded_files`（成功列表，含 `file_id`、`name`）与 `data.failed_uploads`（失败列表，含 `name`、`code`、`message`）。常见失败码：`BadRequest.TooLarge`（超出空间）、`BadRequest.TooMany`（超出数量）。

### 查询与管理

详见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

- **获取指定文件**：`GET /api/v1/files/{file_id}`，返回文件对象及下载链接 `url`。
- **列举文件**：`GET /api/v1/files?page_no=1&page_size=20`，分页参数 `page_no`（最小 1，默认 1）、`page_size`（1~100，默认 10），返回 `total`、`files` 列表。
- **删除文件**：`DELETE /api/v1/files/{file_id}`，成功仅返回 `request_id`。

`file_id` 可通过上传接口或列举接口获取。

### 文件对象属性

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| file_id | String | 文件 ID |
| name | String | 文件名 |
| description | String | 文件描述 |
| size | Number | 文件大小 |
| md5 | String | 文件 MD5 |
| url | String | 文件下载链接 |
| gmt_create | Date | 上传时间 |
| purpose | String | 文件用途 |
| region | String | 文件所在地域 |

此外还包含 `id`（内部 ID）、`user_id`、`api_key_id` 等字段。

## 限制与注意事项

- **空间配额**：有效文件（未删除）总使用空间上限 100 GB。
- **数量配额**：有效文件（未删除）总数量上限 10000 个。
- **单文件大小**：随 `purpose` 而异，见上文表格。
- **地域限制**：当前文件管理 API 仅在北京 Region 开放；使用其他 Region 时，请通过该 Region 的百炼控制台完成文件管理操作。
- **异常处理**：HTTP 状态码非 200 表示请求失败，返回体包含 `code`、`message`、`request_id`，可据此定位问题（如 `InvalidParameter`）。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)


