# use cases

百炼平台的实践教程集合，覆盖 Prompt 工程、多模态内容生成、RAG 应用构建、模型微调、三方模型接入、实时音视频交互以及限流与缓存优化等典型开发场景。本页汇总各场景的核心用法、关键参数和注意事项，帮助开发者快速定位所需教程并上手实现。完整目录见 [实践教程](../../raw/model-user-guide/use-cases.md)。

## 一、Prompt 工程

### 文生文

核心原则是**清晰、具体、无歧义**：明确任务目的、思考方向和执行策略，推荐使用 Prompt 框架规范化结构。平台提供一键优化工具（控制台 **Prompt** 页面的「自动优化」），可自动扩写和补充细节。详见 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)。

> **注意**：Prompt 自动优化功能通过调用大模型实现，会消耗 Token 并按模型推理费用计费。

### 文生图

适用于万相文生图 V1/V2。关键参数：

| 参数 | 说明 |
| --- | --- |
| `prompt` | 正向提示词，支持中英文 |
| `negative_prompt` | 反向提示词，描述不希望出现的内容 |
| `prompt_extend` | 仅 V2 支持，是否开启大模型智能改写，默认 `true`，推荐保持默认 |

提示词公式：**主体 + 场景 + 风格**（基础），配合景别、视角、镜头、光线等词典要素细化。详见 [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)。

### 视频生成

- **万相通用公式**：基础为「主体 + 场景 + 运动」；进阶增加主体/场景/运动的细节描述、美学控制（光源、景别、运镜）与风格化。适用于文生视频、首帧/首尾帧图生视频、参考生视频，见 [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)。
- **万相 3.0**：任务类型扩展至参考生视频（主体/运动/风格/音频/白模/分镜/关键帧/文件网页参考）、视频编辑（指令编辑、参考图编辑、音频编辑）和视频延长。平台提供提示词优化 Skill（下载 `wan3-pe.zip`，在 AI 对话框输入 `/wan3-pe` + 提示词调试），见 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。
- **Vidu**：公式为「主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介」，特定关键词可触发生成效果变化（如「大动态」增大运动幅度），并提供运镜控制词典，见 [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)。

> **注意**：[视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) 的适用范围指向旧版（legacy）图生视频 API，而万相 3.0 有独立的素材组合规则与提示词体系。使用 wan3.0 时应以万相 3.0 专属指南为准，避免混用旧版接口文档。

## 二、RAG 与自定义模型

### 基于 LlamaIndex 构建 RAG 应用

前提条件：已获取 API Key 并配置到环境变量、已开通知识库服务；Python 版本要求 **>=3.9 且 <=3.12**。安装依赖：

```bash
pip install llama-index-core
pip install llama-index-llms-dashscope
pip install llama-index-indices-managed-dashscope
```

使用 `DashScopeParse` 作为文档解析器，支持在线解析 `.doc`、`.docx`、`.pdf`，**单文件 ≤100MB 且 ≤1000 页**。可通过 `DASHSCOPE_WORKSPACE_ID` 环境变量指定业务空间。完整流程见 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。

### 自定义模型调优、部署与评测

流程为三个主步骤：**模型调优 → 模型部署 → 模型评测**，辅以训练数据准备和调整训练策略。要点：

- 调优前需完成数据收集、清洗、数据集划分，并配置学习率、迭代次数等超参数。
- **完成调优的模型必须部署到独占实例后才能调用和评测**。
- 评测不满意可更换基础模型、扩充样本或调整超参数后重复整个流程。
- 需确认账号余额充足，部署时按模型规格计算预估价格。

详见 [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)。

### 文档转视频

方案分四步：LLM 文档切片并生成段落标题 → 生成演示文稿图片（Marp）→ 多模态模型生成讲解语音与字幕 → FFmpeg 合成视频。依赖工具 FFmpeg 和 Marp CLI，教程附完整代码包。见 [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)。

## 三、三方模型接入

百炼支持通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 调用多家三方模型，分为两类供应方式：

