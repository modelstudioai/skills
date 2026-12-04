---
source_url: https://help.aliyun.com/zh/model-studio/step-5
---

# stepfun/step-5

Step 5 是 StepFun 面向真实任务的新一代旗舰基模，重点覆盖编程与专业知识工作。模型原生支持文本、图片和视频输入，提供 1M tokens 上下文窗口，适合需要处理大量信息、调用工具，并持续推进到交付结果的任务。

<a id="推理服务供应商"></a>

<a id="step-5-provider"></a>

## 推理服务供应商

`stepfun/step-5` 模型的推理服务供应商为阶跃星辰。

<a id="模型能力"></a>

<a id="step-5-capabilities"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Text** **Image** **Video** | 输出模态 | **Text** |
| Function Calling | 支持 | 结构化输出 | 支持 |
| 联网搜索 | 不支持 | 前缀续写 | 支持 |
| cache缓存 | 支持 | 批量推理 | 不支持 |

<a id="上下文限制"></a>

<a id="step-5-context"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 1048576 | 最大输出长度 | 65536 |
| 上下文长度 | 1048576 | 最大输入长度（思考模式下） | 1048576 |
| 最大输出长度（思考模式下） | 65536 | 最大思维链长度 | 65536 |

<a id="模型价格"></a>

<a id="step-5-pricing"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 7 | 每百万 Token |
| 输出 | 20 | 每百万 Token |
| 输入（缓存命中） | 0.7 | 每百万 Token |

<a id="限流"></a>

<a id="step-5-rate-limits"></a>

## 限流

<a id="sec-tabs-3"></a>

<a id="华北2-北京-3"></a>

<a id="华北2-北京-3-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 500 |
| TPM（每分钟 Token） | 10,000,000 |

<a id="调用方式"></a>

<a id="step-5-call"></a>

## 调用方式

使用 OpenAI 兼容接口调用模型，具体方法请参见[Stepfun-阶跃星辰](../../../use-cases/third-party-model-integration-tutorial/stepfun.md)。
