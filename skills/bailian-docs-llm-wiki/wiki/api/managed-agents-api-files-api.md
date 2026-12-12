# managed agents api files api

Files API 是 Managed Agents 中的独立文件资源接口：文件上传一次后可被多个会话挂载到沙箱供工具读写，也可作为消息内容（图像、音频、附件）传给智能体。接口提供上传、查询、列出、下载、删除五个操作，所有文件在上传后需经过安全审核，只有 `available` 状态才能被引用。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传 | `POST /files` | `multipart/form-data`，单文件最大 50 MB |
| 查询 | `GET /files/{file_id}` | 返回元数据，不含内容 |
| 列出 | `GET /files` | 按 `created_at` 倒序分页 |
| 下载 | `GET /files/{file_id}/content` | 返回原始二进制流 |
| 删除 | `DELETE /files/{file_id}` | 硬删除，不可恢复 |

调用前需完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`）。资源定位与整体设计见 [File](../../raw/application-api-reference/managed-agents-api/files-api.md)。

## File 对象关键字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 文件 ID，格式 `file_<24位字母数字>` |
| `type` | string | 固定为 `file` |
| `filename` | string | 上传时从表单部分解析得到 |
| `mime_type` | string | 服务端检测，不由客户端指定 |
| `size_bytes` | int | 字节数 |
| `downloadable` | bool | 是否可下载；当前直传与沙箱拷贝均为 `false` |
| `status` | string | 安全审核状态，见下文 |
| `scope` | object | 仅会话沙箱内部拷贝返回，`{"type":"session","id":"sesn_..."}` |
| `created_at` | string | ISO 8601 上传时间 |
| `requestId` | string | 请求唯一标识（Python SDK 中为 `request_id`） |

### status 取值

- `checking`：审核中，新上传文件的默认状态。
- `available`：审核通过，可挂载到会话或作为消息内容引用。
- `rejected`：内容未通过审核。
- `type_rejected`：文件类型不支持。

只有 `available` 的文件可被使用，因此上传后应轮询查询接口确认状态，详见 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md)。

## 使用方式

### 1. 上传

```bash
curl -X POST "$AGENTSTUDIO_URL/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./sales_2025.csv"
```

响应中 `status` 通常为 `checking`。`filename` 与 `mime_type` 均由服务端解析/检测，无需显式传参。完整字段与配额说明见 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md)。

### 2. 轮询审核状态

```bash
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

`status` 变为 `available` 后再挂载会话或作为消息内容传入。

### 3. 分页列出

查询参数：

- `limit`：每页数量，默认 20，最大 100。
- `page`：游标，首次不传，后续传上一次响应的 `next_page`；无更多数据时 `next_page` 不返回或为 `null`。
- `scope_id`：传入会话 ID，仅返回该会话沙箱内的文件。

```bash
curl "$AGENTSTUDIO_URL/files?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应结构为 `{"data": [File...], "next_page": "...", "requestId": "..."}`，参数细节见 [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md)。

### 4. 删除

```bash
curl -X DELETE "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

硬删除元数据与原始内容，不可恢复。已挂载到会话沙箱的内部拷贝不受影响，但新会话无法再挂载该 `file_id`。参见 [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md)。

### 5. 下载（当前不可用）

`GET /files/{file_id}/content` 成功时直接返回二进制流（非 JSON、非预签名 URL），带 `Content-Type` 与 `Content-Length`。但仅 `downloadable=true` 的文件可下载。

错误码：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_request_error` | File '...' is not downloadable |
| 401 | `InvalidApiKey` | Invalid API-key provided. |
| 404 | `not_found_error` | File not found. |

> **注意**：按 [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) 的说明，当前接口直传文件与会话沙箱拷贝的 `downloadable` 均为 `false`，因此该接口对这两类文件调用一定返回 400。实际开发中不要依赖下载接口回读文件内容，沙箱内工具产物的取回需走其他通道。

## 作用域与沙箱拷贝

- 普通上传返回的文件无 `scope` 字段，默认在工作空间内共享，可被多个会话挂载。
- 文件挂载到会话沙箱时，服务端会做内部拷贝并生成**新的 `file_id`**，副本元数据带 `scope: {"type":"session","id":"sesn_..."}`，仅对应会话可见。
- 用 `GET /files?scope_id=sesn_...` 可单独列出某会话沙箱内的文件。
- 删除原始文件不会删除已生成的沙箱副本。

## 配额与限制

- 单文件直传上限 **50 MB**。
- 单个工作空间文件总容量上限 **100 GB**。
- 文件保存时效 **30 天**，超期不保证可用且可能被自动清理；需长期保留请定期重新上传。
- 列表 `limit` 最大 100。
- 未通过审核（`rejected` / `type_rejected`）或仍在 `checking` 的文件不可挂载、不可作为消息内容。

## 文档一致性问题

> **注意**：[上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 的 Python SDK 示例使用了 `purpose='fine-tune'` / `'inference'` 参数，这是模型微调/推理文件接口的语义，与本文所述 Managed Agents 文件资源（无 `purpose` 字段、以安全审核 `status` 为核心）不一致，疑为遗留示例。以 HTTP 接口定义为准。

> **注意**：Python SDK 示例中的文件 ID 写作 `file-xxx`（连字符），而接口规范定义为 `file_<24位字母数字>`（下划线）。请以规范格式为准。

> **注意**：列出接口的 HTTP 分页为游标式（`page` + `next_page`），但 Python SDK 示例使用 `page_no` / `page_size` 页码式参数；两者语义不同，跨语言迁移时不要直接照搬。

> **注意**：删除接口的响应字段在文档中为 `request_id`，而上传/查询/列出接口为 `requestId`（Python SDK 属性统一为 `request_id`）。解析响应时建议对两种命名都做兼容。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


