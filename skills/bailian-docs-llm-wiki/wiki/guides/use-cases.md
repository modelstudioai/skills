# use cases

百炼平台的实践教程（use cases）汇总了从 Prompt 编写、RAG 应用构建、模型微调部署，到三方模型接入、实时音视频交互和限流/缓存优化的完整落地路径。本页按场景归类各教程的适用模型、关键参数与调用方式，并标注跨文档的差异点，便于开发者快速定位所需方案。完整目录见 [实践教程](../../raw/model-user-guide/use-cases.md)。

## 一、Prompt 工程

覆盖文本、图像、视频三类生成任务的提示词写法，核心思路一致：**结构化描述 + 要素词典**。

| 任务 | 提示词公式 | 关键参数 |
| --- | --- | --- |
| 文生文 | 使用 Prompt 框架规范化背景、目的、约束；控制台提供「自动优化」一键扩写 | 无专用参数，优化工具本身消耗 Token 并按推理计费 |
| 文生图 | 基础：主体 + 场景 + 风格；进阶补充景别、视角、镜头、光线 | `prompt`、`negative_prompt`、`prompt_extend`（V2 默认 `true`） |
| 视频（万相旧版） | 基础：主体 + 场景 + 运动；进阶：+ 美学控制 + 风格化 | `prompt` |
| 视频（万相 3.0） | 按任务类型组织，支持多镜头叙事 | 见下方任务矩阵 |
| Vidu | 主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介 | 特定关键词触发生成行为，如「大动态」「镜头 zoom in」 |

- 文生图技巧详见 [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)，适用于万相文生图 V1/V2；V1 不支持 `prompt_extend`。
- 万相 3.0 支持文生视频、首帧/首尾帧图生视频、参考生视频（主体/运动/风格/音频/白模/分镜/关键帧/文档网页）、视频编辑与延长，输入素材组合规则见 [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)。该文档另提供可下载的提示词优化 Skill（`/wan3-pe`）。
- 文生文写法与模糊/清晰对照示例见 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)。

> **注意**：[视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) 的适用范围指向旧版文生视频与 legacy 图生视频 API，与万相 3.0 的任务体系不同。新项目应优先按万相 3.0 文档组织提示词，避免混用两套公式与素材规则。

## 二、RAG 与自定义模型

### 基于 LlamaIndex 构建 RAG

依赖百炼托管知识库与在线文档解析服务，安装三个包即可接入：

```bash
pip install llama-index-core llama-index-llms-dashscope llama-index-indices-managed-dashscope
```

关键约束（见 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)）：

- Python 版本 `>=3.9 且 <=3.12`。
- `DashScopeParse` 在线解析 `.doc/.docx/.pdf`，单文件 ≤100 MB、页数 ≤1000。
- 通过 `DASHSCOPE_WORKSPACE_ID` 指定业务空间，决定解析结果上传位置；使用默认空间时留空。
- 需先在控制台开通知识库服务。

### 模型调优、部署与评测

流程为 **调优 → 部署 → 评测**，辅以训练数据准备与训练策略调整。要点：

- 超参数（学习率、迭代次数等）在调优前设定，训练过程自动完成。
- **完成调优的模型必须先部署到独占实例，才能调用和评测**；部署按规格与资源配置计费，需确认预估价格。
- 评测不满意可换基础模型、扩充样本或调整超参数后重跑全流程。

详见 [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)。另有端到端方案 [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)，链路为文档切片 → Marp 生成演示文稿 → TTS 生成语音字幕 → FFmpeg 合成视频，需本地安装 FFmpeg 与 `@marp-team/marp-cli`。

## 三、三方模型接入

所有三方模型统一走百炼 OpenAI 兼容端点，`base_url` 形如：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

`{WorkspaceId}` 替换为业务空间 ID，API Key 必须与地域匹配。总入口见 [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md)。

### 供应商与地域差异

同一模型家族存在「阿里云部署」与「原厂直供」两条供给，能力与地域不同：

