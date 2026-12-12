# use cases

本页汇总百炼平台「实践教程」目录下的开发者实践内容，覆盖 Prompt 工程、三方模型调用、实时音视频接入、RAG 与模型定制、稳定性与成本优化六大类场景。每类给出适用模型、关键参数、接入方式和已知限制，便于快速定位到对应的原始教程。完整目录见 [实践教程](../../raw/model-user-guide/use-cases.md)。

## 场景总览

| 场景 | 典型任务 | 入口文档 |
| --- | --- | --- |
| Prompt 工程 | 文生文、文生图、视频生成提示词编写与调优 | 文生文 / 文生图 / 万相3.0 / HappyWan / Vidu Prompt 指南 |
| 三方模型调用 | DeepSeek、Kimi、GLM、MiniMax、MiMo、Stepfun、Unisound、Ling、Xing | [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) |
| 实时音视频 | 实时通话、按键对讲、语音输入法、实时翻译、TTS、ASR | WebRTC / AOQ 系列教程 |
| 应用构建 | LlamaIndex RAG、自定义模型调优部署评测 | RAG / 模型训练最佳实践 |
| 稳定性与成本 | 429 限流应对、显式缓存降本 | 限流 / 显式缓存最佳实践 |
| 历史能力 | 万相 2.1 图像编辑、人像重绘、虚拟模特、海报生成等 | [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) |

## Prompt 工程

### 文生文

[文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) 的核心原则是把任务描述写得清晰、具体、无歧义：给出角色、目标、思考方向、输出结构与约束，而不是单句需求。推荐使用 Prompt 框架规范化结构。控制台 **Prompt** 页面提供「自动优化」一键扩写工具。

> **注意**：Prompt 自动优化本身通过调用大模型实现，会消耗 Token 并按模型推理费用计费，不是免费功能。

### 文生图

[文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) 适用于万相文生图 V2 / V1。

关键参数：

- `input.prompt`：正向提示词，支持中英文。
- `input.negative_prompt`：反向提示词，描述不希望出现的内容。
- `parameters.prompt_extend`：**仅 V2 支持**，默认 `true`（大模型智能改写），推荐保留默认。

提示词公式：基础版 `主体 + 场景 + 风格`；进阶版补充景别、视角、镜头类型、光线等词典要素。

```json
{
  "input": { "prompt": "一间有着精致窗户的花店，漂亮的木质门", "negative_prompt": "人物" },
  "parameters": { "prompt_extend": true }
}
```

### 视频生成

三套指南对应不同模型代际，不要混用：

| 指南 | 适用模型 | 特点 |
| --- | --- | --- |
| [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) | 文生视频、图生视频（首帧/首尾帧）、参考生视频等旧版 API | 基础公式 `主体 + 场景 + 运动`；进阶公式追加美学控制与风格化 |
| [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) | wan3.0 | 覆盖文生/图生/参考生视频、视频编辑、视频延长；提供 `/wan3-pe` Skill |
| [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md) | HappyWan 系列 | 单次最长 45 秒、最多 70 个参考素材；提供 `/happywan-pe`、`/happywan-clay-render` Skill |
| Vidu视频生成Prompt指南 | Vidu（三方） | 公式 `主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介`；关键词可触发动态与运镜控制 |

Skill 安装示例（HappyWan）：

```bash
npx --yes skills@latest add "https://www.happywan.cn/" --skill happywan-pe --yes
```

万相3.0 的 Skill 为 zip 下载后解压使用，两者分发方式不同。参考素材组合规则以各自 API 参考中的「素材组合」章节为准。

> **注意**：旧版《视频生成Prompt指南》的适用范围指向 `legacy-video-models` 下的图生视频 API。新项目应优先使用万相3.0 或 HappyWan 指南，旧指南中的公式仍通用，但参数与素材组合规则不通用。

## 三方模型调用

### 供应商与地域

同一模型系列常有「阿里云百炼部署」与「厂商直供」两条链路，能力与地域不同：

- 阿里云部署版（如 DeepSeek-阿里云、Kimi、GLM）通常支持多地域：华北2（北京）、新加坡、日本（东京）、美国（弗吉尼亚）、德国（法兰克福）、中国香港。
- 厂商直供版（Kimi-月之暗面、GLM-智谱、MiniMax-稀宇、MiMo、Stepfun、Unisound、Ling、Xing、DeepSeek-硅基流动）**仅华北2（北京）可用**，且必须先在控制台模型市场「立即开通」并授权，使用北京地域 API Key。
- DeepSeek 两条链路取舍：硅基流动支持更长上下文；阿里云版限流更宽松，且支持联网搜索与上下文缓存（见 [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md)）。

