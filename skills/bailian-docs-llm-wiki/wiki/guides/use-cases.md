# use cases

百炼平台的 use cases 文档面向开发者，系统梳理了模型调用的核心实践路径，覆盖文生文、文生图、文生视频、RAG、实时音视频、三方模型集成等主流场景。所有用例均基于真实 API 能力设计，强调可复现性与工程落地性，不包含营销性描述或功能承诺。

## 支持的模型/功能

百炼支持多模态生成与推理能力，主要包括：
- **文本生成类**：Qwen 系列（如 `qwen3.7-max`）、DeepSeek（`deepseek-v4.1-flash`）、Kimi（`kimi-k3.1-pro`）、GLM（`ZHIPU/GLM-5.3`）、MiniMax（`MiniMax-M2.7`）、MiMo（`xiaomi/mimo-v2.6-pro-ultraspeed`）、Stepfun（`stepfun/step-5-preview`）、Ling（`antdigital/Ling-3.1-flash`）、Xing（`Xing/Xing4.1-Preview`）、Unisound（`unisound/unisound-u2`）等，全部支持 [OpenAI 兼容接口](../concepts/openai-compatibility.md)及思考模式（`enable_thinking` 或 `reasoning_effort` 参数控制）；
- **图像生成类**：万相系列（`wanx-text-to-image-v2`、`wanx-style-repaint-v1`、`wanx-x-painting`），支持文生图、风格重绘、局部重绘等；[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)详细说明了 prompt 与 negative_prompt 的协同使用方式；
- **视频生成类**：万相3.0（`wan3-video-generation`）、Vidu（`vidu-video-generation`）、legacy 文生视频 API，支持文生视频、图生视频、参考生视频等多种任务类型；[万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)明确列出了各任务类型的输入素材组合规则；
- **实时音视频类**：`qwen3.8-omni-flash-realtime`、`qwen-audio-3.1-asr-flash-streaming`、`qwen3.8-livetranslate-flash-realtime`、`fun-asr-realtime` 等，通过 WebRTC 或 AOQ SDK 接入，适用于低延迟语音交互场景；
- **RAG 类**：基于 LlamaIndex 的托管知识库服务，支持 DashScopeParse 文档智能解析与切分；[基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)提供了完整 Python 示例与业务空间 ID 配置说明。

> **注意**：部分 legacy 图像模型（如 `wanx-virtualmodel`、`shoemodel-v1`、`image-instance-segmentation`、`image-erase-completion`）已标注“仅提供免费体验，额度用完后不可调用且不支持付费”，官方推荐迁移到 [图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) 或千问图像编辑方案。

## 关键参数

不同模态模型的关键参数存在显著差异，开发者需按模型类型严格匹配：
- **文本模型通用参数**：`model`（必填，指定模型 ID）、`messages`（必填，结构化对话历史）、`stream`（布尔值，控制[流式输出](../concepts/streaming.md)）、`stream_options.include_usage`（流式响应中返回 Token 消耗）、`reasoning_effort`（控制思考深度，可选 `low`/`medium`/`high`/`max`/`xhigh`）；非标准参数如 `enable_thinking`、`thinking`、`preserve_thinking` 需通过 `extra_body`（Python SDK）或顶层字段（Node.js SDK）传入；
- **图像模型关键参数**：`prompt`（正向提示词）、`negative_prompt`（反向提示词）、`prompt_extend`（V2 默认 `true`，启用大模型智能改写）；[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)强调 `prompt_extend` 对生成质量的提升作用；
- **视频模型关键参数**：除 `prompt` 外，万相3.0 支持 `task_type`（如 `text_to_video`、`image_to_video_first_frame`）和多模态参考输入（首帧图、尾帧图、风格图、音频等）；Vidu 支持 `dynamic_control`（如 `大动态`）、运镜关键词（如 `镜头向左移动`）等细粒度控制；
- **实时模型关键参数**：WebRTC 场景下必须启用 `server_vad`（服务端语音活动检测），不支持手动 VAD；AOQ 场景下需区分 `Inference` 协议（如 ASR）与 `Realtime` 协议（如语音对话），协议类型决定事件格式与音频传输方式。

## 使用方式

统一遵循“开通服务 → 配置凭证 → 构造请求 → 处理响应”四步流程：
- **服务开通**：所有三方模型（DeepSeek、Kimi、GLM、MiniMax 等）均需在百炼控制台 [模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market) 搜索并开通对应卡片；实时模型需在控制台创建对应应用获取 App ID；
- **凭证配置**：API Key 必须通过环境变量（如 `DASHSCOPE_API_KEY`）注入，严禁硬编码；业务空间 ID（`{WorkspaceId}`）需从控制台获取，并拼入 `base_url`（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`）；
- **请求构造**：优先使用 OpenAI 兼容 SDK（`openai==1.50.0+`），`base_url` 和 `model` 字段按文档要求填写；图像/视频类请求需注意文件上传方式（URL、Base64、本地路径）及异步任务处理逻辑（提交 + 轮询）；
- **响应处理**：流式响应需按 chunk 解析 `delta.reasoning_content` 与 `delta.content`；实时音视频需监听 `ontrack`（WebRTC）或 `onReceivedAudioFrame`（AOQ）等生命周期回调；异步图像任务需轮询 `GET /api/v1/tasks/{task_id}` 获取结果。

## 限制和注意事项

- **地域与接入点强绑定**：绝大多数三方模型（DeepSeek、Kimi、GLM、MiniMax、MiMo、Stepfun、Ling、Xing、Unisound）及 legacy 图像模型**仅支持华北2（北京）地域**，且必须使用 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 域名；跨地域调用将失败；
- **限流策略双重约束**：API 同时受 RPM（每分钟请求数）、TPM（每分钟 Token 数）、RPS（每秒请求数）、TPS（每秒 Token 数）及 Traffic Burst（突发流量）限制；[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)建议优先启用服务端排队等待（添加 `X-DashScope-Queue-Enable: enable` 请求头）；
- **缓存与成本优化**：显式缓存（`cache_control`）对高频复用 Prompt 场景可降本 90%，但需注意 Claude Code 默认 system prompt 包含动态信息（git 状态、日期），会降低跨会话命中率，建议启动时加 `--exclude-dynamic-system-prompt-sections` 参数；
- **安全合规红线**：API Key 绝对禁止出现在客户端代码（如 Android/iOS App、前端 JS）或公开仓库中；实时音视频场景中，连接凭证（Token）必须由业务 AppServer 动态签发，客户端仅作临时使用；
- **模型生命周期风险**：小米 MiMo 模型 `xiaomi/mimo-v2.5-pro` 已明确标注将于 2026 年 10 月 21 日下线，必须提前迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)


