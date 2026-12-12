# 语音合成与语音识别 API 对比

本页面向在百炼平台上做语音能力选型的开发者，横向对比**语音合成（TTS）**与**语音识别（ASR）**两类 API 的接入形态、参数结构、模型覆盖与适用场景。

两类 API 虽然同属音频目录、共用 DashScope 协议与业务空间专属域名，但**数据流向相反**（文本 → 音频 vs. 音频 → 文本），因而在输入结构、输出形态、调用模式（同步 / 流式 / 异步）与 SDK 覆盖上差异明显。实际项目中最常见的误区，是把 TTS 的 `input.text` 参数结构套用到 ASR 的 `input.messages` 上，或把 ASR 的异步提交头 `X-DashScope-Async` 误加到 TTS 请求中。本文旨在帮助开发者在动手前厘清这些边界。

---

## 一、核心维度对比总览

| 对比维度 | 语音合成（TTS） | 语音识别（ASR） |
| --- | --- | --- |
| 数据流向 | 文本 → 音频 | 音频 → 文本 |
| 本页覆盖范围 | 非实时语音合成（一次性返回 / SSE 流式） | 非实时（录音文件）识别，含同步、流式与异步文件转写 |
| 输入主体 | `input.text`（Qwen-Audio-TTS / CosyVoice）或多模态生成接口的文本参数（Qwen-TTS / MiniMax） | `input.messages`（同步类）或 `input.file_urls`（异步类） |
| 输入形态 | 纯文本字符串 + 音色 `voice` | 公网 URL、Base64 Data URI、本地文件路径（SDK 转 Data URI）、`oss://` 临时 URL |
| 输出形态 | 音频 URL（含 `expires_at`）、音频字节流（`ByteBuffer`）或 SSE 音频分片 | 识别文本结果；异步任务返回任务 ID，需轮询获取结果 |
| 输出可控参数 | `format`（如 mp3）、`sample_rate`（如 24000）、`voice` | `format` / `sample_rate`（描述**输入**音频）、`diarization_enabled`、`speaker_count` 等 |
| 调用模式 | 同步一次性返回 + SSE 流式（无异步任务模式） | 同步 / SSE 流式（Flash 类）+ 异步提交-轮询（Filetrans 类） |
| 主要接口路径 | `/api/v1/services/audio/tts/SpeechSynthesizer`；`/api/v1/services/aigc/multimodal-generation/generation` | `/api/v1/services/aigc/multimodal-generation/generation`；`/api/v1/services/audio/asr/transcription`；`/compatible-mode/v1/chat/completions` |
| 协议兼容 | DashScope 协议 | DashScope 协议；Qwen-ASR Flash 额外支持 OpenAI 兼容协议 |
| 关键请求头 | `Authorization`、`Content-Type`、`X-DashScope-SSE`（可选） | 上述之外，异步接口**必填** `X-DashScope-Async: enable`；使用 `oss://` 需 `X-DashScope-OssResourceResolve: enable` |
| 地域支持 | Qwen-Audio-TTS：北京 / 新加坡 / 法兰克福；CosyVoice：文档仅列北京 | 北京 / 新加坡（业务空间专属域名） |
| 辅助管理接口 | 无（音色通过 `voice` 指定） | 定制热词 `speech-biasing`，`/api/v1/services/audio/asr/customization`（列表 CRUD） |
| 计费方式 | 源目录文档未展开计费细则，需以控制台模型定价页为准；选型时注意 flash / plus / hd / turbo 等档位对应不同成本与质量 | 同左；此外异步文件转写按音频时长维度计量、同步 Flash 按请求 / 音频量计量，具体口径以定价文档为准 |
| 典型场景 | 语音播报、有声内容生产、智能客服外呼话术、数字人配音 | 会议 / 通话录音转写、字幕生成、语音搜索、质检与内容审核 |

