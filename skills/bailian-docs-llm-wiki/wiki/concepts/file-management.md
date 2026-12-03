# 文件管理

文件管理是百炼平台中统一处理用户上传文件资源的核心能力，为文档理解、多模态推理（图像/音频/视频/3D）、内容生成等模型调用提供安全、可靠、可追溯的文件生命周期支持。所有需以文件为输入的模型请求，均须先通过文件管理 API 完成上传并获取有效 `file_id`，后续方可被引用。

## 在百炼平台的不同场景中，这个概念如何使用

- **文档理解与解析**：PDF、DOCX、PPTX 等文档类文件上传后自动触发文本提取、表格识别、版面分析等预处理，解析结果可通过 `/v1/files/{file_id}/content` 获取，供 `qwen2-doc` 等模型直接消费。
- **多模态模型推理**：`qwen-vl-plus`（图像）、`qwen-audio`（音频）等模型要求输入为 `file_id` 引用；上传时指定 `purpose=vision` 可启用图像缩放、归一化等预处理优化。
- **生成类任务（图像/视频/3D）**：虽主流生成接口（如 `/image-generation`、`/video-synthesis`）支持直接传 `image_url` 或 `video_url`，但若文件暂存于本地或需复用已解析内容（如 PDF 中提取的图表），仍需先调用文件管理 API 上传并等待 `status == "processed"` 后再引用。
- **异步任务依赖**：视频生成、3D 生成等异步流程中，若输入为本地文件（非公网可访问 URL），必须先上传至百炼文件系统获取 `file_id`，再在 `input` 中以 `{ "file_id": "file-xxx" }` 形式传入；部分后处理任务（如 Tripo 贴图、分割）也接受 `file_id` 作为原始模型来源。
- **安全与隔离**：文件归属严格绑定至上传所用 API Key 对应的业务空间（Workspace），跨空间不可见；删除操作不可逆，且 `file_id` 全局唯一、永不复用，保障资源隔离性。

## 关键参数和配置

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `file` | binary | 是 | `multipart/form-data` 表单字段，原始二进制流（**禁止 base64 编码**） |
| `purpose` | string | 否 | 用途标识，取值仅限 `batch`（默认，通用文档/批量任务）或 `vision`（启用图像预处理）；`audio` 已废弃 |
| `file_id` | string | 路径参数 | 上传响应返回的唯一标识（如 `"file-abc123"`），用于查询、删除及模型引用 |

**状态机关键状态**（需轮询 `GET /v1/files/{file_id}` 检查）：
- `uploaded`：文件接收完成，但内容尚未解析  
- `processed`：解析成功，可安全用于模型调用  
- `error`：解析失败，`error.message` 提供具体原因（如“加密 PDF 不支持”、“图像损坏”）  

**硬性限制**：
- 单文件大小：PDF/DOCX ≤ 100 MB｜图像（JPEG/PNG）≤ 50 MB｜音频（WAV/MP3）≤ 20 MB  
- 账号级配额：默认 10,000 个文件（可提工单申请扩容）  
- `file_id` 有效期：永久有效（除非显式删除）；但解析结果缓存保留期为 30 天  

## 面向开发者，简洁实用

- ✅ **必做**：上传后务必轮询 `status`，**严禁**上传即刻发起模型请求——`file_id` 在 `processed` 前不可用。  
- ✅ **推荐**：对同一文件多次调用，复用 `file_id`，避免重复上传和解析开销。  
- ⚠️ **注意**：`purpose=vision` 仅影响图像预处理逻辑，不影响音频/文档；上传音频文件时仍须设 `purpose=batch`。  
- ⚠️ **避坑**：临时文件 URL（如 `get-temporary-file-url`）与文件管理 API 无关，其有效期仅 48 小时且不触发内容解析，**生产环境请优先使用文件管理 API**。  
- 🛠️ **调试技巧**：用 `curl -F "file=@test.pdf" -F "purpose=vision" https://dashscope.aliyuncs.com/api/v1/files` 快速验证上传流程；响应中 `id` 字段即为可用 `file_id`。

## 关联主题页

- [file management api](../api/file-management-api.md)
- [more about models](../api/more-about-models.md)
- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)


