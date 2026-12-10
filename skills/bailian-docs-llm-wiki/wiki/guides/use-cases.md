# use cases

本页汇总百炼平台「实践教程」下的典型开发场景，包括 Prompt 工程、三方模型调用、实时音视频接入、RAG 与模型定制、成本与稳定性优化，以及历史图像模型的使用限制。内容面向开发者，聚焦可落地的接入方式、关键参数与已知约束，便于按场景快速定位对应原始文档。

## 场景总览

| 场景 | 主要能力 | 入口文档 |
| --- | --- | --- |
| Prompt 工程 | 文生文、文生图、视频生成提示词公式与调优 Skill | [实践教程](../../raw/model-user-guide/use-cases.md) |
| 三方模型调用 | DeepSeek / Kimi / GLM / MiniMax / MiMo / Stepfun / Ling / Xing / Unisound | [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) |
| 实时音视频 | WebRTC、AOQ Client SDK 接入 Realtime / ASR / TTS / 翻译模型 | [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) |
| RAG 与模型定制 | LlamaIndex 检索增强、微调—部署—评测闭环 | [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) |
| 成本与稳定性 | 显式缓存、限流应对 | [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) |
| 历史模型 | 万相 2.1 图像编辑、人像重绘、虚拟模特等 | [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) |

## Prompt 工程

### 文生文

核心原则是把任务描述写得清晰、具体、无歧义：给出目的、思考方向、执行策略与输出约束（格式、字数、平台风格等），并推荐使用 Prompt 框架规范化结构。控制台 Prompt 页面提供「自动优化」一键扩写工具。详见 [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md)。

> **注意**：Prompt 一键优化通过调用大模型实现，会消耗 Token 并按模型推理费用计费，不属于免费功能。

### 文生图

关键参数（参见 [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md)）：

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `prompt` | `input` | 正向提示词，支持中英文 |
| `negative_prompt` | `input` | 反向提示词，描述不希望出现的内容 |
| `prompt_extend` | `parameters` | 是否开启大模型智能改写，默认 `true`；**仅文生图 V2 支持** |

提示词公式：基础版 `主体 + 场景 + 风格`；进阶版补充景别、视角、镜头类型、光线等「提示词词典」要素。

### 视频生成

- 万相通用公式：基础 `主体 + 场景 + 运动`；进阶 `主体(描述) + 场景(描述) + 运动(描述) + 美学控制 + 风格化`，见 [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md)。
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md)：支持文生视频、首帧/首尾帧生视频、主体/运动/风格/音频/白模/多宫格分镜/关键帧/文档网页参考，以及视频指令编辑、参考图编辑、音频编辑与视频延长。提供 `/wan3-pe` 提示词优化 Skill（下载 zip 后解压使用）。
- [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md)：单次最长 45 秒、最多 70 个参考素材，支持数十种语言与方言；通过 NPX 安装 Skill：

```bash
npx --yes skills@latest add "https://www.happywan.cn/" --skill happywan-pe --yes
# 白模预演：--skill happywan-clay-render
```

安装后在支持 Skill 的 AI 工具中输入 `/happywan-pe` 或 `/happywan-clay-render` 加创作需求。

- Vidu 使用独立公式 `主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介`，并有触发词词典（如「大动态」「镜头 zoom in」），见 [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md)。

> **注意**：不同视频模型的提示词公式与触发关键词不通用（万相、HappyWan、Vidu 各自一套），迁移 Prompt 时需按目标模型文档重写，不要直接复用。

## 三方模型调用

### 供应商与地域

同一模型系列往往存在「阿里云部署」与「厂商直供」两条供给链路，模型 ID、地域与功能支持不同：

| 系列 | 阿里云部署 | 厂商直供（模型 ID 前缀） |
| --- | --- | --- |
| DeepSeek | [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) | 硅基流动、快手万擎 `vanchin/` |
| Kimi | [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md)（多地域） | 月之暗面 `kimi/` |
| GLM | [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md)（多地域，各模型 100 万免费 Token） | 智谱 `ZHIPU/` |
| MiniMax | `MiniMax-M2.5` | 稀宇科技 `MiniMax/MiniMax-M2.7` |
| 其他 | — | `xiaomi/`、`stepfun/`、`antdigital/`、`Xing/`、`unisound/` |

