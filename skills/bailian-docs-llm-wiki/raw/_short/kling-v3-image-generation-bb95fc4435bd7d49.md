---
source_url: https://help.aliyun.com/zh/model-studio/kling-v3-image-generation
---

# kling/kling-v3-image-generation

支持最多10张参考图，可锁定主体、元素和色调，保证风格一致。融合风格转绘、人像/角色参考、多图融合及局部重绘，操作灵活。人像细节真实，整体画面细腻丰富，色彩氛围兼具影视感。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`kling/kling-v3-image-generation`模型的推理服务供应商为可灵AI。

<a id="上下文限制"></a>

<a id="h-01b911f555"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | — | 最大输出长度 | — |
| 上下文长度 | — |  |  |

<a id="模型价格"></a>

<a id="h-5f88a82697"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 图片生成（1K） | 0.2 | 每张 |
| 图片生成（2K） | 0.2 | 每张 |

<a id="限流"></a>

<a id="h-7aec4423b2"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 300 |
| 并发数 | 10 |

同一百炼 API Key 下，可灵图像和视频模型共享并发额度，合计最多可同时运行 10 个任务。适用模型请参见[模型限流](../model-user-guide/get-started-with-models/rate-limit.md#fdd6e348d2md4)。
