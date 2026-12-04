# use cases

本页面汇总百炼平台的典型使用场景与最佳实践，覆盖 Prompt 工程、三方模型调用、实时音视频接入、RAG 应用构建、模型调优部署以及成本与限流优化等方向。所有场景均基于百炼 API（OpenAI 兼容 / DashScope / Anthropic / AOQ 等协议）实现，开发者可按业务需求选择对应方案快速集成。

## 场景总览

| 类别 | 典型场景 | 核心能力 |
| --- | --- | --- |
| Prompt 工程 | 文生文、文生图、视频生成提示词设计 | Prompt 框架、提示词公式与词典 |
| 三方模型调用 | DeepSeek、Kimi、GLM、MiniMax、Stepfun 等 | [OpenAI 兼容接口](../concepts/openai-compatible-api.md)统一接入 |
| 实时音视频 | 实时通话、语音输入法、语音翻译、TTS、ASR | WebRTC / AOQ SDK |
| RAG 应用 | 基于 LlamaIndex 的知识库问答 | DashScopeParse + 云端知识库 |
| 模型定制 | 微调、部署、评测闭环 | 自定义模型全流程 |
| 工程优化 | 限流应对、显式缓存降本 | 客户端流控、cache_control |
| 多模态流水线 | 文档自动转视频 | LLM + TTS + FFmpeg/Marp |

## Prompt 工程

### 文生文

参考 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)，核心原则是**清晰、具体、无歧义**：提供明确目的、思考方向和执行策略。推荐使用 Prompt 框架规范化结构；控制台 Prompt 页面提供"自动优化"工具，可对输入进行自动扩写（该功能调用大模型，按推理费用计费）。

### 文生图

[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) 适用于万相文生图 V1/V2，关键参数：

- `prompt`：正向提示词，支持中英文
- `negative_prompt`：反向提示词，描述不希望出现的内容
- `prompt_extend`：V2 专属，是否开启大模型智能改写，默认 `true`，推荐保持默认

提示词基础公式：**主体 + 场景 + 风格**；进阶可叠加景别、视角、镜头类型、光线等要素。

### 视频生成

- 万相系列：基础公式为 **主体 + 场景 + 运动**，进阶公式增加美学控制与风格化；图生视频场景下图像已确定主体与风格，提示词主要描述动态过程与运镜。详见 [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)。
- 万相 3.0：支持文生视频、首帧/首尾帧生视频、主体/运动/风格/音频参考、白模渲染、多宫格分镜、视频编辑与延长等任务类型，并提供 `/wan3-pe` 提示词优化 Skill。详见 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。
- Vidu：公式为 **主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介**，特定关键词（如"大动态"、"镜头推进"）可触发动态与运镜控制，详见 [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)。

## 三方模型调用

百炼通过统一的 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)聚合多家模型供应商，完整列表见 [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)。

### 通用调用方式

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="<模型ID>",
    messages=[{"role": "user", "content": "你是谁"}],
    stream=True,
    extra_body={"enable_thinking": True},  # 非 OpenAI 标准参数
)
```

关键点：

- `{WorkspaceId}` 替换为业务空间 ID；不同地域 Base URL 不同（北京、新加坡、东京、弗吉尼亚、法兰克福等）。
- `enable_thinking` 非 OpenAI 标准参数：Python SDK 经 `extra_body` 传入，Node.js SDK 作为顶层参数传入。
- 思考内容通过流式响应的 `reasoning_content` 字段返回，回复内容在 `content` 字段。
- 直供供应商模型（硅基流动、快手万擎、智谱、稀宇科技、阶跃星辰、云知声、蚂蚁数科、小米、星辰）需先在控制台模型市场开通授权，且**仅华北2（北京）地域可用**。

### 各模型思考模式差异

| 模型 | 思考模式控制 | 备注 |
| --- | --- | --- |
| DeepSeek（阿里云/硅基流动/万擎） | `enable_thinking` | 阿里云版支持联网搜索与上下文缓存；硅基流动版上下文更长 |
| GLM-智谱（ZHIPU/GLM-5.3） | `enable_thinking` + `reasoning_effort`（max/high/low） | 支持 1M 上下文 |
| Stepfun（step-3.7-flash / step-5） | **默认开启且不可关闭** | `reasoning_effort`：low/medium/high |
| Unisound（unisound-u2） | `thinking: {"type": "enabled"/"disabled"}` | `reasoning_effort` 支持 xhigh |
| Ling / Xing / MiMo | `enable_thinking`，默认开启 | Ling 支持 `preserve_thinking` 多轮传递思考过程 |

> **注意**：Ling 与 Xing 的[流式输出](../concepts/streaming-output.md)中 `stream_options.include_usage` 强制为 `true`，传 `false` 会报错，与其他模型的可选行为不同。

> **注意**：小米直供 `xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月 21 日下线，请迁移至 `xiaomi/mimo-v2.6-pro-ultraspeed`。

## 实时音视频接入

场景索引见 [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)，按传输方式分为两类：

### WebRTC（浏览器端）

