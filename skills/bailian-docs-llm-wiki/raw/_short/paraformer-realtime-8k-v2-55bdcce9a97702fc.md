---
source_url: https://help.aliyun.com/zh/model-studio/paraformer-realtime-8k-v2
---

# paraformer-realtime-8k-v2

推荐使用 Paraformer实时语音识别模型，支持多个语种自由切换的视频直播、会议等实时场景的语音识别。可以通过language\_hints参数选择语种获得更准确的识别效果。支持8kHz电话客服等场景下的实时语音识别。 支持的语言包括：中文（含粤语等各种方言）、英文、日语、韩语。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`paraformer-realtime-8k-v2`模型的推理服务供应商为阿里云百炼。

<a id="上下文限制"></a>

<a id="h-01b911f555"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | — | 最大输出长度 | — |
| 上下文长度 | — |  |  |

<a id="模型价格"></a>

<a id="h-ff942d4de8"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 音频时长 | 0.00024 | 每秒 |

<a id="调用方式"></a>

## 调用方式

-   [API 参考](paraformer-client-events-2ebe52755a401965.md)
-   [WebSocket 接入](websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md)

<a id="限流"></a>

<a id="h-3d1bbb7eaf"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 1200 |
