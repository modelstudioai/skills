# use cases

百炼平台的实践教程集合，覆盖 Prompt 工程、RAG 应用构建、模型微调与部署、三方模型接入、实时音视频交互、限流与缓存优化等典型开发场景。本页汇总各场景的适用模型、关键参数、接入方式与限制条件，帮助开发者快速定位所需教程并规避常见坑点。完整目录见 [实践教程](../../raw/model-user-guide/use-cases.md)。

## 一、Prompt 工程

### 文生文

核心原则是**清晰、具体、无歧义**：明确任务目的、思考方向与执行策略，推荐使用结构化 Prompt 框架组织背景与目标。控制台提供 Prompt 一键优化工具（自动扩写和细节添加），注意该功能调用大模型实现，按模型推理费用消耗 Token。详见 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)。

### 文生图

适用于万相-文生图 V1/V2，关键参数：

| 参数 | 说明 |
| --- | --- |
| `prompt` | 正向提示词，支持中英文 |
| `negative_prompt` | 反向提示词，描述不希望出现的内容 |
| `prompt_extend` | 仅 V2 支持，大模型智能改写 prompt，默认 `true`，推荐保持默认 |

提示词公式：**主体 + 场景 + 风格**（基础），配合景别、视角、镜头类型、风格、光线五要素词典细化。详见 [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)。

### 视频生成

- **万相通用公式**：基础为「主体 + 场景 + 运动」；进阶追加主体/场景/运动的细节描述、美学控制（光源、景别、运镜）与风格化。适用于文生视频、首帧/首尾帧图生视频、参考生视频，见 [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)。
- **万相 3.0**：任务类型扩展至参考生视频（主体/运动/风格/音频/白模/分镜/关键帧/文档网页参考）、视频编辑（指令编辑、参考图编辑、音频编辑）与视频延长。平台提供提示词优化 Skill（下载 `wan3-pe.zip`，在 AI 对话框输入 `/wan3-pe` + 提示词调试），见 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。
- **Vidu（三方）**：公式为「主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介」，特定关键词可触发生成效果变化（如"大动态"增大运动幅度），并提供运镜控制词典，见 [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)。

> **注意**：万相旧版视频 Prompt 指南的适用范围指向 legacy 图生视频 API；新项目应优先使用万相 3.0 的任务体系与素材组合规则，两套文档的公式与能力范围不完全一致。

## 二、RAG 应用构建（LlamaIndex）

通过 DashScopeCloudIndex 在 LlamaIndex 中使用百炼检索增强服务，见 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。

**前提条件**：
- Python 版本 `>=3.9 且 <=3.12`
- 已获取 API Key 并配置到环境变量；已在控制台开通知识库服务
- 安装依赖：`llama-index-core`、`llama-index-llms-dashscope`、`llama-index-indices-managed-dashscope`

**文档解析**：使用 `DashScopeParse`（`ResultType.DASHSCOPE_DOCMIND`）在线解析 `.doc/.docx/.pdf`，单文件 ≤100MB 且 ≤1000 页。可通过 `DASHSCOPE_WORKSPACE_ID` 环境变量指定业务空间；支持单文件列表或 `SimpleDirectoryReader` 批量解析文件夹。

## 三、自定义模型调优、部署与评测

流程为三个主步骤 + 三个辅助步骤：**训练数据准备 → 模型调优 → 模型部署 → 模型评测**，不满意可调整训练策略（换基础模型、扩充数据、改超参数）后迭代。关键约束：

- **完成调优的模型必须部署到独占实例后才能调用和评测**
- 部署时按模型规格与资源配置计算预估价格，需确认价格后自动部署
- 需开通百炼并保证账号余额充足

详见 [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)。

## 四、文档转视频流水线

四阶段方案：LLM 文档切片与段落标题生成 → Marp 生成演示文稿图片 → 多模态模型生成讲解语音与字幕 → FFmpeg 合成视频。依赖工具：FFmpeg、Marp CLI（`@marp-team/marp-cli`），提供完整代码包。新用户有免费额度，耗尽后按 Token 计费。详见 [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)。

