# file management api

百炼（Model Studio）文件管理 API 提供 DashScope 原生的文件上传、查询、列举与删除能力，上传后返回的 `file_id` 可在模型调优、文档内容分析、Batch 任务等多个场景中复用。接口基址为 `https://dashscope.aliyuncs.com/api/v1/files`，统一使用 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 鉴权。该组接口目前主要面向历史兼容场景，新项目建议优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 接口概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传文件 | `POST /api/v1/files` | `multipart/form-data`，支持一次提交多个文件 |
| 查询文件详情 | `GET /api/v1/files/{file_id}` | 返回单个文件对象，含下载 URL |
| 列举文件 | `GET /api/v1/files` | 分页返回当前账号下的文件列表 |
| 删除文件 | `DELETE /api/v1/files/{file_id}` | 仅返回 `request_id` |

完整的接口清单见 [文件管理](../../raw/model-api-reference/file-management-api.md)，各操作的请求/返回字段定义分别见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

> **注意**：[查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 与 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 均在开头声明"当前接口主要用于兼容历史场景，推荐优先使用 OpenAI 兼容的 File 接口"。若为新接入项目，请直接使用 `/compatible-mode/v1/files`，本页内容用于维护存量 DashScope 原生调用。

## 文件用途（purpose）

`purpose` 决定文件的可用场景与单文件大小上限：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 用 `file_id` 发起模型调优 | 300 MB |
| `file-extract` | 用 `file_id` 做文档内容分析 | 150 MB |
| `batch` | 用 `file_id` 创建 Batch 任务 | 500 MB |

- 不传 `purpose` 也能上传成功，但建议显式指定，便于后续按用途检索与管理。
- 以 `fine-tune` 上传的调优文件，在百炼控制台"模型调优"页面与 API 调用中均可见、可用。
- 视频/图像生成模型微调的训练数据需以 `.zip` 上传（单个 zip 包不超过 1 GB）；也可通过 OSS 挂载加载，此时需将**未压缩**的数据集文件夹整体上传到 OSS，不支持 zip。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 的"使用限制"写明 `fine-tune` 单文件最大 300 MB，而 `purpose` 参数说明中又允许视频/图像微调的 zip 包不超过 1 GB，两处口径不一致。上传大体积训练集前建议先小批量验证，或改用 OSS 挂载方式。

## 关键参数

### 上传（POST，multipart/form-data）

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `files` | 文件流 | 是 | 待上传文件，可重复传入多个 |
| `purpose` | String | 否 | `fine-tune` / `file-extract` / `batch` |
| `descriptions` | String | 否 | 文件描述，与 `files` 一一对应 |

> **注意**：原文参数表将 `files` 描述为"调优文件"、将 `descriptions` 类型标为"文件流"，与示例及实际语义不符：`files` 适用于全部 purpose，`descriptions` 为普通文本字段。以示例中的用法为准。

### 查询 / 删除（path 参数）

| 字段 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `file_id` | String | 是 | 由上传接口或列举接口获得 |

### 列举（Query 参数）

| 字段 | 类型 | 取值 | 默认 |
| --- | --- | --- | --- |
| `page_no` | Number | ≥ 1 | 1 |
| `page_size` | Number | 1 ~ 100 | 10 |

> **注意**：列举接口的参数表把 `page_no`、`page_size` 标为"必选"，但同时给出了默认值（1 和 10）。实际可省略，建议显式传参以避免分页歧义。

## 使用方式

### 上传多个文件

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

返回体区分成功与失败两部分，**部分失败不会导致整体 HTTP 失败**，需逐项检查：

```json
{
  "request_id": "xxx",
  "data": {
    "uploaded_files": [
      { "file_id": "9G2EaQtq7p1fw7oRhYXd...", "name": "test.txt" }
    ],
    "failed_uploads": [
      { "name": "test1.jpg", "code": "BadRequest.TooLarge", "message": "Out of space, ..." },
      { "name": "test2.jpg", "code": "BadRequest.TooMany", "message": "Out of number, ..." }
    ]
  }
}
```

- `data.uploaded_files[].file_id`：后续查询、删除及业务调用的凭据。
- `data.failed_uploads[]`：含 `name`、`code`、`message`，常见错误码为 `BadRequest.TooLarge`（超空间配额）、`BadRequest.TooMany`（超数量配额）。

### 查询文件详情

```bash
curl --location --request GET "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

返回 `data` 为文件对象，其中 `url` 为带签名与过期时间的 OSS 下载链接（示例中含 `Expires`、`Signature` 参数），不应长期缓存或对外分发。

### 列举文件

```bash
curl --location --request GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

返回 `data.total`（总记录数）、`data.page_no`、`data.page_size` 与 `data.files`（文件对象数组）。

### 删除文件

```bash
curl --location --request DELETE "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

成功时仅返回 `request_id`；删除后文件不再计入空间与数量配额。

## 文件对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `file_id` | String | 文件 ID，业务调用使用 |
| `name` | String | 文件名 |
| `description` | String | 文件描述 |
| `size` | Number | 文件大小（字节） |
| `md5` | String | 文件 MD5 |
| `url` | String | 下载链接（带签名，会过期） |
| `gmt_create` | Date | 上传时间，如 `2023-03-25 10:04:11` |
| `purpose` | String | 文件用途 |
| `id` | String | 内部 ID |
| `region` | String | 所在地域，如 `cn-hangzhou` |
| `user_id` | String | 用户 ID |
| `api_key_id` | String | API Key ID |

> **注意**：[查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 中"获取指定文件信息"的返回示例与返回参数表均未包含 `purpose`，但列举接口示例和文件对象定义中存在该字段。解析单文件详情时应对 `purpose` 缺失做兼容处理。

## 限制与注意事项

**配额限制**

- 单文件大小按 purpose 区分：`file-extract` 150 MB、`batch` 500 MB、`fine-tune` 300 MB（zip 例外见上文注意）。
- 有效文件（未删除）总空间配额 **100 GB**。
- 有效文件（未删除）总数量配额 **10000 个**。
- 触发配额时通过 `failed_uploads` 中的 `BadRequest.TooLarge` / `BadRequest.TooMany` 返回，需先删除无用文件再重试。

**地域限制**

- DashScope 原生文件管理 API **仅在北京 Region 开放**。使用其他 Region 时，请通过对应 Region 的百炼控制台完成文件管理操作。

**错误处理**

HTTP 状态码非 200 表示请求失败，返回体形如：

```json
{
  "request_id": "8f25f57c-5cc0-9881-9c83-62bc173dc9ad",
  "code": "InvalidParameter",
  "message": "File not found."
}
```

排查问题时请保留 `request_id`（系统唯一请求码）。删除接口的 `code`、`message` 同样仅在出错时返回。

**实践建议**

- 上传时显式指定 `purpose` 与 `descriptions`，便于按用途批量清理。
- 批量上传后必须遍历 `failed_uploads`，不能仅依据 HTTP 200 判定全部成功。
- 需要长期保存下载能力时，重新调用查询接口获取新的签名 `url`，不要持久化旧链接。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)


