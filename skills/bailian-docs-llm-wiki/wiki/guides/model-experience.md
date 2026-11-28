# model experience

`model experience` 是百炼平台统一的模型调用抽象层，为开发者提供一致的 API 接口与参数语义，屏蔽底层模型类型（文本、视觉、语音等）和部署形态（SaaS/私有化）的差异。所有模型均通过 `/v1/chat/completions` 或 `/v1/embeddings` 等标准化端点接入，支持流式响应、工具调用、结构化输出等通用能力。详细设计目标见 [模型调用](../../raw/model-user-guide/model-experience.md)。

## 支持的模型与功能

- **文本生成**：支持 `qwen-max`、`qwen-plus`、`qwen-turbo` 等大语言模型，具备多轮对话、[函数调用](../concepts/function-calling.md)、JSON Schema 输出约束等功能  
- **视觉理解与生成**：支持 `qwen-vl-plus`（多模态理解）、`wanx-image-generation`（文生图），详见 [视觉](../../raw/model-experience/image-and-video-generation.md)  
- **语音处理**：支持 `speech-asr`（语音识别）、`speech-tts`（文本转语音），接口语义与文本模型对齐，详见 [语音](../../raw/model-experience/speech-and-audio.md)  
- **向量服务**：支持 `text-embedding-v3`（嵌入）、`bge-reranker-v2-m3`（重排序），统一使用 `/v1/embeddings` 和 `/v1/rerank` 端点，详见 [向量](../../raw/model-experience/embedding-rerank-model.md)  
- **全模态模型**：`qwen-omni` 支持文本+图像+语音联合输入与输出，需在 `input` 中显式声明 `media` 字段结构  

> **注意**：文档 [全模态](../../raw/model-experience/omni-modal.md) 中描述的 `audio_input_format: "wav_base64"` 已废弃，当前仅支持 `wav_url` 或 `mp3_url`；实际行为以 [模型调用](../../raw/model-user-guide/model-experience.md) 的最新版本为准。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型标识符（如 `qwen-plus`），必须与 [模型调用](../../raw/model-user-guide/model-experience.md) 中公布的可用列表一致 |
| `messages` | array | 文本/全模态必填 | 对话历史，`content` 支持字符串或含 `type: "image_url"` / `"audio_url"` 的对象数组 |
| `input` | object | 视觉/语音/向量必填 | 替代 `messages`，结构依模型类型而异（如 `image_url`, `text`, `query`） |
| `stream` | boolean | 否 | true 时返回 SSE 流，适用于长文本生成或实时 TTS |
| `response_format` | object | 否 | 指定结构化输出（如 `{ "type": "json_object" }`），仅部分文本模型支持 |

## 使用方式

1. **认证**：在请求 Header 中携带 `Authorization: Bearer <api_key>`  
2. **端点选择**：
   - 文本/全模态/语音理解：`POST https://dashscope.aliyuncs.com/api/v1/chat/completions`  
   - 嵌入/重排序：`POST https://dashscope.aliyuncs.com/api/v1/embeddings` 或 `/api/v1/rerank`  
   - 图像生成：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/text2image/imageGenerations`（注意：该端点未遵循 `/v1/chat/completions` 范式，属例外）  
3. **示例（文本生成）**：
```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-plus",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": false
  }'
```

## 限制和注意事项

- 单次请求 `messages` 或 `input` 总 token 数上限为 32768（具体依模型而异，详见各子文档）  
- 视觉与语音模型不支持 `functions` 参数；若误传将被静默忽略  
- 全模态模型 `qwen-omni` 当前**不支持**流式响应（`stream: true` 将返回 400 错误）  
- 所有模型均要求 `model` 字段严格匹配注册名，大小写敏感；错误名称将返回 `404 Model not found`  
- 语音识别（ASR）结果中的 `text` 字段可能包含标点与大小写修正，但**不保证**与原始音频完全对齐；如需时间戳，请显式设置 `enable_word_timestamps: true`（参见 [语音](../../raw/model-experience/speech-and-audio.md)）

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md)


