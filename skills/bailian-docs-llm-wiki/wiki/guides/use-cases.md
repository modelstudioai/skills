# use cases

百炼平台提供覆盖文本、图像、视频、语音等多模态场景的丰富用例，支持从基础 Prompt 工程、RAG 构建到实时音视频交互的全栈 AI 应用开发。本文档结构化梳理核心能力边界、关键参数与工程实践要点，面向开发者提供可直接落地的技术参考。

## 支持的模型/功能

百炼支持三大类模型调用路径：  
- **原生模型**：包括通义千问系列（如 `qwen3.8-omni-flash-realtime`）、万相系列（文生图 V1/V2、万相3.0 视频生成）等，具备完整 API 与控制台集成；  
- **三方模型直供**：通过统一接入层提供 DeepSeek、Kimi、GLM、MiniMax、MiMo、Stepfun、Unisound、Ling、Xing 等十余家厂商模型，均支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)；  
- **实时音视频模型**：依托 AOQ 或 WebRTC 协议，支持 `qwen3.8-omni-flash-realtime`、`qwen-audio-3.1-asr-flash-streaming`、`qwen3.8-livetranslate-flash-realtime` 等低延迟流式模型 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)；  
- **遗留能力**：部分图像编辑类模型（如虚拟模特、鞋靴模特、图像擦除补全）仍可调用，但已明确标注为“仅免费体验”，额度用尽后不可续费，建议迁移到 [图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) 等新模型。

> **注意**：文档中存在模型状态不一致问题。例如 `wanx-virtualmodel` 和 `shoemodel-v1` 在 [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) 和 [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) 中均声明“免费额度用完后不可调用且不支持付费”，但未提供替代方案细节；而 [图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) 虽被推荐为替代项，却未说明其是否完全覆盖旧模型能力。开发者应以控制台实际可用模型为准。

## 关键参数

不同模态模型的关键参数设计高度结构化：  
- **文生文**：核心为 `messages` 数组（含 `role`/`content`），支持 `stream`、`stream_options.include_usage`、`reasoning_effort`（控制思考深度）、`enable_thinking`（非标准参数，需通过 `extra_body` 传入）等；  
- **文生图**：`prompt`（正向提示词）、`negative_prompt`（反向提示词）、`prompt_extend`（是否启用大模型智能改写，默认 `true`）[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)；  
- **视频生成**：除 `prompt` 外，万相3.0 支持 `task_type`（文生视频/图生视频/参考生视频/视频编辑等）及对应输入组合（如首帧图、尾帧图、风格参考图等）；Vidu 模型则依赖结构化关键词（如 `大动态`、`左移`、`固定镜头`）触发运镜与动态效果；  
- **实时音视频**：`turn_detection`（设为 `null` 启用 Manual 模式，由客户端控制轮次；设为 `server_vad` 或 `semantic_vad` 启用服务端 VAD 自动检测）、`input_audio_buffer.append`（流式音频上行）与 `response.create`（显式触发回复）。

## 使用方式

典型接入流程遵循“准备→调用→处理”三阶段：  
1. **准备**：获取并配置 API Key（推荐设为环境变量），开通对应模型服务（如在控制台市场页点击“立即开通”），确认业务空间 ID 与地域匹配（多数三方模型仅限华北2北京）；  
2. **调用**：  
   - 文本类：使用 OpenAI Python SDK，设置 `base_url="https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1"`；  
   - 图像/视频类：使用 DashScope SDK 或 curl，注意异步任务需轮询 `task_id` 获取结果；  
   - 实时音视频：WebRTC 方式需浏览器端创建 `RTCPeerConnection` 并代理 SDP 交换；AOQ 方式需集成 Client SDK，按平台导入 `.aar`/`.framework` 及 Opus 插件，并申请运行时权限（`RECORD_AUDIO` 必选，`CAMERA` 按需）；  
3. **处理**：流式响应中区分 `reasoning_content`（思考过程）与 `content`（最终答案）；实时语音识别需解析 `sentence_end: true/false` 判断中间结果与终局结果；TTS 合成需监听 `onReceivedAudioFrame` 回调自主管理 PCM 播放队列。

## 限制和注意事项

- **地域与模型绑定严格**：绝大多数三方模型（DeepSeek、Kimi、GLM、MiniMax 等）及遗留图像模型仅支持华北2（北京）地域，且必须使用该地域的 API Key；跨地域调用将失败；  
- **限流维度双重约束**：API 同时受 RPM（每分钟请求数）、TPM（每分钟 [Token](../concepts/token.md) 数）、RPS（每秒请求数）、TPS（每秒 [Token](../concepts/token.md) 数）及 Traffic Burst（突发流量）限制，单一重试策略无效，需结合 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) 的服务端排队、客户端自适应拥塞控制或架构层 MQ 削峰；  
- **缓存与成本优化**：显式缓存（`cache_control`）可降低 90% 成本，但仅 Anthropic 协议模型（如 Claude Code）原生支持；其他模型需自行实现请求哈希+本地缓存；  
- **安全红线**：API Key 绝对禁止硬编码于客户端代码或提交至代码仓库，必须由业务 AppServer 统一鉴权并下发临时凭证；  
- **模型演进风险**：`xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月下线，文档已明确提示迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`；类似生命周期管理需持续关注各模型卡片更新。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)