### 接入地址

```
OpenAI 兼容 base_url：https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
DashScope base_url： https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1
```

`{WorkspaceId}` 为业务空间 ID，各地域域名前缀不同（`us-east-1`、`ap-southeast-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`）。

> **注意**：[GLM-智谱](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/glm-zhipu.md) 等文档建议从 `https://dashscope.aliyuncs.com` 迁移到业务空间专属域名（旧域名仍可用），但 [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) 的 Claude Code 示例仍使用 `dashscope.aliyuncs.com/apps/anthropic`。两处示例域名不一致，接入时以对应功能文档的端点为准。

### 思考模式参数（易错点）

各厂商控制思考的字段并不统一：

| 模型 | 参数 | 说明 |
| --- | --- | --- |
| GLM-5.3、MiMo、Ling、Xing、Kimi-k2.6 | `enable_thinking` | 非 OpenAI 标准参数：Python SDK 走 `extra_body`，Node.js SDK 顶层传入 |
| GLM-5.3、Stepfun、Unisound | `reasoning_effort` | OpenAI 标准参数，直接传入；取值随模型不同（`low/medium/high`、`max/high/low`、`xhigh`） |
| unisound/unisound-u2 | `thinking` | `{"type":"enabled"}` / `{"type":"disabled"}`，非标准参数 |
| stepfun/step-3.7-flash、step-5、step-5-preview | 无 | 默认开启思考且**不支持关闭** |
| kimi-k3、k3.1-pro、k2.7-code 系列 | 无 | 仅思考模型 |
| Kimi、Ling 部分模型 | `preserve_thinking` | 多轮对话中传递思考过程 |

流式输出统一通过 `stream=True` + `stream_options={"include_usage": True}` 获取 Token 消耗；思考内容在 `delta.reasoning_content`，回复在 `delta.content`。Ling 与 Xing 的 `include_usage` **强制为 true**，传 `false` 会报错。

> **注意**：[Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) 中 `kimi/kimi-k2.6` 一处写「默认开启思考模式」，另一处写「非思考模式（`enable_thinking: false` 或不设置）」，二者矛盾。建议显式传参，不要依赖默认值。

> **注意**：[MiMo-小米](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/mimo.md) 声明 `xiaomi/mimo-v2.5-pro` 将于 2026-10-21 下线，推荐 `xiaomi/mimo-v2.6-pro-ultraspeed`；但正文与代码注释仍在描述 v2.5-pro 的默认行为，示例 `model` 已换为 v2.6。迁移时以模型列表页的参数说明为准。

## 实时音视频接入

两种传输通道，按端侧形态选择：

| 通道 | 端 | 特点 |
| --- | --- | --- |
| WebRTC | 浏览器（Chrome/Edge/Firefox/Safari） | 音频走 UDP，内置回声消除与降噪；服务端 ICE-lite，`new RTCPeerConnection({iceServers: []})` 即可 |
| AOQ Client SDK | Android / iOS / HarmonyOS | 媒体与事件分轨（Audio 轨传音频，Data 轨传控制/结果事件）；Opus 需额外导入插件，PCM 不需要 |

覆盖模型与场景：

- `qwen3.8-omni-flash-realtime`：实时音视频通话（WebRTC / AOQ）、按键语音对话。
- `qwen-audio-3.1-asr-flash-streaming`：语音输入法（Inference 协议 `run-task`/`finish-task`，音频经 `sendDataMsg` 以 JSON 发送，服务端解包为二进制）。
- `fun-asr-realtime`：实时字幕/会议转写（Inference 协议，Audio 轨上行 Opus）。
- `qwen3.8-livetranslate-flash-realtime`：实时语音翻译，纯语音无需 CAMERA 权限。
- `qwen-audio-3.1-tts-flash`：语音合成。
- `multimodal-dialog` 多模态交互套件：面向 AI/AR 眼镜、学习机、机器人，需先创建应用拿到 Workspace ID + App ID。

关键约束：

