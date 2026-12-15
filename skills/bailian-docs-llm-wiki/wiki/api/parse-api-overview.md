# parse api overview

ParseX API 提供基于 DashScope 网关的文档解析与结构化信息抽取服务，支持将 PDF、Word、图片及音视频转换为 Markdown 或 JSON 格式。该服务采用异步调用模式，开发者需先提交任务获取 `biz_id`，随后轮询查询接口直至任务完成。所有请求均通过 HTTPS 协议以 POST 方法发送，并使用百炼 API Key 进行鉴权。

## 核心功能与服务地址

ParseX API 主要包含两大功能模块：**文档解析**（Document Parsing）和 **字段抽取**（Field Extraction）。

*   **文档解析**：将非结构化文档（如 PDF、Word、图片）或音视频文件解析为布局信息、Markdown 文本或分段结果。
*   **字段抽取**：基于用户定义的 JSON Schema，从文档中精准提取指定字段的结构化数据。

所有接口统一使用以下服务地址前缀：
```bash
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```
具体路径包括 `/parse/submit`、`/parse/result`、`/extract/submit` 和 `/extract/result`。详见 [API 概览](../../raw/application-api-reference/api-overview.md)。

## 认证与安全

调用 ParseX API 必须携带有效的百炼 API Key。请在控制台获取以 `sk-` 开头的 `DASHSCOPE_API_KEY`，并在每个请求的 Header 中配置：

| Header | 必填 | 说明 |
| :--- | :--- | :--- |
| `Authorization` | 是 | `Bearer $DASHSCOPE_API_KEY` |
| `Content-Type` | 是 | `application/json` |

> **注意**：API Key 具有账号级权限，严禁硬编码在代码仓库中。建议通过环境变量管理密钥，并定期轮转以降低泄露风险。RAM 子账号需获得相应授权后方可调用。详见 [认证](../../raw/application-api-reference/api-overview/authentication.md)。

## 关键参数与使用方式

### 1. 提交任务 (Submit)

无论是解析还是抽取，提交任务时均需指定输入源和处理配置。

*   **输入源选择**：
    *   **在线单文件**：使用 `file_url` 参数。
    *   **离线批量任务**：使用 `batch_job_url` 参数，指向一个包含多个子任务信息的 JSON 数组 URL。离线业务单次最多支持 200 个子任务。
    *   **复用解析结果**（仅抽取）：使用 `parsed_file_biz_id` 引用之前已完成的解析任务 ID，避免重复解析。
*   **处理配置**：
    *   可通过 `config_id` 引用控制台保存的配置。
    *   或通过 `processing` 对象内联配置。若两者同时存在，`processing` 优先生效。
    *   **解析特有参数**：支持 `page_index`（页码范围）、`head_foot`（页眉页脚）、`layout_position`（坐标返回）以及音视频特有的 `enable_diarization`（人声分离）、`frame_extraction`（抽帧配置）等。
    *   **抽取特有参数**：必须提供 `extract_schema`（JSON Schema 定义），可选 `citation_required`（是否返回引用原文）和 `allow_inference`（是否允许推断）。

详见 [提交解析任务](../../raw/application-api-reference/api-overview/document-parsing/parse-submit.md) 和 [提交抽取任务](../../raw/application-api-reference/api-overview/field-extraction/extract-submit.md)。

### 2. 查询结果 (Result)

提交成功后，接口返回 `biz_id`（在线）或 `biz_id_list`（离线）。开发者需轮询对应的结果接口：

*   **状态判断**：检查响应中的 `data.status`。
    *   `init` / `processing`：任务进行中，继续轮询。
    *   `success`：任务完成，读取结果。
    *   `failed`：任务失败，结合错误码排查。
*   **分页拉取**：对于大文档，解析结果可能分片返回。使用 `step_start` 和 `step_size` 控制每次拉取的布局（layouts）或段落（segments）数量。当 `status` 为 `success` 且全部分片拉取完毕后，才会返回最终的 `output_format_result`（如 Markdown 文件 URL）。

## 限制与注意事项

在使用 ParseX API 时，请严格遵守以下限制，以避免任务失败：

1.  **文件大小与页数限制**：
    *   单个文档支持最大 1 GB，页数上限为 1.5 万页。
    *   单张图片支持最大 20 MB。
    *   超出限制将触发 `FileSizeExceeded` 或 `PageCountExceeded` 错误。
2.  **文件格式支持**：
    *   解析支持常见的 PDF、Word、图片及音视频格式。
    *   **抽取不支持音视频输入**，仅支持图文类文档。若尝试对音视频结果进行抽取，将返回 `UnsupportedFileType` 错误。
3.  **结果保留期**：
    *   解析结果默认保留 30 天。超过此期限后，复用解析结果或查询旧任务将返回 `ParseResultExpired` 错误。
    *   > **注意**：部分文档提及复用解析结果需在 7 天内有效，这与 30 天的通用保留期描述可能存在差异。建议在实际开发中以控制台最新配额说明为准，或在复用前确认任务状态。
4.  **错误处理**：
    *   `FileDownloadFailed` 通常不可重试，需检查 URL 有效性。
    *   `FileDownloadTimeout` 可重试。
    *   `ResultNotReady` 表示任务未完成，应继续轮询而非报错。
    *   详细错误码含义见 [ParseX API 错误码](../../raw/application-api-reference/api-overview/errors.md)。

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


