# file management api

百炼（Model Studio）文件管理 API 提供文件的上传、查询、列举与删除能力，上传后返回的 `file_id` 可在模型调优、文档内容分析、Batch 批量推理等任务中复用。接口基于 DashScope 原生 HTTP 协议（`https://dashscope.aliyuncs.com/api/v1/files`），使用 API Key 进行 Bearer 鉴权。该组接口主要用于兼容历史场景，新项目建议优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。

## 接口概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传文件 | `POST /api/v1/files` | `multipart/form-data`，支持一次请求上传多个文件 |
| 查询文件详情 | `GET /api/v1/files/{file_id}` | 返回文件属性及下载链接 |
| 列举文件 | `GET /api/v1/files?page_no=&page_size=` | 分页列举当前账号下的文件 |
| 删除文件 | `DELETE /api/v1/files/{file_id}` | 删除后释放空间与数量配额 |

详细的请求/返回定义见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

## 文件用途（purpose）与适用场景

`purpose` 决定文件的后续使用方式，也影响单文件大小上限：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 用 `file_id` 发起模型调优；文件在控制台"模型调优"页面与 API 中均可见可用 | 300 MB |
| `file-extract` | 用 `file_id` 进行文档内容分析 | 150 MB |
| `batch` | 用 `file_id` 创建 Batch 批量推理任务 | 500 MB |

视频/图像生成模型微调的训练数据需以 `.zip` 格式上传（单个 zip 包不超过 1 GB）；也可将未压缩的数据集文件夹整体上传到 OSS 后以挂载方式加载，该方式不支持 zip 文件。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中"使用限制"给出的 fine-tune 单文件上限为 300 MB，而 `purpose` 参数说明中视频/图像生成微调的 zip 包上限为 1 GB，两处口径不一致。上传大体积训练集前建议先小批量验证，或改用 OSS 挂载方式。

## 关键参数

### 上传文件（POST）

| 字段 | 类型 | 传参方式 | 必选 | 说明 |
| --- | --- | --- | --- | --- |
| `files` | 文件流 | form-data | 是 | 待上传文件，可重复传入多个 |
| `purpose` | String | form-data | 否 | `fine-tune` / `file-extract` / `batch` |
| `descriptions` | String | form-data | 否 | 文件描述，多文件时与 `files` 一一对应 |

> **注意**：`purpose` 标注为非必选，不传也能上传成功，但会影响按用途检索与部分任务的引用，建议始终显式指定。

### 列举文件（GET）

| 字段 | 类型 | 传参方式 | 说明 |
| --- | --- | --- | --- |
| `page_no` | Number | Query | 当前页，最小 1，默认 1 |
| `page_size` | Number | Query | 分页大小，1~100，默认 10 |

> **注意**：[查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 将 `page_no`、`page_size` 标为"必选"，但同时给出了默认值，实际可省略；以默认值行为为准。

### 文件对象主要字段

`file_id`（文件 ID，用于查询/删除及任务引用）、`name`、`description`、`size`、`md5`、`url`（带签名的临时下载链接）、`gmt_create`、`purpose`、`region`、`id`（内部 ID）、`user_id`、`api_key_id`。

## 使用方式

上传（多文件 + 用途 + 描述）：

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="fine-tune data for qwen"' \
  --form 'files=@"/path/to/file2.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="fine-tune data for qwen"'
```

上传返回按文件粒度区分成功与失败，需逐项检查 `failed_uploads`：

```json
{
  "request_id": "xxx",
  "data": {
    "uploaded_files": [{ "file_id": "9G2EaQtq...", "name": "test.txt" }],
    "failed_uploads": [
      { "name": "test1.jpg", "code": "BadRequest.TooLarge", "message": "Out of space..." },
      { "name": "test2.jpg", "code": "BadRequest.TooMany", "message": "Out of number..." }
    ]
  }
}
```

查询、列举与删除：

```bash
# 查询详情
curl -X GET "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 分页列举
curl -X GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"

# 删除
curl -X DELETE "https://dashscope.aliyuncs.com/api/v1/files/${FILE_ID}" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

HTTP 状态码非 200 表示请求失败，返回体包含 `code`、`message`、`request_id`；删除成功仅返回 `request_id`。排查问题时请保留 `request_id`。

## 限制与注意事项

- **配额**：有效文件（未删除）总空间 100 GB，总数量 10000 个；单文件大小按 `purpose` 区分（见上表）。删除文件可释放配额。
- **Region**：原生文件管理 API 仅在北京 Region 开放；其他 Region 请通过当地百炼控制台管理文件。
- **下载链接**：`url` 为带 `Expires`/签名的临时地址，不要长期缓存或对外分发，需要时重新调用查询接口获取。
- **接口选型**：两篇接口文档均标注"当前接口主要用于兼容历史场景"，推荐迁移到 OpenAI 兼容 File 接口，便于与 OpenAI SDK 及 Batch 生态复用。
- **多文件上传语义**：单次请求中部分文件失败不会导致整体失败，务必解析 `failed_uploads` 中的 `BadRequest.TooLarge`（空间不足）与 `BadRequest.TooMany`（数量超限）等错误码。

> **注意**：上传接口返回示例中的 `<1024> B`、`<10> files` 仅为示意值，实际配额为 100 GB / 10000 个，不要据此实现容量判断逻辑。

> **注意**：目录页 [文件管理](../../raw/model-api-reference/file-management-api.md) 当前仅有标题、无正文内容，具体能力与参数请以下级两篇接口文档为准。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)
- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)