- **VAD 模式**：WebRTC 仅支持服务端 VAD（`server_vad` / `semantic_vad`），**不支持 Manual**。需要按键对讲、业务自行判停时，用 AOQ 并把 `session.turn_detection` 设为 `null`，客户端发 `input_audio_buffer.commit` + `response.create`（见 [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md)）。
- **鉴权**：API Key 只保存在业务 AppServer，客户端每次建连前获取新的临时凭证，禁止写入客户端或提交仓库。
- **浏览器 CORS**：Demo 中 SDP 交换需用 curl 完成，生产由 AppServer 代理。
- **TTS 长文本**：服务端空闲约 60 秒断连会终止 SDK 播放链路。需 AOQ SDK **≥ 1.4.2**，用 `onReceivedAudioFrame` 接收 PCM，外部模式启动播放器，由应用自管缓存与播放（见 [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)）。
- **语音输入法延迟优化**：入口可用时预取凭证 → 点击即采集并缓存 PCM → 建连后倍速补发追平 → 转实时；`sentence_end=false` 为中间结果，`true` 为最终结果。
- Android 需 `RECORD_AUDIO`（运行时申请）、`INTERNET`、`ACCESS_NETWORK_STATE`、`MODIFY_AUDIO_SETTINGS`，视频场景另加 `CAMERA`；`minSdk 21`，ABI 为 `armeabi-v7a` / `arm64-v8a`。

## RAG 与自定义模型

### LlamaIndex RAG

[基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md)：

```bash
pip install llama-index-core llama-index-llms-dashscope llama-index-indices-managed-dashscope
```

- Python 版本要求 **>=3.9 且 <=3.12**。
- 需先在控制台开通知识库服务；指定业务空间时设置 `DASHSCOPE_WORKSPACE_ID`（默认空间留空），该变量决定解析结果上传到哪个业务空间。
- `DashScopeParse(result_type=ResultType.DASHSCOPE_DOCMIND)` 在线解析 `.doc/.docx/.pdf`，**单文件 ≤100 MB、页数 ≤1000**。

### 自定义模型

[自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) 的主流程为：数据准备 → 模型调优（学习率、迭代次数等超参）→ 模型部署（独占实例，确认预估价格后自动部署）→ 模型评测。评测不达标可换基础模型、扩充样本或调超参后重跑。

> **注意**：百炼中**完成调优的模型必须先部署才能调用和评测**，不能跳过部署直接评测；部署独占实例会持续产生费用，需确认账号余额充足。

## 稳定性与成本优化

### 限流应对

[限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) 指出限流按**主账号维度、模型独立**计算，触发后通常 1 分钟内恢复，共三类规则：

- 分钟级配额：RPM / TPM
- 瞬时频率：RPS / TPS
- 增速限制：Traffic Burst（阈值动态调整，逐步爬坡可规避）

按改动成本从低到高选择方案：

1. **平台配置**：服务端排队等待（突发流量首选，只需加一个请求头）、PTU、Batch API。
2. **客户端流控**：基础重试 → 指数退避 → 令牌桶 → 自适应拥塞控制（服务端饱和导致超时也适用）。
3. **架构兜底**：模型降级 Fallback、消息队列削峰填谷。

`429` 常见错误码为 `Throttling.RateQuota`（DashScope）/ `limit_requests`（OpenAI 兼容），同一错误码可能由不同维度触发，需结合特征诊断选策略。

### 显式缓存

[显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md)：在请求中打 `cache_control` 标记，实现 100% 确定性命中，不受后端调度影响。

- 成本：首次写入额外开销为标准价格的 25%，命中可省 90%；只要命中 ≥1 次，总成本即低于不缓存。
- 适用：高频复用同一 Prompt、Agent 长上下文（压缩/recap/system reminder 导致上下文漂移时固定关键片段）。
- Claude Code v2.x 起默认在 system、env、最近 user message 三处携带标记，接入 Anthropic 兼容端点即可，无需额外配置。
- 提升跨会话命中率：`claude --exclude-dynamic-system-prompt-sections`（把目录、日期、git 状态等动态信息移出 system prompt）。
- 关闭：`DISABLE_PROMPT_CACHING=1`，也支持按模型粒度关闭（如 `DISABLE_PROMPT_CACHING_HAIKU`）。

端点按套餐区分：Token Plan 团队版 `token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic`、Coding Plan `coding.dashscope.aliyuncs.com/apps/anthropic`、按量计费 `dashscope.aliyuncs.com/apps/anthropic`。

## 历史模型与迁移

[历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) 下的图像/视频能力多为存量文档，**均仅适用于华北2（北京）地域**，且必须使用该地域 API Key。

