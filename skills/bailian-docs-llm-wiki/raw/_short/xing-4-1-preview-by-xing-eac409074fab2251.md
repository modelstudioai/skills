---
source_url: https://help.aliyun.com/zh/model-studio/xing-4-1-preview-by-xing
---

# Xing/Xing4.1-Preview

Xing/Xing4.1-Preview 是由星辰大模型提供推理服务的 Preview 档大模型，让大模型从“会回答”升级为“会做事”的任务执行者。总参数 285B，单次激活 17B，基于全国产昇腾算力生态训练，面向政企知识库、文档处理与数据分析等复杂任务场景深度优化。原生支持 1M 超长上下文，可高效处理长程 Agent 任务，支持多步骤规划、工具调用与复杂推理链路执行。仅支持文本输入。

<a id="推理服务供应商"></a>

<a id="xing-41-preview-provider"></a>

## 推理服务供应商

`Xing/Xing4.1-Preview` 模型的推理服务供应商为星辰大模型。

<a id="模型能力"></a>

<a id="xing-41-preview-capabilities"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Text** | 输出模态 | **Text** |
| Function Calling | 支持 | 结构化输出 | 支持 |
| 联网搜索 | 不支持 | 前缀续写 | 不支持 |
| cache缓存 | 支持 | 批量推理 | 不支持 |

<a id="上下文限制"></a>

<a id="xing-41-preview-context"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 917504 | 最大输出长度 | 131072 |
| 上下文长度 | 1048576 | 最大输入长度（思考模式下） | 917504 |
| 最大输出长度（思考模式下） | 131072 | 最大思维链长度 | 131072 |

<a id="模型价格"></a>

<a id="xing-41-preview-pricing"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 1.5 | 每百万 Token |
| 输出 | 6 | 每百万 Token |
| 输入（缓存命中） | 0.03 | 每百万 Token |

<a id="限流"></a>

<a id="xing-41-preview-rate-limits"></a>

## 限流

<a id="sec-tabs-3"></a>

<a id="华北2-北京-3"></a>

<a id="华北2-北京-3-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 300 |
| TPM（每分钟 Token） | 1,000,000 |

<a id="调用方式"></a>

<a id="xing-41-preview-call"></a>

## 调用方式

使用 OpenAI 兼容接口调用模型，具体方法请参见[Xing-星辰大模型](../model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)。
