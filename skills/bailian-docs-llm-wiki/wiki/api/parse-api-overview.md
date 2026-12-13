# parse api overview

ParseX API 是百炼提供的文档解析与结构化信息抽取服务，通过 DashScope 网关以 HTTPS + JSON 的方式调用。所有接口均为异步任务模式：先提交任务拿到 `biz_id`，再轮询结果接口直到任务 `success` 或 `failed`。本文汇总服务地址、鉴权、关键参数、调用流程与限制，细节以各接口原文为准。

## 能力与接口

| 能力 | 提交接口 | 结果接口 | 说明 |
| --- | --- | --- | --- |
| 文档解析 | `/parse/submit` | `/parse/result` | 将 PDF/Word/图片解析为布局（`layouts`）与 Markdown 等结构化内容 |
| 音视频解析 | `/parse/submit` | `/parse/result` | 输出分段 `segments`（ASR、抽帧描述）、剧情解析结果 |
| 字段抽取 | `/extract/submit` | `/extract/result` | 按 JSON Schema 抽取指定字段，返回结构化结果与引用坐标 |

两条链路的入口说明分别见 [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) 与 [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)。抽取任务可通过 `parsed_file_biz_id` 复用已完成的解析结果，避免重复解析。

## 服务地址与协议

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

- 统一路径前缀 `/api/v2/apps/parse-x`，`{workspaceId}` 替换为实际业务空间 ID。
- 仅支持 **HTTPS**，不支持 HTTP；所有接口均为 **POST**。
- 请求体与响应体均为 JSON，字符集 UTF-8。

约定详见 [API 概览](../../raw/application-api-reference/api-overview.md)。

## 认证

使用百炼 API Key（`sk-` 开头），通过 `Authorization: Bearer $DASHSCOPE_API_KEY` 携带；`Content-Type` 固定为 `application/json`。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

- 阿里云主账号可直接调用；RAM 子账号需先获得授权。
- API Key 为账号级权限，建议用环境变量存储、按应用拆分、定期轮转，不要提交到代码仓库。

获取与使用方式见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 异步调用流程

```
提交任务 → 获得 biz_id（离线为 biz_id_list）
        → 轮询结果接口
        → data.status = init/processing：带上限退避后继续轮询
        → data.status = success：读取结果
        → data.status = failed：按错误码处理
```

成功响应统一包含 `request_id` 与 `data`；失败响应包含 `request_id`、`code`、`message`。

> **注意**：[API 概览](../../raw/application-api-reference/api-overview.md) 中异步流程描述带有"正式入口发布后"的措辞，且只列出 `processing/success/failed`；而结果接口文档明确 `data.status` 还包含 `init`。实现轮询时应把 `init` 一并视为"未完成"继续轮询。

## 关键参数

### 提交解析任务 `/parse/submit`

| 参数 | 说明 |
| --- | --- |
| `file_url` / `batch_job_url` | 二选一。`file_url` 非空走在线单文件；仅 `batch_job_url` 非空走离线批量清单（JSON 数组，元素含 `file_url`/`file_name`/`file_id`） |
| `file_name` / `file_name_extension` | 二选一，指定文件名或文件类型 |
| `config_id` | 已保存的处理配置 ID |
| `processing` | 内联处理配置，**优先级高于 `config_id`** |
| `processing.doc_processing_config` | `page_index`（如 `1-10`）、`head_foot`、`layout_position`、`image_caption` |
| `processing.media_processing_config` | `enable_diarization`、`enable_synopsis_parse` / `_segments` / `_summary`、`frame_extraction`（`mode`=`auto`/`frame_rate`，`frame_rate` 0.2～5，输出帧宽高 32～4096） |
| `output.output_file_format` | 字符串数组，当前可选 `markdown` |
| `output.layout_table_format` | Markdown 中表格格式：`markdown` / `html` |
| `output.oss_config` | 托管 OSS：`bucket`、`endpoint`、`access_key_id`、`access_key_secret`、`security_token` |

返回：在线为 `data.biz_id`；离线为 `data.biz_id_list[]`，每项含 `biz_id`、`file_id`、`status`（`success`/`fail`），失败项返回 `code`/`message` 而不返回 `biz_id`。完整参数与示例见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。

### 查询解析结果 `/parse/result`

- `biz_id`（必填）：在线用 `data.biz_id`，离线用各子任务的 `biz_id`。
- `step_start` / `step_size`：分片窗口，默认均为 `0`。文档分片对应 `layouts`，音视频分片对应 `segments`。
- 关键返回：`data.status`、`data.processing`（进度）、`data.successful_parsing_num`、`page_count`/`image_count`/`table_count`/`paragraph_count`、`data.layouts`、`data.segments`、`data.synopsis_*`、`data.output_format_result`。

拉取全量结果的推荐流程（见 [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)）：

1. 轮询至 `status = success`。
2. 读取 `data.successful_parsing_num` 作为分片总条数（**处理中该字段仅代表已处理进度，不能当总数用**）。
3. 一次性拉取：`step_start=0`、`step_size=successful_parsing_num`；或分批拉取：固定 `step_size`（如 100），每批后 `step_start += 本批实际返回条数`，返回条数小于 `step_size` 即结束。
4. 所有分片取完后，响应才返回 `data.output_format_result`；`output_type=markdown` 时 `output_file_url` 为 Markdown 结果地址。

