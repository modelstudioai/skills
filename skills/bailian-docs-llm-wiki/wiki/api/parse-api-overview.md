# parse api overview

ParseX API 提供文档解析与结构化信息抽取能力，支持 PDF、Word、图片及音视频等多种输入类型。所有接口通过 DashScope 网关以 HTTPS + JSON 方式提供服务，采用异步任务模型：提交任务获取 `biz_id`，再轮询结果接口直到完成。本文汇总服务地址、认证方式、核心接口参数及常见限制，帮助开发者快速集成。

---

## 功能概览

ParseX API 包含两大功能模块：

| 模块 | 说明 | 入口路径 |
|------|------|----------|
| **文档解析** | 将文档、图片和音视频解析为结构化内容（layouts / segments），输出 Markdown 等格式 | `/parse/submit` → `/parse/result` |
| **字段抽取** | 按 JSON Schema 从图文材料中抽取指定字段，返回结构化 JSON 结果及引用信息 | `/extract/submit` → `/extract/result` |

两个模块均支持**在线单文件**和**离线批量清单**两种提交模式。详见 [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) 和 [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md)。

> **注意**：字段抽取不支持音视频输入。如需处理音视频，请先使用文档解析模块，再将解析结果通过 `parsed_file_biz_id` 传给抽取接口复用（需在 7 天保留期内）。

---

## 服务地址与协议

```
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

- 仅支持 **HTTPS**，不支持 HTTP。
- 请求体和响应体均为 **JSON**（UTF-8）。
- 所有接口使用 **POST** 方法。

完整协议约定见 [API 概览](../../raw/application-api-reference/api-overview.md)。

---

## 认证

使用百炼 API Key（以 `sk-` 开头）进行鉴权，每个请求需携带以下 Header：

| Header | 值 |
|--------|----|
| `Authorization` | `Bearer $DASHSCOPE_API_KEY` |
| `Content-Type` | `application/json` |

建议将 API Key 存入环境变量，不要硬编码到代码仓库中。RAM 子账号需获得相应权限授权后方可调用。详细获取与安全建议见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

---

## 异步调用流程

所有任务遵循统一的异步模式：

1. **提交任务** — 调用 `/parse/submit` 或 `/extract/submit`，获得 `biz_id`（在线）或 `biz_id_list`（离线）。
2. **轮询结果** — 使用 `biz_id` 调用对应的 `/result` 接口。`data.status` 为 `init` 或 `processing` 时继续轮询（建议带退避上限），为 `success` 时读取结果，为 `failed` 时按错误码处理。
3. **拉取全量分片**（仅文档解析）— 任务成功后，通过 `step_start` / `step_size` 分批或一次性拉取 `layouts`（文档）或 `segments`（音视频）。全部取完后响应才返回 `output_format_result`（含 Markdown 下载 URL）。

离线批量任务需对每个子任务的 `biz_id` 独立执行上述流程。

---

## 关键参数速查

### 提交解析任务 (`/parse/submit`)

| 参数 | 说明 |
|------|------|
| `file_url` | 在线单文件 URL，与 `batch_job_url` 二选一 |
| `batch_job_url` | 离线批量清单 URL（JSON 数组，≤200 条子任务） |
| `config_id` | 已保存的配置 ID；与内联 `processing` 同时存在时，内联优先 |
| `processing.doc_processing_config` | 文档配置：`page_index`（页码范围）、`head_foot`（页眉页脚）、`layout_position`（坐标）、`image_caption`（图片描述） |
| `processing.media_processing_config` | 音视频配置：人声分离、剧情解析、抽帧模式与帧率等 |
| `output.output_file_format` | 输出格式，可选 `markdown` |
| `output.layout_table_format` | 表格格式，可选 `markdown` / `html` |

完整参数表见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。

### 提交抽取任务 (`/extract/submit`)

| 参数 | 说明 |
|------|------|
| `file_url` / `parsed_file_biz_id` / `batch_job_url` | 三选一：原始文件、已有解析结果、批量清单 |
| `processing.extract_processing_config.extract_schema` | JSON Schema 对象，定义要抽取的字段结构（内联配置时必填） |
| `processing.extract_processing_config.citation_required` | 是否返回引用信息，默认 `true` |
| `processing.extract_processing_config.allow_inference` | 是否允许推断，默认 `false` |

完整参数表见 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)。

### 查询解析结果 (`/parse/result`)

| 参数 | 说明 |
|------|------|
| `biz_id` | 必填，提交接口返回的任务 ID |
| `step_start` / `step_size` | 分片窗口控制。任务成功后 `successful_parsing_num` 即为总条数，可一次性拉取 |

返回字段包括 `status`、`layouts`、`segments`、`output_format_result` 等，详见 [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md)。

### 查询抽取结果 (`/extract/result`)

返回 `extract_result_json`（按 Schema 生成的结构化结果）和 `fields`（字段级详情，含 `status`、`value`、`citations` 引用坐标等），详见 [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md)。

---

## 限制与注意事项

### 文件限制

- 单个文档：**≤1.5 万页**且 **≤1 GB**（PDF、Word 等）。
- 单张图片：**≤20 MB**。
- 离线批量：单次请求 **≤200 条**子任务，超出部分不处理；承诺提交后 **7×24 小时**内完成。

### 解析结果保留期

> **注意**：[ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) 中 `ParseResultExpired` 的描述提到"30-day retention period"，而 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 明确要求复用的解析结果在 **7 天保留期**内。两处表述存在差异，实际使用时建议以 7 天为安全边界，及时消费解析结果。

### 其他要点

- `config_id` 与内联 `processing` 同时传递时，**内联参数优先生效**。
- 离线业务所有子任务共用一个配置，不支持单次请求内各子任务单独配置。
- 在线与离线业务计费逻辑不同，每个离线子任务独立计费。
- 收到 `ResultNotReady`（HTTP 409）时任务尚未完成，应继续轮询而非视为失败。
- `FileDownloadFailed` 不可重试，需修复文件 URL；`FileDownloadTimeout` 可重试。

完整错误码列表与处理建议见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

## 来源文档

- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)



