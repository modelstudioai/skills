# parse api overview

ParseX API 是百炼平台提供的文档解析与结构化信息抽取服务，支持将 PDF、Word、图片及音视频文件转换为可读的结构化内容（Markdown、布局分片、语音转写等），并可按 JSON Schema 从图文材料中抽取指定字段。所有接口均为异步调用模式：提交任务获取 `biz_id`，再轮询结果接口直到完成。

## 服务能力

| 能力 | 说明 |
|------|------|
| **文档解析** | 将 PDF、Word、图片解析为 Markdown 或布局分片，支持页码范围、坐标返回、图片描述等配置 |
| **音视频解析** | 对音视频进行 ASR 转写、人声分离、抽帧描述、剧情摘要 |
| **字段抽取** | 按 JSON Schema 从文档/图片中抽取结构化字段，支持引用定位和推断标注 |

> **注意**：[提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 明确指出抽取接口**不支持音视频输入**。如需处理音视频，请先使用文档解析 API 的音视频能力。

## 服务地址与协议

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

- 仅支持 **HTTPS**，不支持 HTTP
- 请求体和响应体均为 **JSON**（UTF-8）
- 所有接口均使用 **POST** 方法

详见 [API 概览](../../raw/application-api-reference/api-overview.md)。

## 认证

通过 `Authorization: Bearer $DASHSCOPE_API_KEY` Header 鉴权。API Key 以 `sk-` 开头，在百炼控制台获取。建议通过环境变量存储，不要提交到代码仓库。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 核心接口一览

| 接口路径 | 用途 |
|----------|------|
| `/parse/submit` | 提交文档或音视频解析任务 |
| `/parse/result` | 查询解析状态与结果 |
| `/extract/submit` | 提交结构化信息抽取任务 |
| `/extract/result` | 查询抽取状态与结构化结果 |

### 异步调用流程

```
提交任务 → 获得 biz_id → 轮询结果接口 → status=success 时读取结果
                                        → status=failed 时按错误码处理
```

`data.status` 可能的值：`init`、`processing`、`success`、`failed`。处于 `init` 或 `processing` 时应采用带上限的退避策略继续轮询。

## 关键参数

### 解析任务（`/parse/submit`）

| 参数 | 说明 |
|------|------|
| `file_url` | 在线单文件 URL，与 `batch_job_url` 二选一 |
| `batch_job_url` | 离线批量清单 URL（JSON 数组），最多 200 条子任务 |
| `config_id` | 已保存的配置 ID；与内联 `processing` 同时存在时内联优先 |
| `processing.doc_processing_config` | 文档配置：`page_index`、`head_foot`、`layout_position`、`image_caption` |
| `processing.media_processing_config` | 音视频配置：人声分离、剧情解析、抽帧模式与帧率 |
| `output.output_file_format` | 输出格式，可选 `["markdown"]` |
| `output.layout_table_format` | 表格格式，可选 `markdown` / `html` |

详见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。

### 抽取任务（`/extract/submit`）

| 参数 | 说明 |
|------|------|
| `file_url` / `parsed_file_biz_id` / `batch_job_url` | 三选一：新文件、复用已有解析结果、或批量清单 |
| `processing.extract_processing_config.extract_schema` | JSON Schema 对象，定义要抽取的字段结构 |
| `processing.extract_processing_config.citation_required` | 是否返回引用信息（默认 `true`） |
| `processing.extract_processing_config.allow_inference` | 是否允许推断（默认 `false`） |

### 结果查询（`/parse/result`）

| 参数 | 说明 |
|------|------|
| `biz_id` | 必填，提交接口返回的任务 ID |
| `step_start` / `step_size` | 分片窗口，用于分批拉取 layouts 或 segments |

任务成功后，`data.successful_parsing_num` 为分片总条数，可作为一次性拉取的 `step_size`。全部分片取完后才返回 `data.output_format_result`（含 Markdown 下载 URL）。

详见 [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)。

## 限制与注意事项

| 约束 | 值 |
|------|-----|
| 单文档页数上限 | 15,000 页 |
| 单文档大小上限 | 1 GB |
| 单张图片大小上限 | 20 MB |
| 离线批量子任务上限 | 200 条/次 |
| 离线任务完成承诺 | 7×24 小时内 |
| 解析结果保留期（可复用） | 7 天 |

> **注意**：关于解析结果保留期，[提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 中说明复用解析结果需在 **7 天**保留期内，而 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 的描述为"超过 **30 天**保留期"。两者可能分别指"可复用于抽取的有效窗口"与"结果存储的最终过期时间"，开发时请以实际接口行为为准，建议在 7 天内完成复用。

其他要点：

- 离线批量任务的所有子任务共用一个配置，不支持单次请求内各子任务单独配置。
- `file_url` 非空时 `batch_job_url` 被忽略，始终走在线业务。
- 抽取接口的 `parsed_file_biz_id` 不支持音视频类型的解析结果复用。
- 也可通过百炼 CLI（`bl parsex parse submit` / `bl parsex extract submit`）完成同样流程。

## 常见错误码速查

| code | HTTP | 含义 |
|------|------|------|
| `NotExistBizId` | 400 | biz_id 不存在 |
| `ResultNotReady` | 409 | 任务未完成，继续轮询 |
| `FileDownloadFailed` | 400 | 文件下载失败，不可重试 |
| `FileDownloadTimeout` | 400 | 文件下载超时，可重试 |
| `ParseResultExpired` | 400 | 解析结果已过期 |
| `UnsupportedFileType` | 400 | 抽取不支持音视频输入 |
| `InvalidSchema` | 400 | Schema 格式无效 |
| `ServiceQuotaExhausted` | 503 | 配额耗尽 |

完整错误码列表见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

## 来源文档

- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)


