# managed agents api files api

Files API 是 Managed Agents API 中的独立文件资源接口，提供文件的上传、查询、列出、删除与下载能力。上传后的文件可被多个会话挂载到沙箱供工具读写，也可作为消息内容（图像、音频、附件）传给智能体。所有文件在上传后需经过安全审核，只有 `available` 状态才可使用。

## 资源模型

根据 [File](../../raw/application-api-reference/managed-agents-api/files-api.md)，文件是工作空间级别的独立资源，生命周期与会话解耦：

- **一次上传、多处复用**：同一 `file_id` 可被多个会话挂载。
- **两种用途**：挂载到会话沙箱（工具读写）、作为消息内容引用。
- **两类可见性**：普通上传文件默认工作空间共享；挂载到沙箱时服务端会做内部拷贝并生成**新的 `file_id`**，副本带 `scope: {"type": "session", "id": "sesn_..."}`，仅对应会话可见。

前提：已完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`），详见 API 总览与认证。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 上传 | `POST /files` | `multipart/form-data`，单文件 ≤ 50 MB |
| 查询 | `GET /files/{file_id}` | 返回元数据，不含内容 |
| 列出 | `GET /files` | 分页，按 `created_at` 倒序 |
| 删除 | `DELETE /files/{file_id}` | 硬删除，不可恢复 |
| 下载 | `GET /files/{file_id}/content` | 返回原始二进制流，当前实际不可用（见下文） |

## File 对象字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 文件 ID，格式 `file_<24位字母数字>` |
| `type` | string | 固定为 `file` |
| `filename` | string | 上传时从表单部分解析得到 |
| `mime_type` | string | 服务端检测的 MIME 类型（非客户端指定） |
| `size_bytes` | int | 文件大小（字节） |
| `downloadable` | bool | 是否可下载；接口直传与沙箱拷贝当前均为 `false` |
| `status` | string | 安全审核状态，见下节 |
| `scope` | object | 仅会话沙箱内部拷贝返回：`{"type":"session","id":"sesn_..."}` |
| `created_at` | string | 上传时间，ISO 8601 |
| `requestId` | string | 请求唯一标识；Python SDK 中属性名为 `request_id` |

## 安全审核状态

`status` 取值及含义（详见 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md)）：

- `checking`：审核中，**新上传文件的默认状态**。
- `available`：审核通过，可挂载到会话或作为消息内容引用。
- `rejected`：内容未通过审核。
- `type_rejected`：文件类型不支持。

典型流程：上传 → 轮询 `GET /files/{file_id}` 直到 `status == "available"` → 挂载会话或作为消息内容。非 `available` 的文件无法挂载或引用。

## 关键参数

**上传**（[上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md)）

- 编码：`multipart/form-data`，表单字段 `file`。
- `filename` 自动从表单部分获取，`mime_type` 由服务端检测，无需显式传入。

**列出**（[列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md)）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标；首次不传，后续传上一次响应的 `next_page` |
| `scope_id` | string | — | 传入会话 ID，仅返回该会话沙箱内的文件 |

响应结构：`data`（File 对象数组）+ `next_page`（string / null，无更多数据时不返回或为 `null`）+ `requestId`。

**路径参数**：查询、删除、下载均需 `file_id`（string，必填，格式 `file_<24位字母数字>`）。

## 使用方式

上传并确认审核状态：

```bash
# 上传
curl -X POST "$AGENTSTUDIO_URL/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -F "file=@./sales_2025.csv"

# 轮询审核状态
curl "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

分页列出与按会话过滤：

```bash
curl "$AGENTSTUDIO_URL/files?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 仅列出某会话沙箱内的文件
curl "$AGENTSTUDIO_URL/files?scope_id=sesn_xxx&limit=100" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除：

```bash
curl -X DELETE "$AGENTSTUDIO_URL/files/file_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

Java SDK：

```java
AgentStudioFile file = client.files().upload(Paths.get("sales_2025.csv"), "text/csv");
AgentStudioFile f = client.files().retrieve("file_xxx");

CursorPage<AgentStudioFile> page = client.files().list(
    FileListParam.builder().limit(20).build());
for (AgentStudioFile item : page.getData()) {
    System.out.println(item.getId() + " " + item.getFilename());
}

client.files().delete("file_xxx");
```

## 配额与限制

- 单个工作空间文件总容量上限 **100 GB**。
- 文件保存时效 **30 天**，超期不保证可用，可能被自动清理；需长期保留请定期重新上传。
- 接口直传单文件最大 **50 MB**。
- 列表 `limit` 最大 **100**。
- 删除为硬删除（元数据 + 原始内容），不可恢复；已挂载到会话沙箱的内部拷贝不受影响，但新会话无法再挂载该 `file_id`。

## 注意事项与文档不一致

> **注意**：下载接口当前实际不可用。[下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) 说明仅 `downloadable == true` 的文件可下载，而接口直传与会话沙箱拷贝的 `downloadable` 均为 `false`，因此调用 `GET /files/{file_id}/content` 会返回 `400 invalid_request_error`（`File '...' is not downloadable`）。不要在设计中依赖该接口回读文件内容；沙箱内文件请通过工具读取。其他错误码：`401 InvalidApiKey`、`404 not_found_error`。

> **注意**：上传文档中的 Python SDK 示例使用了 `purpose='fine-tune'` / `purpose='inference'` 参数，并读取 `result.file_id` / `result.name`，这与 REST 接口定义不一致——`POST /files` 仅接受 `multipart/form-data` 的 `file` 字段，响应字段为 `id` / `filename`，无 `purpose`。该示例疑似沿用旧版 DashScope 文件接口，请以 REST 定义为准。

> **注意**：列出文档中的 Python SDK 示例使用 `page_no` / `page_size`（页码分页），而 REST 接口使用 `page` 游标 + `next_page`（游标分页）。两者分页模型不同，跨语言迁移时不要按页码推算偏移量，应始终透传 `next_page`。

> **注意**：删除接口的响应字段为 `request_id`（下划线），而上传/查询/列出为 `requestId`（驼峰）；Python 示例中的 `result.deleted` 也未在响应字段表中定义。编写解析逻辑时建议对两种命名做兼容，不要依赖 `deleted` 标志判断成功，以 HTTP 状态码为准。

> **注意**：Python 示例中的 `'file-xxx'` 为占位写法，真实 ID 格式为 `file_<24位字母数字>`（下划线，如 `file_kyu8k8lut4d4x47ii7qf92yk`），校验或正则匹配时勿使用连字符形式。

## 实践建议

- 上传后不要立即挂载，先轮询 `status`；对 `rejected` / `type_rejected` 做失败分支处理。
- 需要区分会话产物与工作空间共享文件时，用 `scope_id` 过滤列表，或检查 File 对象的 `scope` 字段。
- 挂载后若需操作沙箱内文件，使用服务端拷贝生成的新 `file_id`，而非原始上传 ID。
- 长期留存的数据不要依赖 Files API 的 30 天时效，应在外部存储保留源文件并按需重传。

## 来源文档

- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)


