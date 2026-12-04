# api [overview](overview.md)

ParseX API 是百炼平台提供的文档与音视频解析服务，支持将非结构化文件转换为 Markdown、结构化 JSON 等可消费格式。所有接口采用异步调用模式：先提交任务获取 `biz_id`，再轮询查询结果。API 分为**文档解析**和**字段抽取**两大类，均支持在线单文件与离线批量两种业务模式。

## 认证

所有请求通过 `Authorization: Bearer <API_KEY>` Header 鉴权，API Key 以 `sk-` 开头，在百炼控制台获取。建议将 Key 存入环境变量 `DASHSCOPE_API_KEY`，不要硬编码到代码仓库中。RAM 子账号需额外授权后方可调用。详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 功能模块

### 文档解析（Parse）

将 PDF、Word、图片及音视频文件解析为结构化内容。文档输出布局信息（`layouts`）和 Markdown 文件；音视频输出分段信息（`segments`）、ASR 文本、视频帧描述及剧情摘要。

| 端点 | 方法 | 用途 |
|------|------|------|
| `/api/v2/apps/parse-x/parse/submit` | POST | 提交解析任务 |
| `/api/v2/apps/parse-x/parse/result` | POST | 查询解析状态与结果 |

详细参数见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) 和 [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)。

### 字段抽取（Extract）

按用户定义的 JSON Schema 从图文材料中抽取指定字段，返回结构化 JSON 及字段级引用信息（页码、坐标、原文）。支持复用已有解析结果（`parsed_file_biz_id`），避免重复解析。**不支持音视频输入。**

| 端点 | 方法 | 用途 |
|------|------|------|
| `/api/v2/apps/parse-x/extract/submit` | POST | 提交抽取任务 |
| `/api/v2/apps/parse-x/extract/result` | POST | 查询抽取状态与结果 |

详细参数见 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 和 [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md)。

## 关键参数速查

### 提交任务公共参数

| 参数 | 说明 |
|------|------|
| `file_url` | 在线单文件 URL，与 `batch_job_url` 二选一（抽取还支持 `parsed_file_biz_id`） |
| `batch_job_url` | 离线批量清单 URL（JSON 数组），最多 200 条子任务 |
| `config_id` | 引用已保存配置；与内联 `processing` 同时存在时，内联优先 |
| `processing` | 内联处理配置，包含 `doc_processing_config` / `media_processing_config` / `extract_processing_config` |
| `output.output_file_format` | 输出格式，当前支持 `["markdown"]`（仅解析） |
| `output.oss_config` | 托管 OSS 输出配置（bucket、endpoint、AK/SK/STS Token） |

### 查询结果关键参数

| 参数 | 说明 |
|------|------|
| `biz_id` | 必填，提交接口返回的任务 ID |
| `step_start` / `step_size` | 分片窗口（仅解析接口），用于分批拉取 `layouts` 或 `segments` |

### 任务状态流转

`init` → `processing` → `success` / `failed`

轮询时建议使用带上限的退避策略。任务成功后，解析接口通过 `data.successful_parsing_num` 获取分片总数，再一次性或分批拉取全量结果；全部取完后响应才包含 `output_format_result`。

## 限制与配额

| 约束项 | 限制值 |
|--------|--------|
| 单文档页数 | ≤ 15,000 页 |
| 单文档大小 | ≤ 1 GB |
| 单张图片大小 | ≤ 20 MB |
| 离线批量子任务数 | ≤ 200 条/次 |
| 离线任务完成时限 | 提交后 7×24 小时内 |
| 解析结果保留期 | 30 天 |
| 抽取复用解析结果有效期 | 7 天 |
| 抽帧帧率范围 | 0.2 ~ 5 fps |
| 输出帧图像尺寸 | 32 ~ 4096 px |

> **注意**：[ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 描述解析结果保留期为 **30 天**，而 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 中要求复用的解析结果在 **7 天**内有效。两者含义不同：30 天是解析结果本身的存储保留期，7 天是抽取接口允许复用解析结果的时间窗口。超过 7 天但未超 30 天的解析结果仍可查询，但不可用于抽取复用。

## 错误处理

失败响应统一返回 `request_id`、`code`、`message` 三个字段。常见场景：

- **`ResultNotReady`（409）**：任务未完成，继续用原 `biz_id` 轮询。
- **`FileDownloadFailed`（400）**：不可重试，需修复文件 URL。
- **`FileDownloadTimeout`（400）**：可重试。
- **`ParseResultNotReusable`（400）**：解析结果过期或类型不匹配，需重新提交解析。
- **`AccountOverdue`（403）**：欠费停服。
- **`ServiceQuotaExhausted`（503）**：配额耗尽。

完整错误码列表见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

## CLI 快捷调用

除 HTTP API 外，也可通过百炼 CLI 完成相同流程：

```bash
# 文档解析
bl parsex parse submit --workspace-id <id> --file-url "https://example.com/doc.pdf" --output json
bl parsex parse result --biz-id <biz-id> --follow

# 字段抽取
bl parsex extract submit --workspace-id <id> --file-url "https://example.com/doc.pdf" --schema-file schema.json --output json
bl parsex extract result --biz-id <biz-id> --follow
```

## 来源文档

- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)


