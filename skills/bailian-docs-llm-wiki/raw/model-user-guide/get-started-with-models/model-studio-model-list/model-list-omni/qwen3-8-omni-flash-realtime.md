---
source_url: https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime
---

# qwen3.8-omni-flash-realtime

面向实时音视频交互，支持工具调用，可输出文本和音频。

<a id="推理服务供应商"></a>

## 推理服务供应商

`qwen3.8-omni-flash-realtime` 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

部署范围：中国内地

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、流式音频、视频（连续图像帧） | 输出模态 | 文本、音频 |
| Function Calling | 支持 | 联网搜索 | 支持 |
| MCP 工具 | 支持 | 语音打断 | 支持 |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

部署范围：国际

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、流式音频、视频（连续图像帧） | 输出模态 | 文本、音频 |
| Function Calling | 支持 | 联网搜索 | 支持 |
| MCP 工具 | 支持 | 语音打断 | 支持 |

<a id="上下文限制"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 全部输入 Token 总数上限 | 196608 | 音频历史 | 最多 100 轮，累计 600 秒 |
| 视频历史 | 最多 50 轮，累计 240 秒 | 最大输出 Token 数 | 65536 |

超过历史轮次或媒体累计时长上限时，自动丢弃更早的历史信息。媒体累计时长不是整个会话的持续时间。

<a id="模型价格"></a>

## 模型价格

各地域的调用价格和免费额度请参见[模型价格](../../../test-1/model-pricing.md#a162110bff6c4)。

输出语音时，`qwen3.8-omni-flash-realtime` 的音频及对应文本分别按音频输出和文本输出单价计费。

<a id="限流"></a>

## 限流

各地域的限流要求请参见[限流](../../rate-limit.md#a410617af4cte)。

<a id="调用方式"></a>

<a id="invocation"></a>

## 调用方式

-   [接入指南](../../../model-experience/omni-modal/realtime.md#qwen38-realtime)
-   [API 参考](../../../../model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)
