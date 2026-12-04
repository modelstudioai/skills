---
source_url: https://help.aliyun.com/zh/model-studio/tripo-auto-rig
---

# Tripo/Tripo-AutoRig

Tripo绑骨基于Tripo自研的 UniRig 算法，可智能解析模型形体结构，自动完成骨骼生成、定位与蒙皮绑定。精准识别脊椎弯曲路径等关键运动维度，实现更合理的骨骼位置与蒙皮权重分配，快速生成可用于动画制作的角色模型。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`Tripo/Tripo-AutoRig`模型的推理服务供应商为Tripo。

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
| 绑骨 | 25 | 每次 |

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
| 默认并发数 | 10（与绑骨前检查、动画重定向共享） |

<a id="调用方式"></a>

<a id="h-5d3a9e71c4"></a>

## 调用方式

-   [Tripo-自动绑骨](../../../../model-api-reference/3d-generation/tripo-api-reference/tripo-animation-api-reference/tripo-auto-rig-api-reference.md)