| 模型 | 状态 | 替代方案 |
| --- | --- | --- |
| `wanx-virtualmodel` / `virtualmodel-v2`（虚拟模特） | 仅免费体验，额度用完不可调用且不支持付费 | 图像编辑-千问 / 图像编辑-万相2.1 |
| `shoemodel-v1`（鞋靴模特） | 同上 | — |
| `image-erase-completion`（擦除补全） | 同上 | 图像编辑-千问 / 万相2.1 |
| `wanx-x-painting`（局部重绘） | 同上 | 图像编辑-千问 / 万相2.1 |
| `wanx-poster-generation-v1`（创意海报） | 同上 | 文本生成图像 |
| `wanx-style-repaint-v1`（人像风格重绘） | 0.12 元/张，500 张免费额度，**仅 HTTP API** | — |
| 通用图像编辑-万相2.1 | 可用，支持扩图、去水印、风格迁移、指令编辑、局部重绘、修复 | — |

调用形态：图像类接口多为**异步**——HTTP 需带 `X-DashScope-Async: enable` 提交任务拿 `task_id`，再轮询查询；DashScope SDK 在底层封装异步逻辑，上层表现为同步调用。这类模型限流通常按「任务下发接口 QPS」+「同时处理中任务数」双维度约束（例如 2 QPS / 1 并发），与文本模型的 RPM/TPM 口径不同。

> **注意**：[图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) 等文档仍保留「效果业界领先」「高并发稳定服务」等描述，但同时标注模型仅供免费体验、额度耗尽即不可调用。这些能力已不适合新业务集成，请以替代方案为准。

## 通用注意事项

- 所有调用前需完成「获取 API Key → 配置到环境变量 `DASHSCOPE_API_KEY` → 安装 SDK」三步；API Key 与地域、业务空间必须匹配。
- 非 OpenAI 标准参数（`enable_thinking`、`thinking`、`incremental_output` 等）在 Python SDK 中通过 `extra_body` 传入，Node.js SDK 作为顶层参数传入。
- DashScope Java SDK 调用硅基流动 DeepSeek 需 **≥ 2.19.4**；万相2.1 图像编辑的 Python SDK 需 **≥ 2.0.1**。
- 部分教程的文件名与标题不一致（如 `kimi-api.md` 标题为「Kimi」、目录中显示为「Kimi-阿里云」），检索时以路径为准。
- 端到端解决方案（数字人、声音克隆、深度研究、NL2SQL、支付宝 MCP、私网访问等）集中在 [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md)，为外部技术方案页，不在本目录内展开。

## 来源文档

