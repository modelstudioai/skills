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
| `messages` | array | 条件必填 | 文本/全模态请求必需；视觉/语音类模型可能使用 `input` 字段替代（如 `image_url` 或 `audio_url`），详见各子文档 |
| `stream` | boolean | 否 | 默认 `false`；设为 `true` 时返回 SSE 流式响应；**注意**：部分语音 TTS 模型暂不支持流式，详见 [语音](../../raw/model-experience/speech-and-audio.md) |
| `response_format` | object | 否 | 控制输出结构（如 `{ "type": "json_object" }`），仅对支持结构化输出的文本模型生效；向量与语音模型忽略该参数 |

> **注意**：`max_tokens` 在文本模型中表示最大生成长度，但在 embedding 模型中被忽略（由输入长度隐式决定）；该行为与早期文档中“全局统一语义”的描述存在偏差，以 [模型调用](../../raw/model-user-guide/model-experience.md) 的最新实现为准。

## 使用方式

1. **认证**：在请求 Header 中携带 `Authorization: Bearer <api_key>`  
2. **端点选择**：
   - 文本/全模态/语音 ASR/TTS：`POST /v1/chat/completions`
   - Embedding：`POST /v1/embeddings`
   - Rerank：`POST /v1/rerank`
3. **请求示例（文本）**：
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
4. **错误处理**：统一返回 `error.code`（如 `InvalidParameter`、`ModelNotSupported`），需结合 [模型调用](../../raw/model-user-guide/model-experience.md) 中的错误码表进行诊断。

## 限制和注意事项

- 单次请求总 token 数（输入 + 输出）上限因模型而异：文本模型通常为 32k（qwen-max）或 8k（qwen-plus），视觉模型受图像分辨率约束（最大 1568×1568 像素等效），详情见各子文档  
- 免费额度仅覆盖基础文本模型（qwen-turbo）；调用 qwen-max、embedding-v3 等需消耗配额或计费，计费规则以控制台为准  
- **注意**：`tools` 参数目前仅对文本模型（qwen-max/qwen-plus）及全模态模型（qwen2-vl）有效；在语音或纯 embedding 请求中传入将导致 `InvalidParameter` 错误，该限制未在 [语音](../../raw/model-experience/speech-and-audio.md) 文档中明确说明，属已知遗漏  
- 所有模型均不支持跨区域调用（如杭州集群部署的模型不可通过上海 endpoint 访问），须确保 endpoint 与模型部署地域一致

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md)


