---
source_url: https://help.aliyun.com/zh/model-studio/tripo-h3-1
---

# Tripo/Tripo-H3.1

Tripo H3.1 是 Tripo 推出的高精度 3D 生成模型，专为需要极致视觉质量与细节表现的创作者设计。模型通过核心算法升级与模块优化，参数规模达 200 亿级，支持十亿体素级三维分辨率与最高 200 万面多边形生成。在保持高精度几何与真实纹理的同时，Tripo H3.1 对输入参考图的还原度与对齐度进一步提升，在角色形体、面部细节与几何文字等复杂结构上实现更稳定、细致的表达，适用于高质量视觉制作与 3D 打印等高精度资产生产场景。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`Tripo/Tripo-H3.1`模型的推理服务供应商为Tripo。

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

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。价格以积分计，**1积分折合0.07元**。基础项每次调用只计其中一项，附加项按需开启，在基础项积分上累加计费。计费示例请参见[模型调用价格](../../../test-1/model-pricing.md#trp002a0h2001)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

<table><thead><tr><th>计费类型</th><th>计费项</th><th>价格（积分）</th><th>单位</th></tr></thead><tbody><tr><td rowspan="3"><p>基础项</p></td><td><p>文生3D（不含贴图）</p></td><td><p>10</p></td><td><p>每次</p></td></tr><tr><td><p>单图生3D（不含贴图）</p></td><td><p>20</p></td><td><p>每次</p></td></tr><tr><td><p>多图生3D（不含贴图）</p></td><td><p>20</p></td><td><p>每次</p></td></tr><tr><td rowspan="7"><p>附加项</p></td><td><p>标准贴图（2K）</p></td><td><p>10</p></td><td><p>每次</p></td></tr><tr><td><p>高清贴图（4K）</p></td><td><p>20</p></td><td><p>每次</p></td></tr><tr><td><p>超清贴图（8K）</p></td><td><p>30</p></td><td><p>每次</p></td></tr><tr><td><p>高精度几何（Ultra）</p></td><td><p>20</p></td><td><p>每次</p></td></tr><tr><td><p>四边面网格</p></td><td><p>5</p></td><td><p>每次</p></td></tr><tr><td><p>智能低模</p></td><td><p>10</p></td><td><p>每次</p></td></tr><tr><td><p>分部件生成</p></td><td><p>20</p></td><td><p>每次</p></td></tr></tbody></table>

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
| 默认并发数 | 10 |
