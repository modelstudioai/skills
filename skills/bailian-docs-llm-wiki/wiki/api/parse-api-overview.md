# parse api overview

ParseX API 提供以编程方式进行文档解析与结构化信息抽取的能力，所有接口通过 DashScope 网关以 HTTPS + JSON 形式提供服务。接口分为两类：文档解析（文档 / 图片 / 音视频 → 结构化内容）和字段抽取（按 JSON Schema → 结构化字段），均为「提交任务拿 `biz_id`，再轮询结果」的异步模型。本页汇总服务地址、鉴权、关键参数、轮询流程与限制，便于快速接入。

## 功能与接口一览

| 能力 | 提交接口 | 结果接口 | 说明 |
| --- | --- | --- | --- |
| 文档解析 | `/parse/submit` | `/parse/result` | 文档、图片解析为布局分片 `layouts`，可输出 Markdown |
| 音视频解析 | `/parse/submit` | `/parse/result` | 输出 `segments`（ASR、抽帧、画面描述）与剧情解析结果 |
| 字段抽取 | `/extract/submit` | `/extract/result` | 按 JSON Schema 抽取字段，返回字段值与引用信息 |

两类能力均支持**在线单文件**与**离线批量清单**两种提交形态，详见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) 与 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)。

## 服务地址与协议

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

- 统一路径前缀 `/api/v2/apps/parse-x`，`{workspaceId}` 替换为实际业务空间 ID。
- 仅支持 **HTTPS**，不支持 HTTP；所有接口均为 **POST**。
- 请求体与响应体均为 **JSON**，字符集 UTF-8。

成功响应统一为 `request_id` + `data`；失败响应为 `request_id` + `code` + `message`。参见 [API 概览](../../raw/application-api-reference/api-overview.md)。

## 认证

使用百炼 API Key（以 `sk-` 开头），通过 `Authorization` 头传递：

| Header | 必填 | 值 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer $DASHSCOPE_API_KEY` |
| `Content-Type` | 是 | `application/json` |

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

主账号可直接调用；RAM 子账号需先获得授权。API Key 为账号级权限，建议用环境变量存储、按应用拆分并定期轮转，详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 关键参数

### 提交解析任务 `/parse/submit`

| 参数 | 说明 |
| --- | --- |
| `file_url` | 在线单文件 URL，与 `batch_job_url` 二选一 |
| `batch_job_url` | 离线批量清单 URL（JSON 数组，元素含 `file_url`/`file_name`/`file_id`） |
| `file_name` / `file_name_extension` | 文件名或文件类型，二选一 |
| `config_id` | 已保存配置 ID；与内联 `processing` 同时存在时 **`processing` 优先** |
| `processing.doc_processing_config` | `page_index`（如 `1-10`）、`head_foot`、`layout_position`（返回坐标）、`image_caption` |
| `processing.media_processing_config` | `enable_diarization`（人声分离）、`enable_synopsis_parse/segments/summary`（剧情解析）、`frame_extraction`（`mode`=`auto`/`frame_rate`，`frame_rate` 0.2～5，输出宽高 32～4096） |
| `processing.user_prompt` | 自定义 Prompt |
| `output.output_file_format` | 输出格式数组，当前可选 `markdown` |
| `output.layout_table_format` | 表格输出格式：`markdown` / `html` |
| `output.oss_config` | 托管 OSS：`bucket`、`endpoint`、`access_key_id`、`access_key_secret`、`security_token` |

返回：在线为 `data.biz_id`；离线为 `data.biz_id_list[]`，每项含 `biz_id`、`file_id`、`status`（`success`/`fail`，表示**提交**是否成功），失败项返回 `code`/`message` 而不返回 `biz_id`。

### 查询解析结果 `/parse/result`

- `biz_id`（必填）：在线用 `data.biz_id`，离线子任务用 `data.biz_id_list[].biz_id`。
- `step_start`（默认 0）、`step_size`（默认 0）：分片窗口，文档对应 `layouts`，音视频对应 `segments`。
- 关键返回：`data.status`、`data.processing`（进度）、`data.successful_parsing_num`、`page_count`/`image_count`/`table_count`/`paragraph_count`、`data.layouts`、`data.segments`、`data.synopsis_*`、`data.output_format_result[]`（`output_type=markdown` 时给出 `output_file_url`）。

### 提交抽取任务 `/extract/submit`

- 输入三选一：`file_url`、`parsed_file_biz_id`（复用已完成的解析任务）、`batch_job_url`。
- `processing.extract_processing_config`（使用内联 `processing` 时必填）：
  - `extract_schema`：JSON 对象，内联配置时必填；
  - `citation_required`：是否返回引用，默认 `true`；
  - `allow_inference`：是否允许推断，默认 `false`。
- 返回结构与解析提交一致（`biz_id` / `biz_id_list`）。

### 查询抽取结果 `/extract/result`

- 请求：`biz_id`（必填）、可选 `oss_config`。
- 返回：`data.extract_result_json`（按 Schema 生成的结果对象）、`data.fields[]`（`path`、`schema_type`、`status`=`found`/`miss`/`inferred`、`value`、`reason`）、`data.fields[].citations[]`（`quote`、`page`、`page_width/height`、`bbox`=`[x,y,w,h]`）、`data.page_count`。

字段级返回与引用坐标见 [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md)。

## 使用方式

### 异步调用流程

1. 调用 `*/submit` 获取 `biz_id`（离线为 `biz_id_list`）。
2. 用该 ID 轮询对应 `*/result`，`data.status` 为 `init` / `processing` 时继续（建议带上限的退避策略）。
3. `success` 后读取结果；`failed` 时按错误码处理。

### 拉取解析全量结果

1. 轮询至 `status=success`。
2. 读取 `data.successful_parsing_num` 作为分片总条数（**处理中该值仅代表已处理进度，不能当总数用**）。
3. 二选一拉取分片：
   - 一次性：`step_start=0`，`step_size=successful_parsing_num`；
   - 分批：固定 `step_size`（如 100），每批后 `step_start += 本批实际返回条数`，返回条数小于 `step_size` 即结束。
4. 所有分片取完后，响应才会返回 `data.output_format_result`，从中获取 Markdown 文件 URL。

离线批量任务需对每个子任务用各自的 `biz_id` 独立执行上述流程，详见 [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)。

### 请求示例

```bash
# 提交解析（内联配置）
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/submit' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "file_url": "https://example.com/document.pdf",
    "file_name": "document.pdf",
    "processing": {"doc_processing_config": {"page_index": "1-10", "layout_position": true}},
    "output": {"output_file_format": ["markdown"], "layout_table_format": "markdown"}
  }'