> 计费一栏为选型提示而非定价承诺：两条产品线的具体单价、免费额度与计量单位请以百炼控制台对应模型的定价说明为准。

---

## 二、模型与端点对照

### 2.1 语音合成模型族

| 模型族 | 典型模型 ID | 接口路径 | 参数结构 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash` 等 | `/api/v1/services/audio/tts/SpeechSynthesizer` | `input.text` + `voice` + 音频参数 |
| CosyVoice | `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-plus`、`cosyvoice-v3-flash`、`cosyvoice-v2` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 与 Qwen-Audio-TTS 共用同一套结构 |
| Qwen-TTS | `qwen3-tts-flash` 等 | `/api/v1/services/aigc/multimodal-generation/generation` | 多模态生成结构，与上两者**完全不同** |
| MiniMax | `MiniMax/speech-2.8-hd`、`speech-02-hd`、`speech-2.8-turbo`、`speech-02-turbo` | `/api/v1/services/aigc/multimodal-generation/generation` | 多模态生成结构 |

**要点**：TTS 内部存在两套互不兼容的参数体系。跨模型族迁移（如 CosyVoice → MiniMax）不是改一个 `model` 字段就能完成的，需要重写请求体。

### 2.2 语音识别模型族

| 模型系列 | 示例模型 ID | 调用模式 | 端点路径 |
| --- | --- | --- | --- |
| Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` | 同步，可选 SSE | `/api/v1/services/aigc/multimodal-generation/generation` |
| Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| Fun-ASR | `fun-asr` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步，可选 SSE | `/api/v1/services/aigc/multimodal-generation/generation` |
| Qwen-ASR | 千问3-ASR-Flash / 千问3-ASR-Flash-Filetrans | Flash：OpenAI 兼容 + DashScope 同步；Filetrans：仅 DashScope 异步 | `/compatible-mode/v1/chat/completions` 或 DashScope 端点 |
| Paraformer | `paraformer-v2` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| 定制热词 | `speech-biasing` | 同步（CRUD） | `/api/v1/services/audio/asr/customization` |

**要点**：ASR 的模型选择与调用模式强绑定——带 `filetrans` 后缀的模型只能走异步接口，Flash 类只能走同步接口，二者不可互换。

---

## 三、输入 / 输出结构差异

| 项目 | TTS | ASR |
| --- | --- | --- |
| 必填业务字段 | `model`、文本内容、`voice` | `model`、音频来源（`input.messages` 中的 `input_audio` 或 `input.file_urls`） |
| 上下文能力 | 无对话上下文概念 | 支持 `input.messages` 追加 `input_text` / `text` 上下文，或异步的 `input.context`，用于提升专有词汇准确率 |
| 消息顺序约束 | 不适用 | **含音频的 `user` 消息必须放在最后** |
| 批量能力 | 单次请求一段文本 | 异步 `input.file_urls` 为数组结构，但**每次请求仅提交一个 HTTP/HTTPS URL** |
| 采样率语义 | `sample_rate` 指**输出**音频采样率 | `format` / `sample_rate` 指**输入**音频；裸 PCM 必须显式提供实际采样率 |
| 结果时效 | 音频 URL 带 `expires_at`，需及时下载或转存 | 异步任务结果需轮询获取；建议源文件放在 OSS 等稳定存储 |

---

## 四、SDK 与语言覆盖对比

| 语言 / 平台 | TTS 覆盖情况 | ASR 覆盖情况 |
| --- | --- | --- |
| HTTP | 全部模型族 | 全部模型系列 |
| Python | DashScope SDK ≥ 2.0.1，`client.audio.tts.http`；`synthesize()` / `stream()` | 异步类（Filetrans / Fun-ASR / Paraformer）与定制热词支持；同步 Flash 类文档未列 Python |
| Java | DashScope SDK ≥ 2.22.15，`HttpSpeechSynthesizer` + `HttpSpeechSynthesisParam`；`callAndReturnAudio` / `call` / `streamCall` | 异步类与定制热词支持；同步 Flash 类文档未列 Java |
| Node.js | 目录未列出 | Qwen-Audio-ASR-Filetrans 支持 |
| C# / Ruby | 目录未列出 | 同步与异步类均支持 |
| Android / iOS / HarmonyOS | 目录未列出 | 同步与异步类均支持 |

