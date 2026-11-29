# api [overview](overview.md)

ParseX API 提供文档与音视频的结构化解析及字段抽取能力，采用异步调用模式：先提交任务获取 `biz_id`，再轮询查询结果。所有接口均需通过 API Key 鉴权，支持在线实时处理与离线批量处理两种业务模式。

## 支持的模型/功能

- **文档解析**：支持 PDF、Word、Excel、PPT、图片（PNG/JPEG）等格式，输出布局结构（`layouts`）、Markdown、表格、段落等；支持页码范围、页眉页脚、坐标定位、图片描述等配置 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。
- **音视频解析**：支持 MP4、MOV、AVI 等常见格式，输出分段（`segments`）、剧情摘要（`synopsis_summary`）、剧情分段（`synopsis_segments`）、人声分离（`diarization`）、关键帧提取（`frame_extraction`）等 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。
- **字段抽取**：基于用户提供的 JSON Schema 从已解析内容或原始文件中抽取结构化字段，支持引用定位（`citations`）、推断控制（`allow_inference`）和置信度说明（`reason`），但**不支持直接输入音视频** [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)。
- **复用能力**：抽取任务可复用此前解析任务生成的 `parsed_file_biz_id`，但该解析结果须在 7 天保留期内且类型匹配；超过保留期将返回 `ParseResultNotReusable` 错误 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

> **注意**：文档 6 明确指出“抽取接口不支持音视频输入”，而文档 4 中音视频解析示例仅适用于 `/parse/submit`，二者功能边界清晰。但文档 6 的警告与文档 1 中 `UnsupportedFileType` 错误码（HTTP 400）一致，无矛盾。

## 关键参数

| 参数 | 位置 | 说明 | 必填性 |
|------|------|------|--------|
| `file_url` / `batch_job_url` / `parsed_file_biz_id` | 请求体 | 文件来源三选一：在线单文件 URL、离线任务清单 URL 或已解析任务 ID | 三选一 |
| `biz_id` | 查询请求体 | 由 `/submit` 接口返回，用于轮询 `/result` | 是（查询时） |
| `processing.*` | 请求体 | 内联处理配置，优先级高于 `config_id`；如 `doc_processing_config.page_index`、`media_processing_config.enable_diarization`、`extract_processing_config.extract_schema` | 否（但使用内联时 `extract_schema` 必填） |
| `output.output_file_format` | 请求体 | 仅解析任务支持，当前仅 `["markdown"]` 有效 | 否 |
| `step_start` / `step_size` | 查询请求体 | 用于分片拉取 `layouts`（文档）或 `segments`（音视频） | 否（默认全量） |

> **注意**：文档 4 和文档 6 均强调 `file_url` 与 `batch_job_url` 二选一（或三选一），且当多个来源参数非空时存在明确的优先级规则（如 `file_url` 非空则忽略 `batch_job_url`）。该逻辑统一，无冲突。

## 使用方式

1. **认证**：设置环境变量 `DASHSCOPE_API_KEY`，并在每个请求的 `Authorization: Bearer $DASHSCOPE_API_KEY` Header 中携带 [认证](../../raw/application-api-reference/api-overview/authentication.md)。
2. **提交任务**：
   - 解析任务：`POST /api/v2/apps/parse-x/parse/submit` → 获取 `data.biz_id`（在线）或 `data.biz_id_list`（离线）。
   - 抽取任务：`POST /api/v2/apps/parse-x/extract/submit` → 获取 `data.biz_id` 或 `data.biz_id_list`。
3. **轮询结果**：
   - 解析结果：`POST /api/v2/apps/parse-x/parse/result`，检查 `data.status`（`init` → `processing` → `success`/`failed`）。
   - 抽取结果：`POST /api/v2/apps/parse-x/extract/result`，同上。
4. **错误处理**：当 `status` 为 `failed` 时，结合响应中的 `code` 字段，查阅 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 定位原因（如 `ResultNotReady` 需重试，`FileSizeExceeded` 需压缩文件）。

## 限制和注意事项

- **文件限制**：单文件最大 1 GB（文档）或 20 MB（图片）；PDF/Word 最多 15,000 页；离线批量最多 200 个子任务 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。
- **保留期**：
  - 解析结果保留 **30 天**（`ParseResultExpired` 错误码对应此期限）；
  - 抽取任务复用的解析结果仅保留 **7 天**（`ParseResultNotReusable` 错误码对应此期限）[ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。
- **重试策略**：
  - `ResultNotReady`（HTTP 409）：必须重试，使用原 `biz_id` 轮询；
  - `FileDownloadTimeout`（HTTP 400）：建议重试；
  - `FileDownloadFailed`（HTTP 400）：不可重试，需修复 URL 或访问权限 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。
- **OSS 输出**：若需将结果写入客户 OSS，须在 `output.oss_config` 或查询请求的 `oss_config` 中提供完整凭证（`bucket`、`endpoint`、`access_key_id`、`access_key_secret`、`security_token`），且权限需覆盖读写。

## 来源文档

- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)
- [认证](../../raw/application-api-reference/api-overview/authentication.md)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)