# 查询解析结果
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/result' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"biz_id": "parseX-xxx", "step_start": 0, "step_size": 100}'
```

### CLI 等价流程

```bash
bl parsex parse submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --output json
bl parsex parse result --biz-id <biz-id> --follow

bl parsex extract submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --schema-file schema.json --output json
bl parsex extract result --biz-id <biz-id> --follow
```

## 限制和注意事项

**输入规模**

- 单个文档：≤ 1.5 万页且 ≤ 1 GB（PDF、Word 等）；单张图片 ≤ 20 MB。
- 离线批量：单次请求 ≤ 200 条子任务，超过 200 条**整体不处理**；每个子任务独立计费。
- 离线任务承诺提交后 7×24 小时内完成；在线与离线计费逻辑不同。
- 离线业务所有子任务共用一份配置，不支持单请求内逐子任务配置。

**输入选择优先级**

- 解析：`file_url` 非空时忽略 `batch_job_url`，走在线；`file_url` 为空且 `batch_job_url` 非空时走离线。
- 抽取：`file_url` 或 `parsed_file_biz_id` 非空时忽略 `batch_job_url`；两者均为空且 `batch_job_url` 非空时走离线。
- `config_id` 与内联 `processing` 同时提供时，`processing` 生效。

**抽取特有限制**

- 抽取接口**不支持音视频输入**（`UnsupportedFileType`）。
- 复用 `parsed_file_biz_id` 时，解析结果需仍在保留期内且输入类型匹配，否则返回 `ParseResultNotReusable`。
- Schema 规模与长文档页数按工程设计边界规划，公开配额以「支持的文件与限制」页面为准。

> **注意**：解析结果保留期在不同文档中表述不一致——[ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 描述为 **30 天保留期**，而 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 与错误码「处理建议」章节均要求复用的解析结果在 **7 天保留期**内。接入时建议按更严格的 7 天规划复用逻辑，并以最新官方页面为准。

> **注意**：轮询终止条件表述存在差异——[API 概览](../../raw/application-api-reference/api-overview.md) 与 [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) 正文只提到 `processing` 继续轮询，但返回字段定义中 `data.status` 包含 `init`。实现时应将 `init` 与 `processing` 一并视为「未完成」继续轮询，仅在 `success` / `failed` 时停止。

## 错误处理

失败响应包含 `request_id`、`code`、`message`，可用 `request_id` 定位问题。常见错误码：

| 分类 | code | HTTP | 处理建议 |
| --- | --- | --- | --- |
| 任务查询 | `NotExistBizId` | 400 | 检查 `biz_id` 是否正确 |
| 任务查询 | `ResultNotReady` | 409 | 任务未完成，用原 `biz_id` 继续轮询 |
| 文件 | `FileDownloadFailed` | 400 | **不可重试**，先修复 URL 或访问权限 |
| 文件 | `FileDownloadTimeout` | 400 | 可重试 |
| 文件 | `FileFormatNotSupported` / `FileSizeExceeded` / `InvalidFileUrl` | 400 | 校验格式、大小、URL 可访问性 |
| 文件 | `PageCountExceeded` / `PageRangeInvalid` | 400 | 校验页数与 `page_index` |
| 文件 | `ParseResultExpired` | 400 | 解析结果过期，需重新解析 |
| 任务 | `ProcessingFailed` / `ProcessingTimeout` / `BatchProcessingFailed` / `CustomerOssWriteFailed` / `InternalError` | 500 | 稍后重试；OSS 写入失败需检查托管 OSS 配置与权限 |
| 抽取 | `ParseResultNotReusable` / `UnsupportedFileType` / `InvalidSchema` | 400 | 检查复用有效期与类型、输入是否为音视频、Schema 格式 |
| 账号 | `AccountOverdue` | 403 | 欠费停服 |
| 配额 | `ServiceQuotaExhausted` | 503 | 服务配额耗尽 |

完整列表见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

## 来源文档

- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)


