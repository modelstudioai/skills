# parse api overview

ParseX API 提供文档解析与结构化信息抽取能力，所有接口通过 DashScope 网关以 HTTPS + JSON 方式提供服务。调用采用异步模式：先提交任务获得 `biz_id`，再轮询结果接口直到任务完成。本文汇总服务地址、认证方式、核心参数与使用限制，帮助开发者快速接入。

## 功能概览

ParseX 包含两组 API：

| 功能 | 说明 | 端点前缀 |
| --- | --- | --- |
| 文档解析 | 将 PDF、Word、图片及音视频解析为结构化内容（布局、段落、表格、ASR、抽帧等），可输出 Markdown | `/parse/submit`、`/parse/result` |
| 字段抽取 | 按 JSON Schema 从图文材料中抽取指定字段，返回结构化 JSON 及引用信息 | `/extract/submit`、`/extract/result` |

- 文档解析支持**在线单文件**与**离线批量清单**两种模式，详见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。
- 字段抽取额外支持通过 `parsed_file_biz_id` **复用已有解析结果**，避免重复解析，详见 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)。
- 抽取接口**不支持音视频输入**。

## 服务地址与协议约定

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

- 仅支持 **HTTPS**，不支持 HTTP。
- 请求体与响应体均为 **JSON**（UTF-8）。
- 所有接口均使用 **POST** 方法。

完整协议说明见 [API 概览](../../raw/application-api-reference/api-overview.md)。

## 认证

使用百炼 API Key（`sk-` 开头）鉴权，每个请求需携带以下 Header：

| Header | 值 |
| --- | --- |
| `Authorization` | `Bearer $DASHSCOPE_API_KEY` |
| `Content-Type` | `application/json` |

建议将 API Key 存入环境变量，不要提交到代码仓库；按应用拆分 Key 并定期轮转。RAM 子账号需先获得授权。获取与安全实践详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 异步调用流程

```text
提交任务 → 获得 biz_id → 轮询结果接口
  data.status = init / processing → 继续轮询（建议带上限的退避策略）
  data.status = success           → 读取结果
  data.status = failed            → 按错误码处理
```

- 在线任务返回 `data.biz_id`；离线批量任务返回 `data.biz_id_list`，需对每个子任务的 `biz_id` 独立轮询。
- 离线子任务提交状态用 `success` / `fail` 表示（仅指提交是否成功），与任务处理状态 `failed` 含义不同，注意区分。

## 关键参数

### 提交解析任务（`/parse/submit`）

| 参数 | 说明 |
| --- | --- |
| `file_url` / `batch_job_url` | 二选一。`file_url` 非空时走在线业务，`batch_job_url` 被忽略 |
| `file_name` / `file_name_extension` | 文件名或文件类型，二选一 |
| `config_id` | 已保存的配置 ID；与内联 `processing` 同时传递时，**内联参数优先** |
| `processing.doc_processing_config` | 文档配置：`page_index`（页码范围如 `1-10`）、`head_foot`、`layout_position`（坐标）、`image_caption` |
| `processing.media_processing_config` | 音视频配置：人声分离、剧情解析（段落/摘要）、抽帧（`mode`：`auto`/`frame_rate`，帧率 0.2～5，输出宽高 32～4096） |
| `output.output_file_format` | 输出格式数组，可选 `markdown` |
| `output.layout_table_format` | 表格输出格式：`markdown` 或 `html` |
| `output.oss_config` | 托管 OSS 输出配置（bucket、endpoint、AK/SK、token） |

### 查询解析结果（`/parse/result`）

| 参数 | 说明 |
| --- | --- |
| `biz_id` | 必填，提交接口返回的任务 ID |
| `step_start` / `step_size` | 分片窗口。文档分片对应 `layouts`，音视频对应 `segments` |

拉取全量结果的推荐流程（详见 [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)）：

1. 轮询至 `status = success`。
2. 读取 `data.successful_parsing_num` 作为分片总条数（**处理中该字段只反映进度，不能当总数用**）。
3. 一次性拉取（`step_start=0`，`step_size=总条数`）或分批拉取（每批后将 `step_start` 加上实际返回条数，返回条数小于 `step_size` 即取完）。
4. 全部分片取完后，响应才返回 `data.output_format_result`，其中 `output_type=markdown` 对应的 `output_file_url` 为 Markdown 结果文件。

