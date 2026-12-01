# model experience

`model experience` 是百炼平台统一的模型调用抽象层，为开发者提供一致的 API 接口与参数语义，屏蔽底层模型类型（文本、视觉、语音等）和部署形态（SaaS/私有化）的差异。所有模型均通过 `/v1/chat/completions` 或 `/v1/embeddings` 等标准化端点接入，支持流式响应、工具调用、结构化输出等通用能力。详细设计目标见 [模型调用](../../raw/model-user-guide/model-experience.md)。

## 支持的模型与功能

- **文本生成**：支持 Qwen 系列（如 qwen-max、qwen-plus）、CodeQwen、Qwen2-VL 等，涵盖对话、推理、代码生成等场景  
- **视觉理解与生成**：包括图像理解（qwen-vl）、文生图（wanx-image）、视频理解（qwen2-vl-video），详见 [视觉](../../raw/model-experience/image-and-video-generation.md)  
- **语音处理**：支持语音转文字（ASR）、文字转语音（TTS）、语音识别与合成一体化模型（如 qwen-audio），参见 [语音](../../raw/model-experience/speech-and-audio.md)  
- **向量服务**：提供 embedding（如 text-embedding-v3）与 rerank（如 bge-reranker-v2-m3）两类模型，适用于检索增强场景，具体能力见 [向量](../../raw/model-experience/embedding-rerank-model.md)  
- **全模态**：支持多模态输入（图文+语音+文本混合）联合推理，当前仅限 qwen2-vl 及后续版本，能力边界参考 [全模态](../../raw/model-experience/omni-modal.md)

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型唯一标识符（如 `qwen-max`, `text-embedding-v3`），必须与 [模型调用](../../raw/model-user-guide/model-experience.md) 中注册的名称完全一致 |
| `messages` | array | 条件必填 | 文本/全模态请求必需；视觉/语音类模型可能使用 `input` 字段替代（如 `image_url` 或 `audio_url`） |
| `stream` | boolean | 否 | 是否启用流式响应，默认 `false`；流式下需按 SSE 协议解析事件 |
| `response_format` | object | 否 | 控制输出结构（如 `{ "type": "json_object" }`），仅部分文本模型支持，详见各模型文档 |

> **注意**：`max_tokens` 在 embedding 模型中被忽略，而 `input` 字段在文本模型中将被静默丢弃——该行为与 [模型调用](../../raw/model-user-guide/model-experience.md) 中“统一参数映射”章节描述一致，但与早期 SDK 示例存在不一致，请以当前 API 规范为准。

## 使用方式

1. **认证**：在请求 Header 中携带 `Authorization: Bearer <api_key>`  
2. **端点选择**：
   - 文本/全模态/语音识别：`POST /v1/chat/completions`  
   - Embedding：`POST /v1/embeddings`  
   - Rerank：`POST /v1/rerank`  
3. **示例（文本）**：
   ```bash
   curl -X POST https://dashscope.aliyuncs.com/api/v1/chat/completions \
     -H "Authorization: Bearer $API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
           "model": "qwen-max",
           "messages": [{"role": "user", "content": "你好"}],
           "stream": false
         }'
   ```

## 限制和注意事项

- 单次请求最大 `messages` 长度受模型 context window 限制（如 qwen-max 为 32768 tokens），超长内容需预截断或分块  
- 视觉/语音类模型对输入文件大小、格式（如 JPEG/PNG/WAV/MP3）、时长（视频 ≤ 60s）有严格约束，详见 [视觉](../../raw/model-experience/image-and-video-generation.md) 和 [语音](../../raw/model-experience/speech-and-audio.md)  
- 所有模型默认启用安全过滤（含敏感词拦截、内容审核），不可关闭；如需白名单绕过，须单独申请并配置策略  
- 私有化部署场景下，部分高级功能（如 tool calling、JSON schema 输出）可能受限于引擎版本，建议核对 [模型调用](../../raw/model-user-guide/model-experience.md) 中的兼容性矩阵

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md)


