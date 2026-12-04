---
source_url: https://help.aliyun.com/zh/model-studio/mimo-v2-5-pro
---

# xiaomi/mimo-v2.5-pro

MiMo-V2.5-Pro 是小米发布的旗舰模型。与前代模型相比，它在通用智能体能力、复杂软件工程以及长程任务等方面都有显著提升，在 ClawEval、GDPVal 和 SWE-bench Pro 等基准测试中均位列前茅。它能够独立且完全自主地完成需要人类专家耗时数天甚至数周的专业任务，涉及上千次工具调用。其高达 100 万 token 的上下文长度，非常适合集成到各种智能体框架中使用。

> **重要**
>
> xiaomi/mimo-v2.5-pro 将于2026年10月21日下线，推荐使用 [xiaomi/mimo-v2.6-pro-ultraspeed](../../../../_short/mimo-v2-6-pro-ultraspeed-9c24e7f1d6d136d1.md) 替代。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`xiaomi/mimo-v2.5-pro`模型的推理服务供应商为小米Mimo。

<a id="上下文限制"></a>

<a id="h-cc185df703"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 1048576 | 最大输出长度 | 131072 |
| 上下文长度 | 1048576 | 最大输入长度（思考模式下） | 1048576 |
| 最大输出长度（思考模式下） | 131072 | 最大思维链长度 | 131072 |

<a id="模型价格"></a>

<a id="h-7aec4423b2"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 7 | 每百万tokens |
| 输出 | 21 | 每百万tokens |
| 输入（缓存命中） | 1.4 | 每百万tokens |

<a id="限流"></a>

<a id="h-62b6a8fa5d"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 100 |
| TPM（每分钟tokens） | 10,000,000 |
