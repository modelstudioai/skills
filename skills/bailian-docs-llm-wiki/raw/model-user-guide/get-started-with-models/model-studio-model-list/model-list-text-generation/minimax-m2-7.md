---
source_url: https://help.aliyun.com/zh/model-studio/minimax-m2-7
---

# MiniMax/MiniMax-M2.7

M2.7 能够自行构建复杂 Agent Harness，并基于 Agent Teams、复杂 Skills、Tool Search tool 等能力，完成高度复杂的生产力任务。

> **警告**
>
> 稀宇科技直供的 MiniMax/MiniMax-M2.7 将于 **2027 年 1 月 1 日** 下线。建议在下线前切换至 MiniMax-M4 或其他模型。

<a id="推理服务供应商"></a>

<a id="h-490b2834e6"></a>

## 推理服务供应商

`MiniMax/MiniMax-M2.7`模型的推理服务供应商为MiniMax。

<a id="模型能力"></a>

<a id="h-77230e94b5"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Text** | 输出模态 | **Text** |
| Function Calling | 支持 | 结构化输出 | 不支持 |
| 联网搜索 | 不支持 | 前缀续写 | 不支持 |
| cache缓存 | 支持 | 批量推理 | 不支持 |

<a id="上下文限制"></a>

<a id="h-cc185df703"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度 | 204800 | 最大输出长度 | 131072 |
| 上下文长度 | 204800 | 最大输入长度（思考模式下） | 204800 |
| 最大输出长度（思考模式下） | 131072 | 最大思维链长度 | 131072 |

<a id="模型价格"></a>

<a id="h-7aec4423b2"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 2.1 | 每百万tokens |
| 输出 | 8.4 | 每百万tokens |
| 输入（缓存命中） | 0.42 | 每百万tokens |

<a id="限流"></a>

<a id="h-62b6a8fa5d"></a>

## 限流

<a id="sec-tabs-3"></a>

<a id="华北2-北京-3"></a>

<a id="华北2-北京-3-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 500 |
| TPM（每分钟tokens） | 20,000,000 |