| 模型家族 | 阿里云部署 | 原厂直供（需在模型市场开通授权） |
| --- | --- | --- |
| DeepSeek | 多地域（北京/弗吉尼亚/新加坡/法兰克福/东京等），限流更宽松，支持联网搜索与上下文缓存 | 硅基流动（更长上下文）、快手万擎，均仅北京 |
| Kimi | 多地域，`kimi-k3.1-pro` 支持 Chat Completions / Responses / Anthropic Messages / DashScope | 月之暗面，仅北京，模型 ID 带 `kimi/` 前缀 |
| GLM | 多地域；Responses API 仅 `glm-5.2`/`glm-5.3` 且仅北京与新加坡 | 智谱 `ZHIPU/GLM-5.3`，仅北京，1M 上下文 |
| MiniMax | `MiniMax-M2.5`，仅北京 | `MiniMax/MiniMax-M2.7`，仅北京 |
| 其他 | — | MiMo（小米）、Stepfun、Unisound、Ling（蚂蚁数科）、Xing（星辰），均仅北京 |

> **注意**：DeepSeek 两个供应商的能力互有取舍——硅基流动上下文更长但不支持联网搜索与上下文缓存，阿里云版本反之。选型时需按业务是否需要长文档或缓存降本决定，参见 [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) 与 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)。

### 思考模式参数不统一

这是接入三方模型最容易踩坑的地方，**不要假设 `enable_thinking` 通用**：

| 模型 | 控制方式 | 默认行为 |
| --- | --- | --- |
| DeepSeek / GLM / Ling / Xing / MiMo | `enable_thinking`（布尔） | 多为默认开启，可传 `false` 关闭 |
| Kimi（月之暗面） | `kimi-k3` 等为**仅思考模型**；`kimi-k2.6` 用 `enable_thinking` | k2.6 默认开启 |
| Stepfun | **不支持关闭**，无需传 `enable_thinking`；用 `reasoning_effort`（`low`/`medium`/`high`） | 强制思考 |
| Unisound U2 | `thinking: {"type": "enabled"/"disabled"}` + `reasoning_effort`（如 `xhigh`） | 默认开启 |
| 智谱 GLM-5.3 | `enable_thinking` + `reasoning_effort`（`max`/`high`/`low`） | `max` |

传参方式：`enable_thinking`、`thinking` 非 OpenAI 标准参数，Python SDK 走 `extra_body`，Node.js SDK 作为顶层参数；`reasoning_effort` 是标准参数可直接传。思考内容统一从 `delta.reasoning_content` 读取，正文从 `delta.content` 读取。

其他限制：

- Ling 与 Xing 流式输出时 `stream_options.include_usage` 强制为 `true`，传 `false` 报错。
- Kimi、Ling 支持 `preserve_thinking` 在多轮对话中传递思考过程。
- DashScope Java SDK 调用硅基流动 DeepSeek 需 ≥2.19.4。

> **注意**：[MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) 中 `xiaomi/mimo-v2.5-pro` 将于 2026-10-21 下线，但同页示例代码已改用 `xiaomi/mimo-v2.6-pro-ultraspeed`，而注释仍在描述 v2.5-pro 的默认行为。以模型列表中的替代型号为准，勿照抄注释。

## 四、实时音视频接入

两种传输通道，按客户端形态选择（入口见 [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md)）：

- **WebRTC**：浏览器端，UDP 直传、内置回声消除与降噪，服务端 ICE-lite 直连无需配置 ICE 服务器。**仅支持服务端 VAD（`server_vad` / `semantic_vad`），不支持 Manual 模式**。浏览器受 CORS 限制无法直接做 SDP 交换，正式环境须由业务 AppServer 代理。
- **AOQ Client SDK**：Android / iOS / HarmonyOS，Audio 轨传媒体、Data 轨传事件。Opus 编码需额外导入插件；PCM 下行场景（如 TTS）不需要 Opus 插件。

典型场景与模型对应：

| 场景 | 模型 | 协议/模式 |
| --- | --- | --- |
| 实时音视频通话 | `qwen3.8-omni-flash-realtime` | Realtime，VAD 或 Manual |
| 按键对讲 / 按住说话 | `qwen3.8-omni-flash-realtime` | `turn_detection: null`，客户端 `input_audio_buffer.commit` + `response.create` |
| 语音输入法 | `qwen-audio-3.1-asr-flash-streaming` | Inference（run-task / finish-task），Data 通道 JSON 传音频 |
| 实时字幕 / 会议转写 | `fun-asr-realtime` | Inference，Audio 轨上行 |
| 实时语音翻译 | `qwen3.8-livetranslate-flash-realtime` | 纯语音无需 CAMERA 权限 |
| 实时语音对话 | `qwen-audio-3.1-realtime-plus` | Realtime + `server_vad` |
| 语音合成 | `qwen-audio-3.1-tts-flash` | PCM 下行 + Segment 模式 |
| 硬件（眼镜/学习机/机器人） | 多模态交互套件 multimodal-dialog | 需 Workspace ID + App ID，控制台可视化配置 |

