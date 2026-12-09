# parse api overview

ParseX API 是百炼平台提供的文档解析与结构化信息抽取服务，支持将 PDF、Word、图片及音视频文件转换为可读的结构化内容（如 Markdown），或按 JSON Schema 从图文材料中抽取指定字段。所有接口通过 DashScope 网关以异步方式提供服务：先提交任务获取 `biz_id`，再轮询结果接口直到任务完成。

## 功能模块

ParseX API 包含两大功能模块：

- **文档解析**（[文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md)）：将文档、图片和音视频解析为结构化布局信息，支持输出 Markdown 格式文件。适用于文档数字化、内容索引等场景。
- **字段抽取**（[字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)）：按用户定义的 JSON Schema 从图文材料中抽取指定字段，返回带引用定位的结构化结果。适用于合同信息提取、表单识别等场景。抽取任务可复用已完成的解析结果（通过 `parsed_file_biz_id`），避免重复解析。

两个模块均支持**在线单文件**和**离线批量**两种业务模式。在线模式适合快速响应；离线模式单次最多提交 200 条子任务，承诺 7×24 小时内完成，每个子任务独立计费。

## 服务地址与协议

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

| 约定 | 说明 |
|------|------|
| 协议 | HTTPS（不支持 HTTP） |
| 方法 | 所有接口均为 `POST` |
| 格式 | 请求体和响应体均为 JSON，UTF-8 编码 |
| 认证 | `Authorization: Bearer $DASHSCOPE_API_KEY` |

API Key 以 `sk-` 开头，在百炼控制台获取。建议通过环境变量存储，不要提交到代码仓库。详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 核心接口一览

| 接口路径 | 用途 |
|----------|------|
| `/parse/submit` | 提交文档或音视频解析任务 |
| `/parse/result` | 查询解析任务状态与结果 |
| `/extract/submit` | 提交结构化信息抽取任务 |
| `/extract/result` | 查询抽取任务状态与结果 |

## 关键参数

### 提交解析任务（`/parse/submit`）

| 参数 | 说明 |
|------|------|
| `file_url` | 在线文件 URL，与 `batch_job_url` 二选一 |
| `batch_job_url` | 离线批量任务清单 URL（JSON 数组） |
| `config_id` | 已保存的配置 ID，与内联 `processing` 同时存在时后者优先 |
| `processing.doc_processing_config` | 文档处理配置：`page_index`（页码范围）、`head_foot`（页眉页脚）、`layout_position`（坐标）、`image_caption`（图片描述） |
| `processing.media_processing_config` | 音视频处理配置：人声分离、剧情解析、抽帧模式与帧率等 |
| `output.output_file_format` | 输出格式，可选 `markdown` |
| `output.layout_table_format` | 表格输出格式，可选 `markdown` 或 `html` |
| `output.oss_config` | 托管 OSS 输出配置 |

### 提交抽取任务（`/extract/submit`）

| 参数 | 说明 |
|------|------|
| `file_url` / `parsed_file_biz_id` / `batch_job_url` | 输入来源三选一；`parsed_file_biz_id` 可复用已有解析结果 |
| `processing.extract_processing_config.extract_schema` | JSON Schema 对象，定义待抽取字段（使用内联配置时必填） |
| `processing.extract_processing_config.citation_required` | 是否返回引用信息，默认 `true` |
| `processing.extract_processing_config.allow_inference` | 是否允许推断，默认 `false` |

### 查询结果

解析结果接口（`/parse/result`）支持分片拉取：通过 `step_start` 和 `step_size` 控制每次返回的 `layouts`（文档）或 `segments`（音视频）条数。任务成功后 `data.successful_parsing_num` 为分片总条数，全部分片取完后才返回 `output_format_result`（含 Markdown 文件 URL）。

抽取结果接口（`/extract/result`）直接返回 `extract_result_json`（按 Schema 生成的结构化对象）和 `fields`（字段级结果，含引用原文、页码和坐标）。

## 异步调用流程

```
提交任务 → 获得 biz_id → 轮询结果接口
                              ↓
                    status = processing → 继续轮询（建议退避策略）
                    status = success   → 读取结果
                    status = failed    → 按错误码处理
```

离线批量任务需对每个子任务的 `biz_id` 独立执行上述流程。也可通过百炼 CLI 完成同样操作：

```bash
bl parsex parse submit --workspace-id <id> --file-url "https://example.com/doc.pdf" --output json
bl parsex parse result --biz-id <biz-id> --follow
```

## 限制与注意事项

- **文件大小**：单个文档 ≤ 1 GB 且 ≤ 15,000 页；单张图片 ≤ 20 MB。
- **离线批量上限**：单次请求最多 200 条子任务，超出则不处理。
- **抽取不支持音视频**：字段抽取接口仅接受文档和图片输入。
- **解析结果保留期**：解析结果保留 30 天（超期返回 `ParseResultExpired`）。

> **注意**：关于复用解析结果的有效期，[提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 文档明确要求复用的解析结果须在 **7 天**保留期内，而 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 的描述为 30 天保留期。两者适用场景不同：30 天为解析结果本身的存储保留期，7 天为抽取任务可复用解析结果的有效窗口。开发时应以 7 天作为复用时限。

- **错误处理**：收到 `ResultNotReady`（HTTP 409）时任务尚未完成，应继续轮询；`FileDownloadFailed` 不可重试，需修复 URL；`FileDownloadTimeout` 可重试。完整错误码参见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。
- **配置优先级**：`config_id` 与内联 `processing` 同时传递时，内联参数优先生效。离线业务所有子任务共用一个配置，不支持逐条单独配置。

## 来源文档

- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)
- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)


