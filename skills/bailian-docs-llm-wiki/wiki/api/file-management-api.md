# file management api

[文件管理](../concepts/file-management.md) API 用于在百炼平台中上传、查询、删除和管理用户上传的文件资源，是调用多模态模型（如 Qwen-VL、Qwen2-Audio）前必需的预处理步骤。所有文件需先通过该 API 上传并获取 `file_id`，后续请求方可通过 `file_id` 引用。API 设计为 RESTful 风格，支持 `multipart/form-data` 和 `application/json` 两种上传方式。

## 支持的模型/功能

当前仅支持与多模态模型协同使用，包括 `qwen-vl-plus`、`qwen2-audio`、`qwen2-vl-7b-instruct` 等（详见 [文件管理](../../raw/model-api-reference/file-management-api.md)）。纯文本模型（如 `qwen-max`、`qwen-plus`）**不接受** `file_id` 输入，尝试传入将返回 `400 Bad Request`。文件本身不参与模型训练或微调，仅作为单次推理的上下文输入。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `file` | binary | 是（表单上传） | 原始文件二进制流，支持 PNG/JPEG/MP3/WAV/PDF/TXT/DOCX 等格式（[文件管理](../../raw/model-api-reference/file-management-api.md) 列出完整清单） |
| `filename` | string | 否（推荐） | 显式指定文件名，影响 MIME 类型推断；若未提供且服务端无法识别扩展名，将拒绝上传 |
| `purpose` | string | 否 | 固定值 `"batch"` 或 `"vision"`；`"vision"` 用于图像理解类模型（如 Qwen-VL），`"batch"` 用于异步批量处理；默认为 `"vision"` |
| `file_id` | string | — | 上传成功后返回的唯一标识符，后续请求中通过 `{"file_id": "xxx"}` 方式引用 |

> **注意**：原始文档 [文件管理](../../raw/model-api-reference/file-management-api.md) 中曾提及支持 `"audio"` purpose，但该值已于 v2.3.0 版本废弃，实际行为等同于 `"vision"`；请统一使用 `"vision"` 或留空。

## 使用方式

1. **上传文件**（POST `/v1/files`）  
   推荐使用 `multipart/form-data`：
   ```bash
   curl -X POST https://dashscope.aliyuncs.com/api/v1/files \
     -H "Authorization: Bearer $API_KEY" \
     -F "file=@/path/to/image.jpg" \
     -F "purpose=vision"
   ```
   成功响应含 `file_id`、`filename`、`size` 和 `status: "uploaded"`。

2. **引用文件**  
   在模型请求的 `messages` 中以 `{"type": "image_url", "image_url": {"url": "file-{file_id}"}}`（图像）或 `{"type": "audio_url", "audio_url": {"url": "file-{file_id}"}}`（音频）格式嵌入。

3. **查询/删除**（GET `/v1/files/{file_id}` / DELETE `/v1/files/{file_id}`）  
   仅支持对本人上传的文件操作；删除后 `file_id` 不可复用。

## 限制和注意事项

- 单文件大小上限：**100 MB**（PDF/DOCX 类文档建议 ≤50 MB 以保障解析稳定性）  
- 每日上传配额：免费版 100 次/天，企业版按合同约定（参见 [文件管理](../../raw/model-api-reference/file-management-api.md) 的“配额说明”章节）  
- 文件保留期：成功上传后默认保留 **30 天**，无调用记录的文件可能被提前清理  
- 安全限制：不支持 `.exe`、`.sh`、`.py` 等可执行文件类型，上传将直接失败  

> **注意**：`file_id` 为临时凭证，**不可跨项目、跨账号共享**；同一 `file_id` 在不同 `api_key` 下调用会返回 `404 Not Found`。

## 来源文档

- [文件管理](../../raw/model-api-reference/file-management-api.md)


