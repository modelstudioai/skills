# managed agents api files api

Files API 是百炼 Managed Agents 的文件资源管理接口，提供上传、查询、列出、下载和删除五项操作。文件作为独立资源存在，上传一次后可被多个会话挂载至沙箱供工具读写，也可作为消息内容（图像、音频、附件）传给智能体。所有接口均需完成 Endpoint 与鉴权配置后方可调用。

## 核心概念

### 文件生命周期与安全审核

文件上传后进入安全审核流程，`status` 字段取值如下：

| 状态 | 含义 |
|------|------|
| `checking` | 审核中（新上传文件的默认状态） |
| `available` | 审核通过，可挂载到会话或作为消息内容引用 |
| `rejected` | 内容未通过审核 |
| `type_rejected` | 文件类型不支持 |

**仅 `available` 状态的文件可被挂载到会话或作为消息内容引用。** 建议在上传后轮询 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) 接口确认状态已转为 `available`。

### 作用域（scope）

普通上传返回的文件无 `scope` 字段，默认在工作空间内共享。当文件被挂载到会话沙箱时，服务端会做内部拷贝并生成新的 `file_id`，副本元数据带 `scope: {"type": "session", "id": "sesn_..."}`，仅对应会话可见。删除原始文件不影响已挂载的内部拷贝。

## 配额与限制

- **单文件直传上限**：见下方注意事项
- **工作空间总容量上限**：100 GB
- **保留期**：30 天，超期可能被自动清理；需长期保留请定期重新上传

> **注意**：[File](../../raw/application-api-reference/managed-agents-api/files-api.md) 概述页标注单文件直传上限为 **10 MB**，而 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 详情页标注为 **50 MB**。两处数值不一致，请以实际接口行为为准，建议以详情页的 50 MB 为参考并在集成时做好错误处理。

## 接口一览

| 操作 | HTTP 方法 | 端点 | 说明 |
|------|-----------|------|------|
| 上传 | `POST` | `/files` | `multipart/form-data` 编码，初始状态 `checking` |
| 查询 | `GET` | `/files/{file_id}` | 返回元数据与审核状态，不含文件内容 |
| 列出 | `GET` | `/files` | 分页列出，按 `created_at` 倒序，支持按会话过滤 |
| 下载 | `GET` | `/files/{file_id}/content` | 返回原始二进制流，仅 `downloadable=true` 可用 |
| 删除 | `DELETE` | `/files/{file_id}` | 硬删除，不可恢复 |

## 关键参数

### File 对象字段

所有返回 File 对象的接口共享以下字段结构：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 文件 ID，格式 `file_<24位字母数字>` |
| `type` | string | 固定为 `file` |
| `filename` | string | 文件名（上传时从表单部分解析） |
| `mime_type` | string | 服务端检测的 MIME 类型 |
| `size_bytes` | int | 文件大小（字节） |
| `downloadable` | bool | 是否支持下载 |
| `status` | string | 安全审核状态 |
| `scope` | object | 仅会话沙箱内部拷贝返回 |
| `created_at` | string | 上传时间，ISO 8601 |
| `requestId` | string | 请求唯一标识 |

### 列出接口的查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标分页，首次不传，后续传上次响应的 `next_page` |
| `scope_id` | string | — | 传入会话 ID，仅返回该会话沙箱内的文件 |

## 使用方式

### 上传文件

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

### 查询文件状态

```bash
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 列出文件（分页）

```bash
curl "$AGENTSTUDIO_URL/files?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应中 `next_page` 非空时，将其作为下次请求的 `page` 参数继续翻页。

### 删除文件

```bash
curl -X DELETE "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除为硬删除，不可恢复。已挂载到会话沙箱的内部拷贝不受影响，但新会话无法再挂载该 `file_id`。详见 [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md)。

## 注意事项

1. **下载接口当前不可用**：根据 [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md)，当前通过接口直传与会话沙箱拷贝的文件 `downloadable` 均为 `false`，调用下载端点会返回 `400 invalid_request_error`。如需获取文件内容，应通过会话沙箱内的工具读取。

2. **审核等待**：上传后文件默认为 `checking` 状态，需轮询查询接口等待变为 `available` 后再挂载使用，否则挂载会失败。

3. **文件过期**：30 天后文件可能被自动清理且不保证可用，业务侧应做好文件不存在时的容错处理。

4. **SDK 字段命名差异**：REST 响应中使用 `requestId`（camelCase），Python SDK 中对应属性为 `request_id`（snake_case），开发时注意区分。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


