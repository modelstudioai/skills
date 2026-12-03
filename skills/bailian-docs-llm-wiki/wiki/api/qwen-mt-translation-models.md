# qwen mt translation models

Qwen MT 翻译模型系列是百炼平台提供的多模态机器翻译能力集合，覆盖文本、图像、文档及音频等输入形态。该系列包含专用图像翻译模型（`qwen-mt-image`/`qwen-mt-image-2.0`）、通用文本翻译模型（`qwen-mt-plus`）和全模态统一翻译模型（`qwen-mt-uni`），均支持术语干预、领域提示与敏感词过滤等生产级功能。所有模型均通过 DashScope API 或 [OpenAI 兼容接口](../concepts/openai-compatibility.md)调用，需配置有效的 Workspace ID 与 API Key。

## 支持的模型与功能

- **`qwen-mt-image` 与 `qwen-mt-image-2.0`**：专用于图像翻译，支持中、英、日、韩、西、法等 55 种语言互译；`qwen-mt-image-2.0` 支持任意语种对直译，而 `qwen-mt-image` 要求源或目标语种至少为中文或英文（详见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)）。
- **`qwen-mt-plus`**：文本翻译专用模型，通过 [OpenAI 兼容接口](../concepts/openai-compatibility.md)调用，支持术语干预（`terms`）、翻译记忆（`tm_list`）及自动语种检测（`source_lang: "auto"`）。
- **`qwen-mt-uni`**：统一多模态翻译模型，支持 PDF/DOCX/PPTX/XLSX/TXT/HTML/MD/图像/音频等 12+ 种格式输入，输出保持原始格式；同时支持同步与异步两种调用模式，适用于从短文本到长文档/音频的全场景（详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)）。

> **注意**：文档 1 中 `qwen-mt-image` 的语种限制描述（“不支持非中/英语种间直译”）与文档 3 中 `qwen-mt-uni` 对图像输入的支持能力存在功能重叠但边界模糊。实际使用中，若需跨小语种图像翻译且要求高保真排版，应优先选用 `qwen-mt-uni`；若仅需轻量图像翻译且部署在华北2地域，`qwen-mt-image-2.0` 仍为推荐选项。

## 关键参数

| 参数 | 类型 | 是否必选 | 说明 |
|------|------|----------|------|
| `model` | `string` | 是 | 模型名：`qwen-mt-image-2.0`、`qwen-mt-image`、`qwen-mt-plus` 或 `qwen-mt-uni` |
| `input.source_lang` | `string` | 否（`qwen-mt-uni` 可选，`qwen-mt-plus` 和 `qwen-mt-image` 为必选） | 源语言代码或全称（如 `"zh"`、`"Chinese"`），`"auto"` 表示自动检测 |
| `input.target_lang` | `string` | 是 | 目标语言代码或全称（如 `"en"`、`"English"`） |
| `input.fileUrl` / `input.source_texts` | `string` / `array<string>` | 二选一 | `qwen-mt-uni` 必须提供其一：URL 或纯文本（数组支持批量） |
| `input.image_url` | `string` | 是（仅 `qwen-mt-image*`） | 图像公网 URL，格式限 JPG/JPEG/PNG/BMP/WEBP/TIFF 等（详见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)） |
| `ext.domainHint` | `string` | 否 | 英文领域提示（≤200 单词），影响译文风格，**仅支持英文** |
| `ext.sensitives` | `array<string>` | 否 | 敏感词列表（区分大小写，最多 50 个），完全匹配时保留原文不翻译 |
| `ext.terminologies` / `ext.glossary` | `array<object>` | 否 | 术语干预：`qwen-mt-image*` 用 `terminologies`，`qwen-mt-uni` 用 `glossary`，`qwen-mt-plus` 用 `terms`；字段均为 `{src: "...", tgt: "..."}` |

## 使用方式

- **同步调用**（适合文本、小图、短音频）：
  - `qwen-mt-image*`：`POST /api/v1/services/aigc/image2image/image-synthesis`
  - `qwen-mt-uni`：`POST /api/v1/services/aigc/multimodal-generation/generation`
  - `qwen-mt-plus`（OpenAI 兼容）：`POST /compatible-mode/v1/chat/completions`，需在 `extra_body.translation_options` 中传参
- **异步调用**（适合大文档、长音频）：
  - 所有模型均支持，在请求头添加 `X-DashScope-Async: enable`，响应返回 `task_id`，再轮询 `/api/v1/tasks/{task_id}` 获取结果。
  - > **注意**：文档 1 明确指出 `qwen-mt-image` **必须**设置 `X-DashScope-Async: enable`，否则报错；而 `qwen-mt-image-2.0` 和 `qwen-mt-uni` 同步/异步均可，`qwen-mt-plus` 仅支持同步（OpenAI 接口无原生异步机制）。
- **地域与 Endpoint**：
  - 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
  - 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
  - 美国（弗吉尼亚）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`
  - [OpenAI 兼容接口](../concepts/openai-compatibility.md)路径为 `/compatible-mode/v1/chat/completions`；原生 DashScope 接口路径见各模型文档。

## 限制和注意事项

- **文件限制**：图像/文档/音频单文件 ≤100 MB；PDF/DOCX/PPTX ≤200 页；音频时长 3 秒–60 分钟；图像尺寸 15–8192 像素，宽高比 1:10 至 10:1。
- **URL 要求**：所有 `fileUrl` / `image_url` 必须为公网可访问 HTTPS/HTTP 地址，**URL 中不能含中文字符**。
- **术语与敏感词**：`qwen-mt-image*` 的 `terminologies` 和 `sensitives` 区分大小写；`qwen-mt-uni` 的 `glossary` 当前作为 Prompt 注入，不保证 100% 强制替换。
- **兼容性**：`qwen-mt-image` 的旧参数 `skipImgSegment` 已被 `imageSegment` 替代，但仍兼容；新项目请统一使用 `imageSegment`（详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)）。
- **计费差异**：`qwen-mt-plus` 按请求次数计费；`qwen-mt-uni` 按 `input_tokens` 计费（含 document/audio/image tokens 细分）；`qwen-mt-image*` 按图像数量计费（`usage.image_count`）。

## 来源文档

- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)


