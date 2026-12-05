# managed agents api files api

Files API 是百炼 Managed Agents 中管理文件资源的接口集合。文件作为独立资源上传后，可被多个会话挂载至沙箱供工具读写，也可作为消息内容（图像、音频、附件）传递给智能体。本文汇总文件的上传、查询、列出、下载与删除操作及其配额限制。

## 核心概念

- **独立资源**：文件上传一次后可复用于多个会话，无需重复上传。
- **安全审核**：上传后进入审核流程，`status` 取值为 `checking` / `available` / `rejected` / `type_rejected`。**仅 `available` 状态的文件可挂载到会话或作为消息内容引用**。
- **作用域（scope）**：普通上传的文件默认工作空间共享，无 `scope` 字段；当文件被挂载到会话沙箱时，服务端会做内部拷贝并生成新的 `file_id`，副本元数据带 `scope: {"type": "session", "id": "sesn_..."}`，仅对应会话可见。

详见 [File](../../raw/application-api-reference/managed-agents-api/files-api.md)。

## 配额与限制

| 项目 | 限制 |
| --- | --- |
| 单文件直传上限 | 见下方注意事项 |
| 工作空间总容量 | 100 GB |
| 文件保留期 | 30 天，超期可能被自动清理 |

> **注意**：关于单文件直传上限，[File](../../raw/application-api-reference/managed-agents-api/files-api.md) 中标注为 **10 MB**，而 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 中标注为 **50 MB**，两处存在矛盾。以实际接口返回为准，建议按更严格的限制设计上传逻辑。

需要长期保留的文件请定期重新上传，超过 30 天的文件不保证可用。

## 接口一览

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 上传 | `POST /files` | `multipart/form-data` 直传，初始状态 `checking` |
| 查询 | `GET /files/{file_id}` | 返回元数据与审核状态（不含内容） |
| 下载 | `GET /files/{file_id}/content` | 返回原始二进制流，仅 `downloadable=true` 可下载 |
| 列出 | `GET /files` | 分页列出，支持按会话 ID 过滤 |
| 删除 | `DELETE /files/{file_id}` | 硬删除，不可恢复 |

所有接口需先完成 Endpoint 与鉴权配置，请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

### 上传 File

使用 `multipart/form-data` 编码上传单个文件，`filename` 从表单部分自动解析，`mime_type` 由服务端检测。

```bash
curl -X POST "$AGENTSTUDIO_URL/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./sales_2025.csv"
```

响应为 File 对象，新上传文件默认 `status=checking`。关键字段：

- `id`：文件 ID，格式 `file_<24位字母数字>`
- `filename` / `mime_type` / `size_bytes`：文件名、MIME 类型、字节大小
- `downloadable`：是否支持下载，当前直传与会话沙箱拷贝均为 `false`
- `status`：安全审核状态
- `created_at`：上传时间（ISO 8601）
- `requestId`：请求唯一标识（Python SDK 中对应属性为 `request_id`）

完整字段与示例见 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md)。

### 查询 File

`GET /files/{file_id}` 返回文件元数据（不含内容），常用于确认审核 `status` 是否已转为 `available`。`scope` 字段仅在会话沙箱内部拷贝上返回。

```bash
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 列出 File

`GET /files` 按 `created_at` 倒序分页返回工作空间下的文件。查询参数：

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传上一次响应的 `next_page` |
| `scope_id` | string | — | 传入会话 ID，仅返回该会话沙箱内的文件 |

响应包含 `data`（File 对象数组）与 `next_page`（下一页游标，无更多数据时为 `null` 或不返回）。

> **注意**：REST 接口使用游标分页（`page` + `next_page`），而 [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) 中的 Python SDK 示例使用页码分页（`page_no` / `page_size`），两者分页模型不一致，集成时请以所用调用方式为准。

### 下载 File

`GET /files/{file_id}/content` 直接返回文件原始二进制流（非 JSON、非预签名 URL），响应带 `Content-Type` 与 `Content-Length` 头。

> **注意**：当前接口直传与会话沙箱拷贝的文件 `downloadable` 均为 `false`，调用下载接口会返回 **400 `invalid_request_error`**（File is not downloadable）。即现阶段通过本组接口上传的文件无法下载。

常见错误码：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 文件不可下载 |
| 401 | `InvalidApiKey` | API Key 无效 |
| 404 | `not_found_error` | 文件不存在 |

### 删除 File

`DELETE /files/{file_id}` 硬删除文件元数据与原始内容，**不可恢复**。已挂载到会话沙箱的内部拷贝不受影响，但新会话无法再挂载该 `file_id`。

```bash
curl -X DELETE "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

## 使用建议

1. 上传后轮询查询接口，待 `status` 变为 `available` 再挂载或引用，避免使用 `checking` / `rejected` 状态的文件。
2. 删除操作针对原始文件，会话内已生成的沙箱副本独立存在，删除原文件不会中断进行中的会话。
3. 由于保留期为 30 天且下载受限，请勿将 Files API 作为长期存储或文件分发通道使用。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