**选型含义**：

- 若项目是 **Java / Python 后端**且需要 TTS，SDK 路径成熟，可直接用 `streamCall` 或 `stream()` 做流式播报。
- 若项目是 **移动端 / 端侧（Android、iOS、HarmonyOS）或 C# / Ruby 技术栈**，ASR 的官方 SDK 覆盖明显更广；TTS 侧则需以 HTTP 直连方式自行封装。
- 需要 **OpenAI 兼容协议**复用现有 LLM 客户端代码时，只有 ASR 的 Qwen-ASR Flash 提供该入口，TTS 无对应兼容层。

---

## 五、鉴权、域名与常见坑

两类 API 在这部分高度一致，可复用同一套基础设施代码：

- 统一使用业务空间专属域名 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，`{WorkspaceId}` 为业务空间 ID。
- `Authorization: Bearer <API Key>`，**API Key 必须与请求地域匹配**，建议置于环境变量 `DASHSCOPE_API_KEY`。
- `Content-Type: application/json` 固定。
- 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但部分 ASR 移动端 SDK 的 `url` 示例、Node.js SDK 的 `baseUrl` 默认值仍写旧域名，新项目应统一迁移。

差异化注意事项：

| 坑点 | 所属侧 | 说明 |
| --- | --- | --- |
| 漏加 `X-DashScope-Async: enable` | ASR | 异步提交任务接口必填，遗漏将无法提交 |
| 误用 `oss://` URL 未开启解析头 | ASR | 需 `X-DashScope-OssResourceResolve: enable` |
| 跨模型族复用请求体 | TTS | `SpeechSynthesizer` 与 `multimodal-generation` 参数结构不通用 |
| 地域不匹配 | 双方 | CosyVoice 文档仅列北京；出海业务需确认目标模型在目标地域可用 |
| 音频消息位置错误 | ASR | 含音频的 `user` 消息必须置于 `messages` 末尾 |
| 裸 PCM 未指定采样率 | ASR | 必须显式提供真实采样率，否则识别异常 |
| 音频 URL 过期 | TTS | 返回 URL 带 `expires_at`，需及时落盘 |

---

## 六、适用场景建议

### 6.1 语音合成（TTS）

| 场景 | 推荐方向 | 理由 |
| --- | --- | --- |
| 实时语音播报、对话式助手边生成边播 | Qwen-Audio-TTS / CosyVoice 的 flash 档 + `X-DashScope-SSE: enable` | SSE 分片可显著降低首包延迟，Java `streamCall` / Python `stream()` 直接对接播放器 |
| 有声书、课程音频等离线批量生产 | CosyVoice plus 档或 MiniMax hd 档，非流式一次性返回 | 质量优先，直接取 `ByteBuffer` 或音频 URL 落盘，无需流式复杂度 |
| 多语种 / 出海业务 | Qwen-Audio-TTS（北京 / 新加坡 / 法兰克福三地域） | 地域覆盖最广，可就近部署降低时延与合规风险 |
| 高并发、成本敏感的通知类播报 | flash / turbo 档位 | 以吞吐与成本为先，音质要求相对宽松 |
| 需要特定音色风格的营销 / 数字人内容 | MiniMax hd 系列或 CosyVoice plus 系列 | 通过 `voice` 选择音色，建议先做小样本试听评测 |

### 6.2 语音识别（ASR）