## 五、三方模型接入

百炼支持两类供应模式：**阿里云百炼部署**（模型名无前缀，如 `MiniMax-M2.5`）与**厂商直供**（带前缀，如 `kimi/kimi-k3`、`ZHIPU/GLM-5.3`、`vanchin/deepseek-v4-pro`）。直供模型通常需先在控制台模型市场搜索并开通授权。总目录见 [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)。

### 接入地址与地域

统一使用业务空间专属域名，OpenAI 兼容 `base_url` 格式：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

- **多地域可用**：DeepSeek-阿里云、Kimi-阿里云、GLM-阿里云支持北京、新加坡、东京、弗吉尼亚、法兰克福等地域（各地域可调用模型与限流不同）
- **仅华北2（北京）**：所有厂商直供模型（硅基流动、快手万擎、月之暗面、智谱、稀宇、小米、云知声、蚂蚁数科、星辰、阶跃星辰），必须使用该地域的 API Key

> **注意**：同一模型系列的不同供应商能力有差异。以 DeepSeek 为例，[DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) 支持更长上下文，而 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) 限流更宽松且支持联网搜索与上下文缓存，选型时需按业务权衡。

### 思考模式参数（易错点）

各厂商控制思考模式的参数不统一：

| 模型 | 参数 | 行为 |
| --- | --- | --- |
| DeepSeek、Kimi(k2.6)、MiMo、Ling、Xing | `enable_thinking` | 布尔值开关；MiMo/Ling/Xing 默认开启 |
| GLM-智谱、Kimi | `reasoning_effort` | `max`/`high`/`low` 控制思考深度 |
| Unisound-U2 | `thinking: {"type": "enabled"/"disabled"}` + `reasoning_effort` | 默认开启 |
| Stepfun step 系列 | 无需设置 | **默认开启且不支持关闭**，仅可用 `reasoning_effort`（low/medium/high）调深度 |
| kimi-k3/k3.1-pro 等 | — | 仅思考模型，无法关闭 |

- `enable_thinking`、`thinking` 均非 OpenAI 标准参数：Python SDK 经 `extra_body` 传入，Node.js SDK 作为顶层参数传入
- 思考内容通过流式响应的 `reasoning_content` 字段返回，与 `content` 分开收集
- 部分模型支持 `preserve_thinking` 在多轮对话中传递思考过程
- Ling/Xing 流式输出时 `stream_options.include_usage` 强制为 `true`，传 `false` 会报错

