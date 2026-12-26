---
source_url: https://help.aliyun.com/zh/model-studio/kling-v4-long-image-generation
---

# kling/kling-v4-long-image-generation

支持生成电商详情页和网页设计长图。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

kling/kling-v4-long-image-generation 模型的推理服务供应商为可灵 AI。

<a id="模型价格"></a>

<a id="h-737956cb9b"></a>

## 模型价格

本文仅展示模型调用原价，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠，实际折扣以账单为准。

计费规则：输入参考图和输出长图均按积分计费。各计费项的积分单价及计算方式请参见[模型计费](../model-user-guide/test-1/model-pricing.md#kli002a0h3001)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 长图生成（按积分计费） | 0.025 | 每积分 |

<a id="限流"></a>

<a id="h-1742581931"></a>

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

<a id="调用方式"></a>

<a id="kling-long-image-call"></a>

## 调用方式

请参见[可灵-长图生成 API 参考](../model-api-reference/image-generation/kling-image-api-reference/kling-long-image-generation-api-reference.md)。
