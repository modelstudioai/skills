---
source_url: https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank
---

# qwen3.7-text-rerank

基于Qwen3.7底座训练的多语言通用文本重排序模型。相较qwen3-rerank，在通用与Web检索、代码检索、指令遵循、Agentic与Memory检索等方面大幅提升；在MTEB、websearch等评测任务上均取得更优效果，其中websearch相对提升约35%。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`qwen3.7-text-rerank`模型的推理服务供应商为阿里云百炼。

<a id="上下文限制"></a>

<a id="h-01b911f555"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 32768 | 最大输出长度 | 0 |
| 上下文长度 | 32768 |  |  |

<a id="模型价格"></a>

<a id="h-2d8300ccf8"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 文本输入 | 0.5 | 每百万tokens |

<a id="限流"></a>

<a id="h-dc803624db"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 3000 |
| TPM（每分钟tokens） | 9,000,000 |
