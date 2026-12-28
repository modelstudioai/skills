---
source_url: https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime
---

# qwen3.8-livetranslate-flash-realtime

Qwen3.8-LiveTranslate-Flash的实时版本，一款高精度、高响应、高鲁棒性的多语言实时音视频同传大模型。依托Qwen-Omni强大的基座能力、海量多模态数据、跨语言跨模态对齐和视觉增强等技术，通义千问3.8-LiveTranslate-Flash 实现了离线和实时两种音视频翻译能力，能听懂60种语言，会说29种语言。

<a id="推理服务供应商"></a>

## 推理服务供应商

qwen3.8-livetranslate-flash-realtime 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 图片、音频 | 输出模态 | 文本、音频 |
| 源语种指定 | 不支持 | 目标语种指定 | 支持 |
| 翻译热词 | 支持 | 翻译区分发言人 | 支持 |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 图片、音频 | 输出模态 | 文本、音频 |
| 源语种指定 | 不支持 | 目标语种指定 | 支持 |
| 翻译热词 | 支持 | 翻译区分发言人 | 支持 |

<a id="上下文限制"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度（非思考模式下） | 48K | 最大输出长度（非思考模式下） | 4K |
| 上下文长度 | 52K |  |  |

<a id="模型价格"></a>

<a id="pricing"></a>

## 模型价格

模型价格请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#63707cc386etu)。

<a id="限流"></a>

## 限流

各地域的调用限制请参见[限流](../model-user-guide/get-started-with-models/rate-limit.md#ea64133a8buvv)。

<a id="调用方式"></a>

## 调用方式

-   [API 参考](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)
-   [客户端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#af43722339yva)
-   [服务端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#text-delta)
