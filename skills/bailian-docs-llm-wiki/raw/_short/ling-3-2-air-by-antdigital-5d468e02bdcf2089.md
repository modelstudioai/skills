---
source_url: https://help.aliyun.com/zh/model-studio/ling-3-2-air-by-antdigital
---

# antdigital/ling-3.2-air

antdigital/ling-3.2-air 是由蚂蚁数科提供推理服务的 Ling 模型，是百灵开源的原生多模态模型，延续 Ling-3.0-flash-VL 的架构，支持文本和图片输入，拥有 124B 总参数，每个 Token 激活 5.5B 参数，上下文窗口上限为 1M。相比上一代，模型在代码仓库问题修复、多步骤工作流执行、视觉理解和专业文档推理等任务上的表现均有提升。

<a id="推理服务供应商"></a>

<a id="ling-32-air-provider"></a>

## 推理服务供应商

`antdigital/ling-3.2-air` 模型的推理服务供应商为蚂蚁数科。

<a id="模型能力"></a>

<a id="ling-32-air-capabilities"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Text** **Image** | 输出模态 | **Text** |
| Function Calling | 支持 | 结构化输出 | 不支持 |
| 联网搜索 | 不支持 | 前缀续写 | 支持 |
| cache缓存 | 支持 | 批量推理 | 不支持 |

<a id="上下文限制"></a>

<a id="ling-32-air-context"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 1048576 | 最大输出长度 | 262144 |
| 上下文长度 | 1048576 | 最大输入长度（思考模式下） | 1048576 |
| 最大输出长度（思考模式下） | 262144 | 最大思维链长度 | 262144 |

<a id="模型价格"></a>

<a id="ling-32-air-pricing"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.5 | 每百万 Token |
| 输出 | 1.5 | 每百万 Token |
| 输入（缓存命中） | 0.1 | 每百万 Token |

<a id="限流"></a>

<a id="ling-32-air-rate-limits"></a>

## 限流

<a id="sec-tabs-3"></a>

<a id="华北2-北京-3"></a>

<a id="华北2-北京-3-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 300 |
| TPM（每分钟 Token） | 10,000,000 |

<a id="调用方式"></a>

<a id="ling-32-air-call"></a>

## 调用方式

使用 OpenAI 兼容接口调用模型，具体方法请参见[Ling-蚂蚁数科](../model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)。
