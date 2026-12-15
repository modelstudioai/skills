# managed agents api files api

Managed Agents API 的 Files 模块提供了一套完整的文件生命周期管理接口，支持文件的上传、查询、列表、下载及删除操作。文件作为独立资源，既可作为消息内容（如图像、音频）直接传递给智能体，也可挂载至会话沙箱供工具读写。所有文件在上传后需经过安全审核，仅状态为 `available` 的文件方可被正常使用。

## 核心功能与接口

Files API 遵循 RESTful 设计风格，主要包含以下五个核心操作：

1.  **上传 File**：通过 `POST /files` 接口使用 `multipart/form-data` 格式上传单个文件。
2.  **查询 File**：通过 `GET /files/{file_id}` 获取文件的元数据信息，常用于轮询检查审核状态。
3.  **列出 File**：通过 `GET /files` 分页获取工作空间下的文件列表，支持按创建时间倒序排列。
4.  **下载 File**：通过 `GET /files/{file_id}/content` 获取文件的原始二进制流。
5.  **删除 File**：通过 `DELETE /files/{file_id}` 硬删除文件及其元数据。

详细接口定义请参考 [File](../../raw/application-api-reference/managed-agents-api/files-api.md)。

## 关键参数与响应字段

### File 对象结构
所有涉及文件操作的接口返回的核心数据结构均为 File 对象，关键字段如下：

*   `id`: 文件唯一标识，格式为 `file_<24位字母数字>`。
*   `status`: 安全审核状态，取值包括 `available`（可用）、`checking`（审核中）、`rejected`（内容违规）、`type_rejected`（类型不支持）。
*   `downloadable`: 布尔值，表示是否支持下载。**注意**：当前通过 API 直传的文件以及会话沙箱内的拷贝文件，该字段默认为 `false`。
*   `scope`: 仅在文件被挂载到会话沙箱时返回，结构为 `{"type": "session", "id": "sesn_..."}`，表明该副本仅对特定会话可见。普通上传的文件无此字段或为空。

### 上传限制
在调用 [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) 时，需注意以下配额限制：
*   **单文件大小**：最大 50 MB。
*   **存储容量**：单个工作空间下文件总容量上限为 100 GB。
*   **保存时效**：文件默认保存 30 天，超期可能被自动清理。如需长期保留，建议定期重新上传。

## 使用方式示例

开发者可通过 curl、Python SDK 或 Java SDK 进行集成。以下是 Python SDK 的基本用法示例：

```python
import os
import dashscope

client = dashscope.Client(api_key=os.getenv('DASHSCOPE_API_KEY'))

# 1. 上传文件
result = client.files.upload(
    file_path='sales_2025.csv',
    purpose='inference' # 用于推理临时文件
)
file_id = result.file_id

# 2. 查询文件状态（确认是否 available）
file_info = client.files.get(file_id)
if file_info.status == 'available':
    print("文件已就绪，可挂载或引用")

# 3. 列出文件
files_list = client.files.list(page_no=1, page_size=10)
```

更多代码实现细节可参考 [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) 和 [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md)。

## 限制与注意事项

> **注意**：关于文件下载功能的可用性存在明确限制。根据 [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) 文档说明，虽然提供了下载接口，但当前通过 API 直传的文件与会话沙箱内部拷贝的文件，其 `downloadable` 属性均为 `false`。若尝试下载这些文件，服务端将返回 `400 invalid_request_error`。目前该接口主要适用于未来可能支持的特定类型文件或预签名 URL 场景，常规业务开发中请避免依赖此接口进行文件回取。

此外，执行 [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) 操作是**不可恢复**的硬删除。一旦删除，新会话将无法再挂载该 `file_id`，但已挂载到现有会话沙箱中的内部拷贝不受影响，仍可在该会话内继续使用直至会话结束。

## 来源文档

- [File](../../raw/application-api-reference/managed-agents-api/files-api.md) · [官网](https://help.aliyun.com/zh/model-studio/files-api)
- [上传 File](../../raw/application-api-reference/managed-agents-api/files-api/file-upload.md) · [官网](https://help.aliyun.com/zh/model-studio/file-upload)
- [查询 File](../../raw/application-api-reference/managed-agents-api/files-api/file-get.md) · [官网](https://help.aliyun.com/zh/model-studio/file-get)
- [删除 File](../../raw/application-api-reference/managed-agents-api/files-api/file-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/file-delete)
- [下载 File](../../raw/application-api-reference/managed-agents-api/files-api/file-download.md) · [官网](https://help.aliyun.com/zh/model-studio/file-download)
- [列出 File](../../raw/application-api-reference/managed-agents-api/files-api/file-list.md) · [官网](https://help.aliyun.com/zh/model-studio/file-list)


