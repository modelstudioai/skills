---
source_url: https://help.aliyun.com/zh/model-studio/tripo-mesh-completion
---

# Tripo/Tripo-MeshCompletion

Tripo网格补全支持对拆分后的模型部件进行 AI 自动补齐，保证拆分后部件的完整性，提升后续 3D 打印、游戏资产、动画等工作流的处理效率。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`Tripo/Tripo-MeshCompletion`模型的推理服务供应商为Tripo。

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
| AI补全 | 50 | 每次 |
| 快速封口 | 30 | 每次 |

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
| 默认并发数 | 10（与分割、智能分割、重拓扑共享） |

<a id="调用方式"></a>

<a id="h-5d3a9e71c4"></a>

## 调用方式

-   [Tripo-网格补全](../../../../_short/tripo-mesh-completion-api-reference-2b47e6cb5ff8ed91.md)
