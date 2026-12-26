---
source_url: https://help.aliyun.com/zh/model-studio/kling-v4-video-generation
---

# kling/kling-v4-video-generation

支持文生视频和首帧、中间帧、尾帧任意组合的关键帧生视频，固定生成有声视频。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`kling/kling-v4-video-generation` 模型的推理服务供应商为可灵AI。

<a id="模型价格"></a>

<a id="h-737956cb9b"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 视频生成（720P） | 1.0 | 每秒 |
| 视频生成（1080P） | 1.5 | 每秒 |
| 视频生成（4K） | 3.5 | 每秒 |

免费额度：无。请求失败不产生费用。

<a id="限流"></a>

<a id="h-1742581931"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPS（每秒请求数） | 5 |
| 并发数 | 10 |

同一百炼 API Key 下，可灵图像和视频模型共享并发额度，合计最多可同时运行 10 个任务。适用模型请参见[模型限流](../model-user-guide/get-started-with-models/rate-limit.md#kling-third-party-title)。
