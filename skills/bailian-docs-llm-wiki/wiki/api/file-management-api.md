# file management api

百炼平台的文件管理 API 提供上传、查询、列举和删除文件的能力，支持多用途文件复用（如微调、内容提取、批量任务等）。该 API 采用 RESTful 设计，基于 `multipart/form-data` 和标准 HTTP 方法实现。> **注意**：当前接口主要用于兼容历史场景，[上传文件 (raw/model-api-reference/file-management-api/upload-file-api.md)](../../raw/model-api-reference/file-management-api/upload-file-api.md) 和 [查询和管理文件 (raw/model-api-reference/file-management-api/get-file-api.md)](../../raw/model-api-reference/file-management-api/get-file-api.md) 均明确推荐优先使用 OpenAI 兼容的 File 接口。

## 支持的模型/功能

- **上传文件**：支持单次多文件上传，指定 `purpose` 后可被下游任务复用  
- **查询文件详情**：通过 `file_id` 获取文件元信息（含下载 URL、MD5、大小、上传时间等）  
- **列举文件**：分页获取当前用户所有有效文件列表，支持按 `page_no`/`page_size` 控制返回量  
- **删除文件**：释放存储配额并移除文件访问能力  

> **注意**：文档中提及“当前文件管理 API 仅在北京 Region 开放”，但 [查询和管理文件 (raw/model-api-reference/file-management-api/get-file-api.md)](../../raw/model-api-reference/file-management-api/get-file-api.md) 未说明该限制是否适用于所有操作；实际调用时若在非北京 Region 遇到 404 或权限错误，请优先切换至北京 Region 或改用 [OpenAI 兼容接口](../concepts/openai-compatibility.md)。

## 关键参数

### 上传接口（`POST /api/v1/files`）
| 字段 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `files` | 文件流 | 是 | 支持多字段同名上传（如多次 `--form 'files=@...'`） |
| `purpose` | 字符串 | 否 | 取值为 `fine-tune`/`file-extract`/`batch`；不传则文件仍可上传，但无法被对应用途任务识别 |
| `descriptions` | 字符串 | 否 | 文件描述文本，非文件流（原文档中误标为“文件流”，应为字符串） |

### 查询/删除接口（`GET/DELETE /api/v1/files/{file_id}`）
| 字段 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `file_id` | 字符串 | 是 | 由上传成功响应返回，全局唯一 |

### 列举接口（`GET /api/v1/files`）
| 字段 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `page_no` | 整数 | 是 | 起始值为 1 |
| `page_size` | 整数 | 是 | 取值范围 1–100，建议 ≤50 以避免超时 |

## 使用方式

- **上传示例**（Bash）：
  ```bash
  curl -X POST "https://dashscope.aliyuncs.com/api/v1/files" \
    -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
    -F 'files=@/path/to/data.jsonl' \
    -F 'purpose=fine-tune' \
    -F 'descriptions="qwen fine-tune dataset"'
  ```

- **查询文件详情**：
  ```bash
  curl -X GET "https://dashscope.aliyuncs.com/api/v1/files/{file_id}" \
    -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
  ```

- **列举文件**（第 1 页，每页 20 条）：
  ```bash
  curl -X GET "https://dashscope.aliyuncs.com/api/v1/files?page_no=1&page_size=20" \
    -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
  ```

- **删除文件**：
  ```bash
  curl -X DELETE "https://dashscope.aliyuncs.com/api/v1/files/{file_id}" \
    -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
  ```

## 限制和注意事项

- **配额限制**：
  - 单文件大小：`file-extract` ≤150MB，`batch` ≤500MB，`fine-tune` ≤300MB（视频/图像微调训练数据需 `.zip` 格式且 ≤1GB）  
  - 总存储空间：100GB（有效文件，即未删除状态）  
  - 总文件数量：10000 个（有效文件）  

- **行为约束**：
  - 上传失败时，响应中 `data.failed_uploads` 包含具体错误码（如 `BadRequest.TooLarge`）和原因  
  - 删除操作不可逆，且不返回文件内容；成功响应仅含 `request_id`  
  - `purpose` 字段影响文件生命周期管理：例如 `fine-tune` 文件在控制台模型调优页可见，而无 `purpose` 的文件仅能通过通用文件接口管理  

- **兼容性提示**：
  > **注意**：两篇原始文档均强调“当前接口主要用于兼容历史场景”，并一致推荐迁移到 [OpenAI 兼容的 File 接口](../toolkits-and-frameworks/openai-file-interface.md)。新项目应优先采用 `/compatible-mode/v1/files` 路径，以获得更稳定的版本演进与跨平台一致性。

## 来源文档

- [上传文件](../../raw/model-api-reference/file-management-api/upload-file-api.md)
- [查询和管理文件](../../raw/model-api-reference/file-management-api/get-file-api.md)


