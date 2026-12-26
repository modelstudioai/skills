---
source_url: https://help.aliyun.com/zh/model-studio/kling-v4-flash-omni-reference-video-generation
---

# kling/kling-v4-flash-omni-reference-video-generation

支持文生视频、首帧或尾帧生视频、参考生视频和视频编辑。输出 3～20 秒的 720P 视频，支持保留输入视频原声。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`kling/kling-v4-flash-omni-reference-video-generation` 模型的推理服务供应商为可灵AI。

<a id="模型能力"></a>

<a id="kling-capabilities"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Image** **Text** **Video** | 输出模态 | **Video** |
| 提示词改写 | 不支持 | 首尾帧生视频 | 支持 |
| 全模态参考生视频 | 支持（图像、视频和主体） | 视频延长 | 不支持 |
| 视频编辑 | 支持 |  |  |

<a id="模型价格"></a>

<a id="h-737956cb9b"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

计费规则：无视频输入时，按生成视频时长（秒）计费。有视频输入时，计费时长（秒）= max（输入视频总时长，生成视频时长）+ 生成视频时长。更多信息，请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#9cb8313752li4)。

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 视频生成（输出分辨率720P，无视频输入） | 0.6 | 每秒 |
| 视频生成（输出分辨率720P，有视频输入） | 0.4 | 每秒 |

<a id="限流"></a>

<a id="h-1742581931"></a>

## 限流

<a id="sec-tabs-3"></a>

<a id="华北2-北京-3"></a>

<a id="华北2-北京-3-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPS（每秒请求数） | 5 |
| 并发数 | 10 |

同一百炼 API Key 下，可灵图像和视频模型共享并发额度，合计最多可同时运行 10 个任务。适用模型请参见[模型限流](../model-user-guide/get-started-with-models/rate-limit.md#kling-third-party-title)。