| 供应方式 | 特点 | 示例 |
| --- | --- | --- |
| 阿里云部署 | 多地域可用（北京、新加坡、东京、弗吉尼亚、法兰克福等），部分支持 Responses / Anthropic Messages API | DeepSeek-阿里云、Kimi、GLM、MiniMax-M2.5 |
| 厂商直供 | **仅华北2（北京）地域**，需先在控制台模型市场开通并授权，模型 ID 带厂商前缀 | `vanchin/deepseek-v4-pro`、`kimi/kimi-k3`、`ZHIPU/GLM-5.3`、`MiniMax/MiniMax-M2.7`、`xiaomi/mimo-*`、`stepfun/step-*`、`unisound/unisound-u2`、`antdigital/Ling-3.1-flash`、`Xing/Xing4.1-Preview` |

统一接入地址格式（以北京为例，`{WorkspaceId}` 替换为业务空间 ID）：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

### 思考模式关键参数

各模型的思考控制方式不统一，开发时需注意区分：

- **`enable_thinking`**（多数模型）：非 OpenAI 标准参数，Python SDK 经 `extra_body` 传入，Node.js SDK 作为顶层参数。MiMo、Ling、Xing、kimi-k2.6 默认开启，可设 `false` 关闭。
- **`thinking: {"type": "enabled"/"disabled"}`**：云知声 unisound-u2 专用，配合标准参数 `reasoning_effort`（如 `"xhigh"`）。
- **不可关闭**：阶跃星辰 step 系列默认开启思考且不支持关闭，仅可用 `reasoning_effort`（`low`/`medium`/`high`）调节深度；kimi-k3 等为仅思考模型。
- **`preserve_thinking`**：Kimi、Ling 支持在多轮对话中传递思考过程。
- 思考内容通过流式响应的 `reasoning_content` 字段返回，回复内容在 `content` 字段。

> **注意**：同一模型不同供应商能力有差异——硅基流动版 DeepSeek 支持更长上下文，阿里云版限流更宽松且支持联网搜索与上下文缓存（见 [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)）。另外 Ling/Xing 的流式 `stream_options.include_usage` 强制为 `true`，传 `false` 会报错。

> **注意**：小米直供 `xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月 21 日下线，官方推荐迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`，新项目请直接使用替代模型。

完整供应商列表见 [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)，各模型调用示例见对应子文档（如 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)、[GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)）。

## 四、实时音视频接入

两条接入路径，按客户端形态选择：

- **WebRTC**：适合浏览器端低延迟场景，音频走 UDP，内置回声消除与降噪。**仅支持服务端 VAD 模式**（`server_vad` / `semantic_vad`），不支持手动模式。浏览器受 CORS 限制无法直接发起 SDP 交换，正式产品需由业务后端代理。可接入多模态交互套件（面向 AI/AR 眼镜、学习机、机器人等硬件场景）或 qwen3.8-omni-flash-realtime，见 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)。
- **AOQ Client SDK**：面向 Android / iOS / HarmonyOS 原生应用，媒体与事件分轨传输（Audio 轨传音频、Data 轨传协议事件），Opus 编码需额外导入插件。典型场景：

| 场景 | 模型 | 要点 |
| --- | --- | --- |
| 实时音视频通话 | qwen3.8-omni-flash-realtime | 服务端 VAD 自动分轮 |
| 按键语音对话 | qwen3.8-omni-flash-realtime | Manual 模式：`turn_detection` 设为 `null`，客户端发 `input_audio_buffer.commit` + `response.create` |
| 语音输入法 | qwen-audio-3.1-asr-flash-streaming | Inference 协议，预取凭证 + 缓存音频倍速补发追平 |
| 实时语音翻译 | qwen3.8-livetranslate-flash-realtime | 纯语音无需摄像头权限 |
| 实时语音对话 | qwen-audio-3.1-realtime-plus | server_vad，适用语音助手/客服 |
| 语音合成 | qwen-audio-3.1-tts-flash | 需 SDK **≥1.4.2**，用 `onReceivedAudioFrame` 回调 + 外部播放器自管缓存 |
| 实时语音识别 | fun-asr-realtime | Inference 协议（run-task / result-generated / finish-task） |

