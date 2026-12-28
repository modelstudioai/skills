---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-asr-flash-message
---

# qwen-audio-3.1-asr-flash-message

Qwen-Audio-3.1-ASR-Flash-Message 是一款基于大语言模型的高精度、长上下文、高灵活性的多语种语音识别模型。该模型不仅支持超长音频上下文的无缝转录，还支持用户自由指定多种语言和行业专业词汇。通过融合两种自定义热词权重机制，模型能在复杂及专业场景下实现精准对齐，大幅提升特定领域语音识别的准确率。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

qwen-audio-3.1-asr-flash-message 模型的推理服务供应商为阿里云百炼。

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

模型价格请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#asr-message)。

<a id="限流"></a>

<a id="h-e5f4959165"></a>

## 限流

各地域的调用限制请参见[限流](../model-user-guide/get-started-with-models/rate-limit.md#asr-message)。

<a id="调用方式"></a>

## 调用方式

-   [客户端事件](qwen-asr-message-client-events-1721a061cc8750e6.md)
-   [WebSocket 接入](qwen-asr-message-websocket-api-8b78d8662335cafa.md)
-   [AOQ 接入](qwen-asr-message-aoq-access-7699c2c24f2a0149.md)
