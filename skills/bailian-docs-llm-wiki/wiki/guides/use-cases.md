# use cases

本页汇总百炼「实践教程」目录下的场景化文档，覆盖提示词工程、三方模型调用、实时音视频接入、RAG 与模型定制，以及限流、缓存等工程化实践。这些文档面向已获取 API Key 的开发者，侧重可复制的调用参数与端到端流程，而非模型能力清单。完整入口见 [实践教程](../../raw/model-user-guide/use-cases.md)。

## 内容地图

| 方向 | 代表文档 | 适用场景 |
| --- | --- | --- |
| 提示词工程 | 文生文 / 文生图 / 视频生成 Prompt 指南 | 提升生成质量与可控性 |
| 三方模型调用 | DeepSeek、Kimi、GLM、MiniMax、Stepfun、MiMo、Ling、Unisound、Xing | 统一网关调用非通义模型 |
| 实时音视频 | WebRTC / AOQ 接入系列 | 实时通话、语音输入法、TTS、ASR、翻译 |
| 应用构建 | LlamaIndex RAG、文档转视频、自定义模型调优 | 端到端应用与模型定制 |
| 工程化 | 限流应对、显式缓存 | 稳定性与成本优化 |
| 历史模型 | 图像/视频生成历史资源 | 存量业务维护与迁移 |

## 提示词工程

### 文生文

[文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) 的核心是「清晰、具体、无歧义」，并推荐使用 Prompt 框架结构化组织背景、目标、约束与输出格式。控制台 Prompt 页面提供**自动优化**（一键扩写）工具。

> **注意**：Prompt 自动优化本身通过调用大模型实现，会消耗 Token 并按模型推理费用计费，不是免费功能。

### 文生图

[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) 适用于万相文生图 V1/V2，关键参数：

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `prompt` | `input` | 正向提示词，支持中英文 |
| `negative_prompt` | `input` | 反向提示词，描述不希望出现的内容 |
| `prompt_extend` | `parameters` | 仅 V2 支持，默认 `true`，开启大模型智能改写 |

提示词公式：基础 `主体 + 场景 + 风格`；进阶补充景别、视角、镜头类型、光线等词典要素。

### 视频生成

视频侧存在三套并行的指南，需按所用模型选择：

- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)：面向文生视频、首帧/首尾帧图生视频、参考生视频等 API，公式为 `主体 + 场景 + 运动`，进阶追加「美学控制 + 风格化」。
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)：覆盖文生视频、图生视频、8 类参考生视频（主体/运动/风格/音频/白模/多宫格分镜/关键帧/文件网页）、视频编辑与视频延长。提供 `/wan3-pe` 提示词优化 Skill（zip 下载后解压使用）。
- [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md)：单次最长 45 秒、最多 70 个参考素材，支持数十种语言方言。提供两个 NPX 安装的 Skill：`/happywan-pe`（提示词优化）与 `/happywan-clay-render`（白模预演）。
- 三方模型 Vidu 另有独立公式 `主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介`，并支持「大动态/中动态/小动态」等触发关键词控制运动幅度。

> **注意**：通用《视频生成Prompt指南》的适用范围指向 `legacy-video-models` 下的图生视频 API，属于旧版模型链路；新项目应优先参考万相 3.0 或 HappyWan 指南，素材组合规则以对应 API 参考为准。

## 三方模型调用

### 两类供应方式

同一模型系列通常有「阿里云百炼部署」与「厂商直供」两条链路，能力与地域不同：

- 百炼部署（如 [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md)、Kimi、GLM、MiniMax）：多地域可用（北京、新加坡、东京、弗吉尼亚、法兰克福、中国香港），部分模型支持 Chat Completions / Responses / Anthropic Messages / DashScope 四种协议。
- 厂商直供（硅基流动、快手万擎、月之暗面、智谱、稀宇、阶跃星辰、小米、蚂蚁数科、云知声、星辰）：**仅华北2（北京）**，需先在控制台模型市场「立即开通」并授权，模型 ID 带厂商前缀，如 `vanchin/deepseek-v4-pro`、`ZHIPU/GLM-5.3`、`kimi/kimi-k3`、`MiniMax/MiniMax-M2.7`、`stepfun/step-3.7-flash`、`antdigital/Ling-3.1-flash`、`unisound/unisound-u2`、`Xing/Xing4.1-Preview`。

> **注意**：同为 DeepSeek，硅基流动供应商上下文更长，而阿里云百炼供应商限流更宽松且支持联网搜索与上下文缓存；选型时需按业务优先项权衡，不能假设两条链路能力一致。

