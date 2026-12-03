# file management api

[文件管理](../concepts/file-management.md) API 用于在百炼平台上传、查询、删除和管理用户提交的文件资源，是调用文档理解、多模态模型等能力的前提。所有文件需先通过该 API 上传并获取 `file_id`，后续请求方可引用。API 采用 RESTful 设计，支持同步上传与异步状态轮询。

## 支持的模型/功能

- 支持所有需要文件输入的模型，包括 `qwen-vl-plus`、`qwen-audio`、`qwen2-audio` 及文档解析类模型（如 `qwen2-doc`）  
- 提供四种核心操作：`POST /v1/files`（上传）、`GET /v1/files`（列表查询）、`GET /v1/files/{file_id}`（详情获取）、`DELETE /v1/files/{file_id}`（删除）  
- 文件上传后自动触发内容解析（如 PDF 文本提取、图像 OCR），解析结果可通过 `/v1/files/{file_id}/content` 获取（详见 [文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md)）

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `file` | binary | 是 | 表单字段，原始文件二进制流（非 base64） |
| `purpose` | string | 否 | 用途标识，取值为 `batch`（批量任务）或 `vision`（多模态推理），默认为 `batch`；`vision` 模式下将启用图像预处理优化（见 [文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md)） |
| `file_id` | string | 路径参数 | 删除/查询时必需，由上传响应返回 |

> **注意**：文档中曾提及 `purpose=audio` 为有效值，但当前服务端已废弃该枚举，仅接受 `batch` 或 `vision`；请以 [文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md) 中最新参数定义为准。

## 使用方式

1. **上传文件**：`POST https://dashscope.aliyuncs.com/api/v1/files`，使用 `multipart/form-data` 编码，携带 `file` 和可选 `purpose`  
2. **获取 file_id**：响应体中 `id` 字段即为唯一标识（如 `"file-abc123"`）  
3. **等待就绪**：上传成功后状态为 `uploaded`，解析完成变为 `processed`；建议轮询 `GET /v1/files/{file_id}` 直至 `status == "processed"`  
4. **在模型请求中引用**：于 `input.files` 数组中传入 `{ "file_id": "file-abc123" }`

## 限制和注意事项

- 单文件大小上限：100 MB（PDF/DOCX）、50 MB（图像）、20 MB（音频）  
- 每个账号默认配额：10,000 个文件（可申请提升）  
- 已删除文件不可恢复，且 `file_id` 不可复用  
- 文件内容解析可能失败（如加密 PDF、损坏图像），此时 `status` 为 `error`，`error.message` 提供具体原因  
- 注意：上传后立即调用模型可能导致 `file_id` 尚未就绪，务必检查 `status` 字段——此行为与早期文档描述不一致，详见 [文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md) 中“状态机”章节说明

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md)


