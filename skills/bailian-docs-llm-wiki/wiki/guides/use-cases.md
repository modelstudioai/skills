# use cases

本页汇总百炼平台面向开发者的典型使用场景与最佳实践，涵盖 Prompt 工程、三方模型调用、RAG 构建、模型微调、实时音视频接入、限流应对与显式缓存等主题。各场景均提供可直接落地的接入方式、关键参数和示例代码，帮助你在业务中快速集成大模型能力。

## 场景总览

| 类别 | 典型场景 | 参考文档 |
| --- | --- | --- |
| Prompt 工程 | 文生文、文生图、视频生成提示词设计 | [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)、[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) |
| 三方模型调用 | DeepSeek / Kimi / GLM / MiniMax 等直供或部署模型 | [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) |
| RAG 应用 | 基于 LlamaIndex + 百炼知识库检索增强 | [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) |
| 模型定制 | 调优、部署、评测闭环 | [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) |
| 多模态流水线 | 文档自动转视频 | [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) |
| 实时交互 | WebRTC / AOQ 音视频通话、ASR、TTS、翻译 | [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) |
| 稳定性与成本 | 限流应对、显式缓存 | [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)、[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) |

## Prompt 工程

### 文生文

核心原则是**清晰、具体、无歧义**：明确目的、思考方向和执行策略，推荐使用 Prompt 框架规范化结构。平台在控制台 Prompt 页面提供「自动优化」工具，可对输入进行自动扩写和细节补充（该功能调用大模型实现，按推理费用消耗 Token）。详见 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)。

### 文生图

适用于万相文生图 V1/V2，关键参数：

- `prompt`：正向提示词，支持中英文；
- `negative_prompt`：反向提示词，描述不希望出现的内容；
- `prompt_extend`：V2 专属，是否开启大模型智能改写，默认 `true`，推荐保留默认值。

提示词公式：**主体 + 场景 + 风格**（基础），可叠加景别、视角、镜头、光线等词典要素。详见 [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)。

### 视频生成

- **万相系列**：基础公式为「主体 + 场景 + 运动」，进阶公式追加美学控制（光源、景别、运镜）与风格化；图生视频时图像已确定主体与风格，提示词重点描述动态过程和运镜。参见 [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)。
- **万相 3.0**：支持文生视频、首帧/首尾帧生视频、主体/运动/风格/音频参考、白模渲染、分镜故事板、视频编辑与延长等任务类型，并提供 `/wan3-pe` 提示词优化 Skill。参见 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。
- **Vidu（三方）**：公式为「主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介」，特定关键词（如"大动态"、"镜头推进"）可触发动态幅度与运镜控制。参见 [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)。

> **注意**：万相旧版视频模型（文生视频、首帧/首尾帧图生视频）的 API 已归入 legacy 目录，新项目建议优先使用万相 3.0；旧版 Prompt 指南中的公式仍然通用，但接口路径以对应 API 参考为准。

## 三方模型调用

百炼支持两类三方模型供给方式，均通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 调用：

1. **阿里云部署**：如 DeepSeek、Kimi、GLM、MiniMax 的阿里云版本，多数支持多地域（北京、新加坡、东京、弗吉尼亚、法兰克福等），限流条件更宽松，部分支持联网搜索与上下文缓存。
2. **厂商直供**：如硅基流动 DeepSeek、月之暗面 Kimi、智谱 GLM、快手万擎 DeepSeek、小米 MiMo、阶跃星辰 Stepfun、云知声 Unisound、蚂蚁数科 Ling、星辰 Xing 等，需先在控制台模型市场开通并授权，**仅华北2（北京）地域可用**。

