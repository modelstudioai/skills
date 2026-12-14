# parse api overview

ParseX API 提供基于 DashScope 网关的文档解析与结构化信息抽取服务，支持将 PDF、Word、图片及音视频转换为 Markdown 或 JSON 格式。所有接口均采用异步调用模式，通过提交任务获取 `biz_id`，随后轮询查询结果直至任务完成。本文档概述了 API 的基础协议、认证方式、核心功能模块及关键限制。

## 基础协议与认证

### 服务地址与协议
所有 ParseX 接口统一使用以下 HTTPS 端点，路径前缀为 `/api/v2/apps/parse-x`：
```bash
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```
- **方法**：所有接口均使用 `POST` 方法。
- **格式**：请求体和响应体均为 JSON 格式，字符集 UTF-8。
- **安全**：仅支持 HTTPS，不支持 HTTP。

### 认证方式
API 采用百炼 **API Key** 进行鉴权。开发者需在控制台获取以 `sk-` 开头的 `DASHSCOPE_API_KEY`，并在每个请求的 Header 中携带：
```http
Authorization: Bearer $DASHSCOPE_API_KEY
Content-Type: application/json
```
> **注意**：RAM 子账号需获得相应权限授权后方可调用。建议将 API Key 存储在环境变量中，避免硬编码在代码仓库里。详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 核心功能模块

ParseX API 主要包含两大功能模块：**文档解析**和**字段抽取**。两者均遵循“提交任务 -> 获取 ID -> 轮询结果”的异步流程。

### 1. 文档解析 (Document Parsing)
用于将非结构化文档（PDF, Word, 图片）或多媒体文件（音频, 视频）转换为可读的结构化内容（如 Markdown）。

- **输入类型**：支持在线单文件和离线批量清单。
- **输出格式**：目前主要支持 `markdown` 格式，可配置表格输出样式（Markdown 或 HTML）。
- **特殊能力**：
    - **文档**：支持页眉页脚解析、坐标返回、图片描述生成。
    - **音视频**：支持人声分离、剧情解析、摘要生成及自定义抽帧策略。
- **详细参数**：参见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md)。

### 2. 字段抽取 (Field Extraction)
用于根据定义的 JSON Schema，从图文材料中精准提取指定字段的信息。

- **输入来源**：支持直接传入文件 URL，或复用此前已完成的解析任务结果（`parsed_file_biz_id`）。
- **Schema 定义**：必须提供标准的 JSON Schema 对象来定义需要抽取的字段结构。
- **结果特性**：返回结构化 JSON 数据，并可选包含引用信息（Citations），标明数据来源的具体页码和坐标。
- **限制**：**抽取接口不支持音视频输入**，仅适用于文档和图片。详见 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)。

## 关键参数说明

在调用提交接口时，以下参数对处理逻辑有重要影响：

| 参数 | 说明 | 注意事项 |
| :--- | :--- | :--- |
| `file_url` / `batch_job_url` | 文件来源 | 二者互斥。`file_url` 用于在线实时任务；`batch_job_url` 指向 JSON 数组格式的离线批量任务清单。 |
| `config_id` / `processing` | 处理配置 | 若同时提供，内联 `processing` 配置优先生效。离线批量任务中，所有子任务共用同一配置。 |
| `parsed_file_biz_id` | 复用解析结果 | 仅在抽取任务中使用。复用的解析结果必须在 **7 天保留期** 内，且类型匹配。 |
| `output.oss_config` | OSS 输出 | 若需将结果写入客户自有 OSS Bucket，需提供完整的 AccessKey 和 Endpoint 信息。 |

## 异步调用流程与状态管理

所有任务提交后返回 `biz_id`（在线）或 `biz_id_list`（离线）。调用方需使用对应的结果查询接口轮询状态。

1.  **提交任务**：调用 `/parse/submit` 或 `/extract/submit`。
2.  **轮询状态**：调用 `/parse/result` 或 `/extract/result`，检查 `data.status`。
    -   `init` / `processing`：任务进行中，继续轮询。
    -   `success`：任务成功，读取结果。
    -   `failed`：任务失败，结合错误码排查。
3.  **获取结果**：
    -   **解析结果**：当 `status` 为 `success` 时，可通过 `step_start` 和 `step_size` 分页拉取 `layouts` 或 `segments`，或直接获取 `output_format_result` 中的文件 URL。
    -   **抽取结果**：当 `status` 为 `success` 时，直接读取 `extract_result_json` 和 `fields` 数组。

> **注意**：对于离线批量任务，需对列表中的每个子任务独立执行上述轮询流程。部分子任务可能因参数错误单独失败，不影响其他子任务的处理。

## 限制与常见错误

### 文件大小与数量限制
- **单个文档**：最大支持 1 GB，页数上限 1.5 万页。
- **单张图片**：最大支持 20 MB。
- **离线批量任务**：单次请求最多支持 200 个子任务，超过部分不处理。

### 结果保留期
- **解析结果**：默认保留 **30 天**。超过期限后调用结果接口会报错 `ParseResultExpired`。
- **复用解析结果**：若在抽取任务中复用解析结果，该结果必须在 **7 天** 内有效，否则报错 `ParseResultNotReusable`。

> **矛盾提示**：[API 概览](../../raw/application-api-reference/api-overview/api-overview.md) 中提到解析结果保留期为 30 天，而 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) 中强调复用解析结果需在 7 天内。请开发者注意区分“原始解析结果的存储有效期”与“跨任务复用时的时效性要求”，建议在解析完成后尽快发起抽取请求。

### 常见错误码处理
- **`ResultNotReady` (409)**：任务尚未完成，请使用原 `biz_id` 继续轮询。
- **`FileDownloadFailed` (400)**：文件下载失败，通常不可重试，请检查 URL 有效性。
- **`UnsupportedFileType` (400)**：抽取任务尝试传入音视频文件，请改用解析任务或转换文件格式。
- **`InvalidSchema` (400)**：抽取任务的 JSON Schema 格式无效，请校验 Schema 语法。

更多错误详情及处理建议，请参考 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

## 来源文档

- [API 概览](../../raw/application-api-reference/api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/api-overview)
- [认证](../../raw/application-api-reference/api-overview/authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/authentication)
- [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/errors)
- [文档解析 API](../../raw/application-api-reference/api-overview/document-parsing.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/document-parsing)
- [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-submit)
- [查询解析结果](../../raw/application-api-reference/api-overview/document-parsing/parse-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-result)
- [字段解析 API](../../raw/application-api-reference/api-overview/field-extraction.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/field-extraction)
- [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-submit)
- [查询抽取结果](../../raw/application-api-reference/api-overview/field-extraction/extract-result.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-result)