- [实践教程](../../raw/model-user-guide/use-cases.md) · [官网](https://help.aliyun.com/zh/model-studio/use-cases)
- [文生文Prompt指南](../../raw/model-user-guide/use-cases/prompt-engineering-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-engineering-guide)
- [文生图Prompt指南](../../raw/model-user-guide/use-cases/text-to-image-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-image-prompt)
- [HappyWan 视频生成Prompt指南](../../raw/model-user-guide/use-cases/happywan-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/happywan-video-generation-prompt-guide)
- [万相3.0视频生成Prompt指南](../../raw/model-user-guide/use-cases/wan3-video-generation-prompt-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide)
- [视频生成Prompt指南](../../raw/model-user-guide/use-cases/text-to-video-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/text-to-video-prompt)
- [基于LlamaIndex构建RAG应用](../../raw/model-user-guide/use-cases/build-rag-applications-based-on-llamaindex.md) · [官网](https://help.aliyun.com/zh/model-studio/build-rag-applications-based-on-llamaindex)
- [自定义模型调优、部署与评测](../../raw/model-user-guide/use-cases/model-training-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/model-training-best-practices)
- [限流应对最佳实践](../../raw/model-user-guide/use-cases/rate-limiting-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limiting-best-practices)
- [显式缓存最佳实践](../../raw/model-user-guide/use-cases/explicit-cache-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-guide)
- [三方模型调用教程](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-model-integration-tutorial)
- [DeepSeek-阿里云](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api)
- [DeepSeek-硅基流动](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/siliconflow-deepseek-api.md) · [官网](https://help.aliyun.com/zh/model-studio/siliconflow-deepseek-api)
- [Kimi](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api)
- [Kimi-月之暗面](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/kimi-api-by-moonshot-ai.md) · [官网](https://help.aliyun.com/zh/model-studio/kimi-api-by-moonshot-ai)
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
- [通过WebRTC使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-omni-realtime)
- [通过AOQ使用qwen3.8-omni-flash-realtime实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-aoq-omni-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-aoq-omni-realtime)
- [使用 AOQ 接入 qwen3.8-omni-flash-realtime 实现按键语音对话](../../raw/_short/use-aoq-to-access-qwen3-5-omni-plus-realtime-to--dee7ca70112bd23e.md) · [官网](https://help.aliyun.com/zh/model-studio/use-aoq-to-access-qwen3-5-omni-plus-realtime-to-realize-key-voice-dialogue)
- [使用 AOQ 接入 qwen-audio-3.1-asr-flash-streaming 实现语音输入法](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/voice-input-using-aoq-access-qwen-audio-asr.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-input-using-aoq-access-qwen-audio-asr)
- [使用 AOQ 接入 qwen3.8-livetranslate-flash-realtime 实现实时语音翻译](../../raw/_short/real-time-translation-using-aoq-access-qwen-live-9b4d3056b2eade2b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-translation-using-aoq-access-qwen-livetranslate)
- [通过WebRTC使用多模态交互套件实现实时通话](../../raw/model-user-guide/use-cases/realtime-audio-video-integration/best-practice-webrtc-multimodal-dialog.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practice-webrtc-multimodal-dialog)
- [使用 AOQ 接入 qwen-audio-3.1-tts-flash 实现语音合成](../../raw/_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-using-aoq-access-qwen-audio-3-0-tts-flash)
- [使用 AOQ 接入 fun-asr-realtime 实现实时语音识别](../../raw/_short/real-time-speech-recognition-using-aoq-access-fu-1f528aaba4a8fd1b.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-using-aoq-access-fun-asr-realtime)
- [技术解决方案](../../raw/model-user-guide/use-cases/technical-solutions.md) · [官网](https://help.aliyun.com/zh/model-studio/technical-solutions)
- [历史模型指南](../../raw/model-user-guide/use-cases/legacy-resources.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-resources)
- [图像生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-image-generation)
- [通用图像编辑-万相2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/wanx-image-edit.md) · [官网](https://help.aliyun.com/zh/model-studio/wanx-image-edit)
- [人像风格重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/style-repaint.md) · [官网](https://help.aliyun.com/zh/model-studio/style-repaint)
- [虚拟模特生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/virtual-model-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/virtual-model-generation)
- [鞋靴模特](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/shoes-and-boots-model.md) · [官网](https://help.aliyun.com/zh/model-studio/shoes-and-boots-model)
- [图像擦除补全](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-erasure-and-completion.md) · [官网](https://help.aliyun.com/zh/model-studio/image-erasure-and-completion)
- [图像局部重绘](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/vary-region.md) · [官网](https://help.aliyun.com/zh/model-studio/vary-region)
- [创意海报生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/creative-poster-generation-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/creative-poster-generation-overview)
- [人物实例分割](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/image-instance-segmentation.md) · [官网](https://help.aliyun.com/zh/model-studio/image-instance-segmentation)
- [视频生成](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/legacy-video-generation)
- [涂鸦作画](../../raw/model-user-guide/use-cases/legacy-resources/legacy-image-generation/sketch-to-image.md) · [官网](https://help.aliyun.com/zh/model-studio/sketch-to-image)
- [图生视频-基于首尾帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-first-and-last-frames-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-first-and-last-frames-guide)
- [万相-图生视频-基于首帧](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/image-to-video-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/image-to-video-guide)
- [借助大模型将文档转换为视频](../../raw/model-user-guide/use-cases/use-llm-to-convert-document-to-video.md) · [官网](https://help.aliyun.com/zh/model-studio/use-llm-to-convert-document-to-video)
- [DeepSeek](../../raw/model-user-guide/use-cases/third-party-model-integration-tutorial/deepseek-api-by-vanchin.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-api-by-vanchin)
- [使用 AOQ 接入 qwen-audio-3.1-realtime-plus 实现实时语音对话](../../raw/_short/real-time-voice-conversation-using-aoq-access-qw-7e2ab540f9ffd31d.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-voice-conversation-using-aoq-access-qwen-audio-3-0-realtime-plus)
- [视频编辑2.1](../../raw/model-user-guide/use-cases/legacy-resources/legacy-video-generation/wan-vace-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/wan-vace-guide)


