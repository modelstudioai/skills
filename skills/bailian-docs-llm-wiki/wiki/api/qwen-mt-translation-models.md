# qwen mt translation models

Qwen-MT 系列是百炼平台提供的多模态翻译模型族，覆盖纯文本、图像及混合模态（文档/音频）的端到端翻译任务。模型基于 Qwen 大语言模型深度优化，支持高保真语义转换与格式还原。所有接口均提供 DashScope 原生 API 及 OpenAI 兼容模式，适用于本地集成与云上服务调用。

## 支持的模型与功能

- **Qwen-MT**：纯文本翻译，支持 100+ 语种对，含领域自适应（如科技、法律、医疗）和术语强制保留能力。  
- **Qwen-MT-Image**：图片翻译，自动识别图文结构（如表格、多栏排版），输出带原始布局信息的翻译结果；支持 PNG/JPEG/PDF 图片输入。  
- **Qwen-MT-Uni**：全模态翻译，统一处理文本、PDF/Word 文档、图片、MP3/WAV 音频（需先转写为文本），输出结构化翻译结果（含元数据与置信度）。  
详细能力对比见 [原文标题](../../raw/model-api-reference/qwen-mt-translation-models.md)。

## 关键参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `source_language` / `target_language` | string | 必填，ISO 639-1 代码（如 `"zh"`, `"en"`）；`Qwen-MT-Uni` 支持自动检测源语言（设为 `"auto"`） |
| `preserve_format` | boolean | 默认 `true`；仅 `Qwen-MT-Image` 和 `Qwen-MT-Uni` 有效，控制是否保留原始段落/列表/表格结构 |
| `glossary` | object | 可选，用于注入术语表（key-value 形式），生效于全部三类模型；格式详见 [原文标题](../../raw/model-api-reference/qwen-mt-translation-models.md) |
| `audio_transcribe_options` | object | 仅 `Qwen-MT-Uni` 支持，配置语音转写精度与方言适配（如 `"language": "zh-CN", "dialect": "cantonese"`） |

> **注意**：`Qwen-MT-Uni` 的 `audio_transcribe_options` 在 [原文标题](../../raw/model-api-reference/qwen-mt-translation-models.md) 中未列出完整字段，实际可用字段以 DashScope SDK v3.2.0+ 文档为准。

## 使用方式

1. **API 调用**（DashScope 原生）：
   ```bash
   curl -X POST "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-translation/qwen-mt" \
     -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
           "input": {"text": "Hello world"},
           "parameters": {"source_language": "en", "target_language": "zh"}
         }'
   ```

2. **OpenAI 兼容模式**（仅 `Qwen-MT`）：
   ```python
   from openai import OpenAI
   client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1", api_key="sk-xxx")
   response = client.chat.completions.create(
       model="qwen-mt",
       messages=[{"role": "user", "content": "Translate to Chinese: Hello world"}]
   )
   ```

3. **SDK 调用**（推荐）：使用 `dashscope 1.20.0+`，各模型对应 `MultimodalTranslation` 子类（`QwenMt`, `QwenMtImage`, `QwenMtUni`），示例见 [原文标题](../../raw/model-api-reference/qwen-mt-translation-models.md)。

## 限制和注意事项

- 输入长度限制：`Qwen-MT` 单次请求 ≤ 8,192 tokens；`Qwen-MT-Image` 图片分辨率 ≤ 4096×4096 px；`Qwen-MT-Uni` PDF 页数 ≤ 50 页或总大小 ≤ 20 MB。
- 不支持实时流式响应（`stream=true` 无效），所有模型均为同步返回。
- `Qwen-MT-Uni` 处理音频时，若 `audio_transcribe_options.language` 未显式指定，将默认使用 `source_language` 值——该行为与 [原文标题](../../raw/model-api-reference/qwen-mt-translation-models.md) 中“自动检测”的描述存在不一致，建议始终显式设置。

## 来源文档

- [翻译模型](../../raw/model-api-reference/qwen-mt-translation-models.md)


