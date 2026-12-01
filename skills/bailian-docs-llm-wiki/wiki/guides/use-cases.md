# use cases

百炼平台提供覆盖文本、图像、视频、语音、多模态等多领域的 AI 应用场景支持，面向开发者提供标准化 API 接口、结构化 Prompt 指南、模型调优与部署能力，以及实时音视频交互等工程化实践方案。所有用例均基于真实可调用的模型服务，并强调参数准确性、地域约束和生产环境适配性。

## 支持的模型/功能

百炼支持三大类核心能力模型：

- **文生文（LLM）**：包括通义千问系列（Qwen）、三方模型（如 DeepSeek、Kimi、GLM、MiniMax、MiMo、Stepfun、Ling、Xing、Unisound）及自定义微调模型。所有主流三方模型均通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)接入，支持 `enable_thinking` / `reasoning_effort` 等深度推理控制参数 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)。
- **文生图/图生图/图像编辑**：万相系列（如 `wanx-text-to-image-v2`、`wanx-style-repaint-v1`、`wanx-image-edit`），覆盖创意生成、风格重绘、虚拟模特、鞋靴试穿等垂直场景 [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)。
- **文生视频/图生视频/视频编辑**：万相3.0（`wan3-video-generation`）、Vidu 及历史视频模型，支持多任务类型（文生视频、首帧/首尾帧生视频、参考生视频、视频编辑、视频延长）及全模态提示词控制 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。

> **注意**：文档 37–43 中所列“历史模型”（如 `wanx-style-repaint-v1`、`shoemodel-v1`）已明确标注为“仅免费体验，额度用完后不可调用且不支持付费”，实际生产环境应优先选用新版万相2.1或万相3.0等持续维护模型。

## 关键参数

不同模态模型的关键参数设计高度结构化，但存在跨模型差异：

- **文本生成类**：统一支持 `model`、`messages`、`stream`；思考模式由非标准参数控制：
  - `enable_thinking`（DeepSeek、Kimi、MiMo、Ling、Xing、GLM）需通过 `extra_body` 传入；
  - `thinking: {"type": "enabled"}`（Unisound）；
  - `reasoning_effort`（Kimi、GLM、Unisound、Stepfun）控制推理强度（`low`/`medium`/`high`/`max`/`xhigh`）。
- **图像生成类**：核心参数为 `prompt`（正向提示词）与 `negative_prompt`（反向提示词）；万相 V2 新增 `prompt_extend`（默认 `true`，启用大模型智能改写）[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)。
- **视频生成类**：万相3.0 支持 `task_type` 显式指定任务（如 `text_to_video`、`image_to_video_first_frame`）；Vidu 强依赖提示词语序与关键词触发（如 `"大动态"`、`"镜头推"`）；所有视频模型均需严格遵循“主体+场景+运动”基础公式。
- **实时音视频类**：AOQ/WeRTC 场景下关键参数为 `turn_detection`（`server_vad`/`semantic_vad`/`null`）和 `input_audio_buffer.commit`（Manual 模式必需）。

## 使用方式

- **API 调用**：所有模型均支持 HTTP RESTful API 与 SDK（DashScope / OpenAI 兼容）两种方式。[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)需配置地域专属 `base_url`（如华北2北京为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`），且 `{WorkspaceId}` 必须替换为真实业务空间 ID。
- **Prompt 工程**：
  - 文生文：推荐使用 Prompt 框架（角色+背景+任务+输出要求+约束），并利用平台提供的 [Prompt一键优化工具](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) 进行自动扩写。
  - 文生图/视频：必须按公式组织提示词（如文生图=主体+场景+风格；文生视频=主体+场景+运动），避免模糊术语，强化关键风格词在句首/中/尾的重复。
- **实时交互**：WebRTC 方案适用于浏览器端低延迟语音，需处理 SDP 交换代理；AOQ 方案适用于移动端（Android/iOS/HarmonyOS），需集成 Opus 插件并管理音频/数据双轨事件流。
- **RAG 与 Agent**：基于 LlamaIndex 构建 RAG 应用时，必须使用 `DashScopeParse` 解析器处理 PDF/DOCX 文件，并设置 `DASHSCOPE_WORKSPACE_ID` 环境变量指定业务空间 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。

## 限制和注意事项

- **地域强约束**：绝大多数三方模型（DeepSeek、Kimi、GLM、MiniMax、MiMo、Stepfun、Ling、Xing、Unisound、人像重绘、虚拟模特、鞋靴模特）**仅限华北2（北京）地域使用**，且必须使用该地域的 API Key 和 Workspace ID。其他地域（如新加坡、美国弗吉尼亚）仅部分模型（如 Kimi、GLM、MiniMax 的 OpenAI 接口）可用。
- **限流机制**：百炼 API 按主账号维度、模型独立计算 RPM/TPM（分钟级）、RPS/TPS（瞬时）、Traffic Burst（增速）三重限流。突发流量推荐优先启用 [服务端排队等待](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)，仅需添加请求头 `X-DashScope-Queue-Enable: enable`。
- **缓存与成本**：显式缓存（`cache_control`）可降低 90% 成本，但仅 Anthropic 协议（Claude Code、AOQ）原生支持；[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)暂不支持。
- **安全与合规**：
  - API Key **严禁硬编码于客户端代码或提交至仓库**，必须由业务 AppServer 统一鉴权并下发临时凭证；
  - 图像/视频输入 URL **禁止含中文字符**，文件大小、分辨率、格式均有明确上限（如图像实例分割要求单边 512–4096 像素，≤10MB）；
  - 实时音视频需在 AndroidManifest.xml / Info.plist 中声明 `RECORD_AUDIO` 等权限，并在运行时申请用户授权。

## 来源文档

- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)