统一接入模式（OpenAI 兼容）：

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    messages=[{"role": "user", "content": "你是谁"}],
    stream=True,
    extra_body={"enable_thinking": True},  # 非 OpenAI 标准参数
)
```

关键参数与差异：

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 控制思考模式开关，非 OpenAI 标准参数：Python SDK 经 `extra_body` 传入，Node.js SDK 作为顶层参数 |
| `reasoning_effort` | 控制思考深度，取值因模型而异（如 `low/medium/high`、`max`、`xhigh`） |
| `thinking` | 云知声 U2 专用，`{"type": "enabled"/"disabled"}` |
| `preserve_thinking` | 多轮对话中传递思考过程（Kimi、Ling 等支持） |
| `stream_options.include_usage` | 流式返回 Token 用量；Xing/Ling 强制为 `true` |

思考内容通过流式响应的 `reasoning_content` 字段返回，正式回复在 `content` 字段。各模型的开通流程与完整示例见 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)、[GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) 等文档。

> **注意**：同一模型的不同供应商能力有差异——硅基流动 DeepSeek 支持更长上下文，但不支持联网搜索与上下文缓存；阿里云版本限流更宽松。选型时请按业务需求区分，不要假设同名模型行为一致。

> **注意**：Stepfun 系列默认开启思考且**不支持关闭**，无需传 `enable_thinking`；而 MiMo、Xing、Ling 默认开启但可显式关闭。另外 `xiaomi/mimo-v2.5-pro` 将于 2026-10-21 下线，请迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`。

## RAG 应用构建

基于 LlamaIndex 集成百炼托管知识库，流程为：文件解析 → 创建知识库索引 → 检索问答。

前提条件：

- 已获取 API Key 并配置到环境变量；已在控制台开通知识库服务；
- Python 版本 `>=3.9 且 <=3.12`；
- 安装依赖：`llama-index-core`、`llama-index-llms-dashscope`、`llama-index-indices-managed-dashscope`。

使用 `DashScopeParse` 在线解析文档（支持 `.doc/.docx/.pdf`，单文件 ≤100MB 且 ≤1000 页），可通过 `DASHSCOPE_WORKSPACE_ID` 环境变量指定业务空间。完整步骤见 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。

## 自定义模型调优、部署与评测

创建自定义模型的三步闭环：**调优 → 部署 → 评测**，辅以训练数据准备与训练策略调整。

- 调优前需完成数据收集、清洗与数据集划分，配置学习率、迭代次数等超参数后由平台自动训练；
- **完成调优的模型必须先部署到独占实例，才能调用和评测**；
- 评测不满意时可更换基础模型、扩充样本或调整超参数，重复整个流程。

涉及调优、部署、评测多项计费，操作前确认账号余额充足。详见 [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)。

## 文档转视频流水线

组合 LLM 与多模态能力的端到端方案，四步流程：

1. **文档切片**：LLM 总结标题、划分段落并生成段落标题；
2. **生成演示文稿**：用 Marp 将图文素材渲染为幻灯片图片；
3. **生成语音与字幕**：TTS 合成讲解音频，按时长自动生成字幕；
4. **合成视频**：FFmpeg 剪辑图片序列并嵌入音轨与字幕。

依赖工具：FFmpeg、Marp CLI（Node.js），官方提供完整代码包。详见 [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)。

## 实时音视频接入

两条接入路径，按终端形态选择：

| 路径 | 适用端 | 特点 |
| --- | --- | --- |
| WebRTC | 浏览器 | UDP 直传、内置回声消除与降噪；仅支持服务端 VAD（`server_vad`/`semantic_vad`），不支持手动模式 |
| AOQ Client SDK | Android / iOS / HarmonyOS | Audio 轨传媒体、Data 轨传事件；支持 VAD 与 Manual 模式 |

覆盖场景与模型：

- **Omni 实时通话**：`qwen3.8-omni-flash-realtime`，WebRTC 与 AOQ 均有实践，参见 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)；
- **按键对讲（Manual 模式）**：`session.turn_detection` 设为 `null`，客户端发送 `input_audio_buffer.commit` 提交音频、`response.create` 触发回复；
- **实时语音对话**：`qwen-audio-3.1-realtime-plus` + `server_vad`；
- **实时翻译**：`qwen3.8-livetranslate-flash-realtime`；
- **语音识别**：`fun-asr-realtime`（使用 Inference 事件协议：`run-task` / `result-generated` / `finish-task`，而非 Realtime 协议）；
- **语音合成**：`qwen-audio-3.1-tts-flash`，PCM 下行无需 Opus 插件。

