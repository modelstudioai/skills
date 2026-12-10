# managed agents api files api

Files API 是 Managed Agents 下的独立文件资源接口，提供上传、查询、列出、删除与下载五类操作。文件上传一次后可被多个会话挂载到沙箱供工具读写，也可作为消息内容（图像、音频、附件）传给智能体。所有文件上传后需经过安全审核，只有 `status` 为 `available` 的文件才能被挂载或引用。

## 接口总览

参见 [File](../../raw/application-api-reference/managed-agents-api/files-api.md)。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传 | `POST /files` | `multipart/form-data`，单文件最大 50 MB |
| 查询 | `GET /files/{file_id}` | 返回元数据，不含内容 |
| 列出 | `GET /files` | 分页，按 `created_at` 倒序 |
| 删除 | `DELETE /files/{file_id}` | 硬删除，不可恢复 |
| 下载 | `GET /files/{file_id}/content` | 返回原始二进制流，当前实际不可用 |

所有接口需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。

## File 对象与关键参数

### File 对象字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 文件 ID，格式 `file_<24位字母数字>` |
| `type` | string | 固定为 `file` |
| `filename` | string | 文件名，上传时从表单部分解析 |
| `mime_type` | string | 服务端检测的 MIME 类型 |
| `size_bytes` | int | 文件大小（字节） |
| `downloadable` | bool | 是否可下载；接口直传与会话沙箱拷贝均为 `false` |
| `status` | string | 安全审核状态，见下表 |
| `scope` | object | 仅会话沙箱内部拷贝返回：`{"type":"session","id":"sesn_..."}` |
| `created_at` | string | 上传时间，ISO 8601 |
| `requestId` | string | 请求唯一标识 |

### 审核状态 status

| 取值 | 含义 |
| --- | --- |
| `checking` | 审核中，新上传文件的默认状态 |
| `available` | 审核通过，可挂载到会话或作为消息内容 |
| `rejected` | 内容未通过审核 |
| `type_rejected` | 文件类型不支持 |

### 列出接口查询参数

- `limit`：int，默认 20，最大 100。
- `page`：string，首次不传，后续传上一次响应的 `next_page`（游标分页）。
- `scope_id`：string，传入会话 ID，仅返回该会话沙箱内的文件。

响应结构为 `{"data": [File...], "next_page": "...", "requestId": "..."}`；无更多数据时 `next_page` 不返回或为 `null`。

## 使用方式

### 上传并轮询审核状态

上传后文件默认处于 `checking`，需通过查询接口确认转为 `available` 再挂载。详见 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 与 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md)。

```bash
# 上传
curl -X POST "$AGENTSTUDIO_URL/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./sales_2025.csv"

# 查询审核状态
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 分页列出与按会话过滤

```bash
curl "$AGENTSTUDIO_URL/files?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
# 下一页：追加 &page=<上一次响应的 next_page>
# 仅某会话沙箱：追加 &scope_id=sesn_xxx
```

### 删除

```bash
curl -X DELETE "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除为硬删除，元数据与原始内容均不可恢复；已挂载到会话沙箱的内部拷贝不受影响，但新会话无法再挂载该 `file_id`。参见 [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md)。

## 作用域与沙箱拷贝

普通上传的文件无 `scope` 字段，默认在工作空间内共享。当文件被挂载到会话沙箱时，服务端会做**内部拷贝并生成新的 `file_id`**，该副本元数据带 `scope: {"type":"session","id":"sesn_..."}`，仅对应会话可见。因此：

- 删除原始文件不会清理已存在的沙箱副本。
- 列举沙箱内文件需使用 `scope_id`，其返回的 ID 与原始上传 ID 不同。

## 限制与注意事项

- 单文件上传上限 **50 MB**；单工作空间文件总容量上限 **100 GB**。
- 文件保存时效 **30 天**，超期不保证可用且可能被自动清理；需长期保留请定期重新上传。
- 仅 `available` 状态可挂载/引用；`rejected`、`type_rejected` 的文件需修改内容或更换类型后重传。
- 下载接口 `GET /files/{file_id}/content` 成功时返回原始二进制流（带 `Content-Type`、`Content-Length`，不返回 JSON 或预签名 URL），但仅 `downloadable=true` 的文件可下载。

> **注意**：当前接口直传与会话沙箱拷贝的文件 `downloadable` 均为 `false`，调用下载接口会返回 `400 invalid_request_error`（`File '...' is not downloadable`）。[下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) 描述的接口目前实际不可用，请勿在业务链路中依赖它；其他错误码为 `401 InvalidApiKey`、`404 not_found_error`。

> **注意**：多篇文档中的 Python SDK 示例与 REST 定义不一致，疑为沿用通用 DashScope Files API 的旧示例：`client.files.upload(file_path=..., purpose='fine-tune')` 中的 `purpose` 参数在 REST 接口中不存在；`client.files.list(page_no=1, page_size=10)` 使用页码分页，而 REST 为 `page` 游标分页；示例中的 `'file-xxx'` 连字符 ID 也不符合 `file_<24位字母数字>` 格式。以 REST 定义为准。

> **注意**：删除接口响应字段为 `request_id`（下划线），而上传/查询/列出接口为 `requestId`（驼峰）；Python SDK 中统一对应 `request_id` 属性。解析响应时需区分。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


