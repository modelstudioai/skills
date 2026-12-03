# qwen mt translation models

Qwen MT 翻译模型系列是阿里云百炼平台提供的多模态机器翻译能力，覆盖文本、图像、文档及音频等多种输入形式。该系列包含专用图像翻译模型（`qwen-mt-image`）、通用文本翻译模型（`qwen-mt-plus`）和统一多模态翻译模型（`qwen-mt-uni`），支持高保真语义还原与格式保留。所有模型均通过 DashScope API 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，适用于本地化、内容出海、技术文档翻译等场景。

## 支持的模型与功能

- **`qwen-mt-image` / `qwen-mt-image-2.0`**：专注图像翻译，可识别并翻译图像中文字，精准还原排版。`qwen-mt-image-2.0` 支持 55 种语言互译；`qwen-mt-image` 仅支持源或目标语种至少有一项为中文或英文的组合（如日→中、英→法），不支持非中/英语种直译（如日→韩）[原文标题](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)。  
- **`qwen-mt-plus`**：纯文本翻译模型，通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，支持术语干预（`terms`）、翻译记忆（`tm_list`）和领域提示（`domainHint`），适用于技术文档、对话等结构化文本场景 [原文标题](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)。  
- **`qwen-mt-uni`**：全模态统一模型，支持文本（`source_texts`）、PDF/DOCX/PPTX/XLSX/TXT/HTML/Markdown、图像（JPG/PNG）、音频（MP3/WAV）等输入，自动识别模态并执行端到端翻译与格式重构 [原文标题](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。  

> **注意**：文档 1 中 `qwen-mt-image` 的语种限制描述（“不支持在非中/英语种之间直接翻译”）与文档 3 中 `qwen-mt-uni` 的能力存在明显差异——后者明确支持任意语种对的图像/文档翻译（如日→韩），且未复现该限制。开发者应以 `qwen-mt-uni` 为准用于跨语种直译需求；`qwen-mt-image` 仅作历史兼容模型使用。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | `string` | ✅ | 固定值：`qwen-mt-image-2.0`、`qwen-mt-image`、`qwen-mt-plus` 或 `qwen-mt-uni` |
| `source_lang` | `string` | ⚠️ 条件必填 | 源语言代码（如 `zh`、`en`）或 `auto`（自动检测）。`qwen-mt-uni` 和 `qwen-mt-plus` 可省略；`qwen-mt-image` 必须提供。 |
| `target_lang` | `string` | ✅ | 目标语言代码或全称（大小写不敏感），如 `ko`、`Korean`。所有模型均强制要求。 |
| `input.fileUrl` / `input.source_texts` | `string` / `array<string>` | ✅（二选一） | `qwen-mt-uni` 专用：URL（PDF/DOCX/IMG/AUDIO）或纯文本数组；`qwen-mt-image` 仅支持 `image_url`；`qwen-mt-plus` 通过 `messages` 传入文本。 |
| `ext.domainHint` | `string` | ❌ | 英文领域提示（≤200 单词），影响译文风格。三者均支持，但**仅接受英文**。 |
| `ext.sensitives` | `array<string>` | ❌ | 敏感词列表（区分大小写），匹配时保留原文不翻译。`qwen-mt-image` 和 `qwen-mt-uni` 均支持，上限 50 项。 |
| `ext.terminologies` / `ext.glossary` | `array<object>` | ❌ | 术语干预：`qwen-mt-image` 使用 `terminologies`（字段 `src`/`tgt`），`qwen-mt-uni` 使用 `glossary`（同结构），`qwen-mt-plus` 使用 `terms`（字段 `source`/`target`）。 |

## 使用方式

- **同步调用**（推荐小文件/短文本）：  
  - `qwen-mt-image`：`POST /api/v1/services/aigc/image2image/image-synthesis`（需 `X-DashScope-Async` 头**不设置**）  
  - `qwen-mt-uni`：`POST /api/v1/services/aigc/multimodal-generation/generation`（同上）  
  - `qwen-mt-plus`：`POST /compatible-mode/v1/chat/completions`（[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)），需在 `extra_body.translation_options` 中传参。  

- **异步调用**（推荐大文件/长音频）：  
  所有模型均支持，只需在请求头添加 `X-DashScope-Async: enable`，返回 `task_id` 后轮询 `/v1/tasks/{task_id}`（`qwen-mt-uni`）或 `/v1/tasks/{task_id}/result`（`qwen-mt-image`）。  
  > **注意**：文档 1 明确指出 `qwen-mt-image` **必须**设置 `X-DashScope-Async: enable`（即不支持同步），但实际 `qwen-mt-image-2.0` 支持同步。此为文档过时表述，应以 `qwen-mt-image-2.0` 的同步能力为准。

- **地域与 Endpoint**：  
  所有模型均支持华北2（北京）、新加坡、美国（弗吉尼亚）等地域，Endpoint 格式统一为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com`。务必替换 `{WorkspaceId}` 并配置 `DASHSCOPE_API_KEY` 环境变量。

## 限制和注意事项

- **输入限制**：  
  - 图像：宽高 15–8192 px，宽高比 1:10 至 10:1，格式 JPG/JPEG/PNG/BMP/WEBP/TIFF，大小 ≤100 MB（`qwen-mt-image` 和 `qwen-mt-uni` 一致）。  
  - 文档/音频：单文件 ≤100 MB，PDF ≤200 页，音频时长 3 秒–60 分钟（`qwen-mt-uni` 专属）。  
  - URL：禁止含中文字符，需公网可访问。  

- **语种与功能差异**：  
  - `qwen-mt-image` 不支持 `qwen-mt-uni` 的文档/音频能力，且语种直译受限；`qwen-mt-plus` 仅支持文本，无格式保留。  
  - `qwen-mt-uni` 是当前主力模型，覆盖全部模态与语种组合，建议新项目优先选用。  

- **术语与敏感词**：  
  - `qwen-mt-image` 的 `terminologies` 与 `qwen-mt-uni` 的 `glossary` 字段名不同但结构相同；`qwen-mt-plus` 的 `terms` 字段名不同，且 `source`/`target` 键名与前两者不一致（`src`/`tgt`）。  
  - 所有模型的 `sensitives` 均区分大小写，且为**完全匹配**（非子串匹配）。  

- **输出格式**：  
  - `qwen-mt-image` 输出 JPG 图像 URL（有效期 24 小时）；  
  - `qwen-mt-uni` 输出 `TranslatedFileUrl`（文档/图像/音频）或 `TranslatedTexts`（文本），格式与输入严格对应；  
  - `qwen-mt-plus` 输出纯文本字符串（`completion.choices[0].message.content`）。

## 来源文档

- [千问-图像翻译API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-image-api.md)
- [Qwen-MT API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-api.md)
- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)


