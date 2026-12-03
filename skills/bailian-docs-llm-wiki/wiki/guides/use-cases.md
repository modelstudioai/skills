# use cases

百炼平台的 use cases 覆盖从基础文本生成到多模态实时交互的完整技术栈，为开发者提供可直接集成的端到端解决方案。核心能力包括结构化 Prompt 工程、多模态内容生成（文生图/文生视频/图生视频）、RAG 应用构建、模型微调与部署、显式缓存优化、限流应对，以及面向硬件终端的实时音视频交互套件。所有方案均基于生产级 API 设计，强调稳定性、可扩展性与工程落地性。

## 支持的模型/功能

百炼支持两类核心模型能力：**通用大语言模型（LLM）** 和 **多模态生成模型（AIGC）**。

- **LLM 类**：除自研 Qwen 系列外，还通过统一接入层提供 DeepSeek、Kimi、GLM、MiniMax、Stepfun、Ling、Xing、MiMo、Unisound 等十余家第三方厂商模型。所有模型均支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（`chat/completions`），并统一支持 `enable_thinking` / `reasoning_effort` 等深度思考参数控制推理过程 [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)。  
- **AIGC 类**：覆盖万相（WanX）全系图像与视频模型，包括文生图 V1/V2、通用图像编辑、人像风格重绘、虚拟模特、鞋靴模特、人物实例分割、图像擦除补全；视频生成支持文生视频、图生视频（首帧/首尾帧）、参考生视频及视频编辑等全链路能力 [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)。  
- **实时交互类**：提供 WebRTC 与 AOQ 两种接入模式，分别面向浏览器端低延迟场景和移动端/嵌入式设备。支持 qwen3.8-omni-flash-realtime、qwen-audio-3.1-asr-flash-streaming、qwen3.8-livetranslate-flash-realtime 等实时语音/翻译/合成模型 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)。

> **注意**：文档 39（虚拟模特生成）、40（鞋靴模特）、41（人物实例分割）、42（图像擦除补全）均明确标注“当前仅提供免费体验，免费额度用完后不可调用且不支持付费”，而文档 37（万相2.1通用图像编辑）未作此限制，建议优先采用后者作为生产环境替代方案。

## 关键参数

不同模型类型的关键参数存在显著差异，需严格按规范配置：

- **文本生成模型**：核心参数为 `model`（模型 ID）、`messages`（对话历史）、`stream`（流式开关）。深度思考能力由非标准参数控制：`enable_thinking`（True/False）、`reasoning_effort`（max/high/low/xhigh）、`thinking`（云知声专用 JSON 结构）。OpenAI SDK 调用时，非标准参数需通过 `extra_body` 传入 [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)。  
- **文生图模型**：关键参数为 `prompt`（正向提示词）、`negative_prompt`（反向提示词）、`prompt_extend`（是否启用大模型智能扩写，默认 true）[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)。  
- **文生视频模型**：核心为 `prompt`，其结构化公式为 `主体 + 场景 + 运动`（基础）或 `主体（描述）+ 场景（描述）+ 运动（描述）+ 美学控制 + 风格化`（进阶）[万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。  
- **实时音视频模型**：关键参数为 `turn_detection`（轮次检测模式：`server_vad`/`semantic_vad`/`null`），Manual 模式下需客户端显式调用 `input_audio_buffer.commit` 和 `response.create` [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)。

## 使用方式

所有能力均通过标准化 API 调用，但接入路径因场景而异：

- **标准 RESTful API**：适用于所有模型。需配置地域专属 endpoint（如华北2为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），并在请求头中携带 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。HTTP 示例见 [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) 的 curl 调用。  
- **SDK 封装调用**：推荐 Python 开发者使用 `dashscope` 或 `openai` SDK。`dashscope` SDK 对异步任务（如图像生成）自动封装轮询逻辑；`openai` SDK 则需手动处理 `extra_body` 参数 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。  
- **实时交互协议**：WebRTC 模式需在浏览器中创建 `RTCPeerConnection` 并处理 SDP 交换；AOQ 模式需集成客户端 SDK，并通过 Data 轨传输事件、Audio 轨传输媒体流 [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)。  
- **低代码工具链**：Prompt 一键优化、知识库管理、Agent 工作流编排等能力可通过百炼控制台可视化操作，无需编码 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)。

## 限制和注意事项

- **地域与权限绑定**：绝大多数 AIGC 模型（万相系列、虚拟模特、鞋靴模特等）及部分第三方模型（DeepSeek-硅基流动、Kimi-月之暗面等）**仅限华北2（北京）地域使用**，且必须使用该地域的 API Key。跨地域调用将失败 [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)。  
- **限流策略**：API 按 RPM（每分钟请求数）、TPM（每分钟 Token 数）、RPS（每秒请求数）、TPS（每秒 Token 数）及 Traffic Burst（突发流量）五维限流。突发流量阈值动态调整，建议采用渐进式压测而非瞬时高并发 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)。  
- **缓存与成本**：显式缓存（`cache_control`）可降低 90% 成本，但首次写入有 25% 额外开销；其效果依赖于输入内容的确定性，动态系统信息（如当前时间、Git 状态）会破坏缓存命中率，建议通过 `--exclude-dynamic-system-prompt-sections` 参数剥离 [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)。  
- **模型生命周期**：部分模型已明确下线计划，例如 `xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月 21 日下线，文档强烈推荐迁移到 `xiaomi/mimo-v2.6-pro-ultraspeed` [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)。  
- **安全合规**：API Key 必须存储于服务端（AppServer），**严禁硬编码至客户端代码或提交至代码仓库**。所有实时音视频方案均要求业务 AppServer 承担鉴权职责，客户端仅持有短期连接凭证 [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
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
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)


