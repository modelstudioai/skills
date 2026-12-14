# file management api

百炼平台文件管理 API 提供文件的上传、查询、列举及删除功能，支持多文件批量操作及不同用途（如微调、批量推理）的文件隔离。该接口主要用于兼容历史场景，新接入项目建议优先使用 OpenAI 兼容的 File 接口。所有操作均基于 DashScope 原生 RESTful API 进行，需通过 Bearer Token 进行身份验证。

## 核心功能与接口

### 1. 上传文件
支持单次请求上传多个文件，上传成功后返回 `file_id`，可在后续任务中复用。具体实现细节和参数定义请参考 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)。

*   **Endpoint**: `POST https://dashscope.aliyuncs.com/api/v1/files`
*   **Content-Type**: `multipart/form-data`
*   **关键参数**:
    *   `files`: 必选，文件流，支持多文件。
    *   `purpose`: 可选，指定文件用途。若不传则文件仍可上传，但建议明确指定以便管理。
        *   `fine-tune`: 用于模型调优。视频/图像生成模型微调数据需以 `.zip` 格式上传（单包 ≤ 1GB），或通过 OSS 挂载未压缩文件夹。
        *   `file-extract`: 用于内容分析。
        *   `batch`: 用于创建 Batch 任务。
    *   `descriptions`: 可选，文件描述信息。

### 2. 查询与管理文件
提供获取单个文件详情、分页列举所有文件以及删除文件的能力。详细的接口定义和返回字段说明请参见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

*   **获取文件信息**: `GET /api/v1/files/{file_id}`
    *   返回包含文件名、大小、MD5、下载链接 (`url`)、上传时间等元数据。
*   **列举文件**: `GET /api/v1/files?page_no=1&page_size=20`
    *   支持分页查询，`page_size` 最大值为 100。
*   **删除文件**: `DELETE /api/v1/files/{file_id}`
    *   删除后文件不可恢复，且不再占用配额。

## 限制与配额

在使用文件管理服务时，需注意以下硬性限制，这些限制在 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 文档中有详细说明：

| 限制项 | 说明 |
| :--- | :--- |
| **文件大小限制** | 取决于 `purpose`：<br>- `file-extract`: 最大 150MB<br>- `batch`: 最大 500MB<br>- `fine-tune`: 最大 300MB (注：视频/图像微调 zip 包限 1GB) |
| **总存储空间** | 有效文件（未删除）总空间配额为 **100GB**。 |
| **总文件数量** | 有效文件（未删除）总数量配额为 **10,000** 个。 |

> **注意**：
> 1. 当前文件管理 API 仅在北京 Region 开放。若使用其他 Region，请通过该 Region 的百炼控制台完成文件管理操作。
> 2. 虽然 `fine-tune` 类型的普通文本文件限制为 300MB，但视频/图像生成模型的微调数据若采用 zip 包形式，单个 zip 包上限为 1GB，这与通用文件大小限制存在差异，请以具体模型文档为准。
> 3. 本组 API 标记为“兼容历史场景”，官方推荐优先迁移至 [OpenAI 兼容的 File 接口](../toolkits-and-frameworks/openai-file-interface.md)，以获得更好的生态兼容性。

## 使用示例

### 上传文件 (cURL)

```bash
curl --request POST "https://dashscope.aliyuncs.com/api/v1/files" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  --form 'files=@"/path/to/your/file1.jsonl"' \
  --form 'purpose="fine-tune"' \
  --form 'descriptions="sample data for qwen"'
```

### 查询文件详情 (cURL)

```bash
curl --location --request GET "https://dashscope.aliyuncs.com/api/v1/files/{file_id}" \
  --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

## 错误处理

当 HTTP 状态码非 200 时，表示请求失败。常见错误包括：
*   `BadRequest.TooLarge`: 超出存储空间或单个文件大小限制。
*   `BadRequest.TooMany`: 超出文件数量配额。
*   `InvalidParameter`: 参数错误，如 `file_id` 不存在。

错误响应结构通常包含 `code`、`message` 和 `request_id`，开发者应记录 `request_id` 以便排查问题。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md) · [官网](https://help.aliyun.com/zh/model-studio/file-management-api)
- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/upload-file-api)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md) · [官网](https://help.aliyun.com/zh/model-studio/get-file-api)


