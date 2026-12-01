# qwen mt translation models

Qwen MT 翻译模型系列是百炼平台提供的多模态机器翻译能力集合，覆盖纯文本、图像、文档（PDF/DOCX/PPTX等）及音频等多种输入格式。该系列包含专用图像翻译模型（`qwen-mt-image`）、通用文本翻译模型（`qwen-mt-plus`）和统一多模态翻译模型（`qwen-mt-uni`），均支持术语干预、领域提示与敏感词过滤等生产级功能。所有模型均通过 DashScope API 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，需配置有效的 Workspace ID 与 API Key。

## 支持的模型/功能

- **`qwen-mt-image` 与 `qwen-mt-image-2.0`**：专用于图像翻译，支持中、英、日、韩、西、法等 55 种语言互译；`qwen-mt-image-2.0` 支持任意语种对，而 `qwen-mt-image` 仅支持源或目标语种至少有一项为中文或英文 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)。  
- **`qwen-mt-plus`**：面向纯文本的高性能翻译模型，支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，提供术语干预（`terms`）、翻译记忆（`tm_list`）等高级功能 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。  
- **`qwen-mt-uni`**：全模态统一模型，支持文本、图片、PDF、DOCX、PPTX、XLSX、HTML、Markdown、MP3、WAV 等十余种格式输入，并自动识别模态、路由处理、保形重构输出 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。  

> **注意**：文档 1 中 `qwen-mt-image` 的语种限制（“不支持非中/英语种间直译”）与文档 3 中 `qwen-mt-uni` 对图像的处理能力存在功能重叠但边界模糊。实际使用中，若需跨小语种图像翻译（如日→韩），应优先选用 `qwen-mt-uni` 或 `qwen-mt-image-2.0`，而非 `qwen-mt-image`。

## 关键参数

| 参数 | 类型 | 必选性 | 说明 |
|------|------|--------|------|
| `model` | `string` | 必选 | 模型名：`qwen-mt-image` / `qwen-mt-image-2.0` / `qwen-mt-plus` / `qwen-mt-uni` |
| `source_lang` | `string` | 条件必选 | 源语言代码（如 `zh`, `en`, `ja`）或 `auto`；`qwen-mt-plus` 和 `qwen-mt-uni` 支持自动检测，`qwen-mt-image` 需显式指定 |
| `target_lang` | `string` | 必选 | 目标语言代码或全称（大小写不敏感），不可与 `source_lang` 相同 |
| `input.image_url`（图像） / `input.fileUrl`（多模态） / `input.source_texts`（文本） | `string` 或 `array<string>` | 三者择一 | 图像 URL 需公网可访问、无中文字符；文件 URL 同样受限；文本数组支持批量保序翻译 |
| `ext.domainHint` | `string` | 可选 | **仅支持英文**，最多 200 单词，用于引导领域风格（如电商客服、技术文档） |
| `ext.sensitives` | `array<string>` | 可选 | 敏感词列表，**区分大小写**，完全匹配时保留原文且不送入模型；单次请求 ≤50 项 |
| `ext.terminologies`（`qwen-mt-image`） / `ext.glossary`（`qwen-mt-uni`） / `translation_options.terms`（`qwen-mt-plus`） | `array<object>` | 可选 | 术语干预：`{ "src": "...", "tgt": "..." }`；`qwen-mt-uni` 最多支持 100 组，`qwen-mt-image` 建议 ≤50 组 |

## 使用方式

- **同步调用**（适合文本、小图、短音频）：  
  - `qwen-mt-image` / `qwen-mt-image-2.0`：`POST /api/v1/services/aigc/image2image/image-synthesis`  
  - `qwen-mt-plus`（OpenAI 兼容）：`POST /compatible-mode/v1/chat/completions`，传 `translation_options` 字段  
  - `qwen-mt-uni`：`POST /api/v1/services/aigc/multimodal-generation/generation`  
  - 所有同步调用均直接返回结果（文本内容或译后文件 URL），无需轮询。  

- **异步调用**（适合大文档、长音频、高并发）：  
  - 在请求头添加 `X-DashScope-Async: enable`，其余参数与同步一致；  
  - 首次响应返回 `task_id`，后续通过 `GET /api/v1/tasks/{task_id}` 轮询；  
  - `qwen-mt-image` **必须使用异步模式**（文档 1 明确指出：“`qwen-mt-image` 模型必须设置此请求头”），而 `qwen-mt-image-2.0` 和 `qwen-mt-uni` 同步/异步均可。  

- **地域与域名**：  
  推荐使用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），而非旧版 `dashscope.aliyuncs.com`；各地域 base_url 不同，详见 [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。

## 限制和注意事项

- **输入限制**：  
  - 图像：宽高 15–8192 px，宽高比 1:10 至 10:1，格式 JPG/JPEG/PNG/BMP/WEBP/TIFF，≤100 MB；  
  - 文档：PDF/DOCX/PPTX/XLSX ≤100 MB 且 ≤200 页；  
  - 音频：MP3/WAV，时长 3 秒–60 分钟；  
  - 所有 URL 不得含中文字符。  

- **术语与敏感词**：  
  - `qwen-mt-image` 的 `terminologies` 与 `qwen-mt-uni` 的 `glossary` 功能等价，但字段名与最大数量不同（前者未明示上限，后者明确 ≤100）；  
  - `sensitives` 在所有模型中均为**完全匹配 + 区分大小写**，行为一致。  

- **输出差异**：  
  - `qwen-mt-image` 输出为 JPG 图像 URL（24 小时有效期）；  
  - `qwen-mt-plus` 输出为纯文本字符串（`completion.choices[0].message.content`）；  
  - `qwen-mt-uni` 输出结构化：`output.Data.TranslatedTexts`（文本）或 `output.Data.TranslatedFileUrl`（文件），并附带细粒度 token 用量（`input_tokens_details`）。  

> **注意**：文档 1 中 `qwen-mt-image` 的响应体字段为 `output.image_url`，而文档 3 中 `qwen-mt-uni` 的图像响应为 `output.Data.TranslatedFileUrl`，二者路径不兼容，客户端需按模型分别解析。

## 来源文档

- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)