> **注意**：小米直供 `xiaomi/mimo-v2.5-pro` 将于 2026-10-21 下线，官方推荐迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`，见 [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)。另据 [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)，Responses API 目前仅 `glm-5.2`/`glm-5.3` 且仅北京与新加坡地域支持，并非所有模型/地域都可用三种协议。

## 六、实时音视频接入

两条接入路径：**WebRTC**（浏览器端）与 **AOQ Client SDK**（Android/iOS/HarmonyOS）。目录见 [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)。

### WebRTC

- 音频经 UDP 直传，内置回声消除与降噪，适合低延迟浏览器场景
- 服务端 ICE-lite 直连，无需配置 ICE 服务器
- **仅支持服务端 VAD**（`server_vad` / `semantic_vad`），不支持手动模式
- 浏览器受 CORS 限制无法直接发起 SDP 交换，Demo 用 curl 建连，生产环境须由业务后端代理
- 可接入多模态交互套件（multimodal-dialog，面向眼镜/学习机/机器人硬件，需 Workspace ID + App ID）或 `qwen3.8-omni-flash-realtime`，见 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)

### AOQ SDK

通用架构：API Key 只保存在业务 AppServer，客户端每次建连前从 AppServer 获取临时连接凭证；Audio 轨传媒体、Data 轨传事件。Opus 编码需导入对应插件，PCM 下行则不需要。

| 场景 | 模型 | 要点 |
| --- | --- | --- |
| 实时音视频通话 | qwen3.8-omni-flash-realtime | 服务端 VAD 自动分轮 |
| 按键语音对话 | qwen3.8-omni-flash-realtime | Manual 模式：`turn_detection: null`，客户端 `input_audio_buffer.commit` + `response.create` |
| 语音输入法 | qwen-audio-3.1-asr-flash-streaming | Inference 协议；预取凭证、点击即采集、倍速补发追平；经 `sendDataMsg` 传 JSON 音频 |
| 实时语音翻译 | qwen3.8-livetranslate-flash-realtime | 纯语音无需摄像头权限，视觉增强时才申请 CAMERA |
| 实时语音对话 | qwen-audio-3.1-realtime-plus | server_vad，端到端低延迟 |
| 语音合成 | qwen-audio-3.1-tts-flash | 需 SDK **≥1.4.2** 的 `onReceivedAudioFrame` 回调 + 外部播放器模式，应用自管缓存播放 |
| 实时语音识别 | fun-asr-realtime | Inference 协议（run-task/result-generated/finish-task），非 Realtime 协议 |

> **注意**：TTS 场景下服务端空闲约 60 秒断连会终止 SDK 内置播放链路，导致缓存音频无法播完——这是 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) 要求外部播放器方案的直接原因；SDK 1.4.1 及更早版本不满足要求。

## 七、限流应对

限流按**主账号 + 模型**维度独立计算，触发后通常 1 分钟内恢复。三类规则：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst，阈值动态调整）。按改动成本递进的方案：

1. **平台配置**：服务端排队等待（突发流量只需加一个请求头）、PTU、Batch API
2. **客户端流控**：基础重试 → 自适应拥塞控制四级策略
3. **架构兜底**：模型降级 Fallback、消息队列削峰填谷

`429` 错误可能由不同维度触发（如 `Throttling.RateQuota` / `limit_requests`），需先诊断再选策略。详见 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)。

## 八、显式缓存

在请求中添加 `cache_control` 标记，实现 **100% 确定性命中**。经济性：首次写入产生标准价格 25% 的额外开销，命中节省 90% 成本，至少命中一次即优于不使用缓存。适用场景：高频复用相同 Prompt、Agent 长上下文管理（压缩/recap 导致上下文演进时固定关键片段）。

Claude Code v2.x 起默认携带缓存标记，通过 Anthropic 兼容端点接入即可：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
export ANTHROPIC_MODEL="qwen3.7-max"
```

可选优化：`claude --exclude-dynamic-system-prompt-sections` 提升跨会话命中率；`DISABLE_PROMPT_CACHING=1` 关闭（一般无须）。Token Plan/Coding Plan 使用各自专属端点。详见 [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)。

## 九、历史模型（Legacy）

旧版图像/视频能力归档于 [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)，包括图像编辑-万相2.1、人像风格重绘、虚拟模特、鞋靴模特、人物实例分割、擦除补全、局部重绘、创意海报、涂鸦作画等。共同限制：

- **仅华北2（北京）地域**，须使用该地域 API Key
- 多为异步 HTTP API：提交任务获取 `task_id`，再轮询查询结果（DashScope SDK 封装为同步调用）
- 典型限流：任务下发 QPS 2、同时处理中任务数 1（主账号与 RAM 子账号共享）

> **注意**：`wanx-virtualmodel`、`virtualmodel-v2`、`shoemodel-v1`、`image-instance-segmentation` 当前**仅提供免费体验（各 500 张），额度用完后不可调用且不支持付费**。虚拟模特场景官方推荐迁移至图像编辑-千问或图像编辑-万相2.1，见 [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)。新项目请勿依赖这些模型构建生产链路。

## 十、其他技术解决方案

控制台外的端到端方案（智能体与工作流搭建、深度研究报告、AI 解题批改、数字人、零代码微调、对话分析、支付宝 MCP 收款、私网访问模型服务、NL2SQL、声音克隆、Hermes 自进化智能体等）汇总于 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)，均以阿里云技术方案站点形式提供完整部署指引。

## 来源文档

- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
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
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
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
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)


