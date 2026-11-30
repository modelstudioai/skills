# qwen mt translation models

Qwen MT 翻译模型系列是百炼平台提供的多模态机器翻译能力，覆盖文本、图像、文档及音频等多种输入格式。该系列包含专用图像翻译模型（`qwen-mt-image`/`qwen-mt-image-2.0`）、通用文本翻译模型（`qwen-mt-plus`）和全模态统一模型（`qwen-mt-uni`），均支持术语干预、领域提示、敏感词过滤等生产级功能。所有模型均通过 DashScope API 或 [OpenAI 兼容接口](../concepts/openai-compatibility.md)调用，适用于本地化、内容出海、文档处理等场景。

## 支持的模型与功能

- **`qwen-mt-image` 与 `qwen-mt-image-2.0`**：专注图像翻译，支持中、英、日、韩、西、法等 55 种语言互译；`qwen-mt-image-2.0` 支持任意语种对直译，而 `qwen-mt-image` 要求源或目标语种至少为中文或英文（详见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)）。
- **`qwen-mt-plus`**：纯文本翻译模型，通过 [OpenAI 兼容接口](../concepts/openai-compatibility.md)调用，支持术语干预（`terms`）、翻译记忆（`tm_list`）和自动语种检测（`source_lang: "auto"`）。
- **`qwen-mt-uni`**：全模态统一模型，支持文本（`source_texts`）、PDF/DOCX/PPTX/XLSX/TXT/HTML/Markdown/图像/音频（`fileUrl`）等 12+ 种格式输入，输出保持原始格式（如 PDF → PDF、JPG → JPG），并统一返回 Token 用量统计（详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)）。

> **注意**：文档 1 中 `qwen-mt-image` 的语种限制（“不支持非中/英语种间直译”）与文档 3 中 `qwen-mt-uni` 的全语种支持能力存在定位差异，二者适用场景不同：前者专精图像排版保真，后者侧重模态统一与格式还原。开发者应按输入类型选择模型，而非跨模型比较语种范围。

## 关键参数

| 参数 | 类型 | 必选性 | 说明 |
|------|------|--------|------|
| `model` | `string` | ✅ | 固定值：`qwen-mt-image-2.0`、`qwen-mt-image`、`qwen-mt-plus` 或 `qwen-mt-uni` |
| `source_lang` | `string` | ⚠️ 条件必选 | 语种代码（如 `zh`/`en`）或 `auto`；`qwen-mt-uni` 和 `qwen-mt-plus` 可省略（自动检测），`qwen-mt-image` 系列必须显式指定（详见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)） |
| `target_lang` | `string` | ✅ | 目标语种代码或全称（如 `ko`/`Korean`），大小写不敏感 |
| `input.image_url`（图像模型） / `input.fileUrl`（`qwen-mt-uni`） / `input.source_texts`（`qwen-mt-uni` 文本） | `string` 或 `array<string>` | ✅（三者三选一） | 图像 URL（JPG/PNG 等）、文件公网 URL 或纯文本；URL 不得含中文字符 |
| `ext.domainHint` | `string` | ❌ | 英文领域提示，≤200 单词，用于引导译文风格（所有模型均支持） |
| `ext.sensitives` | `array<string>` | ❌ | 敏感词列表，**区分大小写**，完全匹配时保留原文不翻译；单次请求 ≤50 项 |
| `ext.terminologies`（`qwen-mt-image`） / `ext.glossary`（`qwen-mt-uni`） / `translation_options.terms`（`qwen-mt-plus`） | `array<object>` | ❌ | 术语干预：`{ "src": "...", "tgt": "..." }`；`qwen-mt-uni` 最多支持 100 组，其余模型建议 ≤50 组 |

## 使用方式

- **同步调用（推荐小负载）**：
  - `qwen-mt-image-*`：`POST /api/v1/services/aigc/image2image/image-synthesis`
  - `qwen-mt-uni`：`POST /api/v1/services/aigc/multimodal-generation/generation`
  - `qwen-mt-plus`（OpenAI 兼容）：`POST /compatible-mode/v1/chat/completions`，需在 `extra_body.translation_options` 中传参
- **异步调用（推荐大文件/长音频）**：
  - 所有模型均支持，只需在请求头添加 `X-DashScope-Async: enable`，获取 `task_id` 后轮询 `/api/v1/tasks/{task_id}`（`qwen-mt-uni`）或 `/api/v1/tasks/{task_id}/result`（图像模型）
- **地域与认证**：
  - 域名格式统一为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com`（如 `cn-beijing`、`ap-southeast-1`）
  - 请求头必须含 `Authorization: Bearer ${DASHSCOPE_API_KEY}` 和 `Content-Type: application/json`

## 限制和注意事项

- **格式与尺寸**：
  - 图像：宽高 15–8192 px，宽高比 1:10 至 10:1，格式支持 JPG/JPEG/PNG/BMP/WEBP/TIFF（`qwen-mt-image`）；`qwen-mt-uni` 仅支持 JPG/PNG（输出固定为 JPG）。
  - 文档/音频：单文件 ≤100 MB，PDF ≤200 页，音频时长 3 秒–60 分钟（`qwen-mt-uni`）。
- **语种兼容性**：
  - `qwen-mt-image` 模型不支持 `source_lang=ja` 且 `target_lang=ko` 这类非中/英语种直译；若需此类能力，请使用 `qwen-mt-uni` 或 `qwen-mt-plus`。
- **参数兼容性**：
  - `qwen-mt-image` 的旧参数 `skipImgSegment` 已被 `ext.config.imageSegment` 替代，虽仍兼容但**强烈建议迁移**（见 [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)）。
- **Token 计费**：
  - `qwen-mt-uni` 按 `input_tokens` 计费，并提供 `input_tokens_details`（含 `image_tokens`/`document_tokens` 等细分）；`qwen-mt-image` 和 `qwen-mt-plus` 按请求次数计费，无 Token 细分。

## 来源文档

- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)


