# parse api overview

ParseX 是百炼平台提供的文档解析与结构化信息抽取服务，通过 DashScope 网关以 HTTPS + JSON 的 `POST` 接口对外提供能力。所有接口均为异步任务模型：先提交任务拿到 `biz_id`，再轮询结果接口直到任务终态。本文汇总服务地址、鉴权、四类接口的关键参数、调用流程与配额限制，便于快速接入。

## 服务地址与协议

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

- 统一路径前缀 `/api/v2/apps/parse-x`，`{workspaceId}` 替换为你的业务空间 ID。
- 仅支持 **HTTPS**，不支持 HTTP；请求/响应体均为 **UTF-8 JSON**；所有接口使用 `POST`。
- 成功响应统一为 `{"request_id": "...", "data": {...}}`；失败响应为 `{"code": "...", "message": "...", "request_id": "..."}`。

详见 [API 概览](../../raw/application-api-reference/api-overview.md)。

## 认证

使用百炼 API Key（`sk-` 开头），通过 `Authorization` 头传递：

| Header | 必填 | 值 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer $DASHSCOPE_API_KEY` |
| `Content-Type` | 是 | `application/json` |

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

主账号可直接调用；RAM 子账号需先获得授权。API Key 为账号级凭证，建议用环境变量存储、按应用拆分、定期轮转，不要提交到代码仓库。获取与权限细节见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 功能与接口一览

| 能力 | 提交接口 | 结果接口 | 输入 |
| --- | --- | --- | --- |
| 文档 / 图片和音视频解析 | `/parse/submit` | `/parse/result` | 文档、图片、音视频 |
| 按 JSON Schema 字段抽取 | `/extract/submit` | `/extract/result` | 文档、图片，或已完成的解析结果 |

- 解析：输出布局分片 `layouts`（文档）或 `segments`（音视频），可选导出 Markdown 文件；音视频支持 ASR、人声分离、抽帧与剧情解析。参见 [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md)。
- 抽取：按 Schema 返回结构化 JSON，并给出字段级状态与原文引用坐标。参见 [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)。
- **抽取不支持音视频输入**（`UnsupportedFileType`）。

## 关键参数

### 提交解析任务 `/parse/submit`

| 参数 | 说明 |
| --- | --- |
| `file_url` / `batch_job_url` | 二选一。前者为在线单文件 URL，后者为离线批量清单 URL（JSON 数组，元素含 `file_url`/`file_name`/`file_id`）。`file_url` 非空时 `batch_job_url` 被忽略 |
| `file_name` / `file_name_extension` | 在线文件名或文件类型，二选一 |
| `config_id` | 已保存的配置 ID；与内联 `processing` 同传时 **`processing` 优先** |
| `processing.doc_processing_config` | `page_index`（如 `1-10`）、`head_foot`、`layout_position`（返回坐标）、`image_caption` |
| `processing.media_processing_config` | `enable_diarization`、`enable_synopsis_parse` / `_segments` / `_summary`；`frame_extraction.mode`（`auto`/`frame_rate`）、`frame_rate`（0.2～5）、`output_image_width/height`（32～4096） |
| `output.output_file_format` | 字符串数组，当前可选 `markdown` |
| `output.layout_table_format` | Markdown 中表格格式：`markdown` 或 `html` |
| `output.oss_config` | 托管 OSS：`bucket`、`endpoint`、`access_key_id`、`access_key_secret`、`security_token` |

完整参数与示例见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。

### 提交抽取任务 `/extract/submit`

| 参数 | 说明 |
| --- | --- |
| `file_url` / `parsed_file_biz_id` / `batch_job_url` | 三选一。`parsed_file_biz_id` 用于复用已完成的解析结果；前两者任一非空即走在线业务 |
| `config_id` / `processing` | 二选一，`processing` 优先级更高 |
| `processing.user_prompt` | 自定义 Prompt |
| `processing.extract_processing_config.extract_schema` | JSON 对象形式的抽取 Schema，使用内联配置时必填 |
| `processing.extract_processing_config.citation_required` | 是否返回引用，默认 `true` |
| `processing.extract_processing_config.allow_inference` | 是否允许推断，默认 `false` |
| `output.oss_config` | 同上 |

离线清单的子任务可用 `file_url` 或 `parsed_file_biz_id`（二选一），并可带 `file_id` 自定义标识。详见 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)。

### 查询结果

- `/parse/result`：`biz_id`（必填）、`step_start`（默认 0）、`step_size`（默认 0）、`oss_config`。返回 `data.status`、`data.processing`、`data.successful_parsing_num`、`layouts` / `segments`、各类计数，以及取完分片后才出现的 `data.output_format_result`。
- `/extract/result`：`biz_id`（必填）、`oss_config`。返回 `data.extract_result_json` 与 `data.fields[]`（`path`、`schema_type`、`status` 为 `found`/`miss`/`inferred`、`value`、`citations[]` 含 `quote`/`page`/`bbox`，`inferred` 时带 `reason`）。

## 使用方式

### 异步调用流程

```
提交任务 → 获得 biz_id → 轮询结果接口
  status = init / processing → 退避后继续轮询
  status = success           → 读取结果
  status = failed            → 按错误码处理
