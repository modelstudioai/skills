---
source_url: https://help.aliyun.com/zh/model-studio/tripo-smart-segmentation
---

# Tripo/Tripo-SmartSegmentation

Tripo智能分割支持图片或者模型的输入，提供端到端的模型分割能力；适用于需要按照语义控制进行更精准分割的场景，例如指定拆分特定部件、控制分割范围或调整分割精度。推荐在需要更高可控性的工作流中使用。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`Tripo/Tripo-SmartSegmentation`模型的推理服务供应商为Tripo。

<a id="上下文限制"></a>

<a id="h-01b911f555"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | — | 最大输出长度 | — |
| 上下文长度 | — |  |  |

<a id="模型价格"></a>

<a id="h-6af6eab13e"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。价格以积分计，**1积分折合0.07元**。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（积分） | 单位 |
| --- | --- | --- |
| 智能分割（图片输入） | 85 | 每次 |
| 智能分割（模型输入） | 55 | 每次 |

<a id="限流"></a>

<a id="h-c40c678050"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 300 |
| 默认并发数 | 10（与分割、网格补全、重拓扑共享） |

<a id="调用方式"></a>

<a id="h-5d3a9e71c4"></a>

## 调用方式

-   [Tripo-智能分割](tripo-smart-segmentation-api-reference-f1e96e6bbd63884a.md)
