# use cases

本页汇总百炼平台面向开发者的实践教程与解决方案，覆盖 Prompt 工程、RAG 应用构建、模型微调、三方模型接入、实时音视频交互及性能优化等典型场景。所有教程均提供可运行的代码示例或分步操作指引，帮助开发者快速将大模型能力集成到业务系统中。

---

## Prompt 工程

### 文生文

[文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) 提供了系统化的 Prompt 设计方法：

- **清晰具体**：明确任务目的、思考方向和执行策略，避免模糊描述。
- **Prompt 框架**：使用结构化模板（角色、背景、目标、约束、输出格式）规范输入，显著提升模型表现。
- **一键优化**：百炼控制台提供 Prompt 自动优化工具，可对输入进行扩写和细节补充（消耗 Token，按推理费用计费）。

### 文生图

[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) 适用于万相文生图 V1/V2 模型，核心参数：

| 参数 | 说明 |
|------|------|
| `prompt` | 正向提示词，支持中英文 |
| `negative_prompt` | 反向提示词，描述不希望出现的内容 |
| `prompt_extend` | V2 专属，默认 `true`，开启大模型智能改写 |

提示词公式：**主体 + 场景 + 风格**（基础）；进阶可叠加景别、视角、镜头类型、光线等美学控制词。

### 视频生成

[视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) 适用于万相文生视频、图生视频、参考生视频等 API。基础公式为 **主体 + 场景 + 运动**，进阶公式增加主体描述、场景描述、运动描述、美学控制和风格化五个维度。

万相 3.0 额外支持多任务类型（文生视频、首帧/首尾帧生视频、主体/运动/风格/音频参考、视频编辑、视频延长等），并提供专用提示词优化 Skill（`/wan3-pe`）。

> **注意**：万相 3.0 的任务类型和素材组合规则与早期版本差异较大，请以 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) 为准，旧版指南中的部分公式仅适用于 legacy 模型。

---

## RAG 应用构建

[基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) 演示了如何在 LlamaIndex 中使用百炼的检索增强服务。

**前提条件**：
- Python >= 3.9 且 <= 3.12
- 已获取 API Key 并配置到环境变量
- 已在百炼控制台开通知识库服务

**关键依赖**：
```bash
pip install llama-index-core llama-index-llms-dashscope llama-index-indices-managed-dashscope
```

**文档解析**：使用 `DashScopeParse` 在线解析 `.doc`、`.docx`、`.pdf` 文件，单文件 ≤ 100MB、≤ 1000 页。支持单文件或整个文件夹批量解析。

---

## 自定义模型调优与部署

[自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) 介绍了完整的微调流程：

1. **训练数据准备** → 数据收集、清洗、划分
2. **模型调优** → 选择预置模型，配置超参数（学习率、迭代次数等），平台自动训练
3. **模型部署** → 部署到独占实例后方可调用和评测
4. **模型评测** → 选择评测方式和维度，平台自动完成

> **注意**：完成调优的模型**必须部署后**才能调用和评测。对评测结果不满意时，可调整基础模型、扩充数据或修改超参数后重复整个流程。

---

## 三方模型接入

[三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) 汇总了百炼平台上可用的第三方模型，统一通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 调用。

### 支持的模型供应商

| 供应商 | 代表模型 | 地域限制 |
|--------|----------|----------|
| DeepSeek（阿里云） | deepseek-v4.1-flash 等 | 多地域（北京、弗吉尼亚、新加坡、法兰克福、东京、港） |
| DeepSeek（硅基流动） | SiliconFlow DeepSeek | 仅华北2（北京） |
| DeepSeek（快手万擎） | vanchin/deepseek-v4-pro | 仅华北2（北京） |
| Kimi（阿里云） | kimi-k3.1-pro | 多地域 |
| Kimi（月之暗面） | kimi/kimi-k3 等 | 仅华北2（北京） |
| GLM（阿里云） | glm-5.2、glm-5.3 | 多地域 |
| GLM（智谱） | ZHIPU/GLM-5.3 | 仅华北2（北京） |
| MiniMax（阿里云） | MiniMax-M2.5 | 仅华北2（北京） |
| MiniMax（稀宇科技） | MiniMax/MiniMax-M2.7 | 仅华北2（北京） |
| MiMo（小米） | xiaomi/mimo-v2.6-pro-ultraspeed | 仅华北2（北京） |
| Stepfun（阶跃星辰） | stepfun/step-3.7-flash、step-5 | 仅华北2（北京） |
| Unisound（云知声） | unisound/unisound-u2 | 仅华北2（北京） |
| Ling（蚂蚁数科） | antdigital/Ling-3.1-flash | 仅华北2（北京） |
| Xing（星辰大模型） | Xing/Xing4.1-Preview | 仅华北2（北京） |

