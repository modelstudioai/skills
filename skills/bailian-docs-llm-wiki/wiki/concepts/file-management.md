# 文件管理

文件管理是百炼平台中用于安全、高效地上传、标识、引用和生命周期控制用户自有文件资源的核心能力，为多模态模型推理提供标准化的输入准备机制。所有需作为上下文参与视觉理解、音频分析等多模态任务的本地文件，必须先通过文件管理流程获得平台内唯一有效的 `file_id`，方可被模型请求正确识别和加载。

## 在百炼平台的不同场景中，这个概念如何使用

- **多模态模型推理（同步调用）**：调用 `qwen-vl-plus`、`qwen2-vl-7b-instruct`、`qwen2-audio` 等模型前，必须先上传图像（PNG/JPEG）、音频（MP3/WAV）、文档（PDF/TXT/DOCX）等文件，获取 `file_id`；随后在 `messages` 中以 `{"type": "image_url", "image_url": {"url": "file-{file_id}"}}` 或类似结构嵌入，实现文件内容注入。
- **向量计算（多模态 Embedding）**：使用 `qwen3-vl-embedding` 等多模态向量模型时，支持直接传入 `file_id`（而非原始二进制），平台自动解析并生成语义向量；无需重复上传，复用已管理文件即可。
- **RAG 应用与知识库构建**：在应用支持层，文件管理是知识库文档导入的基础前置步骤——上传的 PDF/DOCX/TXT 文件经解析后进入向量化与索引流程；注意：知识库导入要求 `MD5` 校验且文件后缀小写（如 `pdf`），否则失败。
- **异步任务（如文生图、音视频处理）**：部分异步任务支持通过 `file_id` 引用已上传的参考图或音频素材，避免重复传输；但需确保 `purpose` 参数与任务类型匹配（当前统一使用 `"vision"`）。

> ⚠️ 不适用场景：纯文本模型（如 `qwen-max`、`qwen-plus`）**不接受** `file_id`；临时文件 URL（非 `file_id`）仅用于调试，有效期仅 48 小时，**严禁用于生产环境**；`file_id` 严格绑定创建时的 API Key 所属账号与项目，不可跨账号、跨项目共享。

## 关键参数和配置

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `file` | binary | 是 | 原始文件流，支持 PNG/JPEG/MP3/WAV/PDF/TXT/DOCX 等（详见格式清单）；不支持 `.exe`、`.sh`、`.py` 等可执行类型。 |
| `filename` | string | 否（推荐） | 显式指定文件名，影响 MIME 类型推断；若未提供且服务端无法识别扩展名，上传将被拒绝。 |
| `purpose` | string | 否 | 当前有效值仅 `"vision"`（默认）；`"batch"` 保留但暂未启用；`"audio"` 已废弃，行为等同 `"vision"`。 |
| `MD5` | string | 否（知识库场景必填） | 文件内容校验值，用于完整性验证；知识库导入时强制要求。 |

- **配额与限制**：
  - 单文件上限：**100 MB**（PDF/DOCX 建议 ≤50 MB 以保障解析稳定性）
  - 保留期：上传成功后默认保留 **30 天**；无调用记录的文件可能被提前清理
  - 配额：免费版 100 次/天；企业版按合同约定
  - 安全约束：`file_id` 为临时凭证，仅对创建者可见；删除后不可复用，且不触发事件通知

## 面向开发者，简洁实用

- ✅ **推荐做法**：始终使用 `multipart/form-data` 方式上传；显式传 `filename`；`purpose` 留空或设为 `"vision"`；上传后立即缓存 `file_id` 并在后续请求中复用。
- ❌ **禁止行为**：将 `file_id` 硬编码到前端、跨账号传递、尝试用于纯文本模型、用作持久化存储替代方案。
- 🔧 **调试提示**：遇到 `400 Bad Request`，检查是否误传 `file_id` 给文本模型；遇到 `404 Not Found`，确认 `file_id` 是否属于当前 API Key 所属账号；上传失败时优先校验 `filename` 扩展名与 `MD5`。
- 📦 **生产建议**：高频/大流量场景应预上传常用文件并池化管理 `file_id`；长期运行应用需自行实现文件存活检测与自动刷新逻辑（如定期查询 `GET /v1/files/{file_id}`）。

## 关联主题页

- [file management api](../api/file-management-api.md)
- [more about models](../api/more-about-models.md)
- [vector and sort](../api/vector-and-sort.md)
- [application support](../guides/application-support.md)


