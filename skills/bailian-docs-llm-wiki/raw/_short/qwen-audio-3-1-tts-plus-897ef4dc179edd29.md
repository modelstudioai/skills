---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-plus
---

# qwen-audio-3.1-tts-plus

Qwen-Audio-3.1-TTS-Plus 是面向高质量语音生成场景打造的语音合成大模型，支持多个小语种和中文方言。该模型具有较好的方言发音正宗度，支持 free-style 指令遵循和细粒度标签控制能力，可更准确地控制情绪、语气、角色、语速、音量和合成风格。同时，在声音复刻场景中，模型对噪声、混响等复杂声学条件具备更强鲁棒性，进一步提升了音质、清晰度、分辨率和整体表现力。Plus 版本更强调合成效果和细节表现，适用于有更高音质、自然度和表现力要求的专业场景，如内容创作、有声书、影视配音、品牌声音设计等高品质语音服务。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

qwen-audio-3.1-tts-plus 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

<a id="h-77230e94b5"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本 | 输出模态 | 音频 |
| 背景设定 | 支持 | 语气标签 | 支持 |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本 | 输出模态 | 音频 |
| 背景设定 | 支持 | 语气标签 | 支持 |

<a id="上下文限制"></a>

<a id="h-01b911f555"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | \- | 最大输出长度 | \- |
| 上下文长度 | \- |  |  |

<a id="模型价格"></a>

<a id="h-2d8300ccf8"></a>

## 模型价格

模型价格请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#qattcn002h3)。

<a id="限流"></a>

<a id="h-e5f4959165"></a>

## 限流

各地域的调用限制请参见[限流](../model-user-guide/get-started-with-models/rate-limit.md#79352135767l3)。

<a id="调用方式"></a>

<a id="invocation"></a>

## 调用方式

-   [客户端事件](qwen-audio-tts-client-events-26c1ffacfaed1e62.md)
-   [WebSocket 接入](qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)
-   [AOQ 接入](../model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)
-   [非实时 HTTP API](qwen-audio-tts-http-api-ee05f9b13900b687.md)
-   [Qwen-Audio-TTS 音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts31-plus-voices)