### 通用调用模式

所有三方模型均支持 OpenAI 兼容方式，Base URL 格式为：
```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

**思考模式控制**因模型而异：
- 多数模型通过 `enable_thinking`（非 OpenAI 标准参数，Python SDK 经 `extra_body` 传入）控制
- 云知声使用 `thinking: {"type": "enabled/disabled"}` + `reasoning_effort`
- 阶跃星辰默认开启思考且**不支持关闭**，仅可通过 `reasoning_effort` 调节深度

> **注意**：小米直供模型 `xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月 21 日下线，请迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`。同一供应商的阿里云托管版与厂商直供版在限流、功能（如联网搜索、上下文缓存）和地域覆盖上存在差异，选型时需对比确认。

---

## 实时音视频交互

[实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) 提供了多种接入方案：

### WebRTC（浏览器端）

适用于低延迟语音/视频通话场景，音频通过 UDP 直传，内置回声消除和降噪。支持两种模式：
- **qwen3.8-omni-flash-realtime**：直接对接 Realtime API，仅支持服务端 VAD（`server_vad` / `semantic_vad`）
- **多模态交互套件**：面向 AI 眼镜、学习机、机器人等硬件场景，提供可视化应用配置和预置 Agent

### AOQ Client SDK（移动端）

支持 Android、iOS、HarmonyOS，覆盖以下场景：

| 场景 | 模型 | 协议 |
|------|------|------|
| 实时音视频通话 | qwen3.8-omni-flash-realtime | Realtime |
| 按键语音对话（Manual 模式） | qwen3.8-omni-flash-realtime | Realtime |
| 实时语音对话（VAD 模式） | qwen-audio-3.1-realtime-plus | Realtime |
| 语音输入法 | qwen-audio-3.1-asr-flash-streaming | Inference |
| 实时语音识别 | fun-asr-realtime | Inference |
| 实时语音翻译 | qwen3.8-livetranslate-flash-realtime | Realtime |
| 语音合成 | qwen-audio-3.1-tts-flash | Inference |

**关键注意事项**：
- API Key 只保存在业务 AppServer，禁止写入客户端代码
- 每次建连前需从 AppServer 获取新的临时连接凭证
- TTS 场景需 SDK ≥ 1.4.2，使用 `onReceivedAudioFrame` 回调自行管理播放缓存，避免服务端空闲断连导致剩余音频丢失

---

## 性能优化

### 限流应对

[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) 按改动成本从低到高提供三层方案：

1. **平台配置**（零代码）：服务端排队等待（加请求头即可）、PTU 预留吞吐、Batch API
2. **客户端流控**：基础重试 → 指数退避 → 令牌桶 → 自适应拥塞控制
3. **架构兜底**：模型降级 Fallback、消息队列削峰填谷

限流按**主账号 × 模型**独立计算，触发后通常 1 分钟内恢复。三种限流维度：RPM/TPM（分钟级）、RPS/TPS（瞬时）、Traffic Burst（增速）。

### 显式缓存

[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) 通过在请求中添加 `cache_control` 标记实现确定性命中：

- 首次写入缓存：标准价格 + 25% 额外开销
- 后续命中：节省 90% 成本
- 至少一次命中即总体成本低于无缓存方案

Claude Code v2.x 原生支持显式缓存，接入百炼 Anthropic 兼容端点后无需额外配置。可通过 `--exclude-dynamic-system-prompt-sections` 提升跨会话命中率。

---

## 文档转视频

[借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) 提供完整代码包，流程为：

1. LLM 总结文档标题并分段
2. 生成演示文稿图片（依赖 Marp）
3. 多模态模型生成讲解语音 + 字幕
4. FFmpeg 合成最终视频

依赖工具：FFmpeg、Marp CLI、Node.js。

---

## 历史模型（Legacy）

[历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) 收录了早期图像/视频生成模型的文档，包括：

- 通用图像编辑（万相 2.1）：扩图、去水印、风格迁移、局部重绘等
- 人像风格重绘（`wanx-style-repaint-v1`）：0.12 元/张，500 张免费额度
- 虚拟模特生成、鞋靴模特、图像擦除补全等

> **注意**：`wanx-virtualmodel`、`virtualmodel-v2`、`shoemodel-v1`、`image-erase-completion` 等模型当前仅提供免费体验，额度用完后不可调用且不支持付费。推荐使用图像编辑-千问或图像编辑-万相 2.1 作为替代方案。所有 legacy 图像模型仅限华北2（北京）地域。

## 来源文档

- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md) · [官网](https://help.aliyun.com/zh/model-studio/antdigital)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md) · [官网](https://help.aliyun.com/zh/model-studio/xing)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)


