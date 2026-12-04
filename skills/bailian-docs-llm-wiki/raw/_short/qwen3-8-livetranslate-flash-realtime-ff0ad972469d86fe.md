---
source_url: https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime
---

# qwen3.8-livetranslate-flash-realtime

Qwen3.8-LiveTranslate-Flash-Realtime 是多语言实时音视频同传模型，支持音频和图像输入、文本和音频输出，可识别 60 种源语言，并支持 29 种语言的语音输出。

<a id="推理服务供应商"></a>

## 推理服务供应商

`qwen3.8-livetranslate-flash-realtime`模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Audio** **Image** | 输出模态 | **Audio** **Text** |
| 翻译热词 | 支持 | 目标语种指定 | 支持 |
| 翻译区分发言人 | 支持 | 源语种指定 | 不支持 |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Audio** **Image** | 输出模态 | **Audio** **Text** |
| 翻译热词 | 支持 | 目标语种指定 | 支持 |
| 翻译区分发言人 | 支持 | 源语种指定 | 不支持 |

<a id="上下文限制"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 49152 | 最大输出长度 | 4096 |
| 上下文长度 | 53248 |  |  |

<a id="模型价格"></a>

<a id="pricing"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 音频输入 | 40 | 每百万 Token |
| 图片输入 | 3.3 | 每百万 Token |
| 文本输出 | 100 | 每百万 Token |
| 音频输出 | 160 | 每百万 Token |

<a id="新加坡-2"></a>

<a id="新加坡-2-h4"></a>

#### 新加坡

服务部署范围：国际

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 音频输入 | 54.688 | 每百万 Token |
| 图片输入 | 4.01 | 每百万 Token |
| 文本输出 | 145.835 | 每百万 Token |
| 音频输出 | 218.752 | 每百万 Token |

<a id="限流"></a>

## 限流

<a id="sec-tabs-3"></a>

<a id="华北2-北京-3"></a>

<a id="华北2-北京-3-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 10 |
| TPM（每分钟 Token 数） | 100,000 |

<a id="新加坡-3"></a>

<a id="新加坡-3-h4"></a>

#### 新加坡

服务部署范围：国际

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 10 |
| TPM（每分钟 Token 数） | 100,000 |

<a id="调用方式"></a>

## 调用方式

通过 Realtime API 的 AOQ、WebRTC 或 WebSocket 协议调用，模型 ID 为 `qwen3.8-livetranslate-flash-realtime`。协议选型和接入方式参见 [实时音视频翻译 API 参考](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)，WebSocket 连接地址和示例参见[实时翻译使用指南](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#a36e6dc44fucp)。

本模型使用 `session.output_modalities` 配置输出模态。流式译文使用 `response.text.delta` 或 `response.audio_transcript.delta` 事件返回。参数和事件与 `qwen3.5-livetranslate-flash-realtime` 存在差异，详见[客户端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md#af43722339yva)和[服务端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#text-delta)。
