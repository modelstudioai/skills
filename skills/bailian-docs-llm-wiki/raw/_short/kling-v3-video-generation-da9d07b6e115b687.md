---
source_url: https://help.aliyun.com/zh/model-studio/kling-v3-video-generation
---

# kling/kling-v3-video-generation

智能分镜可读懂剧本场景流转，自动调度机位和景别。原生多模态框架支持音画一致性。打破时长限制，多镜头故事创作更自由。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`kling/kling-v3-video-generation`模型的推理服务供应商为可灵AI。

<a id="上下文限制"></a>

<a id="h-01b911f555"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | — | 最大输出长度 | — |
| 上下文长度 | — |  |  |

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
| 视频生成（720P） | 0.9 | 每秒 |
| 视频生成（1080P） | 1.2 | 每秒 |
| 视频生成（4K） | 3 | 每秒 |
| 视频生成（720P 无声） | 0.6 | 每秒 |
| 视频生成（1080P 无声） | 0.8 | 每秒 |
| 视频生成（4K 无声） | 3 | 每秒 |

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