- 适用低延迟语音/音视频交互，音频经 UDP 直传，内置回声消除与降噪。
- 可接入多模态交互套件（面向 AI/AR 眼镜、学习机、机器人等硬件场景）或 `qwen3.8-omni-flash-realtime` 模型。
- **限制**：WebRTC 仅支持服务端 VAD（`server_vad` / `semantic_vad`），不支持手动模式；浏览器受 CORS 限制无法直接完成 SDP 交换，正式产品需由业务后端代理。

### AOQ Client SDK（Android / iOS / HarmonyOS）

覆盖场景与模型对应关系：

| 场景 | 模型 | 要点 |
| --- | --- | --- |
| 实时音视频通话 | qwen3.8-omni-flash-realtime | Audio 轨传媒体，Data 轨传事件 |
| 按键语音对话 | qwen3.8-omni-flash-realtime | Manual 模式：`turn_detection=null`，客户端 `commit` + `response.create` |
| 语音输入法 | qwen-audio-3.1-asr-flash-streaming | 预取凭证 + 缓存音频倍速补发追平 |
| 实时语音翻译 | qwen3.8-livetranslate-flash-realtime | Opus 编码，视觉增强需摄像头权限 |
| 实时语音对话 | qwen-audio-3.1-realtime-plus | server_vad 自动划分轮次 |
| 语音合成 | qwen-audio-3.1-tts-flash | 需 SDK ≥ 1.4.2，用 `onReceivedAudioFrame` 自管播放缓存 |
| 实时语音识别 | fun-asr-realtime | Inference 协议（run-task / finish-task） |

安全要求：**API Key 只保存在业务 AppServer**，客户端每次建连前从 AppServer 获取临时连接凭证，切勿将 Key 写入客户端代码或提交仓库。

> **注意**：TTS 场景中服务端空闲约 60 秒会断开连接，若使用 SDK 内置播放器，缓存中未播完的音频可能丢失；应采用外部播放器模式自行管理缓存（参见 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)）。

## RAG 应用构建

参考 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)：

```bash
pip install llama-index-core llama-index-llms-dashscope llama-index-indices-managed-dashscope
```

- Python 版本要求：>=3.9 且 <=3.12。
- 需在控制台开通知识库服务；指定业务空间时设置 `DASHSCOPE_WORKSPACE_ID` 环境变量。
- `DashScopeParse` 解析器支持在线解析 .doc/.docx/.pdf，单文件 ≤100MB 且 ≤1000 页。

## 模型调优、部署与评测

[自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) 描述完整闭环：

1. **调优**：准备训练数据（收集、清洗、划分），配置超参数（学习率、迭代次数等），平台自动训练。
2. **部署**：将模型部署到独占实例，确认预估价格后自动部署。
3. **评测**：对已部署模型创建评测任务；结果不满意可调整基础模型、扩充数据或修改超参数后重复流程。

**限制**：完成调优的模型必须先部署才能调用和评测；账号余额需充足，涉及调优、部署、评测多项计费。

## 工程优化

### 限流应对

[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) 指出限流按主账号维度、模型独立计算，含三类规则：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst），触发后通常 1 分钟内恢复。方案按改动成本递进：

- **平台配置**：服务端排队等待（仅需加请求头，适合突发流量）、PTU、Batch API。
- **客户端流控**：基础重试 → 自适应拥塞控制。
- **架构兜底**：模型降级 Fallback、消息队列削峰填谷。

### 显式缓存

[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)：通过 `cache_control` 标记实现 100% 确定性命中。首次写入产生标准价格 25% 的额外开销，命中节省 90% 成本，至少命中一次即整体划算。适用于高频复用 Prompt 和 Agent 长上下文管理。Claude Code v2.x 起原生携带缓存标记，接入百炼 Anthropic 兼容端点即可；可用 `--exclude-dynamic-system-prompt-sections` 提升跨会话命中率，`DISABLE_PROMPT_CACHING=1` 关闭。

## 端到端方案示例

[借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) 提供完整代码包，流水线为：LLM 文档切片 → Marp 生成演示文稿图片 → TTS 生成语音与字幕 → FFmpeg 合成视频。依赖 FFmpeg 与 Marp CLI，需提前安装。更多行业方案（NL2SQL、数字人、声音克隆、对话分析等）见 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)。

## 历史模型与注意事项

旧版图像编辑能力（人像风格重绘、虚拟模特、鞋靴模特、人物实例分割、图像擦除补全等）归档于 [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)，均仅限华北2（北京）地域，采用异步任务模式（提交任务获取 task_id 后查询结果）。

> **注意**：`shoemodel-v1`、`wanx-virtualmodel`、`virtualmodel-v2`、`image-instance-segmentation`、`image-erase-completion` 等模型当前**仅供免费体验**（各 500 张额度），额度用完后不可调用且不支持付费；官方推荐迁移至图像编辑-千问或 [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)。新项目请勿依赖这些免费体验模型构建生产链路。

> **注意**：部分文档仍使用旧域名 `https://dashscope.aliyuncs.com`，官方已推出业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 并建议迁移，旧域名目前仍可用。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md)


