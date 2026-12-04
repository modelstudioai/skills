# use cases

本页汇总百炼平台「使用场景（use cases）」类文档，覆盖提示词工程、三方模型调用、实时音视频接入、RAG 与端到端应用实践、模型调优与稳定性/成本优化等主题。内容按开发者落地路径组织：先确定场景与模型，再确认接入方式与关键参数，最后核对地域、限流与生命周期限制。各主题的完整步骤与代码请跳转对应原始文档。

## 场景与文档索引

| 场景 | 主要内容 | 入口文档 |
| --- | --- | --- |
| 提示词工程 | 文本、图像、视频 Prompt 公式与词典 | [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)、[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) |
| 三方模型调用 | DeepSeek/Kimi/GLM/MiniMax 等直供与自营模型 | [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) |
| 实时音视频 | WebRTC / AOQ 接入 Realtime、ASR、TTS、翻译 | [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) |
| RAG 应用 | LlamaIndex + 百炼托管检索 | [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) |
| 端到端实践 | 文档转视频、自定义模型训练 | [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)、[自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) |
| 稳定性与成本 | 限流应对、显式缓存 | [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)、[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) |
| 历史图像能力 | 万相 2.1 编辑、风格重绘、虚拟模特等 | [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) |

## 提示词工程

### 文生文

核心原则是把任务描述写得清晰、具体、无歧义，并使用 Prompt 框架规范化结构（背景、目的、约束、输出格式等）。控制台 **Prompt** 页面提供「自动优化」一键扩写工具。

> **注意**：Prompt 自动优化本身调用大模型实现，会消耗 Token 并按模型推理价格计费，不是免费功能。

### 文生图

适用于万相文生图 V2 / V1，两个提示词参数：

- `input.prompt`：正向提示词，中英文均可。
- `input.negative_prompt`：反向提示词，描述不希望出现的内容。
- `parameters.prompt_extend`：**仅 V2 支持**，是否开启大模型智能改写，默认 `true`，推荐保持默认。

提示词公式：基础版 `主体 + 场景 + 风格`；进阶版补充景别、视角、镜头类型、光线等词典要素。详见 [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)。

### 视频生成

- 通用公式（[视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)）：
  - 基础：`主体 + 场景 + 运动`
  - 进阶：`主体(描述) + 场景(描述) + 运动(描述) + 美学控制 + 风格化`
  - 图生视频：图像已确定主体/场景/风格，提示词只描述动态过程与运镜。
- 万相 3.0（[万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)）支持文生视频、首帧/首尾帧图生视频、参考生视频（主体/运动/风格/音频/白模/多宫格分镜/关键帧/文档网页）、视频编辑与视频延长。平台提供提示词优化 Skill：下载 `wan3-pe.zip` 解压后，在 AI 对话框输入 `/wan3-pe <你的提示词>` 调优。
- Vidu 使用独立公式 `主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介`，并有关键词触发机制（如「大动态」「镜头 zoom in」），见 [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)。

> **注意**：通用《视频生成Prompt指南》的适用范围指向文生视频与 legacy 图生视频 API，万相 3.0 的任务类型与素材组合规则以《万相3.0视频生成Prompt指南》及其 API 参考为准，两者不要混用。

## 三方模型调用

### 接入方式

绝大多数三方模型走 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，Base URL 形如：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

`{WorkspaceId}` 替换为业务空间 ID；部分模型同时提供 DashScope 原生接口（`/api/v1`）。自营部署的 DeepSeek、Kimi、GLM 支持多地域（北京、新加坡、东京、弗吉尼亚、法兰克福、中国香港等），**厂商直供模型（SiliconFlow、快手万擎、智谱、月之暗面、稀宇、小米、阶跃星辰、云知声、蚂蚁数科、星辰）目前仅华北2（北京）可用**，且需先在控制台模型市场「立即开通」并授权。

### 思考模式参数对照

| 模型示例 | 思考开关 | 思考深度 | 备注 |
| --- | --- | --- | --- |
| `vanchin/deepseek-v4-pro` | `enable_thinking` | — | 流式返回 `reasoning_content` |
| `ZHIPU/GLM-5.3` | `enable_thinking` | `reasoning_effort`: max/high/low | 1M 上下文 |
| `kimi/kimi-k3`、`kimi-k3.1-pro`、`kimi-k2.7-code` | 仅思考模型，不可关 | `reasoning_effort` | 支持 `preserve_thinking` |
| `kimi/kimi-k2.6` | `enable_thinking` | `reasoning_effort: max` | 支持 `preserve_thinking` |
| `xiaomi/mimo-v2.6-pro-ultraspeed` | `enable_thinking`（默认 true） | — | 见下方下线提示 |
| `stepfun/step-3.7-flash`、`step-5` | 默认开启且**不支持关闭** | `reasoning_effort`: low/medium/high | 无需传 `enable_thinking` |
| `unisound/unisound-u2` | `thinking: {"type":"enabled"/"disabled"}` | `reasoning_effort`（如 `xhigh`） | 参数形态与其他模型不同 |
| `antdigital/Ling-3.1-flash`、`Xing/Xing4.1-Preview` | `enable_thinking`（默认 true） | — | 仅文本输入 |
| `MiniMax-M2.5`（自营）/ `MiniMax/MiniMax-M2.7`（直供） | — | — | 流式返回 `reasoning_content` |