工程要点：

- **API Key 只保存在 AppServer**，每次建连由客户端向 AppServer 换取新的临时凭证，禁止写入客户端或提交仓库。
- 语音输入法建议提前预取凭证并缓存 PCM，建连后倍速补发追平再切实时，避免首字延迟。
- TTS 长文本合成需 SDK **≥1.4.2** 的 `onReceivedAudioFrame` 回调 + 外部播放器模式；否则服务端空闲约 60 秒断连时，SDK 播放链路结束会丢失缓存中未播完的音频。详见 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)。

## 五、性能与成本优化

### 限流应对

限流按**主账号维度、模型独立计算**，触发后通常 1 分钟内恢复。三类规则：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst，阈值动态调整）。

按改动成本递进的方案（详见 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)）：

1. **平台配置**：服务端排队等待（仅需加一个请求头，突发流量首选）、PTU、Batch API。
2. **客户端流控**：基础重试 → 自适应拥塞控制，共四级策略。
3. **架构兜底**：模型降级 Fallback、消息队列削峰填谷。

`429` 可能由不同维度触发（`Throttling.RateQuota` / `limit_requests` 等），单纯遇错重试效果有限，需先按错误码与特征诊断定位维度。

### 显式缓存

在请求中添加 `cache_control` 标记，实现 **100% 确定性命中**，不受后端调度影响。适用于高频复用同一 Prompt、Agent 长上下文中固定关键片段（压缩、recap、system reminder 会导致上下文漂移）。

成本模型：首次写入额外开销为标准价格的 25%，命中节省 90%，**只要命中一次总成本即低于不使用缓存**。

Claude Code 自 v2.x 起默认携带 `cache_control`，接入 Anthropic 兼容端点即可：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
export ANTHROPIC_MODEL="qwen3.7-max"
claude --exclude-dynamic-system-prompt-sections  # 可选：提升跨会话命中率
```

端点按套餐区分：Token Plan 团队版 `token-plan.cn-beijing.maas.aliyuncs.com`、Coding Plan `coding.dashscope.aliyuncs.com`、按量计费 `dashscope.aliyuncs.com`，路径均为 `/apps/anthropic`。关闭缓存用 `DISABLE_PROMPT_CACHING=1`（支持按模型粒度）。详见 [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)。

> **注意**：显式缓存文档示例使用旧域名 `dashscope.aliyuncs.com`，而三方模型文档已推荐迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 以获得更好稳定性。两者路径不同（`/apps/anthropic` vs `/compatible-mode/v1`），迁移前先确认所用协议与套餐对应的端点。

## 六、历史模型与替代方案

[历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) 收录旧版图像/视频生成能力，均**仅限华北2（北京）**且需该地域 API Key，采用异步任务模式（`X-DashScope-Async: enable` 提交任务拿 `task_id`，再轮询查询）。

| 模型 | 状态 | 说明 |
| --- | --- | --- |
| `wanx-style-repaint-v1` | 付费可用，0.12 元/张 | 仅提供 HTTP API，无 SDK 封装；QPS 2、并发 1 |
| 通用图像编辑-万相2.1 | 可用 | 扩图、去水印、风格迁移、局部重绘等；DashScope SDK ≥2.0.1 |
| `wanx-virtualmodel` / `virtualmodel-v2` | **仅免费体验** | 额度用完不可调用且不支持付费 |
| `image-instance-segmentation` | **仅免费体验** | 输入单边 512–4096、≤10 MB，URL 不含中文 |
| `shoemodel-v1` | **仅免费体验** | 长短边比需在 [2:3, 3:2]，多视角图 <3 张 |

> **注意**：虚拟模特、人物实例分割、鞋靴模特三个模型的免费额度耗尽后无法付费续用，不应作为生产链路依赖。官方推荐迁移至图像编辑-千问或图像编辑-万相2.1，参见 [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md)。

## 通用注意事项

- 所有教程的前置步骤统一为：获取 API Key → 配置到环境变量 → （SDK 调用时）安装 SDK。地域与 API Key 必须匹配，跨地域调用会失败。
- 各地域可调用的模型清单与限流条件不同，接入前查阅对应地域的模型列表与限流文档。
- 更多端到端行业方案（智能体工作流、深度研究、NL2SQL、支付宝 MCP、私网访问等）见 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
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
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)



