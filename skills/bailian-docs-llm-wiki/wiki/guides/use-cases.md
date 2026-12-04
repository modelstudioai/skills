# use cases

本页汇总百炼平台「使用案例」类文档，覆盖 Prompt 编写、三方模型接入、实时音视频交互、RAG 与模型调优、成本与稳定性优化，以及历史图像模型的调用方式。所有案例均以 API/SDK 调用为核心，前置条件统一为：开通百炼、获取对应地域的 API Key 并配置到环境变量（`DASHSCOPE_API_KEY`），SDK 调用还需安装 DashScope 或 OpenAI SDK。

## 一、Prompt 工程

不同模态有各自的提示词结构约定，建议先按公式搭建骨架，再补充细节词典。

| 场景 | 核心公式 / 要点 | 参考文档 |
| --- | --- | --- |
| 文本生成 | 清晰具体的任务描述 + Prompt 框架（背景、目的、约束、输出格式）；控制台提供「自动优化」一键扩写 | [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) |
| 图像生成 | `prompt = 主体 + 场景 + 风格`；配合景别、视角、镜头、风格、光线五要素词典 | [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) |
| 视频生成（万相旧版） | 基础：`主体 + 场景 + 运动`；进阶追加美学控制与风格化 | [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) |
| 视频生成（万相 3.0） | 按任务类型组织提示词，支持文生/图生/参考生/编辑/延长；提供 `/wan3-pe` Skill 调优 | [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) |
| Vidu 视频 | `主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介`；关键词可触发动态幅度与运镜 | [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) |

关键参数（文生图）：

- `input.prompt`：正向提示词，中英文均可。
- `input.negative_prompt`：反向提示词，描述不希望出现的内容。
- `parameters.prompt_extend`：仅 V2 支持，默认 `true`，由大模型智能改写 prompt，推荐保留默认值。

> **注意**：Prompt 自动优化工具本身会调用大模型并按推理 Token 计费，不是免费功能。

## 二、三方模型接入

百炼同时提供两类供给：**阿里云部署**（模型名无前缀，如 `MiniMax-M2.5`、`kimi-k3.1-pro`）与**厂商直供**（带命名空间前缀，如 `ZHIPU/GLM-5.3`、`vanchin/deepseek-v4-pro`）。完整清单见 [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)。

### 接入地址

统一使用业务空间专属域名，将 `{WorkspaceId}` 替换为真实业务空间 ID：

```
OpenAI 兼容：https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
DashScope ：https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1
```

`<region>` 取值包括 `cn-beijing`、`ap-southeast-1`、`us-east-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`。

> **注意**：多数厂商直供模型（快手万擎 DeepSeek、硅基流动 DeepSeek、月之暗面 Kimi、智谱 GLM、稀宇 MiniMax、小米 MiMo、阶跃 Stepfun、云知声 U2、蚂蚁 Ling、星辰 Xing）**仅在华北2（北京）可用**，且必须使用该地域的 API Key；而阿里云部署版本（如 [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)、[DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)）支持多地域。选型时先确认地域约束。

### 服务开通

厂商直供模型需先在控制台「模型市场」搜索对应卡片 → 立即开通 → 确认授权，否则调用会失败。阿里云部署模型无需此步骤。

### 思考模式参数差异

各厂商开关不一致，这是最容易踩坑的地方：

| 模型 | 开关参数 | 默认行为 |
| --- | --- | --- |
| `vanchin/deepseek-v4-pro`、`ZHIPU/GLM-5.3`、`antdigital/Ling-3.1-flash`、`Xing/Xing4.1-Preview`、`xiaomi/mimo-*` | `enable_thinking`（布尔） | 默认开启，可设 `false` 关闭 |
| `kimi/kimi-k2.6` | `enable_thinking` | 默认开启；`kimi-k3`、`k3.1-pro`、`k2.7-code` 系列为**仅思考模型**，不可关闭 |
| `stepfun/step-3.7-flash`、`step-5` | 无开关 | 强制思考，仅可用 `reasoning_effort`（`low`/`medium`/`high`）调节深度 |
| `unisound/unisound-u2` | `thinking: {"type": "enabled"/"disabled"}` | 默认开启；`reasoning_effort` 支持 `xhigh` |

调用约定：

- `enable_thinking`、`thinking` 均非 OpenAI 标准参数：Python SDK 通过 `extra_body` 传入，Node.js SDK 作为顶层参数传入。
- 思考内容在流式响应的 `delta.reasoning_content` 中返回，正式回复在 `delta.content`。
- `stream_options.include_usage`：Ling 只接受 `true`（传 `false` 报错），Xing 强制为 `true` 无法关闭。
- `preserve_thinking` 可在多轮对话中回传思考过程（Kimi、Ling 支持）。
- DashScope Java SDK 调用硅基流动 DeepSeek 需 ≥ 2.19.4。

> **注意**：同一模型的不同供应商能力不同——硅基流动 DeepSeek 上下文更长，阿里云 DeepSeek 限流更宽松且支持联网搜索与上下文缓存。另据 [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md)，`xiaomi/mimo-v2.5-pro` 将于 2026-10-21 下线，新项目请直接使用 `xiaomi/mimo-v2.6-pro-ultraspeed`。

