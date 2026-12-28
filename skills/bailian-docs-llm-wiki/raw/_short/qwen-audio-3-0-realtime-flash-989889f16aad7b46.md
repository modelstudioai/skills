---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash
---

# qwen-audio-3.0-realtime-flash

Qwen-Audio-3.0-Realtime-Flash 是一款实时双工语音大模型，曾在第三方评测平台 Artificial Analysis 的 Speech-to-Speech 子项中取得综合排名第一。千问实时语音对话大模型 3.0 兼顾了模型智商与双工对话节奏，在保持流畅、自然的实时交互体验的同时，语音推理能力不打折扣；并通过并行推理和全向流式等工程优化，将端到端响应时延控制在低水平，实现“又快又聪明”的对话体验。极速版更注重响应速度。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

qwen-audio-3.0-realtime-flash 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

<a id="h-77230e94b5"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、音频 | 输出模态 | 文本、音频 |
| Function Calling | 支持 | 联网搜索 | 支持 |
| 语音打断 | 支持 | 说话人增强 | 支持 |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、音频 | 输出模态 | 文本、音频 |
| Function Calling | 支持 | 联网搜索 | 支持 |
| 语音打断 | 支持 | 说话人增强 | 支持 |

<a id="上下文限制"></a>

<a id="h-cc185df703"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度（非思考模式下） | 56K | 最大输出长度（非思考模式下） | 8K |
| 上下文长度 | 65K |  |  |

<a id="模型价格"></a>

<a id="h-148cd5886a"></a>

## 模型价格

模型价格请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#01caa1110fbvp)。

<a id="限流"></a>

<a id="h-61cfd6863b"></a>

## 限流

各地域的调用限制请参见[限流](../model-user-guide/get-started-with-models/rate-limit.md#739e085c10fxx)。

<a id="调用方式"></a>

<a id="invocation"></a>

## 调用方式

-   [API 参考](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)
