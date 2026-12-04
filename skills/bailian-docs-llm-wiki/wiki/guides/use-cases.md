# use cases

本页汇总百炼平台「实践教程」目录下的开发者用例，覆盖 Prompt 工程、三方模型接入、实时音视频交互、RAG 与模型调优、成本与稳定性优化，以及历史图像模型的迁移建议。所有用例均以 API/SDK 调用为核心，前置条件统一为：开通百炼、获取对应地域的 API Key 并配置到环境变量（参见 [实践教程](../../raw/model-user-guide/use-cases.md) 的完整目录）。

## 一、Prompt 工程

### 文本生成

[文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) 的核心原则是"清晰、具体、无歧义"，推荐使用 Prompt 框架（背景 + 目的 + 风格 + 语气 + 受众 + 输出格式）组织输入。控制台提供 **自动优化** 工具，可对 Prompt 自动扩写和补充细节；该功能通过大模型实现，按推理 Token 计费。

### 图像生成

[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) 适用于万相文生图 V1/V2，关键参数：

| 参数 | 说明 |
| --- | --- |
| `prompt` | 正向提示词，支持中英文 |
| `negative_prompt` | 反向提示词，描述不希望出现的内容 |
| `prompt_extend` | 仅 V2 支持，大模型智能改写 [prompt](prompt.md)，默认 `true`，推荐保持默认 |

基础公式：**主体 + 场景 + 风格**；进阶可叠加景别、视角、镜头类型、光线等词典要素。

### 视频生成

- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)：基础公式为 **主体 + 场景 + 运动**，进阶公式追加主体/场景/运动的细节描述、美学控制（光源、景别、运镜）与风格化。
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)：wan3.0 支持文生视频、首帧/首尾帧图生视频、8 类参考生视频（主体/运动/风格/音频/白模/分镜/关键帧/文档网页）、视频编辑与延长。平台提供提示词优化 Skill（下载 `wan3-pe.zip`，在 AI 对话框输入 `/wan3-pe <提示词>` 调试）。
- Vidu 模型使用独立公式 **主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介**，且特定关键词（如"大动态"、"镜头推进"）可直接触发运动幅度与运镜变化，详见 [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)。

> **注意**：万相与 Vidu 的提示词公式和触发词机制不同，不要跨模型套用；Vidu 的关键词触发能力在万相文档中未定义。

## 二、三方模型接入

百炼同时提供两类三方模型服务，接入方式与限制差异明显（目录见 [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)）：

| 类型 | 代表 | 地域 | 开通方式 |
| --- | --- | --- | --- |
| 阿里云部署 | DeepSeek、Kimi、GLM、MiniMax | 北京及多个海外地域（各模型不同） | 直接调用 |
| 供应商直供 | 硅基流动 DeepSeek、快手万擎 DeepSeek、月之暗面 Kimi、智谱 GLM、稀宇 MiniMax、小米 MiMo、阶跃 Stepfun、云知声、蚂蚁 Ling、星辰 Xing | **仅华北2（北京）** | 需先在模型市场开通并授权 |

### 通用调用方式