## 三、实时音视频接入

入口索引见 [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)。两条技术路线：

- **WebRTC**：浏览器端，音频走 UDP，内置回声消除与降噪。服务端 ICE-lite 直连，无需配置 ICE 服务器。**仅支持服务端 VAD**（`server_vad` / `semantic_vad`），不支持手动模式。参见 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)。
- **AOQ Client SDK**：Android / iOS / HarmonyOS 原生端，Audio 轨传媒体、Data 轨传事件。Opus 编码需额外导入 `libPluginOpus.so` / `PluginOpus.framework`；PCM 下行场景（TTS）不需要 Opus 插件。

典型场景与模型对应关系：

| 场景 | 模型 | 协议 / 模式 |
| --- | --- | --- |
| 全模态实时通话 | `qwen3.8-omni-flash-realtime` | Realtime，VAD 或 Manual |
| 按键对讲 / 按住说话 | `qwen3.8-omni-flash-realtime` | `turn_detection: null`，客户端 `commit` + `response.create` |
| 纯语音对话 | `qwen-audio-3.1-realtime-plus` | Realtime，`server_vad` |
| 语音输入法 / 实时字幕 | `qwen-audio-3.1-asr-flash-streaming`、`fun-asr-realtime` | Inference（`run-task` / `result-generated` / `finish-task`） |
| 语音合成 | `qwen-audio-3.1-tts-flash` | 分段发文本，PCM 下行 |
| 实时语音翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime |

工程要点：

1. **API Key 只保存在业务 AppServer**，客户端每次建连前向 AppServer 换取临时连接凭证，禁止硬编码或提交仓库。
2. Android 需声明 `INTERNET`、`ACCESS_NETWORK_STATE`、`RECORD_AUDIO`、`MODIFY_AUDIO_SETTINGS`，视频场景加 `CAMERA`；录音与摄像头为运行时权限。`minSdk 21`，ABI 限定 `armeabi-v7a` / `arm64-v8a`。
3. 语音输入法建议**预取凭证 + 点击即采集 + 倍速补发追平**，避免首字延迟；中间结果 `sentence_end: false` 实时回显，`true` 时落库。
4. TTS 长文本合成必须使用 SDK **≥ 1.4.2** 的 `onReceivedAudioFrame` 回调 + 外部播放器模式自管缓存，否则服务端空闲约 60 秒断连后剩余音频无法播完。
5. 浏览器受 CORS 限制无法直接完成 SDP 交换，Demo 用 curl 代劳，生产环境须由业务后端代理。

## 四、应用构建与模型定制

- **RAG**：[基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。安装 `llama-index-core`、`llama-index-llms-dashscope`、`llama-index-indices-managed-dashscope`（Python 3.9–3.12）。`DashScopeParse` 在线解析 `.doc/.docx/.pdf`，单文件 ≤ 100 MB 且 ≤ 1000 页；通过 `DASHSCOPE_WORKSPACE_ID` 指定文档上传的业务空间。需先在控制台开通知识库服务。
- **模型调优**：[自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)。流程为「数据准备 → 调优 → 部署 → 评测」，不满意可换基座模型/扩样本/调超参后重跑。**调优完成的模型必须先部署到独占实例才能调用和评测**，部署按实例规格计费。
- **端到端方案**：[借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) 提供完整代码包，链路为「文档切片 → Marp 生成演示文稿图 → TTS 生成语音与字幕 → FFmpeg 合成」，本地需安装 FFmpeg 与 `@marp-team/marp-cli`。更多行业方案（NL2SQL、数字人、声音克隆、私网访问等）见 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)。

## 五、稳定性与成本优化

### 限流应对

[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) 按改动成本给出三层方案：

- **平台侧**：服务端排队等待（仅加一个请求头，突发流量首选）、PTU 独占算力、Batch API 离线批处理。
- **客户端**：基础重试 → 退避抖动 → 令牌桶 → 自适应拥塞控制。
- **架构侧**：模型降级 Fallback、消息队列削峰填谷。

限流按**主账号 + 模型**独立计算，含分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst）三类规则，触发后通常 1 分钟内恢复。`429` 可能对应 `Throttling.RateQuota` / `limit_requests` 等不同维度，需先诊断再选策略——单纯"遇错重试"对 Token 维度限流无效。

### 显式缓存

[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)：在请求中打 `cache_control` 标记，实现 100% 确定性命中。首次写入额外开销为标准价格的 25%，命中后节省 90%，只要命中一次总成本即低于不缓存。适用于高频复用 Prompt、Agent 长上下文管理。

Claude Code v2.x 起默认携带 `cache_control`，通过 Anthropic 兼容端点接入即可：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
claude --exclude-dynamic-system-prompt-sections  # 把动态信息移出 system，提升跨会话命中率
```

Token Plan 团队版与 Coding Plan 使用各自专属端点。如需关闭可设 `DISABLE_PROMPT_CACHING=1`（支持按模型粒度）。

## 六、历史图像模型（Legacy）

[历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) 下的图像能力仍可调

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md) · [官网](https://help.aliyun.com/zh/model-studio/antdigital)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md) · [官网](https://help.aliyun.com/zh/model-studio/xing)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)


