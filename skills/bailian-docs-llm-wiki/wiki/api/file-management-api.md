# file management api

百炼平台的文件管理 API 提供文件上传、查询、列举和删除能力，支持多用途文件复用（如微调、内容提取、批量任务）。该接口为 DashScope 原生实现，**当前主要用于兼容历史场景，推荐优先使用 [OpenAI 兼容的 File 接口](../toolkits-and-frameworks/openai-file-interface.md)**。所有操作均需通过 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 认证。

## 支持的模型/功能

- **上传文件**：支持单次多文件上传，指定 `purpose` 后可被对应下游任务（如 fine-tune、file-extract、batch）直接引用；  
- **查询文件**：通过 `file_id` 获取单个文件元信息（含 `url` 下载链接、`md5`、`size` 等）；  
- **列举文件**：分页获取当前用户全部有效文件列表，返回中包含 `purpose` 字段，可用于按用途筛选；  
- **删除文件**：释放存储配额并使文件不可再被任何任务引用。  

> **注意**：文档 2 明确指出“当前文件管理 API 仅在北京 Region 开放”，但文档 1 未提及地域限制。实际调用前请确认您的 API endpoint 所属 Region，非北京 Region 用户应通过控制台或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)操作 —— 参见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

## 关键参数

| 参数 | 类型 | 位置 | 必选 | 说明 |
|------|------|------|------|------|
| `files` | 文件流 | `multipart/form-data` | 是 | 支持多次提交，即一次请求上传多个文件 |
| `purpose` | 字符串 | `multipart/form-data` | 否 | 取值为 `fine-tune` / `file-extract` / `batch`；[上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md) 中明确说明不传亦可成功上传，但建议显式指定以便后续管理 |
| `descriptions` | 字符串 | `multipart/form-data` | 否 | 文件描述文本，非文件流（文档 1 表格中误标为“文件流”，应为笔误） |
| `file_id` | 字符串 | path | 是（查询/删除） | 由上传响应返回，全局唯一，用于后续操作 |
| `page_no`, `page_size` | 数字 | query | 是（列举） | `page_size` 最大为 100，最小为 1；`page_no` 最小为 1 |

## 使用方式

- **上传**：`POST /api/v1/files`，`Content-Type: multipart/form-data`，示例见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)；  
- **查询单个文件**：`GET /api/v1/files/{file_id}`，返回含 `url` 的完整元数据；  
- **列举文件**：`GET /api/v1/files?page_no=1&page_size=20`，响应中 `data.files[].purpose` 可用于区分用途；  
- **删除文件**：`DELETE /api/v1/files/{file_id}`，成功响应无 body，仅含 `request_id`。  

所有接口均返回标准 `request_id`，用于问题排查。

## 限制和注意事项

- **配额限制**：  
  - 单文件大小上限依 `purpose` 而异：`file-extract` ≤ 150MB，`batch` ≤ 500MB，`fine-tune` ≤ 300MB（视频/图像微调训练数据需 `.zip` 格式且 ≤ 1GB）；  
  - 总有效文件数 ≤ 10,000 个，总有效存储空间 ≤ 100GB；  
  - 配额统计以“未删除”文件为准，删除后立即释放配额。  

- **行为注意事项**：  
  - 上传失败时，响应中 `data.failed_uploads` 包含具体错误码（如 `BadRequest.TooLarge`），详见 [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)；  
  - 删除文件后，该 `file_id` 不可再用于任何 API（包括 `file-extract` 或 `fine-tune` 任务），且无法恢复；  
  - `purpose` 在上传时指定后不可修改，如需变更用途，请重新上传并指定新 `purpose`。  

> **注意**：文档 1 中提到“视频/图像生成模型微调的训练数据需以 .zip 格式上传”，而文档 2 的“文件对象”表格中 `purpose` 字段存在于列举响应里，但文档 1 的上传响应示例及返回参数表均未列出 `purpose` 字段。实际开发中应以列举或查询接口返回的 `purpose` 为准，上传响应不保证返回该字段 —— 参见 [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)