### 提交抽取任务（`/extract/submit`）

| 参数 | 说明 |
| --- | --- |
| `file_url` / `parsed_file_biz_id` / `batch_job_url` | 三选一。前两者任一非空时走在线业务 |
| `processing.extract_processing_config.extract_schema` | JSON Schema 对象，使用内联配置时**必须提供** |
| `processing.extract_processing_config.citation_required` | 是否返回引用信息，默认 `true` |
| `processing.extract_processing_config.allow_inference` | 是否允许推断，默认 `false` |
| `processing.user_prompt` | 自定义 Prompt |

### 查询抽取结果（`/extract/result`）

返回 `data.extract_result_json`（按 Schema 生成的结构化结果）和 `data.fields`（字段级结果）。每个字段包含：

- `status`：`found` / `miss` / `inferred`
- `citations`：引用原文、页码及相对页面的 `bbox` 坐标 `[x, y, w, h]`
- `reason`：仅 `status=inferred` 时生效的原因说明

## 使用方式

### curl 示例（在线解析）

```bash
curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/submit' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "file_url": "https://example.com/document.pdf",
    "file_name": "document.pdf",
    "processing": {
      "doc_processing_config": {"page_index": "1-10", "layout_position": true}
    },
    "output": {"output_file_format": ["markdown"]}
  }'
```

拿到 `biz_id` 后调用 `/parse/result` 轮询即可。

### CLI

也可用百炼 CLI 完成同样流程：

```bash
bl parsex parse submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --output json
bl parsex parse result --biz-id <biz-id> --follow

bl parsex extract submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" --schema-file schema.json --output json
bl parsex extract result --biz-id <biz-id> --follow
```

## 限制与注意事项

- **文件规格**：单个文档 ≤ 1.5 万页且 ≤ 1 GB（PDF、Word 等）；单张图片 ≤ 20 MB。
- **离线批量**：单次请求最多 200 条子任务，超过 200 个时不处理；所有子任务共用一个配置，不支持逐条单独配置；承诺提交后 7×24 小时内完成；每个子任务独立计费，在线与离线计费逻辑不同。
- **结果保留期**：抽取复用解析结果要求结果仍在 **7 天**保留期内且类型匹配。

> **注意**：关于解析结果保留期，[ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 描述为 **30 天**保留期，而抽取相关文档及同一错误码文档的处理建议均写 **7 天**。两处口径不一致，建议以正式配额页面为准，并在实现中按较短的 7 天规划复用窗口。

- **抽取限制**：不支持音视频输入（`UnsupportedFileType`）；Schema 规模与长文档页数按工程设计边界规划，公开配额以正式页面为准。

## 错误处理

失败响应统一包含 `request_id`、`code`、`message`。常见错误码：

| code | HTTP | 处理建议 |
| --- | --- | --- |
| `ResultNotReady` | 409 | 任务未完成，继续用原 `biz_id` 轮询 |
| `NotExistBizId` | 400 | 检查任务 ID 是否正确 |
| `FileDownloadFailed` | 400 | **不可重试**，先修复文件 URL 或访问条件 |
| `FileDownloadTimeout` | 400 | 可重试 |
| `FileFormatNotSupported` / `FileSizeExceeded` / `PageCountExceeded` | 400 | 检查文件格式、大小、页数是否符合限制 |
| `ParseResultNotReusable` / `UnsupportedFileType` | 400 | 检查复用结果是否过期、类型是否匹配，或输入是否为音视频 |
| `InvalidSchema` | 400 | 检查 Schema 格式 |
| `ProcessingFailed` / `ProcessingTimeout` / `InternalError` | 500 | 服务端错误，稍后重试 |
| `AccountOverdue` | 403 | 欠费停服 |
| `ServiceQuotaExhausted` | 503 | 配额耗尽 |

完整错误码列表见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

## 来源文档

- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)