### 接入地址

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
```

`{WorkspaceId}` 为业务空间 ID，各地域域名不同（`us-east-1`、`ap-southeast-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`）。DashScope 原生方式路径为 `/api/v1/services/aigc/text-generation/generation`，Java SDK 需 ≥ 2.19.4。

> **注意**：[GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) 建议从 `https://dashscope.aliyuncs.com` 迁移到业务空间专属域名，旧域名仍可用；但显式缓存文档中的 Anthropic 兼容端点仍使用 `dashscope.aliyuncs.com/apps/anthropic` 或套餐专属域名，两类端点不要混用。

### 思考模式参数差异

| 模型 | 控制参数 | 备注 |
| --- | --- | --- |
| DeepSeek（硅基流动/万擎）、GLM-智谱、MiMo、Ling、Xing | `enable_thinking` | 非 OpenAI 标准参数：Python 走 `extra_body`，Node.js 顶层传入 |
| GLM-智谱 | `reasoning_effort` | `max`（默认）/`high`/`low` |
| Stepfun step-3.7-flash / step-5 | 无需设置 | 默认开启且**不支持关闭**；`reasoning_effort` 取 `low`/`medium`/`high` |
| Unisound U2 | `thinking: {"type": "enabled"/"disabled"}` | `reasoning_effort` 为标准参数，如 `"xhigh"` |
| Kimi（月之暗面）k3 / k3.1-pro / k2.7-code 系列 | 无 | 仅思考模型；`preserve_thinking` 支持多轮传递思考过程 |

流式输出统一通过 `reasoning_content` 收集思考、`content` 收集回复；`stream_options.include_usage=true` 返回 Token 消耗。Ling 与 Xing 的 `include_usage` **强制为 true**，传 `false` 会报错。

> **注意**：[Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) 中 `kimi/kimi-k2.6` 一处写「默认开启思考模式」，另一处写「非思考模式（`enable_thinking: false` 或不设置）」，二者矛盾。建议显式传参而不要依赖默认值。

> **注意**：[MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) 正文以 `mimo-v2.5-pro` 描述默认行为，示例代码却调用 `xiaomi/mimo-v2.6-pro-ultraspeed`；且 `xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月 21 日下线，新接入请直接使用 v2.6 系列。

## 实时音视频接入

### 传输方式选择

| 方式 | 端 | 特点 |
| --- | --- | --- |
| WebRTC | 浏览器（JS） | UDP 直传、内置回声消除与降噪；服务端 ICE-lite，无需配置 ICE 服务器 |
| AOQ Client SDK | Android / iOS / HarmonyOS | Audio 轨传媒体、Data 轨传协议事件；需导入 Opus 插件（PCM 下行除外） |
| 多模态交互套件 | 浏览器 + 应用配置 | 面向 AI/AR 眼镜、学习机、机器人，需 Workspace ID + App ID |

WebRTC 侧受 CORS 限制，浏览器无法直接完成 SDP 交换：Demo 用 curl 建连，生产必须由业务 AppServer 代理。参见 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)。

> **注意**：WebRTC 仅支持服务端 VAD（`server_vad` / `semantic_vad`），**不支持 Manual 模式**；需要按键对讲、客户端判停的场景必须走 AOQ（`session.turn_detection = null` + `input_audio_buffer.commit` + `response.create`）。

### 典型场景与协议

| 场景 | 模型 | 协议 | 要点 |
| --- | --- | --- | --- |
| 实时语音对话 | qwen-audio-3.1-realtime-plus | Realtime | `server_vad` 自动判停 |
| 按键语音对话 | qwen3.8-omni-flash-realtime | Realtime（Manual） | Audio 轨传音频，无需 `input_audio_buffer.append` |
| 实时语音识别 | fun-asr-realtime | Inference | `run-task` → `task-started` → `result-generated` → `finish-task` |
| 语音输入法 | qwen-audio-3.1-asr-flash-streaming | Inference | 预取凭证、点击即采集、倍速补发追平；音频经 `sendDataMsg` 以 JSON 传输 |
| 语音合成 | qwen-audio-3.1-tts-flash | TTS | PCM 下行，外部播放器模式 |
| 实时翻译 | qwen3.8-livetranslate-flash-realtime | Realtime | 纯语音无需 CAMERA 权限，视觉增强时才申请 |

安全约束一致：**API Key 只保存在业务 AppServer**，客户端每次建连前向 AppServer 获取新的临时凭证，禁止写入客户端代码或提交仓库。

> **注意**：TTS 场景要求 AOQ Client SDK **≥ 1.4.2**（提供 `onReceivedAudioFrame` 回调）。使用 SDK 内置播放器时，服务端空闲约 60 秒断连会导致缓存音频无法播完，因此长文本合成必须自行管理缓存与播放。

## 工程化最佳实践

### 限流应对

[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) 指出限流按**主账号 + 模型**独立计算，触发后通常 1 分钟内恢复，包含三类规则：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst，阈值动态调整）。方案按改动成本递增：

1. 平台配置：服务端排队等待（突发流量首选，只需加一个请求头）、PTU、Batch API。
2. 客户端流控：基础重试 → 自适应拥塞控制，共四级策略。
3. 架构兜底：模型降级 Fallback、消息队列削峰填谷。

`429` 排查时注意同一错误码（`Throttling.RateQuota` / `limit_requests`）可能由不同维度触发，需按特征诊断表定位。

### 显式缓存

[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) 通过 `cache_control` 标记实现 100% 确定性命中：首次写入额外开销为标准价格的 25%，命中可省 90% 成本，**至少命中一次即优于不缓存**。适用于高频复用 Prompt、Agent 长上下文（压缩/recap/system reminder 导致上下文漂移）等场景。

Claude Code 自 v2.x 起默认携带 `cache_control`，接入 Anthropic 兼容端点即可：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
claude --exclude-dynamic-system-prompt-sections  # 可选：提升跨会话命中率
```

