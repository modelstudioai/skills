---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-4-live
---

# qwen-audio-4-live

千问实时语音模型服务（Qwen-Audio-4-Live）是新一代原生全双工语音交互模型服务，全面升级模型智能、低时延双工交互与 Agentic 任务执行能力，带来更聪明、更自然、更能办事的“边听边说、边聊边办”体验。模型进一步提升复杂问题理解、逻辑推理、多轮上下文理解及指令遵循能力，能够更准确地理解用户需求，处理复杂问题及多约束任务。同时，大幅降低接话时延，通过语义级话轮控制，结合上下文、语气及停顿，更准确地判断用户是在思考、附和、补充信息还是主动打断，并支持模型主动插话与双向打断，实现更流畅、更具主动性、更接近真人的实时交流。服务采用前台语音模型与后台推理模型协同的架构，进一步强化任务意图识别、执行决策与工具调用能力，支持前后台分别注册工具，实现任务智能分发与协同执行。简单任务由前台快速处理，复杂任务交由后台执行。任务执行期间，用户仍可持续交流，随时补充、修改或取消任务，模型将任务进展与执行结果自然融入对话。此外，服务进一步提升语音生成的自然度、稳定性与情感表现力，增强方言、唱歌、共情及角色扮演能力，支持多人语音交互，并引入 Standby 待机模式，降低长连接场景下的空闲推理开销，适用于个人智能助手、办公 Agent、智能座舱、具身智能、AI 硬件、客户服务、教育陪练及情感陪伴等场景。

<a id="推理服务供应商"></a>

## 推理服务供应商

qwen-audio-4-live 模型的推理服务供应商为阿里云百炼。

<a id="模型能力"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、音频 | 输出模态 | 文本、音频 |

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | 文本、音频 | 输出模态 | 文本、音频 |

<a id="上下文限制"></a>

## 上下文限制

| 参数 | 值 |
| --- | --- |
| 最大输入长度 | 64K |

<a id="模型价格"></a>

## 模型价格

模型价格请参见[模型调用计费](../../../test-1/model-pricing.md#qwen-audio-live-pricing)。

<a id="限流"></a>

## 限流

各地域的调用限制请参见[限流](../../rate-limit.md#qwen-audio-live-rate-limit)。

<a id="调用方式"></a>

<a id="invocation"></a>

## 调用方式

-   [API 参考](../../../../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md)
    
-   [系统音色](../../../../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md#live-session-voice)
    
-   [音色复刻 HTTP API](../../../../_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md#h3-create-enrollment)