| 场景 | 推荐方向 | 理由 |
| --- | --- | --- |
| 长录音、会议 / 通话批量转写 | Qwen-Audio-ASR-Filetrans / Fun-ASR / Paraformer 异步接口 | 提交-轮询模式不受单请求时长限制，适合大批量离线处理 |
| 需要区分发言人（会议纪要、客服质检） | 异步 Filetrans 类 + `diarization_enabled`、`speaker_count` | 说话人分离参数在异步 `parameters` 中提供 |
| 短音频即时识别、语音输入 / 语音搜索 | Qwen-Audio-ASR-Flash / Fun-ASR-Flash 同步接口 | 一次请求即返回，链路最短；可选 SSE 做增量展示 |
| 已有 OpenAI SDK 代码栈 | Qwen-ASR Flash（`/compatible-mode/v1/chat/completions`） | 复用现有客户端与鉴权封装，改造成本最低 |
| 行业术语、产品名、人名识别准确率低 | 任一 ASR 模型 + `speech-biasing` 定制热词 / `input.context` | 热词表与对话上下文双通道纠偏 |
| 移动端 / 端侧录音识别 | Qwen-Audio-ASR 或 Fun-ASR-Flash 的 Android / iOS / HarmonyOS SDK | 官方端侧 SDK 覆盖完整，支持本地文件路径输入 |

### 6.3 组合场景（TTS + ASR 同时使用）

语音客服、语音 Agent、口语陪练等闭环场景通常两侧都要接：

- **共用**：域名构造、API Key 管理、地域路由、错误重试与限流封装可抽象为同一层。
- **分离**：请求体构造、响应解析、超时策略必须分开实现——ASR 异步任务需要独立的轮询 / 回调调度器，TTS 流式需要独立的音频分片缓冲与播放队列。
- **时延预算**：闭环总时延 ≈ ASR 识别 + LLM 推理 + TTS 首包。优先在 ASR 侧选 Flash 同步、TTS 侧选 flash + SSE，把两端都压到首包最优。

---

## 七、开发者选型决策清单

按顺序回答以下问题，即可快速定位接口族：

1. **数据方向是什么？** 文本转音频 → TTS；音频转文本 → ASR。
2. **音频有多长？** ASR 侧：长录音走异步 `audio/asr/transcription`；短音频走同步 `multimodal-generation`。TTS 侧无异步模式，超长文本需自行分段合成再拼接。
3. **是否要求首包低延迟？** 是 → 双方均开启 `X-DashScope-SSE: enable`，TTS 选 flash 档，ASR 选 Flash 类模型。
4. **部署在哪个地域？** 出海优先确认模型地域可用性；CosyVoice 目前文档仅列北京，跨地域需求可评估 Qwen-Audio-TTS。
5. **用什么语言 / 平台？** 移动端、C#、Ruby → ASR SDK 直连；Java / Python 后端 → 两侧 SDK 均可用；Node.js → ASR 异步有 SDK，TTS 走 HTTP。
6. **是否需要兼容现有 OpenAI 代码？** 仅 ASR 的 Qwen-ASR Flash 提供兼容入口。
7. **是否有专有词汇 / 音色定制需求？** ASR 用 `speech-biasing` 热词表与 `context`；TTS 用 `voice` 与音质档位。
8. **成本档位如何取舍？** 先以 flash / turbo 跑通链路与压测，再对质量敏感环节升级到 plus / hd，避免一开始全量使用高价档位。

---

## 八、延伸阅读

- 语音合成 API 参考（audio/api/audio-api-directory-speech-synthesis-api-reference.md）：模型目录、HTTP 端点、Python / Java SDK 用法与流式回调细节。
- 语音识别 API 参考（audio/api/audio-api-directory-speech-recognition-api-reference.md）：同步 / 异步模型对照、请求头约定、`input.messages` 与 `input.file_urls` 参数详解、定制热词管理。

> 本文仅汇总目录级差异，具体字段取值范围、错误码与限流配额请以上述两篇参考页及其子文档为准。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


