---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-asr-flash-streaming
---

# qwen-audio-3.0-asr-flash-streaming

qwen-audio-3.0-asr-flash-streaming是通义实验室专为低延迟、高并发实时交互场景打造的旗舰级语音识别模型。它不仅能实现“边说边出字”的极致流畅体验，并深度集成了 Context（上下文增强）能力，还针对垂直行业专业词汇进行了深度强化训练，是构建实时会议同传、智能客服坐席辅助、语音助手等应用的首选。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`qwen-audio-3.0-asr-flash-streaming`模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

<a id="h-77230e94b5"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Audio** | 输出模态 | **Text** |
| 预编译热词 | 支持 | 即时热词 | 支持 |
| 说话人分离 | 不支持 |  |  |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Audio** | 输出模态 | **Text** |
| 即时热词 | 支持 | 预编译热词 | 支持 |

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

部署范围：欧盟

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
| 最大输入长度 | — | 最大输出长度 | — |
| 上下文长度 | — |  |  |

<a id="模型价格"></a>

<a id="h-2d8300ccf8"></a>

## 模型价格

模型价格请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#1681755cc2kcb)。

<a id="限流"></a>

<a id="h-e5f4959165"></a>

## 限流

限流请参见[限流](../model-user-guide/get-started-with-models/rate-limit.md#6314d076aabhs)。

<a id="调用方式"></a>

## 调用方式

-   [客户端事件](qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md)
-   [WebSocket 接入](qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)
-   [AOQ 接入](qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)