传参约定：`enable_thinking`、`thinking` 均非 OpenAI 标准参数，**Python SDK 通过 `extra_body` 传入，Node.js SDK 作为顶层参数传入**；`reasoning_effort` 是标准参数，直接传。参见 [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)、[Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)。

### 选型差异与生命周期

- DeepSeek 有两个供应商：硅基流动版上下文更长；阿里云百炼版限流更宽松，且支持联网搜索与上下文缓存（[DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)）。
- `kimi/kimi-k2.7-code-highspeed` 与 `kimi-k2.7-code` 功能一致，速度提升 5~6 倍。
- GLM 系列每个模型各有 100 万免费 Token；Responses API 仅 `glm-5.2`/`glm-5.3` 且仅北京、新加坡可用。

> **注意**：`xiaomi/mimo-v2.5-pro` 将于 2026-10-21 下线，应改用 `xiaomi/mimo-v2.6-pro-ultraspeed`；但 [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) 正文仍以 v2.5-pro 描述默认行为，示例代码却已使用 v2.6，阅读时以模型 ID 为准。

> **注意**：[Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) 中 `kimi/kimi-k2.6` 一处写「默认开启思考模式」，另一处又把「不设置 `enable_thinking`」归为非思考模式，表述互相矛盾；生产环境请显式传 `enable_thinking` 以免歧义。

> **注意**：`antdigital/Ling-3.1-flash` 流式下 `stream_options.include_usage` 传 `false` 会报错，`Xing/Xing4.1-Preview` 则强制为 `true` 无法关闭，与通用 OpenAI 语义不同。

## 实时音视频接入

两条接入路径：

- **WebRTC（浏览器）**：音频走 UDP，内置回声消除与降噪，服务端 ICE-lite 直连，无需配置 ICE 服务器。仅支持服务端 VAD（`server_vad` / `semantic_vad`），**不支持 Manual 模式**。可接入多模态交互套件（multimodal-dialog，面向 AI/AR 眼镜、学习机、机器人，需 Workspace ID + App ID）或 `qwen3.8-omni-flash-realtime`。
- **AOQ Client SDK（Android / iOS / HarmonyOS）**：Audio 轨传媒体、Data 轨传协议事件，支持 Opus 插件；Realtime 协议（Omni、Audio-Realtime）与 Inference 协议（ASR、TTS：`run-task` / `finish-task`）分别处理。

| 目标能力 | 模型 | 参考文档 |
| --- | --- | --- |
| 浏览器实时通话 | 多模态交互套件 | [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) |
| 移动端音视频通话 | `qwen3.8-omni-flash-realtime` | [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) |
| 按键对讲 / 拍照提问 | `qwen3.8-omni-flash-realtime`（Manual） | [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) |
| 语音对话（VAD） | `qwen-audio-3.1-realtime-plus` | [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) |
| 语音输入法 | `qwen-audio-3.1-asr-flash-streaming` | [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) |
| 实时字幕 / 会议转写 | `fun-asr-realtime` | [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) |
| 语音合成 | `qwen-audio-3.1-tts-flash` | [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) |
| 实时语音翻译 | `qwen3.8-livetranslate-flash-realtime` | [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) |

关键工程要点：

- **Manual 模式**：`session.turn_detection = null`，客户端 `input_audio_buffer.commit` 提交、`response.create` 触发回复；音频走 Audio 轨，无需 `input_audio_buffer.append`。
- **鉴权**：API Key 只保存在业务 AppServer，客户端每次建连前向 AppServer 换取新的临时连接凭证，禁止把 Key 写进客户端或代码仓库。
- **首字延迟优化（语音输入法）**：入口可用时预取凭证 → 点击即采集并缓存 PCM → 建连后倍速补发追平 → 切回实时；该场景通过 `sendDataMsg` 以 JSON 传音频。
- **TTS 长文本播放**：需 AOQ SDK **≥ 1.4.2** 的 `onReceivedAudioFrame` 回调 + 外部播放器模式，应用自管缓存；否则服务端空闲约 60 秒断连会截断剩余音频。PCM 下行无需 Opus 插件。
- **浏览器限制**：Demo 中 SDP 交换受 CORS 限制需用 curl 代劳，正式产品由业务后端代理即可。

## RAG 与端到端应用

**LlamaIndex + 百炼托管检索**（[原文](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)）：

```bash
pip install llama-index-core llama-index-llms-dashscope llama-index-indices-managed-dashscope
```

- Python 版本要求 `>=3.9, <=3.12`

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)


