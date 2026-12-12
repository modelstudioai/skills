# file management api

百炼（DashScope）文件管理 API 提供文件的上传、查询、列举和删除能力，上传后返回的 `file_id` 可在模型调优、内容分析、Batch 批量推理等任务中复用。所有接口均为 DashScope 原生 HTTP 接口，基础路径为 `https://dashscope.aliyuncs.com/api/v1/files`，通过 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 鉴权。

> **注意**：原生文件管理接口主要用于兼容历史场景，新项目推荐优先使用 OpenAI 兼容的 File 接口（`/compatible-mode/v1/files`）。详见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

## 接口概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传文件 | `POST /api/v1/files` | `multipart/form-data`，支持一次上传多个文件 |
| 查询文件详情 | `GET /api/v1/files/{file_id}` | 返回文件对象及下载链接 |
| 列举文件 | `GET /api/v1/files` | 分页返回当前账号下的文件 |
| 删除文件 | `DELETE /api/v1/files/{file_id}` | 仅返回 `request_id` |

接口清单与文件对象定义参见 [文件管理](../../raw/model-api-reference/file-management-api.md) 与 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

## 文件用途（purpose）

`purpose` 决定文件的可用场景与单文件大小上限：

| purpose | 用途 | 单文件大小上限 |
| --- | --- | --- |
| `fine-tune` | 用 `file_id` 发起模型调优 | 300 MB |
| `file-extract` | 用 `file_id` 做文档内容分析 | 150 MB |
| `batch` | 用 `file_id` 创建 Batch 任务 | 500 MB |

- 不传 `purpose` 也能上传成功，但建议显式指定，便于后续按用途管理。
- 视频/图像生成模型微调的训练数据需以 `.zip` 上传（单个 zip 包不超过 1 GB）；也可将未压缩的数据集文件夹整体上传到 OSS 后挂载加载，此方式不支持 zip。
- 通过 `fine-tune` 上传的调优文件，在百炼控制台模型调优页面与 API 中均可见可用。

> **注意**：[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中「使用限制」给出的 `fine-tune` 上限为 300 MB，而 `purpose` 参数说明中允许视频/图像微调的 zip 包达到 1 GB。二者存在冲突，实际以对应任务文档或控制台校验为准。

## 上传文件

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/your/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="a sample fine-tune data file for qwen"'
```

请求参数（均为 `multipart/form-data`）：

| 字段 | 必选 | 说明 |
| --- | --- | --- |
| `files` | 是 | 文件流，可重复传入实现多文件上传 |
| `purpose` | 否 | `fine-tune` / `file-extract` / `batch` |
| `descriptions` | 否 | 文件描述文本 |

多文件上传时，`files`、`purpose`、`descriptions` 按出现顺序一一对应。

返回结果分为成功与失败两部分，需分别处理：

```json
{
  "request_id": "xxx",
  "data": {
    "uploaded_files": [
      { "file_id": "9G2EaQtq7p1fw...", "name": "test.txt" }
    ],
    "failed_uploads": [
      { "name": "test1.jpg", "code": "BadRequest.TooLarge", "message": "Out of space..." },
      { "name": "test2.jpg", "code": "BadRequest.TooMany", "message": "Out of number..." }
    ]
  }
}
```

> **注意**：原文将 `descriptions` 的类型标为「文件流」，但示例与语义均为普通字符串，按字符串传参即可。

## 查询、列举与删除

**查询详情**：`GET /api/v1/files/{file_id}`，`file_id` 为 path 参数，来自上传返回或列举结果。

**列举文件**：`GET /api/v1/files?page_no=1&page_size=20`

| 字段 | 传参方式 | 取值 |
| --- | --- | --- |
| `page_no` | Query | 最小 1，默认 1 |
| `page_size` | Query | 1~100，默认 10 |

返回 `data.total`、`data.page_no`、`data.page_size` 与 `data.files`（文件对象数组）。

> **注意**：原文将 `page_no`、`page_size` 标为「必选」，但同时给出了默认值，实际可省略；建议显式传参以获得稳定的分页行为。

**删除文件**：`DELETE /api/v1/files/{file_id}`，成功仅返回 `request_id`；失败时返回 `code`、`message`。

## 文件对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `file_id` | String | 文件 ID，任务中引用文件的凭据 |
| `name` | String | 文件名 |
| `description` | String | 文件描述 |
| `size` | Number | 文件大小（字节） |
| `md5` | String | 文件 MD5 |
| `url` | String | 文件下载链接（带签名，有有效期） |
| `gmt_create` | Date | 上传时间 |
| `purpose` | String | 文件用途 |
| `id` / `region` / `user_id` / `api_key_id` | String | 内部 ID、地域、用户与 API Key 标识 |

完整字段定义见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。注意「查询详情」的返回示例中未包含 `purpose`，而列举接口返回中包含该字段。

## 限制与配额

- 单文件大小按 `purpose` 区分：`file-extract` 150 MB、`batch` 500 MB、`fine-tune` 300 MB。
- 有效文件（未删除）总容量配额：**100 GB**。
- 有效文件（未删除）总数量配额：**10000 个**。
- 超限时上传返回 `BadRequest.TooLarge`（容量不足）或 `BadRequest.TooMany`（数量超限），可通过删除无用文件释放配额。

## 注意事项

- **地域限制**：文件管理 API 仅在北京 Region 开放；其他 Region 请通过当地百炼控制台管理文件。

> **注意**：[查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) 的返回示例中出现 `"region": "cn-hangzhou"`，与「仅北京 Region 开放」的说明不一致，示例应为历史数据，不应据此判断可用地域。

- **下载链接时效**：`url` 为带 `Expires`/`Signature` 的临时链接，不要长期缓存，需要时重新调用查询接口获取。
- **错误处理**：HTTP 状态码非 200 时返回 `code`、`message`、`request_id`（如 `InvalidParameter` / `File not found.`）；批量上传即使 HTTP 200 也可能存在 `failed_uploads`，务必逐项校验。
- **迁移建议**：新接入优先使用 OpenAI 兼容 File 接口，便于直接使用 OpenAI SDK；原生接口保留用于历史场景兼容。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)


