# api [overview](overview.md)

ParseX API 是百炼平台提供的文档与音视频智能解析及结构化信息抽取服务，采用异步任务模型。开发者通过提交任务获取 `biz_id`，再轮询查询结果，支持在线实时处理与离线批量处理两种模式。所有请求均需通过 API Key 鉴权，并遵循统一的错误响应规范。

## 支持的模型/功能

ParseX 提供两大核心能力：

- **文档解析（Document Parsing）**：将 PDF、Word、图片（≤20 MB）、音视频（MP4 等）等输入解析为结构化布局（`layouts`）、Markdown 输出、ASR 文本、帧图像、剧情摘要（`synopsis_summary`）、分段内容（`segments`）等。支持页码范围裁剪、页眉页脚控制、坐标返回、人声分离（diarization）及抽帧配置。详见 [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md)。
  
- **字段抽取（Field Extraction）**：基于用户定义的 JSON Schema，从已解析文档或原始文件中抽取结构化字段（如合同号、金额），支持引用溯源（`citations`）、推断开关（`allow_inference`）和置信度状态（`found`/`miss`/`inferred`）。**不支持直接对音视频进行抽取**，仅可复用其解析结果（且需在 7 天保留期内）。详见 [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)。

> **注意**：  
> 文档 6 明确指出“抽取接口不支持音视频输入”，而文档 4 的音视频解析示例中未限制后续抽取复用——二者逻辑一致，但需注意复用前提（解析结果有效且类型兼容）。实际调用时，若尝试对音视频 `file_url` 直接提交抽取任务，将返回 `UnsupportedFileType` 错误（见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)）。

## 关键参数

| 参数 | 位置 | 说明 | 必填 |
|------|------|------|------|
| `file_url` / `batch_job_url` / `parsed_file_biz_id` | 请求体 | 三选一：在线单文件 URL、离线任务清单 URL 或已解析任务 ID | 否（三选一） |
| `biz_id` | `/parse/result` 或 `/extract/result` 请求体 | 由 `/parse/submit` 或 `/extract/submit` 返回的任务 ID | 是 |
| `processing` | 请求体 | 内联处理配置对象，优先级高于 `config_id`；含 `doc_processing_config`（文档）、`media_processing_config`（音视频）或 `extract_processing_config`（抽取） | 否（但若使用则需完整） |
| `processing.extract_processing_config.extract_schema` | 请求体 | 字段抽取必需的 JSON Schema 定义，类型为 `object` | 是（当使用内联 `processing` 时） |
| `output.output_file_format` | 请求体 | 解析输出格式，当前仅支持 `["markdown"]` | 否 |

## 使用方式

1. **认证**：设置环境变量 `DASHSCOPE_API_KEY`，并在每个请求 Header 中携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。获取方式详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。  
2. **提交任务**：
   - 解析任务：调用 `POST /api/v2/apps/parse-x/parse/submit`，传入 `file_url` 或 `batch_job_url`，获得 `biz_id` 或 `biz_id_list`。  
   - 抽取任务：调用 `POST /api/v2/apps/parse-x/extract/submit`，传入 `file_url`、`parsed_file_biz_id` 或 `batch_job_url`，获得 `biz_id` 或 `biz_id_list`。  
3. **轮询结果**：
   - 解析结果：调用 `POST /api/v2/apps/parse-x/parse/result`，传入 `biz_id`，检查 `data.status`（`success`/`failed`/`processing`）。  
   - 抽取结果：调用 `POST /api/v2/apps/parse-x/extract/result`，传入 `biz_id`，检查 `data.status` 并读取 `extract_result_json` 或 `fields`。  
4. **CLI 辅助**：支持百炼 CLI 快速验证，如 `bl parsex parse submit` 和 `bl parsex extract result`（见 [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) 和 [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)）。

## 限制和注意事项

- **文件限制**：单文件 ≤1 GB（PDF/Word）或 ≤20 MB（图片）；音视频无明确大小上限但受处理超时约束；单次离线任务 ≤200 个子任务；文档页数 ≤15,000 页。
- **保留期**：
  - 解析结果默认保留 **30 天**（过期返回 `ParseResultExpired` 错误）；
  - 抽取任务复用解析结果时，该结果须在 **7 天内**（过期返回 `ParseResultNotReusable`）。
- **错误处理**：
  - `ResultNotReady`（HTTP 409）：任务未完成，需继续轮询同一 `biz_id`；
  - `FileDownloadTimeout`（HTTP 400）：可重试；`FileDownloadFailed`（HTTP 400）：不可重试，需修复 URL 权限；
  - `ServiceQuotaExhausted`（HTTP 503）：配额耗尽，需升配或等待周期重置。
- **安全要求**：API Key 必须通过环境变量注入，禁止硬编码或提交至代码仓库；建议按应用拆分 Key 并定期轮转（见 [认证](../../raw/application-api-reference/api-overview/authentication.md)）。

## 来源文档

- [认证](../../raw/application-api-reference/api-overview/authentication.md)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md)


