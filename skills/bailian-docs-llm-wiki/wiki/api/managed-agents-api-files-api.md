# managed agents api files api

Files API 是百炼 Managed Agents 的文件资源管理接口，提供上传、查询、列出、下载和删除五个操作。文件作为独立资源存在：上传一次后可被多个会话挂载至沙箱供工具读写，也可作为消息内容（图像、音频、附件）传给智能体。所有接口需先完成 Endpoint 与鉴权配置（Bearer Token 方式携带 `DASHSCOPE_API_KEY`）。

## 核心概念

### 文件生命周期与安全审核

上传后文件进入安全审核流程，`status` 取值如下：

| 状态 | 含义 |
| --- | --- |
| `checking` | 审核中（新上传文件的初始状态） |
| `available` | 审核通过，可挂载到会话或作为消息内容引用 |
| `rejected` | 内容未通过审核 |
| `type_rejected` | 文件类型不支持 |

**仅 `available` 状态的文件可被使用**。建议上传后轮询 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md)（`GET /files/{file_id}`）确认状态转为 `available` 后再挂载。

### 作用域（scope）

- 普通上传的文件无 `scope` 字段，默认工作空间共享。
- 文件挂载到会话沙箱时，服务端会做内部拷贝并生成**新的 `file_id`**，副本元数据带 `scope: {"type": "session", "id": "sesn_..."}`，仅对应会话可见。
- 删除原始文件不影响已挂载的会话内拷贝，但新会话无法再挂载该 `file_id`。

## 接口一览

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| 上传 | `POST /files` | `multipart/form-data` 直传，初始状态 `checking` |
| 查询 | `GET /files/{file_id}` | 返回元数据与审核状态，不含内容 |
| 列出 | `GET /files` | 分页列出，按 `created_at` 倒序，支持按会话过滤 |
| 下载 | `GET /files/{file_id}/content` | 返回原始二进制流（受 `downloadable` 限制，见下文） |
| 删除 | `DELETE /files/{file_id}` | 硬删除，不可恢复 |

## 关键参数与响应字段

### File 对象字段

各接口响应的 File 对象包含以下字段（详见 [File](../../raw/application-api-reference/managed-agents-api/files-api.md)）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 文件 ID，格式 `file_<24位字母数字>` |
| `type` | string | 固定为 `file` |
| `filename` | string | 文件名（上传时从表单部分解析） |
| `mime_type` | string | 服务端检测的 MIME 类型 |
| `size_bytes` | int | 文件大小（字节） |
| `downloadable` | bool | 是否支持下载；当前直传与会话拷贝均为 `false` |
| `status` | string | 安全审核状态 |
| `scope` | object | 仅会话沙箱内部拷贝返回 |
| `created_at` | string | 上传时间，ISO 8601 |

### 列出接口的查询参数

[列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) 支持：

- `limit`（int，默认 20，最大 100）：每页数量
- `page`（string）：游标分页，首次不传，后续传上一次响应的 `next_page`
- `scope_id`（string）：传入会话 ID，仅返回该会话沙箱内的文件

响应包含 `data`（File 数组）与 `next_page`（无更多数据时为 `null` 或不返回）。

## 使用方式

### 上传文件

```bash
curl -X POST "$AGENTSTUDIO_URL/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./sales_2025.csv"
```

Python SDK：

```python
import os
import dashscope

client = dashscope.Client(api_key=os.getenv('DASHSCOPE_API_KEY'))
result = client.files.upload(file_path='sales_2025.csv', purpose='fine-tune')
print(result.file_id, result.name)
```

Java：

```java
AgentStudioFile file = client.files().upload(Paths.get("sales_2025.csv"), "text/csv");
```

### 查询与列出

```bash
# 查询单个文件（确认审核状态）
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 分页列出
curl "$AGENTSTUDIO_URL/files?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 删除文件

```bash
curl -X DELETE "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除为硬删除（元数据与原始内容一并清除），不可恢复。响应仅含请求唯一标识。

> **注意**：单文件上传大小上限在不同文档中不一致——[File](../../raw/application-api-reference/managed-agents-api/files-api.md) 总览写的是 **10 MB**，而 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 详情页写的是 **50 MB**。以实际接口行为为准，建议按更严格的限制设计上传逻辑或向平台确认。

## 限制和注意事项

- **容量配额**：单个工作空间文件总容量上限 **100 GB**。
- **保留期**：文件保存时效 **30 天**，超期不保证可用，可能被自动清理。需要长期保留请定期重新上传。
- **下载限制**：[下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) 仅对 `downloadable: true` 的文件生效。**当前接口直传与会话沙箱拷贝的文件 `downloadable` 均为 `false`**，调用下载会返回 `400 invalid_request_error`（File is not downloadable）。即现阶段该端点实际上不可用于这两类文件。
- **下载响应格式**：成功时直接返回原始二进制流（非 JSON、非预签名 URL），带 `Content-Type` 与 `Content-Length` 头。
- **常见错误码**（下载接口）：`400 invalid_request_error`（不可下载）、`401 InvalidApiKey`（密钥无效）、`404 not_found_error`（文件不存在）。
- **ID 格式**：REST 接口的文件 ID 格式为 `file_<24位字母数字>`（下划线），部分 SDK 示例中出现 `file-xxx`（连字符）写法，实际调用请以接口返回的 `id` 为准。
- **SDK 差异**：Python SDK 中 `requestId` 对应属性为 `request_id`；列出接口 Python SDK 使用 `page_no`/`page_size` 参数，与 REST 的游标分页（`page`/`next_page`）语义不同，跨语言迁移时需注意。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


