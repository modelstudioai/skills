# use cases

阿里云百炼平台提供了丰富的实践教程，涵盖从基础 Prompt 优化、多模态内容生成（文生图/视频）、RAG 应用构建到三方模型集成及实时音视频交互等核心场景。本文档汇总了关键的使用指南与最佳实践，帮助开发者快速落地 AI 应用并解决性能、成本及稳定性问题。

## 1. Prompt 工程与内容生成

高质量的 Prompt 是发挥大模型能力的关键。针对不同模态，平台提供了专门的编写指南和优化工具。

*   **文本生成**：建议采用结构化框架（如角色设定、任务描述、输出要求）来明确意图。对于复杂任务，可利用百炼控制台提供的“Prompt 自动优化”功能进行扩写和改进 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)。
*   **图像生成**：万相系列模型支持通过 `prompt`（正向提示词）和 `negative_prompt`（反向提示词）控制画面。推荐公式为“主体 + 场景 + 风格”，V2 版本还支持开启 `prompt_extend` 参数以利用大模型智能改写提示词 [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)。
*   **视频生成**：
    *   **HappyWan**：支持最长 45 秒视频生成及多参考素材输入。可通过安装特定的 Skill（如 `/happywan-pe`）来优化动作、镜头和声音细节的描述 [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md)。
    *   **万相 3.0**：支持更复杂的任务类型，包括首尾帧生视频、参考生视频（主体/运动/风格/音频参考）以及视频编辑。同样提供 `/wan3-pe` Skill 辅助调优 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。
    *   **通用技巧**：遵循“主体+场景+运动”的基础公式，进阶时可加入美学控制（景别、运镜）和风格化描述 [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)。

## 2. 应用开发与集成

### RAG 应用构建
基于 LlamaIndex 框架，开发者可以快速构建检索增强生成应用。需配置 DashScope API Key 并开通知识库服务。使用 `DashScopeParse` 解析器可在线处理 .doc/.pdf 等文件（单文件 <100M，页数 <1000），并将文档切片上传至指定业务空间 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。

### 自定义模型
若通用模型无法满足特定领域需求，可进行模型微调。流程包括：**数据准备** -> **模型调优**（设置超参数如学习率）-> **模型部署**（独占实例）-> **模型评测**。注意，完成调优的模型必须部署后才能调用 [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)。

### 三方模型接入
百炼平台集成了多家第三方厂商的模型，统一通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 调用：
*   **DeepSeek**：支持阿里云直供、硅基流动及快手万擎等多个供应商。不同供应商在上下文长度、限流宽松度及联网搜索等功能上存在差异 [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)。
*   **Kimi/GLM/MiniMax 等**：均支持思考模式（Thinking Mode）。部分模型（如 Kimi-k3, GLM-5.3）默认开启思考，可通过 `enable_thinking` 参数控制；而 Stepfun 等模型则强制开启且不支持关闭 [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)。

> **注意**：关于 DeepSeek 模型，[DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) 指出硅基流动供应商支持更长上下文，但阿里云直供版本限流更宽松且支持联网搜索。请根据具体业务需求选择供应商。此外，小米 MiMo-v2.5-pro 将于 2026 年下线，建议迁移至 v2.6-pro-ultraspeed [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)。

## 3. 实时音视频交互

针对低延迟语音和视频场景，平台提供了 WebRTC 和 AOQ (Alibaba Cloud Real-time Communication) 两种接入方式。

*   **WebRTC**：适用于浏览器端，通过 UDP 传输音频，内置回声消除。支持 qwen3.8-omni-flash-realtime 等多模态模型，仅支持服务端 VAD 模式 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)。
*   **AOQ SDK**：适用于 Android/iOS/HarmonyOS 移动端。支持更灵活的轮次控制（Manual 模式 vs VAD 模式）。
    *   **语音输入法**：结合 qwen-audio-asr-streaming，通过预取凭证和倍速补发机制降低首字延迟 [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)。
    *   **实时翻译与对话**：支持 qwen-livetranslate 和 qwen-audio-realtime 模型，需注意 API Key 应保存在后端 AppServer，客户端仅获取临时连接凭证 [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)。

## 4. 性能优化与运维

### 显式缓存
在 Agent 或高频复用相同 Prompt 的场景中，使用显式缓存可显著降低成本。通过在请求中添加 `cache_control` 标记，可实现 100% 确定性命中。首次写入产生额外开销，后续命中节省约 90% 成本。Claude Code 等工具已原生支持此特性 [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)。

### 限流应对
百炼 API 受 RPM/TPM（分钟级配额）、RPS/TPS（瞬时频率）及 Traffic Burst（增速限制）约束。遇到 429 错误时，建议采取以下策略：
1.  **平台侧**：启用服务端排队等待（添加请求头）、使用 PTU（预留吞吐单元）或 Batch API。
2.  **客户端侧**：实施指数退避重试、自适应拥塞控制算法。
3.  **架构侧**：设计模型降级（Fallback）机制或使用消息队列削峰填谷 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)。

## 5. 其他实用方案

*   **文档转视频**：利用 LLM 总结文档结构，结合 TTS 和多模态模型自动生成带配音和字幕的视频，依赖 FFmpeg 和 Marp 工具链 [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)。
*   **历史模型**：部分旧版图像编辑模型（如 wanx-style-repaint-v1, image-instance-segmentation）仅提供免费体验额度，用完即止且不支持付费，建议迁移至新版万相或千问图像编辑模型 [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)。

## 来源文档

- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md) · [官网](https://help.aliyun.com/zh/model-studio/antdigital)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md) · [官网](https://help.aliyun.com/zh/model-studio/xing)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)


