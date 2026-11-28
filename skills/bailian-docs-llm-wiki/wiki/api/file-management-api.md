# file management api

百炼平台的文件管理 API 提供文件上传、查询、列举和删除能力，支持多用途文件复用（如微调、内容提取、批量任务）。该接口为 DashScope 原生实现，**当前主要用于兼容历史场景，推荐优先使用 [OpenAI 兼容的 File 接口](../toolkits-and-frameworks/openai-file-interface.md)**。所有操作均需通过 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 认证。

## 支持的模型/功能

- **上传文件**：支持单次多文件上传，指定 `purpose` 后可被对应下游任务复用（如 `fine-tune`、`file-extract`、`batch`）  
- **查询文件详情**：通过 `file_id` 获取文件元信息（含 `url` 下载链接、`md5`、`size` 等）  
- **列举文件列表**：分页获取当前用户全部有效文件，返回中包含 `purpose` 字段，便于按用途筛选  
- **删除文件**：释放存储配额，删除后不可恢复  

> **注意**：文档 2 明确指出“当前文件管理 API 仅在北京 Region 开放”，但文档 1 未提及地域限制。实际调用前请确认您的 API endpoint 所属 Region；若非北京 Region，应通过对应 Region 的百炼控制台操作，或改用 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)（其跨 Region 支持更明确）。

## 关键参数

| 参数 | 类型 | 位置 | 必选 | 说明 |
|------|------|------|------|------|
| `files` | 文件流 | `multipart/form-data` | 是 | 支持多次出现以上传多个文件；单个请求最多上传 10 个文件 |
| `purpose` | 字符串 | `multipart/form-data` | 否 | 取值为 `fine-tune` / `file-extract` / `batch`；[上传文件 (raw/model-api-reference/file-management-api/upload-file-api.md)](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中明确说明不传时仍可上传成功，但建议显式指定以便后续管理 |
| `descriptions` | 字符串 | `multipart/form-data` | 否 | 每个 `files` 字段可配对一个 `descriptions`，用于描述该文件用途 |
| `file_id` | 字符串 | path | 是（查询/删除） | 由上传接口返回，全局唯一；[查询和管理文件 (raw/model-api-reference/file-management-api/get-file-api.md)](../../raw/model-api-reference/file-management-api/get-file-api.md) 中定义其为所有管理操作的核心标识 |
| `page_no`, `page_size` | 数字 | query | 是（列举） | `page_no ≥ 1`，`page_size ∈ [1, 100]`；默认 `page_no=1`, `page_size=10` |

## 使用方式

- **上传**：`POST /api/v1/files`，`Content-Type: multipart/form-data`  
  示例：上传两个 fine-tune 文件 → [上传文件 (raw/model-api-reference/file-management-api/upload-file-api.md)](../../raw/model-api-reference/file-management-api/upload-file-api.md)  
- **查询单个文件**：`GET /api/v1/files/{file_id}`  
- **列举文件**：`GET /api/v1/files?page_no=1&page_size=20`  
- **删除文件**：`DELETE /api/v1/files/{file_id}`  

所有接口均返回 `request_id`，用于问题排查；失败时 HTTP 状态码非 `200`，响应体含 `code` 和 `message` 字段。

## 限制和注意事项

- **配额限制**：
  - 单文件大小：`file-extract` ≤ 150MB，`batch` ≤ 500MB，`fine-tune` ≤ 300MB（视频/图像微调训练数据需 `.zip` 格式，单包 ≤ 1GB；也可通过 OSS 挂载方式加载未压缩数据集）
  - 总存储空间：100GB（仅统计“有效文件”，即未删除状态）
  - 总文件数量：10000 个（同上）

- **行为约束**：
  - 上传失败时，响应中 `data.failed_uploads` 包含具体错误码（如 `BadRequest.TooLarge`、`BadRequest.TooMany`）
  - 删除操作不可逆，且删除后 `file_id` 不再可用于任何下游任务
  - `purpose` 在上传时指定后不可修改；如需变更用途，须重新上传

- **兼容性提醒**：
  > **注意**：两篇原始文档均强调“当前接口主要用于兼容历史场景，推荐优先使用 [OpenAI 兼容的 File 接口](../toolkits-and-frameworks/openai-file-interface.md)”。该兼容接口路径为 `/compatible-mode/v1/files`，语义与 OpenAI v1 完全一致，且文档 2 明确指出其可用作替代方案。新项目应优先集成 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)以获得长期维护保障。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)


