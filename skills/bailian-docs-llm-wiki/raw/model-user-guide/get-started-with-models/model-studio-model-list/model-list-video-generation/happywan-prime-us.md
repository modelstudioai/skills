---
source_url: https://help.aliyun.com/zh/model-studio/happywan-prime-us
---

# happywan-prime-us

happywan-prime-us 是 HappyWan 全能参考（All-in-One）视频生成模型的优速版，任务完成速度更快，能力对齐标准版。支持文生视频、图生视频（首帧/尾帧/首尾帧）、参考生视频和视频延长，支持 480P、720P、1080P 和 4K 分辨率输出（4K 支持 HDR 动态范围），最长可生成 45 秒视频。

<a id="推理服务供应商"></a>

<a id="hwus-provider"></a>

## 推理服务供应商

happywan-prime-us 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

<a id="hwus-capabilities"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="美国-弗吉尼亚"></a>

<a id="美国-弗吉尼亚-h4"></a>

#### 美国（弗吉尼亚）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Audio** **Image** **Text** **Video** | 输出模态 | **Video** |
| 提示词改写 | 不支持 | 首尾帧生视频 | 支持 |
| 全模态参考生视频 | 支持 | 视频延长 | 支持 |
| 视频编辑 | 支持 |  |  |

<a id="模型价格"></a>

<a id="hwus-price"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

计费规则：输入视频和输出视频均按**视频秒数**计费，输入单价和输出单价根据输出视频的分辨率和动态范围确定。更多信息，请参见[模型调用计费](../../../test-1/model-pricing.md#happywan-video-pricing)。

计费表中的 480P、720P、1080P 和 4K 均表示 SDR（标准动态范围）视频的价格，4K HDR 表示 HDR（高动态范围）视频的价格。

免费额度：无。请求失败不产生费用。

<a id="sec-tabs-2"></a>

<a id="美国-弗吉尼亚-2"></a>

<a id="美国-弗吉尼亚-2-h4"></a>

#### 美国（弗吉尼亚）

部署范围：美国

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 视频输入（输出分辨率480P） | 0.297503 | 每秒 |
| 视频输入（输出分辨率720P） | 0.612506 | 每秒 |
| 视频输入（输出分辨率1080P） | 1.225012 | 每秒 |
| 视频输入（输出分辨率4K） | 2.260439 | 每秒 |
| 视频输入（输出分辨率4K HDR） | 2.260439 | 每秒 |
| 视频生成（输出分辨率480P） | 0.495838 | 每秒 |
| 视频生成（输出分辨率720P） | 1.020844 | 每秒 |
| 视频生成（输出分辨率1080P） | 2.041687 | 每秒 |
| 视频生成（输出分辨率4K） | 3.718787 | 每秒 |
| 视频生成（输出分辨率4K HDR） | 4.302127 | 每秒 |

<a id="限流"></a>

<a id="hwus-rate-limit"></a>

## 限流

happywan-prime-us 的限流值请前往[百炼控制台模型广场](https://bailian.console.aliyun.com/cn-beijing/model/market)，切换至美国（弗吉尼亚）地域并查看对应模型详情。

<a id="调用方式"></a>

<a id="hwus-invocation"></a>

## 调用方式

[HappyWan 视频生成 API 参考](../../../../model-api-reference/video-generation-api/happywan-api-reference/happywan-video-generation-api-reference.md)