端点按套餐区分：Token Plan 团队版 `token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic`、Coding Plan `coding.dashscope.aliyuncs.com/apps/anthropic`、按量计费 `dashscope.aliyuncs.com/apps/anthropic`。如需关闭可设 `DISABLE_PROMPT_CACHING=1`（支持按模型粒度）。

### RAG 与模型定制

- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)：安装 `llama-index-core`、`llama-index-llms-dashscope`、`llama-index-indices-managed-dashscope`，Python 要求 **≥3.9 且 ≤3.12**；需先开通知识库服务，`DASHSCOPE_WORKSPACE_ID` 决定解析结果归属空间。`DashScopeParse` 在线解析 .doc/.docx/.pdf，单文件 ≤100 MB 且 ≤1000 页。
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)：流程为调优 → 部署 → 评测，辅以数据准备与训练策略调整。**完成调优的模型必须部署到独占实例后才能调用和评测**；评测不达标可换基础模型、扩样本、调超参数后重跑。
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md)：四步流水线（文档切片 → 生成演示文稿图片 → 生成语音与字幕 → 合成视频），依赖 FFmpeg 与 Marp CLI，提供完整代码包。

> **注意**：目录页将自定义模型文档标注为「自定义模型最佳实践」，实际文档标题为「自定义模型调优、部署与评测」，检索时以 URL `model-training-best-practices` 为准。

## 历史模型与迁移

[历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) 收录图像与视频生成的旧版能力，均**仅华北2（北京）**可用：

| 模型 | 状态 | 关键限制 |
| --- | --- | --- |
| `wanx-style-repaint-v1`（人像风格重绘） | 0.12 元/张，500 张免费 | 仅 HTTP API；下发 QPS 2，同时处理任务 1；`style_index` 不可为 -1 |
| `wanx-virtualmodel` / `virtualmodel-v2`（虚拟模特） | 仅免费体验，额度用完不可付费 | 推荐迁移至图像编辑-千问或万相 2.1 |
| `shoemodel-v1`（鞋靴模特） | 仅免费体验，500 张 | 长短边比需在 [2:3, 3:2]，推荐 4:3；单图 ≤5 MB；多视角图 <3 张 |
| 万相 2.1 通用图像编辑 | 可用 | 扩图/去水印/风格迁移/局部重绘等；异步任务，SDK 封装为同步调用，DashScope Python SDK ≥2.0.1 |

图像类异步 API 统一流程：带 `X-DashScope-Async: enable` 提交任务获取 `task_id`，再轮询查询结果。

> **注意**：虚拟模特文档「特色优势」宣称支持短边最大 2024 像素与高并发稳定服务，但模型概览仅列出 512/1024 像素，且实际限流为 QPS 2、并发 1，宣传性描述与规格表不一致，请以规格表和限流文档为准。

## 通用限制与注意事项

- 所有调用前需获取 API Key 并配置到环境变量；地域与 API Key 必须匹配，跨地域调用会失败。
- 厂商直供模型一律限华北2（北京），且需先在模型市场开通授权。
- 非 OpenAI 标准参数（`enable_thinking`、`thinking`、`preserve_thinking`）在 Python SDK 中必须放入 `extra_body`，Node.js SDK 作为顶层参数。
- 免费额度、计费单价与限流条件以各模型文档和控制台为准；GLM 系列每模型 100 万免费 Token，新用户额度耗尽后按 Token 计费。
- 更多端到端方案（Agent/工作流、深度研究、NL2SQL、数字人、声音克隆、私网访问等）见 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)。

## 来源文档

- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md) · [官网](https://help.aliyun.com/zh/model-studio/antdigital)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md) · [官网](https://help.aliyun.com/zh/model-studio/xing)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)