统一使用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，Base URL 为业务空间专属域名：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",           # 直供模型带供应商前缀
    messages=[{"role": "user", "content": "你是谁"}],
    stream=True,
    extra_body={"enable_thinking": True},  # 非 OpenAI 标准参数
)
```

要点：

- `{WorkspaceId}` 替换为真实业务空间 ID；API Key 必须与地域、业务空间匹配。
- `enable_thinking` 非 OpenAI 标准参数：Python SDK 经 `extra_body` 传入，Node.js SDK 作为顶层参数。
- 思考内容通过流式响应的 `reasoning_content` 字段返回，正文在 `content` 字段。
- DashScope 原生方式部分模型也支持（Java SDK ≥ 2.19.4），增量输出用 `incremental_output`。

### 思考模式差异（易踩坑）

| 模型 | 思考控制 |
| --- | --- |
| kimi/kimi-k3、k3.1-pro、k2.7-code 系列 | 仅思考模型，不可关闭 |
| kimi/kimi-k2.6 | `enable_thinking` 控制，默认开启 |
| stepfun/step-3.7-flash、step-5 | 强制思考，不支持关闭；`reasoning_effort`: low/medium/high |
| unisound/unisound-u2 | 用 `thinking: {"type": "enabled"/"disabled"}` 而非 `enable_thinking`；`reasoning_effort` 支持 xhigh |
| xiaomi/mimo-v2.5-pro、Xing、Ling | `enable_thinking` 控制，默认开启 |
| ZHIPU/GLM-5.3 | `reasoning_effort`: max（默认）/high/low |

其他限制：Xing 与 Ling [流式输出](../concepts/streaming-output.md)时 `stream_options.include_usage` 强制为 `true`；Kimi/Ling 支持 `preserve_thinking` 在多轮对话中传递思考过程。协议支持上，`kimi-k3.1-pro` 支持 Chat Completions、Responses、Anthropic Messages 与 DashScope 四种；GLM 的 Responses API 仅 `glm-5.2`/`glm-5.3` 且限北京与新加坡。

> **注意**：同名模型不同供应商能力不一致——硅基流动 DeepSeek 上下文更长，但联网搜索与上下文缓存仅阿里云供应商支持（见 [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)）。另外 [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) 已公告 `xiaomi/mimo-v2.5-pro` 将于 2026-10-21 下线，应迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`，但该文档示例注释仍描述 v2.5-pro 的默认行为，以模型列表页为准。

## 三、实时音视频交互

接入通道分两种（目录见 [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)）：

- **WebRTC**：浏览器端低延迟场景，UDP 传输音频，内置回声消除与降噪。仅支持服务端 VAD（`server_vad`/`semantic_vad`），**不支持手动模式**。浏览器受 CORS 限制无法直接完成 SDP 交换，Demo 用 curl 代劳，生产环境须由业务后端代理。可接入多模态交互套件（面向眼镜/学习机/机器人硬件）或 qwen3.8-omni-flash-realtime。
- **AOQ Client SDK**：Android/iOS 等客户端，Audio 轨传媒体、Data 轨传事件。API Key 只保存在业务 AppServer，客户端每次建连前从 AppServer 获取临时凭证。

典型场景与模型对应：

| 场景 | 模型 | 关键机制 |
| --- | --- | --- |
| 按键语音对话 | qwen3.8-omni-flash-realtime | Manual 模式：`turn_detection: null`，客户端 `input_audio_buffer.commit` + `response.create` |
| 实时语音对话 | qwen-audio-3.1-realtime-plus | server_vad 自动划分轮次 |
| 语音输入法 | qwen-audio-3.1-asr-flash-streaming | Inference 协议；预取凭证、点击即采集、倍速补发追平 |
| 实时字幕/转写 | fun-asr-realtime | Inference 协议（run-task / result-generated / finish-task） |
| 语音合成 | qwen-audio-3.1-tts-flash | 需 SDK ≥ 1.4.2 的 `onReceivedAudioFrame` 回调，应用自管播放缓存 |
| 实时翻译 | qwen3.8-livetranslate-flash-realtime | Opus 音频，视觉增强需额外摄像头权限 |

> **注意**：TTS 场景下服务端空闲约 60 秒会断连，若使用 SDK 内置播放器，缓存中未播完的音频会丢失——务必采用外部播放器模式自行管理队列（见 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)）。ASR/TTS 类模型走 Inference 协议，Omni/Audio-Realtime 走 Realtime 协议，事件语义不可混用。

## 四、RAG、模型调优与端到端方案

