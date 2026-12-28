---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus
---

# qwen-audio-3.1-realtime-plus

Qwen-Audio-3.1-Realtime 是实时全双工语音大模型，进一步增强口语推理、多轮指令遵循、共情表达与角色扮演能力，兼顾智能应答与自然对话节奏。模型优化噪声拒识、多人对话理解与动态语义感知，让开放场景下的打断、等待与接话更自然；支持多语言交流与智能工具调用，可连接知识库及业务系统，将任务执行结果自然融入对话。同时强化安全拒答与边界控制，为智能客服、办公协作、语音陪伴等应用提供更智能、自然、可靠的交互体验。

<a id="推理服务供应商"></a>

## 推理服务供应商

qwen-audio-3.1-realtime-plus 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、音频 | 输出模态 | 文本、音频 |
| Function Calling | 支持 | 联网搜索 | 支持 |
| 语音打断 | 支持 | 说话人增强 | 支持 |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、音频 | 输出模态 | 文本、音频 |
| Function Calling | 支持 | 联网搜索 | 支持 |
| 语音打断 | 支持 | 说话人增强 | 支持 |

<a id="上下文限制"></a>

## 上下文限制

| 参数 | 值 | 参数 | 值 |
| --- | --- | --- | --- |
| 最大输入长度（非思考模式下） | 240K | 最大输出长度（非思考模式下） | 16K |
| 上下文长度 | 256K | 最大思维链长度 | 16K |
| 最大输入长度（思考模式下） | 240K | 最大输出长度（思考模式下） | 16K |

<a id="模型价格"></a>

## 模型价格

模型价格请参见[模型调用计费](../model-user-guide/test-1/model-pricing.md#01caa1110fbvp)。

<a id="限流"></a>

## 限流

各地域的调用限制请参见[限流](../model-user-guide/get-started-with-models/rate-limit.md#739e085c10fxx)。

<a id="调用方式"></a>

<a id="invocation"></a>

## 调用方式

-   [API 参考](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)
-   [客户端事件](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)
