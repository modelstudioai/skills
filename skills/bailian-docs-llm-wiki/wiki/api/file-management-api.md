# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后获得的 `file_id` 可在模型调优、内容分析、Batch 任务等多个场景中复用。接口基于 DashScope 原生 HTTP 协议（`https://dashscope.aliyuncs.com/api/v1/files`），使用 API Key 进行 Bearer 鉴权。

> **注意**：根据 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的说明，当前这套原生接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 功能概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传文件 | `POST /api/v1/files` | multipart/form-data，支持一次请求上传多个文件 |
| 获取指定文件信息 | `GET /api/v1/files/{file_id}` | 返回文件属性及下载链接 |
| 列举文件 | `GET /api/v1/files` | 分页返回当前账号下的文件列表 |
| 删除文件 | `DELETE /api/v1/files/{file_id}` | 删除后释放空间与数量配额 |

所有请求均需携带 Header：`Authorization: Bearer ${DASHSCOPE_API_KEY}`。

## 文件用途（purpose）

上传时通过 `purpose` 声明文件用途，决定后续可用的下游能力和大小限制：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 用 `file_id` 发起模型调优；上传后在百炼控制台模型调优页面与 API 中均可见可用 | 300 MB |
| `file-extract` | 用 `file_id` 进行文档内容分析 | 150 MB |
| `batch` | 用 `file_id` 创建 Batch 任务 | 500 MB |

`purpose` 为非必选参数，不传也能上传成功，但建议显式指定以便按用途管理文件。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中对视频/图像生成模型微调的训练数据另有规定——需以 `.zip` 格式上传且单个 zip 包不超过 1 GB，这与 fine-tune 通用 300 MB 的限制不一致，属于特定模型类型的例外；此类数据也可改用 OSS 挂载方式加载（上传未压缩的数据集文件夹，不支持 zip）。

## 关键参数

### 上传文件

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `files` | 文件流 | 是 | 待上传文件，可重复传入实现多文件上传 |
| `purpose` | String | 否 | `fine-tune` / `file-extract` / `batch` |
| `descriptions` | String | 否 | 文件描述，多文件时与 `files` 一一对应 |

返回体分为两部分：`data.uploaded_files`（含 `file_id`、`name`）与 `data.failed_uploads`（含 `name`、`code`、`message`）。**部分失败不会导致整体请求失败**，需逐项检查 `failed_uploads`，常见错误码为 `BadRequest.TooLarge`（空间不足）和 `BadRequest.TooMany`（数量超限）。

### 列举文件

| 字段 | 类型 | 传参方式 | 说明 |
| --- | --- | --- | --- |
| `page_no` | Number | Query | 当前页，最小 1，默认 1 |
| `page_size` | Number | Query | 分页大小，1~100，默认 10 |

返回 `data.total`、`data.page_no`、`data.page_size` 和 `data.files` 数组。

### 文件对象属性

`file_id`、`name`、`description`、`size`、`md5`、`url`（下载链接）、`gmt_create`（上传时间）、`purpose`、`region`、`id`（内部 ID）、`user_id`、`api_key_id`。

> **注意**：[查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 中「获取指定文件信息」的返回示例与参数表存在出入——参数表列出了 `id`、`region`、`user_id`、`api_key_id`，但示例未包含，且该接口参数表未列出 `purpose`（列举接口的示例中却有）。实际字段以接口返回为准，建议对可选字段做空值兜底。

## 使用方式

上传（多文件 + 用途声明）：

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="qwen fine-tune data"' \
  --form 'files=@"/path/to/file2.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="qwen fine-tune data"'
```

查询、列举与删除：

```bash
# 查询单个文件
curl -X GET "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 分页列举
curl -X GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 删除
curl -X DELETE "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

典型流程：上传拿到 `file_id` → 传给调优 / 内容分析 / Batch 任务 → 任务结束后删除文件释放配额。

## 限制与注意事项

- **空间配额**：有效文件（未删除）总占用不超过 100 GB。
- **数量配额**：有效文件（未删除）总数不超过 10000 个。
- **单文件大小**：随 `purpose` 变化，见上表；视频/图像微调 zip 包为 1 GB 特例。
- **地域限制**：文件管理 API 仅在北京 Region 开放，其他 Region 请通过当地百炼控制台管理文件。
- **下载链接时效**：查询返回的 `url` 为带签名和 `Expires` 参数的 OSS 临时链接，不要长期缓存或持久化，需要时重新调用查询接口获取。
- **错误处理**：HTTP 状态码非 200 时返回 `code`、`message`、`request_id`（如 `InvalidParameter: File not found.`）。排查问题时请保留 `request_id`。
- **删除幂等性**：删除成功仅返回 `request_id`，`code` 与 `message` 只在出错时出现，可据此判断结果。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)


