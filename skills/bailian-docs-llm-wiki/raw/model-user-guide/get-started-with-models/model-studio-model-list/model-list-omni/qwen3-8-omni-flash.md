---
source_url: https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash
---

# qwen3.8-omni-flash

面向音视频理解和内容分析，支持文本、图片、音频、视频输入及文本输出。

<a id="推理服务供应商"></a>

## 推理服务供应商

`qwen3.8-omni-flash` 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

部署范围：中国内地

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、音频、视频 | 输出模态 | 文本 |
| Function Calling | 支持 | 结构化输出 | 支持 JSON Mode（暂不支持 JSON Schema） |
| 联网搜索 | 支持 | cache缓存 | 支持 |
| 批量推理 | 不支持 | 深度思考 | 支持 |
| 流式输出 | 支持 |  |  |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

部署范围：国际、全球

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、音频、视频 | 输出模态 | 文本 |
| Function Calling | 支持 | 结构化输出 | 支持 JSON Mode（暂不支持 JSON Schema） |
| 联网搜索 | 支持 | cache缓存 | 支持 |
| 批量推理 | 不支持 | 深度思考 | 支持 |
| 流式输出 | 支持 |  |  |

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

部署范围：全球

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、音频、视频 | 输出模态 | 文本 |
| Function Calling | 支持 | 结构化输出 | 支持 JSON Mode（暂不支持 JSON Schema） |
| 联网搜索 | 支持 | cache缓存 | 支持 |
| 批量推理 | 不支持 | 深度思考 | 支持 |
| 流式输出 | 支持 |  |  |

<a id="美国-弗吉尼亚"></a>

<a id="美国-弗吉尼亚-h4"></a>

#### 美国（弗吉尼亚）

部署范围：全球

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、音频、视频 | 输出模态 | 文本 |
| Function Calling | 支持 | 结构化输出 | 支持 JSON Mode（暂不支持 JSON Schema） |
| 联网搜索 | 支持 | cache缓存 | 支持 |
| 批量推理 | 不支持 | 深度思考 | 支持 |
| 流式输出 | 支持 |  |  |

<a id="日本-东京"></a>

<a id="日本-东京-h4"></a>

#### 日本（东京）

部署范围：全球

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、音频、视频 | 输出模态 | 文本 |
| Function Calling | 支持 | 结构化输出 | 支持 JSON Mode（暂不支持 JSON Schema） |
| 联网搜索 | 支持 | cache缓存 | 支持 |
| 批量推理 | 不支持 | 深度思考 | 支持 |
| 流式输出 | 支持 |  |  |

<a id="中国香港"></a>

<a id="中国香港-h4"></a>

#### 中国香港

部署范围：全球

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、图片、音频、视频 | 输出模态 | 文本 |
| Function Calling | 支持 | 结构化输出 | 支持 JSON Mode（暂不支持 JSON Schema） |
| 联网搜索 | 支持 | cache缓存 | 支持 |
| 批量推理 | 不支持 | 深度思考 | 支持 |
| 流式输出 | 支持 |  |  |

<a id="上下文限制"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 上下文长度 | 1M Token | 最大输入长度（非思考模式） | 991808 Token |
| 最大输入长度（思考模式） | 983616 Token | 最大输出长度 | 131072 Token |

<a id="模型价格"></a>

## 模型价格

模型调用价格请参见[模型价格](../../../test-1/model-pricing.md#4c2e910ce4pcq)。

<a id="限流"></a>

## 限流

模型调用的限流说明请参见[限流](../../rate-limit.md#5b7c656e788u8)。

<a id="调用方式"></a>

<a id="invocation"></a>

## 调用方式

-   [接入指南](../../../model-experience/omni-modal/qwen-omni.md#qwen38-offline)
-   [Chat Completions API 参考](../../../../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)
-   [Responses API 参考](../../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)