安全要求：**API Key 只保存在业务 AppServer**，不得写入客户端代码；每次建连前从 AppServer 获取新的临时连接凭证。TTS 场景注意服务端空闲约 60 秒断连后，SDK 内置播放链路会结束，长文本合成务必自行管理播放缓存，详见 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)。全部场景索引见 [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)。

## 五、稳定性与成本优化

### 限流应对

限流按**主账号维度、模型独立**计算，触发后通常 1 分钟内恢复。三种规则：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst，阈值动态调整）。按改动成本从低到高的方案：

1. **平台配置**：服务端排队等待（突发流量只需加一个请求头）、PTU、Batch API。
2. **客户端流控**：从基础重试到自适应拥塞控制，四级递进策略。
3. **架构兜底**：模型降级（Fallback）、消息队列削峰填谷。

遇到 `429`（`Throttling.RateQuota` / `limit_requests`）时先按错误诊断表定位触发维度再选策略。详见 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)。

### 显式缓存

在请求中添加 `cache_control` 标记，实现 **100% 确定性命中**。成本模型：首次写入产生标准价格 25% 的额外开销，命中节省 90%，只要命中至少一次总成本即低于不用缓存。适用场景：高频复用相同 Prompt、Agent 长上下文管理（压缩/recap 导致上下文变化时固定关键片段）。

Claude Code v2.x 起默认携带缓存标记，接入百炼 Anthropic 兼容端点即用：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
export ANTHROPIC_MODEL="qwen3.7-max"
claude --exclude-dynamic-system-prompt-sections  # 可选：提升跨会话命中率
```

Token Plan / Coding Plan 需替换为对应套餐端点。详见 [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)。

## 六、历史模型（Legacy）

以下图像模型归入历史资源，**均仅限华北2（北京）地域**，且必须使用该地域的 API Key：

| 模型 | 能力 | 计费状态 |
| --- | --- | --- |
| 通用图像编辑-万相2.1（wanx-image-edit） | 扩图、去水印、风格迁移、局部重绘等 | 正常计费 |
| wanx-style-repaint-v1 | 人像风格重绘 | 0.12 元/张，免费 500 张，仅 HTTP API |
| wanx-virtualmodel / virtualmodel-v2 | 虚拟模特生成 | **仅免费体验**，额度用完不可调用且不支持付费 |
| shoemodel-v1 | 鞋靴 AI 试穿 | **仅免费体验**，同上 |
| image-instance-segmentation | 人物像素级掩码分割 | **仅免费体验**，同上 |

> **注意**：虚拟模特、鞋靴模特、人物实例分割三个模型已停止付费支持，不建议在新项目中依赖。官方推荐替代方案为图像编辑-千问或图像编辑-万相2.1，参见 [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) 中的迁移说明。历史资源索引见 [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)。

## 通用限制与注意事项

- **地域与域名**：多数厂商直供模型仅限华北2（北京）；推荐使用业务空间专属域名 `https://{WorkspaceId}.<region>.maas.aliyuncs.com` 以获得更好的性能与稳定性，旧域名 `dashscope.aliyuncs.com` 仍可用。各地域可调用的模型和限流不同，调用前查阅限流文档。
- **API Key 安全**：统一通过环境变量注入（`DASHSCOPE_API_KEY`），客户端类应用一律经业务后端换取临时凭证。
- **异步任务模式**：图像/视频生成类 API 多为异步（提交任务获取 `task_id` 后轮询结果），DashScope SDK 已封装为同步接口，HTTP 调用需自行处理两步流程。
- **免费额度**：新用户及多数模型提供免费额度，耗尽后按 Token 或按张计费，个别 legacy 模型耗尽后直接不可用。

## 来源文档

- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md) · [官网](https://help.aliyun.com/zh/model-studio/antdigital)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md) · [官网](https://help.aliyun.com/zh/model-studio/xing)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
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
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)


