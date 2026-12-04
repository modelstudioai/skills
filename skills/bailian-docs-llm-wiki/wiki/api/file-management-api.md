# file management api

百炼平台（DashScope）原生文件管理 API 提供文件的上传、查询、列举与删除能力，上传后获得的 `file_id` 可在模型调优、文档内容分析、Batch 任务等多个场景中复用。接口统一位于 `https://dashscope.aliyuncs.com/api/v1/files`，使用 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 鉴权。该组接口主要用于兼容历史场景，新项目建议优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 功能与文件用途（purpose）

文件通过 `purpose` 区分用途，不同用途对应不同的下游任务与大小限制。详见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)。

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 用 `file_id` 发起模型调优；控制台模型调优页面与 API 均可见可用 | 300 MB |
| `file-extract` | 用 `file_id` 进行文档内容分析 | 150 MB |
| `batch` | 用 `file_id` 创建 Batch 任务 | 500 MB |

- `purpose` 为非必选参数，不传也能上传成功，但建议显式指定，便于后续按用途管理。
- 视频/图像生成模型微调的训练数据需以 `.zip` 格式上传（单个 zip 包不超过 1 GB）；也可将未压缩的数据集文件夹整体上传到 OSS 后挂载加载，此方式不支持 zip。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 的「使用限制」中 `fine-tune` 单文件上限为 300 MB，而 `purpose` 参数说明中允许单个 zip 包不超过 1 GB。两处口径不一致，涉及大体积多模态训练数据时请以实际接口返回或控制台提示为准。

## 关键参数

### 上传（multipart/form-data）

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `files` | 文件流 | 是 | 支持一次请求上传多个文件（重复传 `files` 字段） |
| `purpose` | 字符串 | 否 | `fine-tune` / `file-extract` / `batch` |
| `descriptions` | 字符串 | 否 | 文件描述，与 `files` 一一对应 |

> **注意**：原文参数表将 `descriptions` 的类型标为「文件流」，但请求示例中以普通表单字段（`--form 'descriptions="..."'`）传递，实际应按字符串处理。

### 查询 / 列举 / 删除

| 字段 | 传参方式 | 必选 | 说明 |
| --- | --- | --- | --- |
| `file_id` | path | 是 | 文件 ID，来自上传接口或列举接口 |
| `page_no` | Query | 是 | 当前页，最小 1，默认 1 |
| `page_size` | Query | 是 | 分页大小，1~100，默认 10 |

### 文件对象主要属性

`file_id`、`name`、`description`、`size`、`md5`、`url`（下载链接）、`gmt_create`（上传时间）、`purpose`（用途）、`region`、`id`（内部 ID）、`user_id`、`api_key_id`。完整字段定义见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

## 使用方式

### 1. 上传文件

```http
POST https://dashscope.aliyuncs.com/api/v1/files
Content-type: multipart/form-data
```

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/your/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"' \
  --form 'files=@"/path/to/your/file2.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"'
```

返回体中 `data.uploaded_files` 为成功列表（含 `file_id`、`name`），`data.failed_uploads` 为失败列表（含 `name`、`code`、`message`）。**多文件上传为部分成功语义**：HTTP 200 时仍需检查 `failed_uploads`，常见错误码为 `BadRequest.TooLarge`（空间不足）与 `BadRequest.TooMany`（数量超限）。

### 2. 查询指定文件

```bash
curl --location --request GET "https://dashscope.aliyuncs.com/api/v1/files/{file_id}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

返回 `data` 为单个文件对象，其中 `url` 为带签名的临时下载链接（示例中含 `Expires`、`Signature`），不宜长期缓存。

### 3. 列举文件

```bash
curl --location --request GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

返回 `data.total`、`data.page_no`、`data.page_size` 与 `data.files` 数组，可据此遍历全部 `file_id`。

### 4. 删除文件

```bash
curl --location --request DELETE "https://dashscope.aliyuncs.com/api/v1/files/{file_id}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

成功时仅返回 `request_id`。删除后文件不再占用空间与数量配额。

### 错误响应

HTTP 状态码非 200 时返回：

```json
{
  "request_id": "8f25f57c-5cc0-9881-9c83-62bc173dc9ad",
  "code": "InvalidParameter",
  "message": "File not found."
}
```

`code` 为错误码，`message` 为错误信息，`request_id` 为本次请求的系统唯一码，排查问题时请一并提供。

## 限制和注意事项

- **单文件大小**：`file-extract` 150 MB、`batch` 500 MB、`fine-tune` 300 MB（多模态 zip 见上文注意）。
- **账号配额**：有效（未删除）文件总空间 100 GB，总数量 10000 个。超限上传会在 `failed_uploads` 中返回 `BadRequest.TooLarge` / `BadRequest.TooMany`。
- **地域限制**：当前文件管理 API 仅在北京 Region 开放；其他 Region 请通过该 Region 的百炼控制台完成文件管理操作。
- **接口选型**：原生接口用于兼容历史场景，推荐使用 OpenAI 兼容 File 接口（`/compatible-mode/v1/files`）。
- **调优文件可见性**：以 `fine-tune` 上传的文件在控制台模型调优页面和 API 调用中均可见可用。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 的返回示例中配额显示为 `<1024> B` 空间、`<10>` 个文件，与正文的 100 GB / 10000 个不一致，示例数值仅为示意，不应作为实际配额依据。

> **注意**：[查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 中「获取指定文件信息」的返回参数表与示例未列出 `purpose` 字段，而列举接口与文件对象定义中包含该字段。若需按用途过滤文件，建议使用列举接口。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)


