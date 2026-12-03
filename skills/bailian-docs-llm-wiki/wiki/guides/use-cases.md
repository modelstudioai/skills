# use cases

百炼平台提供覆盖文本、图像、视频、语音等多模态内容生成与处理的完整用例体系，支持从基础 Prompt 工程到复杂实时交互的全栈开发。本文档面向开发者，结构化梳理核心能力边界、关键参数、调用方式及实践约束，避免营销性描述，聚焦可落地的技术事实。

## 支持的模型/功能

百炼支持三大类模型调用路径：  
- **原生模型**：包括通义千问系列（如 `qwen3.7-max`）、万相系列（如 `wanx-text-to-image-v2`）、Qwen-Omni 实时多模态模型（如 `qwen3.8-omni-flash-realtime`）等，均通过统一 API 接口调用；  
- **三方直供模型**：通过百炼统一接入层调用 DeepSeek、Kimi、GLM、MiniMax、MiMo、Stepfun、Unisound、Ling、Xing 等厂商模型，各模型在华北2（北京）地域均需使用专属业务空间域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)；  
- **Legacy 与专用模型**：如虚拟模特（`wanx-virtualmodel`）、鞋靴模特（`shoemodel-v1`）、人物实例分割（`image-instance-segmentation`）等历史图像模型，当前仅限免费体验且额度用完即不可调用 [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)。

> **注意**：部分 Legacy 模型（如 `wanx-virtualmodel`、`shoemodel-v1`、`image-instance-segmentation`）明确标注“免费额度用完后不可调用且不支持付费”，无替代付费通道，生产环境应规避依赖。

## 关键参数

不同模态任务的关键参数存在显著差异：  
- **文生文**：核心为 `messages` 数组（含 `role`/`content`），支持 `stream` [流式输出](../concepts/streaming.md)及 `stream_options.include_usage` 返回 Token 消耗；思考型模型（如 `kimi/kimi-k3.1-pro`、`stepfun/step-5`）需通过 `reasoning_effort`（`max`/`medium`/`low`）或 `extra_body={"enable_thinking": true}` 控制推理深度 [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)；  
- **文生图/图生图**：`prompt`（正向提示词）与 `negative_prompt`（反向提示词）为必需字段；万相 V2 支持 `prompt_extend: true` 启用大模型智能改写；  
- **视频生成**：万相3.0 支持 `task_type` 显式声明任务类型（如 `text_to_video`、`image_to_video_by_first_and_last_frame`、`video_editing`），并需按任务类型组合输入（提示词、首帧图、尾帧图、参考视频等）；  
- **实时音视频**：AOQ 协议下需区分 `Audio` 轨（传输原始音频流）与 `Data` 轨（传输事件），`turn_detection` 参数决定轮次控制模式（`server_vad` 自动检测 或 `null` 手动提交）。

## 使用方式

- **API 调用**：所有模型均支持 [OpenAI 兼容接口](../concepts/openai-compatibility.md)（需配置 `base_url` 为业务空间专属域名）和 DashScope 原生 SDK；HTTP 请求必须携带 `Authorization: Bearer ${DASHSCOPE_API_KEY}`；  
- **Prompt 工程**：文生文推荐使用 [Prompt 框架](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) 结构化设计（角色+背景+指令+约束）；文生图/视频需遵循公式化结构（如“主体+场景+运动”），并善用提示词词典细化美学控制；  
- **RAG 集成**：基于 LlamaIndex 构建时，需使用 `DashScopeParse` 解析器处理文档，其支持 `.pdf`/`.docx` 等格式（单文件 ≤100MB，≤1000页）；  
- **实时交互**：WebRTC 方案适用于浏览器端低延迟语音（需处理 SDP 交换代理），AOQ 方案适用于移动端（需集成 `AoqClientSdk` 及 Opus 插件，并严格管理运行时权限如 `RECORD_AUDIO`）。

## 限制和注意事项

- **地域与域名强绑定**：除特别说明外，所有三方模型（DeepSeek、Kimi、GLM 等）及 Legacy 图像模型仅支持华北2（北京）地域，且必须使用 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 域名，旧域名 `https://dashscope.aliyuncs.com` 不保证兼容性；  
- **限流维度双重约束**：API 同时受 RPM（每分钟请求数）、TPM（每分钟 Token 数）及瞬时 RPS/TPS 限制，突发流量易触发 `429` 错误；推荐优先启用服务端排队等待（加 `X-DashScope-Queue-Enable: enable` 请求头）而非简单重试；  
- **缓存与成本优化**：显式缓存（`cache_control`）对高频复用 Prompt 场景可降本 90%，但需注意 Claude Code 等工具默认注入动态信息（如 git 状态）会降低跨会话命中率，建议启动时添加 `--exclude-dynamic-system-prompt-sections` 参数；  
- **安全与合规**：API Key 必须保存于服务端（AppServer），严禁硬编码至客户端代码或提交至仓库；所有音视频方案均需在 Android/iOS 平台主动申请 `RECORD_AUDIO` 等运行时权限。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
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
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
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
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)


