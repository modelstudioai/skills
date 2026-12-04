---
source_url: https://help.aliyun.com/zh/model-studio/tripo-p1-0
---

# Tripo/Tripo-P1.0

Tripo P1.0 是面向实时应用与生产管线的 3D 生成模型，专为需要干净拓扑和引擎可用网格的开发者与创作者设计。模型可在约 2 秒内生成具备专业级拓扑结构的 3D 资产，适用于游戏、Web3D 与各类实时交互场景。针对 UGC 内容生产中对“速度”和“开箱即用”的需求，Tripo P1.0 在保证质量的同时大幅提升生成效率，使资产能够快速接入实时引擎与开发流程。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`Tripo/Tripo-P1.0`模型的推理服务供应商为Tripo。

<a id="上下文限制"></a>

<a id="h-01b911f555"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | — | 最大输出长度 | — |
| 上下文长度 | — |  |  |

<a id="模型价格"></a>

<a id="h-80ff34b1ac"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。价格以积分计，**1积分折合0.07元**。基础项每次调用只计其中一项，附加项按需开启，在基础项积分上累加计费。计费示例请参见[模型调用价格](../../../test-1/model-pricing.md#trp002a0h2001)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

<table><thead><tr><th>计费类型</th><th>计费项</th><th>价格（积分）</th><th>单位</th></tr></thead><tbody><tr><td rowspan="3"><p>基础项</p></td><td><p>文生3D（不含贴图）</p></td><td><p>30</p></td><td><p>每次</p></td></tr><tr><td><p>单图生3D（不含贴图）</p></td><td><p>40</p></td><td><p>每次</p></td></tr><tr><td><p>多图生3D（不含贴图）</p></td><td><p>40</p></td><td><p>每次</p></td></tr><tr><td rowspan="3"><p>附加项</p></td><td><p>标准贴图（2K）</p></td><td><p>10</p></td><td><p>每次</p></td></tr><tr><td><p>高清贴图（4K）</p></td><td><p>20</p></td><td><p>每次</p></td></tr><tr><td><p>超清贴图（8K）</p></td><td><p>30</p></td><td><p>每次</p></td></tr></tbody></table>

<a id="限流"></a>

<a id="h-9514da434d"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 300 |
| 默认并发数 | 5 |