安全要求：**API Key 只保存在业务 AppServer**，客户端每次建连前从 AppServer 获取临时连接凭证，切勿写入客户端代码。浏览器 Demo 因 CORS 限制需 curl 代理 SDP 交换，生产环境由业务后端代理。

> **注意**：TTS 长文本合成场景中，服务端空闲约 60 秒断连会导致 SDK 内置播放链路终止、缓存音频丢失。需使用 AOQ SDK **1.4.2+** 的 `onReceivedAudioFrame` 回调 + 外部播放器模式自行管理缓存（1.4.1 及更早版本不满足要求），参见 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)。

## 限流应对

限流按**主账号 + 模型**维度独立计算，含三类规则：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst），触发后通常 1 分钟内恢复。按改动成本递进的三层方案：

1. **平台配置**（低成本）：服务端排队等待（仅需加请求头，适合突发流量）、PTU、Batch API；
2. **客户端流控**：从基础重试到自适应拥塞控制的四级策略；
3. **架构兜底**：模型降级 Fallback、消息队列削峰填谷。

`429` 报错（`Throttling.RateQuota` / `limit_requests`）可能由不同维度触发，需按错误特征诊断选择策略。详见 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)。

## 显式缓存

在请求中添加 `cache_control` 标记，实现相同输入 **100% 确定性命中**缓存。适用场景：高频复用相同 Prompt、Agent 长上下文管理（压缩/recap 导致上下文演进时固定关键片段）。

成本模型：首次写入产生标准价格 25% 的额外开销，命中节省 90% 成本，至少命中一次即优于不用缓存。

Claude Code（v2.x+）等工具经 Anthropic 兼容端点接入后自动使用显式缓存：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
claude --exclude-dynamic-system-prompt-sections  # 可选：提升跨会话命中率
```

如需关闭可设 `DISABLE_PROMPT_CACHING=1`（支持按模型粒度）。详见 [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)。

## 历史图像模型（Legacy）

以下模型仍可使用但已进入历史资源目录，多数**仅提供免费体验（500 张），额度用完不可调用且不支持付费**，仅限华北2（北京）地域，采用异步 HTTP API（`X-DashScope-Async: enable`，先创建任务获取 `task_id` 再查询结果）：

| 模型 | 功能 | 状态 |
| --- | --- | --- |
| `wanx-style-repaint-v1` | 人像风格重绘 | 可付费（0.12 元/张） |
| `wanx-virtualmodel` / `virtualmodel-v2` | 虚拟模特生成 | 仅免费体验 |
| `shoemodel-v1` | 鞋靴 AI 试穿 | 仅免费体验 |
| `image-instance-segmentation` | 人物像素级掩码分割 | 仅免费体验 |
| `image-erase-completion` | 指定 mask 区域擦除补全 | 仅免费体验 |
| `wanx-x-painting` | 局部涂抹重绘 | 仅免费体验 |

典型组合用法：人物实例分割输出 mask → 图像擦除补全实现 AI 人体消除。输入图片 URL 不能包含中文字符。

> **注意**：虚拟模特、擦除补全、局部重绘等免费模型额度耗尽后无法继续使用，官方推荐迁移至「图像编辑-千问」或「图像编辑-万相2.1」替代方案，新项目请直接选用替代模型。完整清单见 [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)。

## 通用注意事项

- **地域与域名**：多数三方直供模型与全部 legacy 图像模型仅限华北2（北京）；北京地域推荐从 `dashscope.aliyuncs.com` 迁移至业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，性能与稳定性更优（旧域名仍可用）。
- **API Key 管理**：统一配置到环境变量 `DASHSCOPE_API_KEY`；移动端/浏览器场景务必经由业务后端签发临时凭证。
- **更多行业方案**：智能体工作流、深度研究、数字人、NL2SQL、声音克隆等落地方案见 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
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
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)


