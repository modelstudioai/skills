---
source_url: https://help.aliyun.com/zh/model-studio/deepseek-v3-1-terminus-by-vanchin
---

# vanchin/deepseek-v3.1-terminus

DeepSeek-V3.1-Terminus 是 DeepSeek-V3.1 的更新版本，旨在保持模型原有核心能力的同时，针对用户反馈的问题进行了修复和优化。该版本的模型结构与 DeepSeek-V3 保持一致，并在特定领域进行了显著增强。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`vanchin/deepseek-v3.1-terminus`模型的推理服务供应商为快手万擎。

<a id="上下文限制"></a>

<a id="h-cc185df703"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 32768 | 最大输出长度 | 65536 |
| 上下文长度 | 131072 | 最大输入长度（思考模式下） | 32768 |
| 最大输出长度（思考模式下） | 65536 |  |  |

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
| 输入 | 4 | 每百万tokens |
| 输出 | 12 | 每百万tokens |
| 输入（缓存命中） | 1.6 | 每百万tokens |

<a id="限流"></a>

<a id="h-62b6a8fa5d"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 500 |
| TPM（每分钟tokens） | 1,000,000 |
