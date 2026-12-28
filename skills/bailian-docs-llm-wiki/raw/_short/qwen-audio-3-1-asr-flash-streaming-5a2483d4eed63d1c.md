---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-streaming
---

# qwen-audio-3.1-asr-flash-streaming

Qwen-Audio-3.1-ASR-Flash-Streaming端到端实时语音识别大模型，面向实时会议、直播字幕与智能交互等场景，具备低延迟、高精度的流式语音转写能力。模型支持多语种与多地区中文方言识别、中英文自由切换、热词及上下文增强、标点预测与文本规范化，并具备较强的噪声鲁棒性，可适应复杂声学环境。同时该版本支持多种方言 ASR/AST 可控输出。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

qwen-audio-3.1-asr-flash-streaming 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

<a id="h-77230e94b5"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 音频 | 输出模态 | 文本 |
| 预编译热词 | 支持 | 即时热词 | 支持 |
| 说话人分离 | 不支持 |  |  |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 音频 | 输出模态 | 文本 |
| 预编译热词 | 支持 | 即时热词 | 支持 |
| 说话人分离 | 不支持 |  |  |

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

模型价格请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#1681755cc2kcb)。

<a id="限流"></a>

<a id="h-e5f4959165"></a>

## 限流

各地域的调用限制请参见[限流](../model-user-guide/get-started-with-models/rate-limit.md#6314d076aabhs)。

<a id="调用方式"></a>

## 调用方式

-   [客户端事件](qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md)
-   [WebSocket 接入](qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)
-   [AOQ 接入](qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)
