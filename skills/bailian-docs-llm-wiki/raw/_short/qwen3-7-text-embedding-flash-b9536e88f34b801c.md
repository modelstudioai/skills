---
source_url: https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash
---

# qwen3.7-text-embedding-flash

基于Qwen3.7训练的轻量级多语言文本向量模型，面向成本和吞吐敏感场景。相较text-embedding-v4，在多语言覆盖（100→201种）、长文本处理（32K→128K）和Sparse Embedding等能力上大幅升级；在语义、跨语言及代码检索评测上整体效果基本持平，其中AIRBench-zh提升约3%。支持256、512、768、1024维用户自定义向量维度，默认1024维。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`qwen3.7-text-embedding-flash`模型的推理服务供应商为阿里云百炼。

<a id="上下文限制"></a>

<a id="h-b5329ad381"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 131072 | 最大输出长度 | — |
| 上下文长度 | 131072 |  |  |

<a id="模型价格"></a>

<a id="h-39c82d5b9c"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 文本输入 | 0.125 | 每百万tokens |
| Batch调用（OpenAI兼容） | 0.063 | 每百万tokens |

<a id="限流"></a>

<a id="h-f5b3234974"></a>

## 限流

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 24000 |
| TPM（每分钟tokens） | 1,000,000 |