```

> **注意**：[API 概览](../../raw/application-api-reference/api-overview.md) 的流程图只列出 `processing`/`success`/`failed`，而 [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) 与 [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) 的字段说明中还包含 `init`。实现轮询时应把 `init` 一并视为"未完成"继续等待。

### 在线单文件示例

```bash
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/submit' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "file_url": "https://example.com/document.pdf",
    "file_name": "document.pdf",
    "processing": {"doc_processing_config": {"page_index": "1-10", "layout_position": true}},
    "output": {"output_file_format": ["markdown"], "layout_table_format": "markdown"}
  }'
# → {"request_id":"...","data":{"biz_id":"parseX-2026xxxx-xxxxxxx"}}

curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/result' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"biz_id": "parseX-xxx", "step_start": 0, "step_size": 1}'
```

### 拉取全量解析结果

1. 轮询到 `status = success`。
2. 读取 `data.successful_parsing_num` 作为分片总条数（**处理中该值仅代表已处理进度，不能当总数用**）。
3. 二选一拉取分片：
   - 一次性：`step_start=0`，`step_size=successful_parsing_num`；
   - 分批：固定 `step_size`（如 100），每批后 `step_start += 本批实际返回条数`，返回条数小于 `step_size` 即取完。
4. 分片取完后响应才返回 `data.output_format_result`；`output_type=markdown` 时 `output_file_url` 即 Markdown 结果地址。

离线批量任务需对 `data.biz_id_list[].biz_id` 中的每个子任务独立执行上述流程。

### CLI 快捷方式

```bash
bl parsex parse   submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --output json
bl parsex parse   result --biz-id <biz-id> --follow
bl parsex extract submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --schema-file schema.json --output json
bl parsex extract result --biz-id <biz-id> --follow
```

## 限制与注意事项

**文件与批量配额**

- 单个文档：≤ 1.5 万页且 ≤ 1 GB（PDF、Word 等）；单张图片 ≤ 20 MB。
- 离线批量：单次请求 ≤ 200 条子任务，超过 200 条整体不处理；每个子任务独立计费。
- 离线业务的所有子任务共用一份配置，不支持逐子任务单独配置；在线与离线计费逻辑不同。
- 离线任务承诺"提交后 7×24 小时内完成"，适合可容忍较长等待的场景；实时场景走在线业务。

**结果复用与保留期**

- 抽取复用 `parsed_file_biz_id` 时，解析结果必须仍在保留期内且输入类型可复用，否则返回 `ParseResultNotReusable`。

> **注意**：保留期口径在不同文档中不一致——[提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 与 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 的"处理建议"均写 **7 天**，但同页错误码 `ParseResultExpired` 的 message 写的是 **30 天保留期**。接入前请以控制台/正式配额页面为准，并按更短的 7 天设计复用逻辑。

**其他**

- Schema 规模与长文档页数属工程设计边界，公开配额以正式页面为准。
- 轮询请使用带上限的退避策略，避免高频空转触发配额限制。
- `oss_config` 中的 AccessKey/Token 为敏感信息，建议使用 STS 临时凭证并最小化授权。

## 错误码速查

| code | HTTP | 含义 / 处理 |
| --- | --- | --- |
| `NotExistBizId` | 400 | biz ID 不存在，检查任务 ID |
| `ResultNotReady` | 409 | 任务未完成，用原 `biz_id` 继续轮询 |
| `FileDownloadFailed` | 400 | 下载失败，**不可重试**，先修复 URL 或访问权限 |
| `FileDownloadTimeout` | 400 | 下载超时，**可重试** |
| `FileFormatNotSupported` / `FileSizeExceeded` / `PageCountExceeded` / `PageRangeInvalid` / `InvalidFileUrl` | 400 | 输入不合规，按提示修正 |
| `ParseResultExpired` | 400 | 解析结果过期 |
| `ParseResultNotReusable` / `UnsupportedFileType` / `InvalidSchema` | 400 | 抽取输入或 Schema 问题 |
| `ProcessingFailed` / `ProcessingTimeout` / `BatchProcessingFailed` / `CustomerOssWriteFailed` / `InternalError` | 500 | 服务端错误，可重试并保留 `request_id` |
| `AccountOverdue` | 403 | 欠费停服 |
| `ServiceQuotaExhausted` | 503 | 配额耗尽 |

完整列表见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。排查失败请求时请一并提供 `request_id`。

## 来源文档

- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)


