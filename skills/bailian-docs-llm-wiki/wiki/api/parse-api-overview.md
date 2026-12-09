# parse api overview

ParseX API 是百炼平台提供的文档解析与结构化信息抽取服务，支持将 PDF、Word、图片及音视频文件转换为可读的结构化内容（如 Markdown），或按 JSON Schema 从图文材料中抽取指定字段。所有接口采用异步调用模式：先提交任务获取 `biz_id`，再轮询结果接口直到任务完成。API 通过 DashScope 网关统一提供服务，使用 HTTPS + JSON 协议。

## 功能模块

ParseX API 包含两大核心功能：

### 文档解析（Parse）

将文档、图片和音视频解析为结构化内容。支持在线单文件实时解析和离线批量清单两种模式。详见 [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md)。

- **输入**：PDF、Word 等文档（≤1.5 万页、≤1 GB）、单张图片（≤20 MB）、音视频文件
- **输出**：Markdown 格式文本、布局坐标、图片描述；音视频可输出 ASR 转写、抽帧画面描述、剧情摘要等
- **端点**：`/parse/submit`（提交）、`/parse/result`（查询）

### 字段抽取（Extract）

按用户定义的 JSON Schema 从图文材料中抽取指定字段，返回带引用定位的结构化结果。详见 [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)。

- **输入**：文件 URL、已完成的解析任务 ID（`parsed_file_biz_id`）、或离线批量清单
- **输出**：符合 Schema 的 JSON 对象，每个字段附带状态（`found` / `miss` / `inferred`）、原文引用及页面坐标
- **端点**：`/extract/submit`（提交）、`/extract/result`（查询）
- **限制**：不支持音视频输入

## 服务地址与协议

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

| 约定 | 说明 |
|------|------|
| 协议 | HTTPS（不支持 HTTP） |
| 方法 | 所有接口均为 `POST` |
| 格式 | 请求体和响应体均为 JSON，UTF-8 编码 |

## 认证

使用百炼 API Key（以 `sk-` 开头）进行鉴权，通过 `Authorization: Bearer $DASHSCOPE_API_KEY` Header 传递。详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"

curl -X POST 'https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/parse/submit' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ ... }'
```

安全建议：API Key 存入环境变量，不入代码仓库；按应用拆分独立 Key；定期轮转。

## 关键参数

### 提交解析任务（`/parse/submit`）

| 参数 | 说明 |
|------|------|
| `file_url` | 在线单文件 URL，与 `batch_job_url` 二选一 |
| `batch_job_url` | 离线批量清单 URL（JSON 数组，≤200 条子任务） |
| `config_id` | 已保存的配置 ID |
| `processing.doc_processing_config` | 文档处理配置：`page_index`（页码范围）、`head_foot`（页眉页脚）、`layout_position`（坐标）、`image_caption`（图片描述） |
| `processing.media_processing_config` | 音视频配置：人声分离、剧情解析、抽帧模式与帧率等 |
| `output.output_file_format` | 输出格式，可选 `["markdown"]` |
| `output.layout_table_format` | 表格格式，可选 `markdown` 或 `html` |
| `output.oss_config` | 自定义 OSS 输出目标 |

`config_id` 与内联 `processing` 同时存在时，内联参数优先生效。

### 提交抽取任务（`/extract/submit`）

| 参数 | 说明 |
|------|------|
| `file_url` / `parsed_file_biz_id` / `batch_job_url` | 三选一：文件 URL、已有解析结果 ID、批量清单 |
| `processing.extract_processing_config.extract_schema` | JSON Schema 对象，定义要抽取的字段结构（必填） |
| `processing.extract_processing_config.citation_required` | 是否返回引用信息，默认 `true` |
| `processing.extract_processing_config.allow_inference` | 是否允许推断，默认 `false` |

### 查询结果（`/parse/result`）

| 参数 | 说明 |
|------|------|
| `biz_id` | 任务 ID（必填） |
| `step_start` | 分片起始位置，默认 `0` |
| `step_size` | 单次返回分片条数上限，默认 `0` |

任务成功后，`data.successful_parsing_num` 为分片总条数，可用于一次性拉取全量结果。全部分片取完后才返回 `data.output_format_result`（含 Markdown 文件 URL）。

## 异步调用流程

```
提交任务 → 获得 biz_id → 轮询结果接口
                              ↓
                    status = init/processing → 继续轮询（建议退避策略）
                    status = success → 读取结果
                    status = failed → 按错误码处理
```

离线批量任务返回 `biz_id_list`，需对每个子任务独立执行上述流程。离线任务承诺提交后 7×24 小时内完成。

也可通过百炼 CLI 完成同样流程：

```bash
bl parsex parse submit --workspace-id <id> --file-url "https://example.com/doc.pdf" --output json
bl parsex parse result --biz-id <biz-id> --follow
```

## 限制与注意事项

| 项目 | 限制 |
|------|------|
| 单文档页数 | ≤15,000 页 |
| 单文档大小 | ≤1 GB |
| 单张图片大小 | ≤20 MB |
| 离线批量子任务数 | ≤200 条/次 |
| 解析结果保留期 | 30 天 |
| 抽取复用解析结果有效期 | 7 天 |
| 抽取输入类型 | 不支持音视频 |

> **注意**：[ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 的描述为"超过 30 天保留期"，而 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 中复用解析结果的有效期为 7 天。两者含义不同：解析结果本身保留 30 天可供查询，但作为抽取任务的输入复用时仅有 7 天窗口期。开发时请注意区分。

### 常见错误处理

- **`ResultNotReady`（409）**：任务未完成，继续用原 `biz_id` 轮询
- **`FileDownloadFailed`（400）**：不可重试，需修复文件 URL
- **`FileDownloadTimeout`（400）**：可重试
- **`ParseResultNotReusable`（400）**：解析结果过期或类型不匹配，需重新提交解析
- **`ServiceQuotaExhausted`（503）**：配额耗尽，联系平台扩容

完整错误码列表参见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

## 来源文档

- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)


