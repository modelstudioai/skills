# managed agents api files api

Files API 是 Managed Agents 的文件资源管理接口，提供上传、查询、列出、删除和下载五个操作。文件作为独立资源存在于工作空间中，上传并通过安全审核后可被多个会话挂载至沙箱供工具读写，也可作为消息内容（图像、音频、附件）传给智能体。所有接口基于 RESTful 风格，使用 `DASHSCOPE_API_KEY` 进行 Bearer Token 鉴权。

## 核心概念

根据 [File](../../raw/application-api-reference/managed-agents-api/files-api.md) 的定义，文件是独立于会话的资源实体。一次上传后，同一个 `file_id` 可被多个会话引用。当文件被挂载到会话沙箱时，服务端会做内部拷贝并生成新的 `file_id`，该副本带有 `scope: {"type": "session", "id": "sesn_..."}` 元数据，仅对应会话可见。

### File 对象字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 文件 ID，格式 `file_<24位字母数字>` |
| `type` | string | 固定为 `file` |
| `filename` | string | 文件名（上传时从表单部分解析） |
| `mime_type` | string | 服务端检测的 MIME 类型 |
| `size_bytes` | int | 文件大小（字节） |
| `downloadable` | bool | 是否支持下载 |
| `status` | string | 安全审核状态：`available` / `checking` / `rejected` / `type_rejected` |
| `scope` | object | 仅会话沙箱内部拷贝返回，普通上传不含此字段 |
| `created_at` | string | 上传时间，ISO 8601 |

### 安全审核状态流转

新上传文件默认进入 `checking` 状态，审核通过后变为 `available`。**仅 `available` 状态的文件可被挂载到会话或作为消息内容引用。** `rejected` 表示内容未通过审核，`type_rejected` 表示文件类型不支持。

## 接口一览

| 操作 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 上传 | POST | `/files` | multipart/form-data 编码，单文件最大 50 MB |
| 查询 | GET | `/files/{file_id}` | 返回元数据，不含文件内容 |
| 列出 | GET | `/files` | 分页列出，按 created_at 倒序 |
| 删除 | DELETE | `/files/{file_id}` | 硬删除，不可恢复 |
| 下载 | GET | `/files/{file_id}/content` | 返回原始二进制流 |

## 上传文件

详见 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./sales_2025.csv"
```

Python SDK：

```python
import os, dashscope

client = dashscope.Client(api_key=os.getenv('DASHSCOPE_API_KEY'))
result = client.files.upload(file_path='sales_2025.csv', purpose='fine-tune')
print(result.file_id, result.name)
```

上传成功后返回 File 对象，`status` 初始为 `checking`。需轮询查询接口确认状态变为 `available` 后再使用。

## 查询与列出

**查询单个文件** — `GET /files/{file_id}`，常用于确认审核状态：

```bash
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**分页列出** — `GET /files`，支持以下查询参数：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标，传上一次响应的 `next_page` |
| `scope_id` | string | — | 传入会话 ID，仅返回该会话沙箱内的文件 |

响应包含 `data`（File 对象数组）和 `next_page`（下一页游标，无更多数据时为 `null`）。

> **注意**：REST API 的分页使用游标模式（`page` + `next_page`），而 Python SDK 示例中使用的是 `page_no` + `page_size` 页码模式，两者参数名和语义不同。开发时请以实际使用的 SDK 版本为准。

## 删除文件

详见 [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md)。

```bash
curl -X DELETE "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除为硬删除，元数据与原始内容均不可恢复。已挂载到会话沙箱的内部拷贝不受影响，但新会话无法再挂载该 `file_id`。

## 下载文件

`GET /files/{file_id}/content` 直接返回文件原始二进制流（非 JSON），响应带 `Content-Type` 和 `Content-Length` 头。

> **注意**：当前通过接口直传与会话沙箱拷贝的文件 `downloadable` 均为 `false`，调用下载接口会返回 `400 invalid_request_error`。该接口目前仅对 `downloadable` 为 `true` 的文件生效，实际可用性受限。

错误码：

| HTTP 状态码 | 错误码 | 说明 |
|-------------|--------|------|
| 400 | `invalid_request_error` | 文件不可下载 |
| 401 | `InvalidApiKey` | API Key 无效 |
| 404 | `not_found_error` | 文件不存在 |

## 配额与限制

- **单文件上限**：50 MB（接口直传）
- **工作空间总容量**：100 GB
- **文件保存时效**：30 天，超期文件可能被自动清理，需长期保留请定期重新上传
- **下载限制**：当前直传文件 `downloadable` 为 `false`，无法通过 API 下载

## 典型使用流程

1. **上传** → `POST /files`，获得 `file_id`，状态为 `checking`
2. **轮询审核** → `GET /files/{file_id}`，等待 `status` 变为 `available`
3. **挂载使用** → 将 `file_id` 传入会话创建或消息发送接口
4. **清理** → `DELETE /files/{file_id}` 释放空间

## 来源文档

- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)
- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)


