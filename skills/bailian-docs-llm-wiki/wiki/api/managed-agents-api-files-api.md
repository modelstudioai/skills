# managed agents api files api

Managed Agents API 的 Files API 提供了一套完整的文件生命周期管理接口，支持文件的上传、查询、列表、删除及下载。文件作为独立资源，既可作为消息内容（如图像、音频）传递给智能体，也可挂载至会话沙箱供工具读写，实现跨会话复用与上下文增强。

## 核心功能与使用方式

Files API 遵循 RESTful 设计风格，所有操作均基于 `file_id` 进行定位。开发者需先通过 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 获取文件 ID，随后根据业务需求调用相应接口。

### 1. 上传文件 (Upload)
使用 `multipart/form-data` 编码将本地文件上传至服务端。上传后文件进入安全审核流程，仅当状态变为 `available` 时方可被挂载或引用。

*   **接口**: `POST /files`
*   **关键参数**:
    *   `file`: 二进制文件流。
    *   `purpose`: 可选，指定用途（如 `fine-tune` 用于微调，`inference` 用于推理临时文件）。
*   **响应**: 返回包含 `id`, `status`, `mime_type` 等元数据的 File 对象。

> **注意**：Python SDK 示例中使用了 `client.files.upload(file_path=..., purpose=...)`，而 curl 示例直接传递表单字段。请确保在集成 SDK 时正确映射参数名称，部分旧版文档可能未明确区分 `purpose` 对 Managed Agents 场景的具体影响，建议以实际 API 响应为准。

### 2. 查询与列出文件 (Get & List)
*   **查询单个文件**: `GET /files/{file_id}`
    主要用于轮询检查文件的安全审核状态。详见 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md)。
*   **列出文件**: `GET /files`
    支持分页查询工作空间下的所有文件，或通过 `scope_id` 过滤特定会话沙箱内的文件副本。详见 [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md)。

### 3. 删除文件 (Delete)
执行硬删除操作，移除文件元数据及原始内容。此操作不可恢复。

*   **接口**: `DELETE /files/{file_id}`
*   **行为说明**: 删除源文件后，已挂载到现有会话沙箱的内部拷贝不受影响，但新会话将无法再挂载该 `file_id`。详见 [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md)。

### 4. 下载文件 (Download)
获取文件的原始二进制流。

*   **接口**: `GET /files/{file_id}/content`
*   **限制**: 当前版本中，通过 API 直传的文件以及会话沙箱拷贝的文件，其 `downloadable` 属性均为 `false`。因此，直接调用下载接口通常会返回 `400 Bad Request` 错误。详见 [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md)。

## 关键参数与状态说明

### File 对象结构
所有涉及文件操作的接口响应中均包含标准的 File 对象，主要字段如下：

| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | string | 文件唯一标识，格式为 `file_<24位字母数字>` |
| `filename` | string | 文件名，由上传时的表单部分解析得到 |
| `mime_type` | string | 服务端自动检测的 MIME 类型 |
| `size_bytes` | int | 文件大小（字节） |
| `status` | string | 安全审核状态，见下文详解 |
| `downloadable` | bool | 是否支持下载。**当前默认为 false** |
| `scope` | object | 仅当文件为会话沙箱内部拷贝时存在，标记所属会话 ID |

### 安全审核状态 (`status`)
文件上传后并非立即可用，必须经过异步安全审核。开发者需在代码中处理以下状态流转：

1.  **`checking`**: 初始状态，审核进行中。此时文件不可挂载。
2.  **`available`**: 审核通过。文件可被挂载至会话或作为消息内容发送。
3.  **`rejected`**: 内容违规，审核未通过。
4.  **`type_rejected`**: 文件类型不支持。

## 配额与限制

在使用 Files API 时，请务必遵守以下平台约束，以避免请求失败或数据丢失：

*   **单文件大小上限**: 50 MB。超过此限制的文件无法通过 `/files` 接口直传。
*   **存储容量上限**: 单个工作空间下所有文件总容量不超过 100 GB。
*   **保存时效**: 文件默认保存 **30 天**。超过 30 天的文件不保证可用，系统可能会自动清理。若需长期保留重要文件，建议定期重新上传以刷新有效期。
*   **下载限制**: 目前绝大多数场景下 `downloadable` 为 `false`，请勿依赖下载接口进行数据备份或回传，应自行维护原始文件副本。

## 最佳实践

1.  **异步轮询**: 上传文件后，不要立即尝试挂载。应通过定时调用 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) 接口，直到 `status` 变为 `available` 后再进行后续操作。
2.  **作用域隔离**: 理解“源文件”与“沙箱拷贝”的区别。普通上传的文件在工作空间共享；当文件被挂载到具体会话时，服务端会生成带有 `scope: {"type": "session", ...}` 的内部拷贝。删除源文件不影响已存在的会话拷贝，但会阻止新的挂载请求。
3.  **错误处理**: 针对 `400 invalid_request_error` (File not downloadable) 和 `404 not_found_error` 建立明确的异常捕获机制，特别是在自动化流水线中。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