- **RAG**：[基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)，安装 `llama-index-core`、`llama-index-llms-dashscope`、`llama-index-indices-managed-dashscope`（Python 3.9–3.12）。`DashScopeParse` 在线解析 .doc/.docx/.pdf，单文件 ≤ 100 MB 且 ≤ 1000 页；需先开通知识库服务，跨业务空间时设置 `DASHSCOPE_WORKSPACE_ID`。
- **自定义模型**：流程为 数据准备 → 调优 → 部署 → 评测，不满意可换基座/扩数据/调超参后重训。**调优完成的模型必须先部署到独占实例才能调用和评测**，部署按实例规格计费。
- **文档转视频**：LLM 切片总结 → Marp 生成演示文稿图片 → TTS 生成语音与字幕 → FFmpeg 合成视频，依赖本地安装 FFmpeg 与 Marp CLI，官方提供完整代码包。
- 更多场景化方案（深度研究、NL2SQL、数字人、声音克隆、支付宝 MCP 收款等）见 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)。

## 五、稳定性与成本优化

### 限流应对

[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)：限流按主账号 × 模型独立计算，含 RPM/TPM（分钟配额）、RPS/TPS（瞬时频率）、Traffic Burst（增速）三类规则，触发后通常 1 分钟内恢复。按改动成本递进选择：

1. **平台配置**：服务端排队等待（突发流量首选，只需加一个请求头）、PTU、Batch API。
2. **客户端流控**：基础重试 → 指数退避 → 令牌桶 → 自适应拥塞控制。
3. **架构兜底**：模型降级 Fallback、消息队列削峰填谷。

`429`（Throttling.RateQuota / limit_requests）需先按诊断表定位触发维度，单纯"遇错重试"对双维度限流效果有限。

### 显式缓存

[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)：在请求中添加 `cache_control` 标记可实现 100% 确定性命中。首次写入产生标准价格 25% 的额外开销，命中节省 90% 成本，至少命中一次即整体划算。适用于高频复用 Prompt 和 Agent 长上下文管理。Claude Code（v2.x 起默认携带标记）等工具经 Anthropic 兼容端点接入即自动生效：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
claude --exclude-dynamic-system-prompt-sections  # 可选：提升跨会话命中率
```

Token Plan / Coding Plan / 按量计费的端点各不相同，需按套餐选择。

## 六、历史图像模型与迁移

以下模型位于历史模型目录，**均仅限华北2（北京）地域**，多数只提供 HTTP 异步 API（提交任务获取 `task_id` → 轮询结果），限流普遍为下发 QPS 2、并发处理任务 1：

| 模型 | 状态 | 替代方案 |
| --- | --- | --- |
| wanx-style-repaint-v1（人像风格重绘） | 付费可用，0.12 元/张 | — |
| wanx-virtualmodel / virtualmodel-v2（虚拟模特） | 仅免费体验，额度用完不可调用 | 图像编辑-千问 / 万相2.1 |
| shoemodel-v1（鞋靴模特） | 仅免费体验 | — |
| image-instance-segmentation（人物实例分割） | 仅免费体验 | — |
| image-erase-completion（图像擦除补全） | 仅免费体验 | 图像编辑-千问 / 万相2.1 |

人物实例分割 + 图像擦除补全可组合实现 AI 人体消除（先取像素级 mask，再按 mask 擦除）。通用编辑需求推荐直接使用 [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)，支持文本指令扩图、去水印、风格迁移、局部重绘等，DashScope SDK（≥ 2.0.1）封装了异步逻辑，上层表现为同步调用。

> **注意**：新项目不要依赖"仅免费体验"的历史模型做生产链路——免费额度耗尽后无法付费续用；输入限制也较严（如鞋靴模特要求长短边比在 [2:3, 3:2]、多视角图少于 3 张，实例分割单边 512–4096 px、≤ 10 MB、URL 不含中文）。

## 来源文档

- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md) · [官网](https://help.aliyun.com/zh/model-studio/xing)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md) · [官网](https://help.aliyun.com/zh/model-studio/antdigital)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)



