# use cases

百炼平台提供覆盖文本、图像、视频、语音等多模态场景的丰富用例，支持从基础 Prompt 工程、RAG 应用构建，到实时音视频交互、模型微调与部署的全链路开发。所有用例均基于统一 API 体系设计，兼顾易用性与生产级可靠性。

## 支持的模型/功能

百炼平台支持三大类核心能力模型：

- **文生文（Text-to-Text）**：包括 Qwen 系列（如 `qwen3.7-max`）、DeepSeek（`deepseek-v4-pro`）、Kimi（`kimi/kimi-k3.1-pro`）、GLM（`ZHIPU/GLM-5.3`）、MiniMax（`MiniMax/MiniMax-M2.7`）、Xing（`Xing/Xing4.1-Preview`）等主流开源及商业大模型，全部支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)、Anthropic Messages 协议及 DashScope 原生调用；[文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) 提供系统化 Prompt 设计框架与一键优化工具。

- **多模态生成**：涵盖文生图（万相 V1/V2）、文生视频（万相 3.0、Vidu）、图生视频、参考生视频等完整视频生成链路；其中 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) 明确支持 9 类任务类型（如文生视频、首尾帧生视频、主体/运动/风格参考等），并提供全模态提示词要素写作规范。

- **实时音视频与语音模型**：包括 `qwen3.8-omni-flash-realtime`（端到端多模态对话）、`qwen-audio-3.1-asr-flash-streaming`（流式语音识别）、`qwen3.8-livetranslate-flash-realtime`（实时语音翻译）、`qwen-audio-3.1-tts-flash`（语音合成）等，全部通过 AOQ 或 WebRTC 协议接入，支持 Manual 模式（按键控制）与 VAD 模式（服务端自动轮次检测）。

> **注意**：文档 41（虚拟模特生成）和文档 43（图像擦除补全）均明确标注“当前仅提供**免费体验**，免费额度用完后不可调用且不支持付费”，而文档 39（万相2.1图像编辑）和文档 40（人像风格重绘）未作此限制，开发者应优先选用后者作为生产替代方案。

## 关键参数

不同模型类别具有差异化关键参数，需按场景精准配置：

- **文本生成类**：通用参数包括 `model`、`messages`、`stream`；思考型模型（如 Kimi、GLM、Xing、Stepfun 等）需通过非标准字段启用推理过程：`enable_thinking`（OpenAI SDK 需置于 `extra_body`）、`reasoning_effort`（可选 `low`/`medium`/`high`/`max`/`xhigh`）、`thinking: {"type": "enabled"}`（Unisound）；[Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) 文档特别说明 `preserve_thinking` 可用于多轮对话中传递思考过程。

- **图像/视频生成类**：
  - 文生图：`prompt`（正向提示词）、`negative_prompt`（反向提示词）、`prompt_extend`（是否开启大模型智能改写，默认 `true`）；
  - 视频生成：除基础 `prompt` 外，万相 3.0 支持 `task_type` 显式指定任务（如 `"text_to_video"`、`"image_to_video_first_frame"`），Vidu 支持运镜关键词（如 `"镜头向左移动"`、`"推镜头"`）及动态强度（`"大动态"`/`"小动态"`）。

- **实时音视频类**：核心为 `turn_detection` 配置——设为 `null` 启用 Manual 模式（客户端控制起止），设为 `{"type": "server_vad"}` 或 `{"type": "semantic_vad"}` 启用服务端 VAD 模式；AOQ 场景下还需配置 `input_audio_buffer.append` / `commit` 和 `response.create` 事件触发逻辑。

## 使用方式

- **API 调用**：所有模型均支持 HTTP RESTful 接口与 SDK（DashScope、OpenAI 兼容 SDK）调用。地域与业务空间 ID 必须严格匹配，例如华北2（北京）地域需使用 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`；[DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) 文档强调其支持更长上下文，而 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) 则明确支持联网搜索与上下文缓存，二者能力存在差异，不可互换。

- **低代码集成**：RAG 应用可通过 LlamaIndex 快速构建，依赖 `llama-index-indices-managed-dashscope` 包直接对接百炼知识库服务；[基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) 提供完整的文档解析（DashScopeParse）、索引创建与查询示例。

- **Prompt 工程化**：支持结构化 Prompt 框架（角色+任务+约束+输出格式）、公式化撰写（如文生图“主体+场景+风格”、视频“主体+场景+运动”）、以及显式缓存标记（`cache_control`）提升 Agent 长上下文稳定性；[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) 明确指出 Claude Code、Open Code 等工具原生支持该机制。

## 限制和注意事项

- **地域与模型绑定**：多数三方模型（如 Kimi、MiniMax、GLM-智谱、MiMo、Stepfun、Unisound、Ling、Xing）均强制限定仅在**华北2（北京）地域可用**，且必须使用该地域的 API Key 与业务空间 ID；跨地域调用将失败。

- **限流策略**：百炼 API 按主账号维度、模型独立实施三重限流：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst）。突发流量建议优先启用“服务端排队等待”（加 `X-DashScope-Queue-Enable: true` 请求头）；[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) 提供从平台配置、客户端流控到架构兜底的完整方案矩阵。

- **模型生命周期**：部分历史模型已进入维护期或即将下线，例如 MiMo 文档明确提示 `xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月 21 日下线，推荐迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`；所有 `legacy-resources` 相关文档（如文档 37–43）均属历史模型，新项目应避免依赖。

- **安全与合规**：API Key **严禁硬编码于客户端代码或提交至代码仓库**，必须由业务 AppServer 统一管理并动态下发临时凭证；实时音视频场景需在 Android/iOS/HarmonyOS 中显式申请 `RECORD_AUDIO`、`CAMERA` 等运行时权限。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)


