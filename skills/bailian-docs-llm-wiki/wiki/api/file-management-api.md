# file management api

文件管理 API 用于在百炼平台中上传、查询、删除和管理用户上传的文件资源，是调用多模态模型（如 Qwen-VL、Qwen2-Audio）前必需的预处理步骤。所有文件需先通过该 API 上传并获取 `file_id`，后续请求方可通过 `file_id` 引用。API 设计为 RESTful 风格，支持同步上传与异步状态轮询。

## 支持的模型/功能

- **支持模型**：Qwen-VL、Qwen2-Audio、Qwen2-VL、Qwen3-VL（仅限图像/音频类输入场景）  
- **核心功能**：  
  - `POST /v1/files`：上传文件（支持 multipart/form-data 或 base64）  
  - `GET /v1/files/{file_id}`：查询单个文件元信息及处理状态  
  - `DELETE /v1/files/{file_id}`：删除已上传文件（仅限未被引用的文件）  
  - `GET /v1/files`：分页列出当前空间下所有文件（默认按创建时间倒序）  
该能力覆盖文档中描述的“文件生命周期全链路管控”[文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md)，但注意：Qwen3-VL 的视频文件支持目前仍处于灰度阶段，详见 [文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md) 中的“灰度功能说明”章节。

## 关键参数

| 参数 | 位置 | 类型 | 必填 | 说明 |
|------|------|------|------|------|
| `file` | form-data | binary | 是 | 原始文件二进制流，最大 100 MB（图片/音频）或 500 MB（PDF/DOCX） |
| `purpose` | form-data | string | 否 | 取值 `vision`（图像）、`audio`（音频）、`document`（文档解析），影响后端处理策略；默认为 `document` |
| `file_id` | path | string | 是（除 POST 外） | 由 `/v1/files` 返回的唯一标识符，格式为 `file-xxxxxx` |
| `limit` / `offset` | query | integer | 否 | 分页参数，默认 `limit=20, offset=0` |

> **注意**：`purpose=vision` 时，API 会自动触发 OCR 和视觉特征提取，但该行为在 [文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md) 的 v1.2 版本说明中已被标记为“可选增强”，实际是否启用取决于模型调用时的 `input_format` 配置，开发者不应依赖其默认生效。

## 使用方式

1. **上传文件**（推荐使用 multipart）：
   ```bash
   curl -X POST "https://dashscope.aliyuncs.com/api/v1/files" \
     -H "Authorization: Bearer $API_KEY" \
     -F "file=@/path/to/image.jpg" \
     -F "purpose=vision"
   ```
   成功返回 `{"id": "file-abc123", "status": "uploaded", ...}`。

2. **等待就绪**（若 `status` 为 `processing`，需轮询 `GET /v1/files/{file_id}` 直至 `status == "ready"`）。

3. **在模型请求中引用**：
   ```json
   { "model": "qwen2-vl", "input": { "files": ["file-abc123"] } }
   ```

## 限制和注意事项

- 单文件大小上限：图像/音频 ≤ 100 MB，PDF/DOCX ≤ 500 MB，视频暂不支持（计划 Q3 开放）  
- 文件保留期：成功上传且未被任何模型请求引用的文件，7 天后自动清理；被引用的文件保留至最后一次引用后 7 天  
- 并发上传：同一账号每秒最多 5 个并发上传请求，超出将返回 `429 Too Many Requests`  
- 删除限制：`file_id` 被任意活跃推理请求引用时，`DELETE` 将返回 `409 Conflict`，需先终止相关任务  

请始终以 [文件管理 (raw/model-api-reference/file-management-api.md)](../../raw/model-api-reference/file-management-api.md) 中的最新版“错误码表”为准校验响应异常。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md)