- 阿里云部署的 DeepSeek / Kimi / GLM 覆盖北京、新加坡、东京、弗吉尼亚、法兰克福、中国香港等地域；**厂商直供模型基本仅在华北2（北京）可用**，需使用对应地域的 API Key。
- 厂商直供模型需先在控制台「模型市场」搜索模型卡片并**单击立即开通、确认授权**后才能调用。
- 能力差异示例：硅基流动版 DeepSeek 支持更长上下文；阿里云版限流更宽松且支持联网搜索与上下文缓存（见 [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)）。

### 接入地址与调用方式

统一使用业务空间专属域名，`{WorkspaceId}` 替换为真实业务空间 ID：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    messages=[{"role": "user", "content": "你是谁"}],
    stream=True,
    stream_options={"include_usage": True},
    extra_body={"enable_thinking": True},   # 非 OpenAI 标准参数
)
```

- OpenAI 兼容：`/compatible-mode/v1/chat/completions`；部分模型另支持 Responses API 与 Anthropic Messages API。
- DashScope 原生：`/api/v1/services/aigc/text-generation/generation`（Java SDK 需 ≥ 2.19.4，增量输出用 `incremental_output`）。
- 流式响应中，思考内容在 `delta.reasoning_content`，正式回复在 `delta.content`，需分别累积。

### 思考模式相关参数

| 参数 | 适用与取值 |
| --- | --- |
| `enable_thinking` | 多数混合推理模型（`kimi/kimi-k2.6`、`xiaomi/mimo-*`、`antdigital/Ling-*`、`Xing/*`、`ZHIPU/GLM-*`）。Python SDK 走 `extra_body`，Node.js SDK 顶层传入 |
| `thinking` | 云知声 `unisound/unisound-u2` 专用：`{"type":"enabled"}` / `{"type":"disabled"}` |
| `reasoning_effort` | 控制思考深度，**各厂商取值不同**：GLM `max/high/low`；Stepfun `low/medium/high`；Unisound 支持 `xhigh` |
| `preserve_thinking` | 多轮对话中传递思考过程（Kimi、Ling 等） |
| `stream_options.include_usage` | 返回 Token 用量；Ling / Xing 强制为 `true`，传 `false` 报错 |

仅思考模型（如 `kimi/kimi-k3`、`kimi-k3.1-pro`、`kimi-k2.7-code*`、`stepfun/step-3.7-flash`、`step-5*`）默认开启思考且不支持关闭，无需设置 `enable_thinking`。

> **注意**：[Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) 中对 `kimi/kimi-k2.6` 同时写有「默认开启思考模式」和「非思考模式（`enable_thinking: false` 或不设置）」，两处描述互相矛盾。建议显式传参而不依赖默认值。

> **注意**：[MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) 中 `xiaomi/mimo-v2.5-pro` 将于 2026 年 10 月 21 日下线，推荐迁移到 `xiaomi/mimo-v2.6-pro-ultraspeed`；该文示例代码已使用新模型，但参数注释仍描述 v2.5-pro 的默认行为，属残留的过时说明。

> **注意**：Responses API 支持范围有限，例如 GLM 系列仅 `glm-5.2`、`glm-5.3` 且仅华北2（北京）与新加坡提供，不能假定所有模型/地域均可用。

## 实时音视频接入

两条接入路径：

- **WebRTC（浏览器）**：`new RTCPeerConnection()`，服务端 ICE-lite 直连，无需配置 ICE 服务器；音频走 UDP，内置回声消除与降噪。可接入多模态交互套件（multimodal-dialog，需 Workspace ID + App ID）或 `qwen3.8-omni-flash-realtime`。参见 [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md)。
- **AOQ Client SDK（Android / iOS / HarmonyOS）**：Audio 轨传输上下行音频，Data 轨传输协议事件；Opus 编码需额外导入 `libPluginOpus.so` / `PluginOpus.framework`，PCM 下行则不需要。

| 场景 | 模型 | 协议/模式 |
| --- | --- | --- |
| 实时音视频通话 | `qwen3.8-omni-flash-realtime` | Realtime，`server_vad` / `semantic_vad` |
| 按键语音对话 | `qwen3.8-omni-flash-realtime` | Realtime Manual，`turn_detection: null` |
| 实时语音对话 | `qwen-audio-3.1-realtime-plus` | Realtime，`server_vad` |
| 语音输入法 | `qwen-audio-3.1-asr-flash-streaming` | Inference（run-task / finish-task） |
| 实时语音识别 | `fun-asr-realtime` | Inference |
| 语音合成 | `qwen-audio-3.1-tts-flash` | TTS，PCM 下行 |
| 实时语音翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime |

关键工程要点：

1. **API Key 只保存在业务 AppServer**，客户端每次建连前向 AppServer 获取新的临时连接凭证，禁止写入客户端代码或仓库。
2. Manual 模式由客户端发送 `input_audio_buffer.commit` 提交音频、`response.create` 触发回复；音频通过 Audio 轨传输，无需 `input_audio_buffer.append`。
3. 语音输入法建议**提前预取凭证 + 点击即采集缓存 + 倍速补发追平**，中间结果 `sentence_end: false` 实时回显，`true` 时追加到输入框。
4. TTS 长文本应使用 `onReceivedAudioFrame` 接收回调 + 外部播放器自管缓存，避免服务端空闲约 60 秒断连导致剩余音频无法播放（见 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)，要求 SDK ≥ **1.4.2**）。
5. Android 需声明 `RECORD_AUDIO`（运行时申请），视频场景再加 `CAMERA`；`minSdk 21`，ABI 限 `armeabi-v7a` / `arm64-v8a`。

> **注意**：WebRTC 仅支持服务端 VAD（`server_vad` / `semantic_vad`），**不支持 Manual 模式**；按键对讲等客户端判停场景必须走 AOQ 接入。此外浏览器受 CORS 限制无法直接发起 SDP 交换，Demo 用 curl 代劳，正式产品需由业务后端代理。

> **注意**：部分实时教程的文件名/URL 仍为旧模型标识（如 `qwen3-5-omni-plus-realtime`、`qwen-audio-3-0-*`），而正文标题与示例已升级为 `qwen3.8-omni-flash-realtime`、`qwen-audio-3.1-*`。以正文中的模型 ID 为准。

## RAG 与自定义模型

### 基于 LlamaIndex 构建 RAG

前提：已获取并配置 API Key 到环境变量、在控制台开通知识库服务、（可选）获取业务空间 ID；Python 版本要求 **>=3.9 且 <=3.12**。

```bash
pip install llama-index-core llama-index-llms-dashscope llama-index-indices-managed-dashscope
```

使用 `DashScopeParse(result_type=ResultType.DASHSCOPE_DOCMIND)` 在线解析文档，可配合 `SimpleDirectoryReader` 批量处理目录；`DASHSCOPE_WORKSPACE_ID` 决定解析结果上传到哪个业务空间。解析限制：支持 `.doc/.docx/.pdf`，单文件 ≤ 100 MB 且 ≤ 1000 页。完整流程见 [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)。

### 自定义模型调优、部署与评测

三个主步骤：**模型调优 → 模型部署 → 模型评测**，辅以训练数据准备、评测模板设计、训练策略调整。

- 调优前需完成数据收集、清洗、数据集划分，并配置学习率、迭代次数等超参数。
- **完成调优的模型必须先部署到独占实例，才能调用和评测**；部署按自定义模型规格与资源配置计费，需确认预估价格且账号余额充足。
- 评测不满意可换基础模型、扩充样本、调整超参数后重复整个流程。自定义模型不涉及评测模板设计环节。

详见 [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md)。

## 成本与稳定性优化

### 显式缓存

适用场景：需要 100% 确定性命中、高频复用同一 Prompt、Agent 长上下文（压缩 / recap / system reminder 导致上下文频繁变化）。首次写入缓存额外开销为标准价格的 25%，命中可节省 90% 成本，**至少命中一次即优于不使用缓存**。

Claude Code 自 v2.x 起默认携带 `cache_control`（system、env、最近 user message 三处），接入 Anthropic 兼容端点即可：

```bash
export ANTHROPIC_BASE_URL="https://dashscope.aliyuncs.com/apps/anthropic"
export ANTHROPIC_AUTH_TOKEN="${DASHSCOPE_API_KEY}"
export ANTHROPIC_MODEL="qwen3.7-max"
claude --exclude-dynamic-system-prompt-sections   # 可选：提升跨会话命中率
```

端点按套餐区分：Token Plan 团队版 `token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic`、Coding Plan `coding.dashscope.aliyuncs.com/apps/anthropic`、按量计费 `dashscope.aliyuncs.com/apps/anthropic`。关闭缓存用 `DISABLE_PROMPT_CACHING=1`（支持按模型粒度）。

> **注意**：[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) 的示例仍使用 `dashscope.aliyuncs.com`，而 [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) 等文档推荐迁移到业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 以获得更好性能与稳定性。旧域名仍可用，新建议优先使用专属域名（Anthropic 兼容端点路径需按套餐文档确认）。

### 限流应对

限流按**主账号 + 模型**独立计算，触发后通常 1 分钟内恢复，共三类规则：分钟级配额（RPM/TPM）、瞬时频率（RPS/TPS）、增速限制（Traffic Burst，阈值动态调整）。

按改动成本从低到高选择方案：

1. **平台配置**：服务端排队等待（突发流量首选，只需加一个请求头）、PTU、Batch API。
2. **客户端流控**：基础重试 → 自适应拥塞控制，共四级策略。
3. **架构兜底**：模型降级 Fallback、基于消息队列的削峰填谷。

`429` 排查时注意同一错误码（`Throttling.RateQuota` / `limit_requests`）可能由不同维度触发，需按特征诊断选择策略，详见 [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md)。

## 历史图像模型与限制

[历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) 下的图像能力（万相 2.1 图像编辑、人像风格重绘、虚拟模特、鞋靴模特、图像擦除补全、局部重绘、创意海报、涂鸦作画等）**仅适用于华北2（北京）地域**，且必须使用该地域 API Key。

调用模式多为异步：`X-DashScope-Async: enable` 提交任务获取 `task_id`，再轮询查询结果；DashScope SDK 在底层封装为同步接口。部分模型仅提供 HTTP API（如 `wanx-style-repaint-v1`）。

| 模型 | 状态与约束 |
| --- | --- |
| `wanx-style-repaint-v1` | 0.12 元/张，500 张免费额度；下发 QPS 2，同时处理中任务 1；`style_index` 不能设为 -1（预置风格） |
| `wanx-virtualmodel` / `virtualmodel-v2` | **仅免费体验**，额度用完不可调用且不支持付费 |
| `shoemodel-v1` | **仅免费体验**；模板图与鞋靴图长短边比需在 `[2:3, 3:2]`，推荐 4:3，建议 ≤5 MB，多视角图少于 3 张 |
| `image-erase-completion` | **仅免费体验**；不支持通过 [prompt](prompt.md) 指定消除，需传入擦除/保留掩码，建议配合人物实例分割获取像素级 mask |

> **注意**：虚拟模特、鞋靴模特、图像擦除补全等模型已进入「仅免费体验、额度耗尽即不可用」状态，不应作为生产链路依赖。官方推荐迁移到「图像编辑-千问」或 [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md)（支持扩图、去水印、风格迁移、指令编辑、局部重绘、图像修复）。

## 通用注意事项

- 所有调用前需完成：获取 API Key → 配置到环境变量 → 安装对应 SDK；地域与业务空间必须与 API Key 匹配。
- 非 OpenAI 标准参数（`enable_thinking`、`thinking` 等）在 Python SDK 中通过 `extra_body` 传入，Node.js SDK 作为顶层参数传入。
- 免费额度、限流条件、模型下线时间会随版本变化，上线前请以对应原始文档与控制台模型卡片为准。
- 更多端到端方案（智能体与工作流、深度研究、数字人、声音克隆、NL2SQL、私网访问等）见 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)。

## 来源文档

- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
- [GLM](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm.md) · [官网](https://help.aliyun.com/zh/model-studio/glm)
- [GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) · [官网](https://help.aliyun.com/zh/model-studio/glm-zhipu)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api)
- [MiniMax](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-api-by-minimax)
- [Vidu视频生成Prompt指南](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/vidu-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vidu-video-generation-prompt-guide)
- [MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) · [官网](https://help.aliyun.com/zh/model-studio/mimo)
- [Stepfun-阶跃星辰](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/stepfun.md) · [官网](https://help.aliyun.com/zh/model-studio/stepfun)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [Ling-蚂蚁数科](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/antdigital.md) · [官网](https://help.aliyun.com/zh/model-studio/antdigital)
- [Xing-星辰大模型](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/xing.md) · [官网](https://help.aliyun.com/zh/model-studio/xing)
- [实时音视频接入](../../raw/model-user-guide/use-cases/realtime-audio-video-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-audio-video-integration)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [Unisound-云知声](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/unisound-cloud-sound.md) · [官网](https://help.aliyun.com/zh/model-studio/unisound-cloud-sound)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)


