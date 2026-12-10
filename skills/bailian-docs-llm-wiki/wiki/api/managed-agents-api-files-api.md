# managed agents api files api

Files API 是百炼 Managed Agents 的文件资源管理接口，提供上传、查询、列出、下载和删除五个操作。文件作为独立资源存在，上传一次后可被多个会话挂载至沙箱供工具读写，也可作为消息内容（图像、音频、附件）传给智能体。所有接口需先完成 Endpoint 与鉴权配置。

## 核心概念

根据 [File](../../raw/application-api-reference/managed-agents-api/files-api.md) 的定义，文件是独立于会话的资源实体。其生命周期如下：

1. **上传** → 进入安全审核（`checking`）
2. **审核通过** → 状态变为 `available`，可挂载到会话或作为消息引用
3. **挂载到会话** → 服务端内部拷贝，生成新 `file_id`，副本带 `scope: {"type": "session", "id": "sesn_..."}`
4. **删除原始文件** → 已挂载的沙箱副本不受影响，但新会话无法再挂载该 `file_id`

### 安全审核状态

| status | 含义 |
|---|---|
| `available` | 审核通过，可挂载或引用 |
| `checking` | 审核中（新上传默认状态） |
| `rejected` | 内容未通过审核 |
| `type_rejected` | 文件类型不支持 |

仅 `available` 状态的文件可被使用。建议上传后轮询 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) 接口确认状态。

## 接口一览

| 操作 | 方法 | 路径 | 说明 |
|---|---|---|---|
| 上传 | `POST` | `/files` | multipart/form-data，单文件最大 50 MB |
| 查询 | `GET` | `/files/{file_id}` | 返回元数据，不含内容 |
| 列出 | `GET` | `/files` | 分页，按 created_at 倒序 |
| 下载 | `GET` | `/files/{file_id}/content` | 返回二进制流 |
| 删除 | `DELETE` | `/files/{file_id}` | 硬删除，不可恢复 |

## 关键参数

### File 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | 格式 `file_<24位字母数字>` |
| `type` | string | 固定 `file` |
| `filename` | string | 文件名 |
| `mime_type` | string | 服务端检测的 MIME 类型 |
| `size_bytes` | int | 文件大小（字节） |
| `downloadable` | bool | 是否支持下载 |
| `status` | string | 安全审核状态 |
| `scope` | object | 仅会话沙箱副本返回 |
| `created_at` | string | ISO 8601 时间戳 |

### 列出接口查询参数

| 参数 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标，传上次响应的 `next_page` |
| `scope_id` | string | — | 传入会话 ID，仅返回该会话沙箱内文件 |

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

> **注意**：[上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 文档中 Python SDK 示例使用了 `purpose='fine-tune'` 参数，但该参数属于 DashScope 通用文件接口的微调场景，Managed Agents Files API 的 REST 接口本身不要求此参数。开发者应以实际 SDK 版本为准。

### 查询文件状态

```bash
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 分页列出文件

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

## 限制和注意事项

- **单文件上限**：50 MB（直传接口）。
- **工作空间总容量**：100 GB。
- **保存时效**：30 天，超期文件可能被自动清理。需长期保留请定期重新上传。
- **下载限制**：当前接口直传与会话沙箱拷贝的文件 `downloadable` 均为 `false`，调用下载接口会返回 `400 invalid_request_error`。参见 [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md)。
- **删除不可恢复**：硬删除元数据与原始内容；已挂载到会话的沙箱副本不受影响。
- **作用域隔离**：普通上传文件无 `scope` 字段（工作空间共享）；挂载到会话时服务端做内部拷贝，副本仅对应会话可见。

> **注意**：[列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) 的 Python SDK 示例使用 `page_no` / `page_size` 分页参数，而 REST 接口使用游标式 `page` + `limit`。两者分页机制不同，集成时请以 REST 接口规范为准，SDK 封装可能做了内部转换。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


