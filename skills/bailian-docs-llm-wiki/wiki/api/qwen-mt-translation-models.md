# qwen mt translation models

Qwen-MT-Uni 是百炼平台提供的全模态机器翻译模型，支持文本、图片、音频及多种文档格式（PDF/DOCX/PPTX/XLSX/HTML/MD 等）的一体化高保真翻译。它通过统一的模态识别、智能路由与原格式重构能力，在保持原始排版与结构的前提下完成跨语言转换。该模型提供同步与异步两种调用模式，适配从短文本到长文档/音频的多样化生产场景。详细协议规范请参见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)。

## 支持的模型与功能

- **唯一公开模型**：当前仅开放 `qwen-mt-uni` 模型，无其他子型号或变体。
- **全模态输入支持**：文本（`str` / `list[str]`）、PDF、DOCX、PPTX、XLSX、TXT、HTML、Markdown、PNG/JPG、MP3/WAV。
- **双模式执行**：
  - **同步调用**：适用于文本、小图、短音频（≤30s），请求后直接返回结果（`output.Data`）或译后文件 URL。
  - **异步调用**：需在请求头添加 `X-DashScope-Async: enable`，返回 `task_id` 后轮询查询，适用于大文档（≤200页）、长音频（3s–60min）等耗时任务。
- **格式保真输出**：输入 PDF → 输出 PDF；输入 DOCX → 输出 DOCX；输入 JPG → 输出 JPG（含 OCR+翻译+图像重绘）；输入 MP3 → 输出 MP3（含 ASR+TTS 翻译流水线）。

> **注意**：原始文档中未提及 `qwen-mt-base` 或 `qwen-mt-pro` 等衍生模型名称，所有功能均归属 `qwen-mt-uni`。若其他内部文档存在此类命名，请以本 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 为准。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | `string` | ✅ | 固定为 `"qwen-mt-uni"` |
| `input.fileUrl` | `string` | ⚠️ 条件必填 | 可访问的 HTTPS URL（不含中文字符），服务端自动识别模态类型；与 `source_texts` 二选一。 |
| `input.source_texts` | `string \| string[]` | ⚠️ 条件必填 | 文本批量翻译，保持输入顺序与数组形状；与 `fileUrl` 二选一。 |
| `input.target_lang` | `string` | ✅ | 目标语言代码（如 `"en"`, `"ja"`, `"ko"`），详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 中语种列表。 |
| `input.source_lang` | `string` | ❌ | 源语言代码（如 `"zh"`），不填则自动识别。 |
| `input.ext.domainHint` | `string` | ❌ | 英文领域提示（≤200词），用于引导译文风格（如电商客服、技术文档）。**仅支持英文**。 |
| `input.ext.format_hint` | `string` | ❌ | 当 `fileUrl` 无后缀时显式指定格式（如 `"pdf"`、`"image"`）。 |
| `input.ext.sensitives` | `string[]` | ❌ | 敏感词列表（区分大小写，≤50项），匹配则保留原文不翻译。 |
| `input.ext.glossary` | `{src: string, tgt: string}[]` | ❌ | 术语表（≤100组），支持强制替换、保留原文、空目标等策略。 |
| `input.ext.config.imageSegment` | `boolean` | ❌ | **仅图像生效**：`true` 时跳过人物/Logo等主体区域文字翻译；默认 `false`（全文翻译）。 |

## 使用方式

### 同步调用（推荐用于文本/小文件）
```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen-mt-uni",
    "input": {
        "source_texts": ["Hello world", "Thank you very much"],
        "target_lang": "zh"
    }
}'
```
- 成功响应：顶层含 `output` 对象，结果在 `output.Data.TranslatedTexts`（文本）或 `output.Data.TranslatedFileUrl`（文件）。
- 失败响应：顶层含 `code` 和 `message` 字段（非 `output` 结构），详见 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 错误码章节。

### 异步调用（必需用于大文件/长音频）
1. **创建任务**（加请求头 `X-DashScope-Async: enable`）：
   ```bash
   curl --location '...' \
   --header 'X-DashScope-Async: enable' \
   --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
   --header 'Content-Type: application/json' \
   --data '{...}'  # 同步参数完全一致
   ```
   → 响应含 `output.task_id`（24 小时有效）。

2. **轮询结果**（使用 `task_id` 查询）：
   ```bash
   curl --location "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
   --header "Authorization: Bearer $DASHSCOPE_API_KEY"
   ```
   - 循环直到 `output.task_status == "SUCCEEDED"`；
   - 若 `output.Success == true`，结果在 `output.Data`；
   - 若 `output.Success == false`，错误原因在 `output.Code` / `output.Message`。

## 限制和注意事项

- **文件限制**：
  - 单文件 ≤ 100 MB；
  - PDF/DOCX/PPTX/XLSX ≤ 200 页；
  - 音频时长 3 秒 – 60 分钟；
  - URL 地址中**禁止含中文字符**；
  - `.doc` / `.ppt` 等旧格式需先转为 `.docx` / `.pptx`。
- **语言与内容**：
  - `domainHint` **仅支持英文**，中文提示将被忽略；
  - `sensitives` 匹配严格区分大小写与全字符串；
  - `glossary` 中 `tgt` 为空字符串（`""`）表示保留源词不翻译。
- **计费与用量**：
  - 按 `input_tokens` 计费，`usage.input_tokens_details` 细分 `document_tokens` / `image_tokens` / `audio_tokens` 等；
  - 图像/音频类输入 Token 消耗显著高于纯文本，建议预估用量。
- **安全与合规**：
  - 所有 `fileUrl` 必须为公网可读 HTTPS 资源；
  - 敏感词过滤在服务端执行，不依赖客户端逻辑。

> **注意**：异步任务 `task_id` 有效期为 24 小时，且**不可重复创建相同任务**——务必复用已有 `task_id` 轮询，避免资源浪费与状态冲突。此行为与部分旧版文档中“任务 ID 可多次提交”的描述矛盾，应以本 [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md) 为准。

## 来源文档

- [Qwen-MT-Uni API参考](../../raw/model-api-reference/qwen-mt-translation-models/qwen-mt-uni-api.md)


