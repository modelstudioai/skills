# file management api

百炼平台的文件管理 API 提供文件的上传、查询、列举和删除能力，上传后的文件通过 `file_id` 在模型调优、内容分析、Batch 任务等场景中复用。接口基于 DashScope 原生 HTTP 协议（`https://dashscope.aliyuncs.com/api/v1/files`），使用 API Key 进行 Bearer 鉴权。

> **注意**：根据 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的说明，当前这套原生接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 功能概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传文件 | `POST /api/v1/files` | `multipart/form-data`，支持一次请求上传多个文件 |
| 查询指定文件 | `GET /api/v1/files/{file_id}` | 返回文件属性及下载链接 |
| 列举文件 | `GET /api/v1/files` | 分页返回当前账号下的文件列表 |
| 删除文件 | `DELETE /api/v1/files/{file_id}` | 删除后释放空间与数量配额 |

所有请求均需携带 Header：`Authorization: Bearer ${DASHSCOPE_API_KEY}`。

## 文件用途（purpose）

上传时通过 `purpose` 声明文件用途，决定后续可用的下游能力和单文件大小上限：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 用 `file_id` 发起模型调优；上传后在控制台模型调优页面与 API 中均可见可用 | 300 MB |
| `file-extract` | 用 `file_id` 进行文档内容分析 | 150 MB |
| `batch` | 用 `file_id` 创建 Batch 批量推理任务 | 500 MB |

视频/图像生成模型微调的训练数据需以 `.zip` 格式上传（单个 zip 包不超过 1 GB）；也可将未压缩的数据集文件夹整体上传到 OSS 后挂载加载，该方式不支持 zip 文件。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 的「使用限制」中写明 fine-tune 文件最大 300 MB，但同文档 `purpose` 参数说明又允许视频/图像微调的 zip 包达到 1 GB，两处口径不一致。上传大体积训练数据前建议先小批量验证或咨询支持。

`purpose` 为非必选参数，不传也能上传成功，但建议明确指定以便按用途管理和检索文件。

## 关键参数

### 上传（multipart/form-data）

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `files` | 文件流 | 是 | 支持重复传入多个 `files` 字段实现多文件上传 |
| `purpose` | String | 否 | `fine-tune` / `file-extract` / `batch` |
| `descriptions` | String | 否 | 文件描述，多文件时与 `files` 一一对应 |

### 列举（Query）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `page_no` | Number | 当前页，最小 1，默认 1 |
| `page_size` | Number | 分页大小，最小 1，最大 100，默认 10 |

### 文件对象主要字段

`file_id`（文件 ID）、`name`（文件名）、`description`（描述）、`size`（字节数）、`md5`、`url`（带签名的临时下载链接）、`gmt_create`（上传时间）、`purpose`（用途）、`region`、`user_id`、`api_key_id`、`id`（内部 ID）。完整定义见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的「文件对象」小节。

## 使用方式

### 上传多个调优文件

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="qwen fine-tune data 1"' \
  --form 'files=@"/path/to/file2.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="qwen fine-tune data 2"'
```

返回体区分成功与失败两部分，**部分失败不会导致整个请求报错**，需逐项检查：

```json
{
  "request_id": "xxx",
  "data": {
    "uploaded_files": [
      { "file_id": "9G2EaQtq7p1fw7oRhYXdHTtDFYAMVQSh...", "name": "test.txt" }
    ],
    "failed_uploads": [
      { "name": "test1.jpg", "code": "BadRequest.TooLarge", "message": "Out of space..." },
      { "name": "test2.jpg", "code": "BadRequest.TooMany", "message": "Out of number..." }
    ]
  }
}
```

### 查询、列举与删除

```bash
# 查询指定文件（含下载 url）
curl -X GET "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 分页列举
curl -X GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 删除
curl -X DELETE "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

列举接口返回 `data.total`、`data.page_no`、`data.page_size` 与 `data.files` 数组，可据此实现翻页遍历。删除成功仅返回 `request_id`。

### 错误处理

HTTP 状态码非 200 表示请求失败，返回结构为：

```json
{
  "request_id": "8f25f57c-5cc0-9881-9c83-62bc173dc9ad",
  "code": "InvalidParameter",
  "message": "File not found."
}
```

常见错误码包括 `InvalidParameter`（参数或文件不存在）、`BadRequest.TooLarge`（超出空间配额）、`BadRequest.TooMany`（超出文件数量配额）。排查问题时请保留 `request_id`。

## 限制与注意事项

- **空间配额**：有效（未删除）文件总占用不超过 100 GB。
- **数量配额**：有效（未删除）文件总数不超过 10000 个。删除文件可释放上述两项配额。
- **单文件大小**：按 `purpose` 区分，见上文表格。
- **地域限制**：文件管理 API 仅在北京 Region 开放；其他 Region 请通过当地百炼控制台完成文件管理操作。
- **下载链接时效**：`url` 为带 `Expires` 与签名的 OSS 临时地址，不应长期缓存或分发，需要时重新调用查询接口获取。
- **幂等与去重**：接口不做内容去重，相同内容重复上传会占用多份配额，可用返回的 `md5` 自行校验。
- **迁移建议**：若已在使用 OpenAI SDK 生态，直接改用 OpenAI 兼容 File 接口可减少适配成本；两套接口管理的文件互通性请以实际验证为准。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)