### 提交抽取任务 `/extract/submit`

- 输入三选一：`file_url`、`parsed_file_biz_id`（复用解析结果）、`batch_job_url`。前两者任一非空时 `batch_job_url` 被忽略。
- `processing.extract_processing_config`（使用内联 `processing` 时必填）：
  - `extract_schema`：JSON 对象形式的 Schema，内联配置下必填；
  - `citation_required`：是否返回引用，默认 `true`；
  - `allow_inference`：是否允许推断，默认 `false`。
- `processing.user_prompt`：自定义 Prompt；`output.oss_config` 同解析接口。

详见 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)。

### 查询抽取结果 `/extract/result`

请求仅需 `biz_id`（可选 `oss_config`）。返回：

- `data.extract_result_json`：按 Schema 生成的结构化结果；
- `data.fields[]`：`path`、`schema_type`、`status`（`found`/`miss`/`inferred`）、`value`、`reason`（仅 `inferred` 时生效）；
- `data.fields[].citations[]`：`quote`、`page`、`page_width`/`page_height`、`bbox`（`[x,y,w,h]`，相对页面宽高）；
- `data.page_count`：预估页数。

字段定义见 [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md)。

## 使用方式

### HTTP 调用

```bash
# 1. 提交解析任务（内联配置）
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/submit' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "file_url": "https://example.com/document.pdf",
    "file_name": "document.pdf",
    "processing": {"doc_processing_config": {"page_index": "1-10", "layout_position": true}},
    "output": {"output_file_format": ["markdown"], "layout_table_format": "markdown"}
  }'

# 2. 轮询解析结果
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/result' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"biz_id": "parseX-xxx", "step_start": 0, "step_size": 100}'

# 3. 复用解析结果做字段抽取
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/extract/submit' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "parsed_file_biz_id": "parseX-xxx",
    "processing": {"extract_processing_config": {
      "citation_required": true,
      "allow_inference": false,
      "extract_schema": {"type": "object", "properties": {"contract_number": {"type": "string"}}}
    }}
  }'
```

### CLI

```bash
bl parsex parse submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --output json
bl parsex parse result --biz-id <biz-id> --follow

bl parsex extract submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --schema-file schema.json --output json
bl parsex extract result --biz-id <biz-id> --follow
```

## 限制与注意事项

**文件与批量限制**

- 单个文档：≤ 1.5 万页且 ≤ 1 GB（PDF、Word 等）；单张图片 ≤ 20 MB。
- 离线批量清单单次最多 200 条子任务，超过 200 条不处理；每个子任务独立计费。
- 离线任务承诺提交后 7×24 小时内完成；在线与离线计费逻辑不同。
- 离线批量所有子任务共用一份配置（`config_id` 或内联 `processing`），不支持逐子任务单独配置。
- 离线子任务需各自用自己的 `biz_id` 独立轮询与拉取分片。

**功能边界**

- 抽取接口**不支持音视频输入**（`UnsupportedFileType`）；音视频解析结果不可用于抽取复用（`ParseResultNotReusable`）。
- `output.output_file_format` 目前仅支持 `markdown`。
- Schema 规模与长文档页数按工程设计边界规划，公开配额以"支持的文件与限制"页面为准。

> **注意**：解析结果保留期在不同文档中表述不一致——[ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 提示为 **30 天**保留期，而 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 要求复用的解析结果仍在 **7 天**内。稳妥做法是在解析完成后 7 天内发起复用抽取，超期则重新提交解析。

## 错误处理

失败响应结构：`request_id` + `code` + `message`。常见错误码：

| code | HTTP | 处理建议 |
| --- | --- | --- |
| `NotExistBizId` | 400 | 检查 `biz_id` 是否正确 |
| `ResultNotReady` | 409 | 任务未完成，用原 `biz_id` 继续轮询 |
| `FileDownloadFailed` | 400 | **不可重试**，先修复 URL 或访问权限 |
| `FileDownloadTimeout` | 400 | 可重试 |
| `FileFormatNotSupported` / `FileSizeExceeded` / `PageCountExceeded` / `PageRangeInvalid` / `InvalidFileUrl` | 400 | 修正输入文件或 `page_index` |
| `ParseResultExpired` / `ParseResultNotReusable` | 400 | 重新解析或改用 `file_url` 提交抽取 |
| `UnsupportedFileType` / `InvalidSchema` | 400 | 抽取输入不支持音视频；校验 Schema 格式 |
| `ProcessingFailed` / `ProcessingTimeout` / `BatchProcessingFailed` / `CustomerOssWriteFailed` / `InternalError` | 500 | 服务端错误，可退避重试；OSS 写入失败需检查托管配置 |
| `AccountOverdue` | 403 | 欠费停服 |
| `ServiceQuotaExhausted` | 503 | 配额耗尽 |

完整列表与处理建议见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。排查时请保留 `request_id` 以便定位失败请求。

## 来源文档

- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)


