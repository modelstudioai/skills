# 语音合成与语音识别 API 对比

## 对比目的与背景

百炼平台的音频类 API 分为两大方向：**语音合成（TTS，Text-to-Speech）** 把文本转成音频，**语音识别（ASR，Automatic Speech Recognition）** 把音频转成文本。二者在业务上经常成对出现（语音客服、会议助手、有声内容生产），但在**接口路径、调用范式、参数体系、SDK 覆盖、地域可用性**上差异很大，甚至同一方向内部也存在多套互不兼容的接口。

本页基于《[audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)》与《[audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)》两份目录文档，横向对比两类 API 的关键维度，帮助开发者在立项阶段回答三个问题：

1. 我的场景该选 TTS、ASR，还是两者组合？
2. 同一方向内该选哪条接口主线（同步 / 流式 / 异步任务）？
3. 接入时有哪些必须提前规避的差异与坑点？

> 说明：本页聚焦**非实时**接口（录音文件转写、整段文本合成）。实时双向流式对话类接口不在本次对比范围内。

---

## 一、本质差异：数据流向与交付物

| 维度 | 语音合成（TTS） | 语音识别（ASR） |
| --- | --- | --- |
| 数据流向 | 文本 → 音频 | 音频 → 文本 |
| 核心输入 | `input.text`（纯文本 / SSML / LaTeX） | 音频公网 URL、Base64 Data URI 或音视频文件 URL |
| 核心输出 | 音频字节流（`ByteBuffer`）、音频分片，或含音频 URL 的 JSON | 转写文本 + **词级时间戳**，异步场景为 `transcription_url` 指向的 JSON |
| 结果时效 | 音频 URL 带 `expiresAt` 过期时间，需及时落盘 | 异步任务结果通过 `transcription_url` 下载，同样需及时持久化 |
| 质量调节手段 | 音色（`voice`）、采样率（`sample_rate`）、格式（`format`）、SSML 标记 | 对话上下文（`input_text` / `assistant.text`）、**定制热词**（`speech-biasing`）、说话人分离参数 |
| 独有的配套服务 | 无独立管理接口 | 有热词管理接口（创建 / 查询 / 更新 / 删除热词列表） |

一个关键的不对称点：**ASR 有"准确率增强"的配套控制面（热词列表），TTS 没有对应物**；反过来，**TTS 的输出是有二进制体积和过期时间的资源，ASR 的输出是结构化文本**。这直接决定了两者在存储、重试、幂等设计上的不同做法。

---

## 二、关键维度总览对比

| 对比维度 | 语音合成（TTS） | 语音识别（ASR） |
| --- | --- | --- |
| 接口主线数量 | 2 条：`audio/tts/SpeechSynthesizer` 与 `multimodal-generation/generation` | 3 条：`multimodal-generation/generation`（同步/SSE）、`audio/asr/transcription`（异步）、`audio/asr/customization`（热词管理） |
| 主 API 端点 | `POST /api/v1/services/audio/tts/SpeechSynthesizer`<br>`POST /api/v1/services/aigc/multimodal-generation/generation` | `POST /api/v1/services/aigc/multimodal-generation/generation`<br>`POST /api/v1/services/audio/asr/transcription`<br>`GET /api/v1/tasks/{task_id}`<br>`POST /api/v1/services/audio/asr/customization` |
| OpenAI 兼容入口 | 目录中未列出 | Qwen-ASR 部分模型支持 `/compatible-mode/v1/chat/completions` |
| 调用范式 | 一次性返回 JSON（含音频 URL）或 SSE 流式分片 | 同步一次性 / SSE 流式；或"提交—轮询—下载"异步任务 |
| 必需特殊请求头 | `X-DashScope-SSE: enable`（仅流式需要） | 同步流式：`X-DashScope-SSE: enable`；异步提交：**`X-DashScope-Async: enable`（遗漏则无法提交）**；临时 `oss://` URL：`X-DashScope-OssResourceResolve: enable` |
| 支持模型 | Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax | Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR、Fun-ASR-Flash、Qwen-ASR、Paraformer、定制热词 |
| 输入格式 | 文本字符串，支持 SSML / LaTeX 标记 | 音频 URL / Base64 Data URI（同步）；服务端可访问的音视频文件 URL（异步） |
| 输出格式 | 音频（格式与采样率可配）或音频下载 URL | 文本 + 时间戳 JSON；可选说话人分离结果 |
| 可用地域 | 北京、新加坡；法兰克福仅 Qwen-Audio-TTS 文档列出 | 北京、新加坡 |
| SDK 语言覆盖 | Java、Python 为主（Qwen-TTS Java 走多模态接口） | HTTP、Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS |
| 移动端支持 | 目录中未列出移动端 SDK | 明确覆盖 Android / iOS / HarmonyOS，使用 `wss://` 前缀同路径 |
| 典型场景 | 有声读物、播报、配音、IVR 语音播报、Agent 语音输出 | 录音转写、字幕生成、会议纪要、质检、语音指令输入 |
| 计费方式 | 目录文档未展开定价细节；通常按合成文本量 / 字符计量，需以控制台定价与账单口径为准 | 目录文档未展开定价细节；通常按音频时长计量，需以控制台定价与账单口径为准 |

> **计费口径提醒**：两份来源文档均为 API 参考目录，未给出单价与计量规则。上表"计费方式"一栏仅说明计量对象的差异方向，**实际单价、免费额度、是否按 flash/plus 分档、异步任务失败是否计费，请以百炼控制台的产品定价页与账单明细为准**，不要以本页推断作为成本估算依据。

---

## 三、模型与端点对照矩阵

### 3.1 语音合成侧

| 模型系列 | 模型 ID 示例 | HTTP 路径 | 参数体系 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 与 CosyVoice 共用一套 |
| CosyVoice | `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-plus`、`cosyvoice-v3-flash`、`cosyvoice-v2` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 与 Qwen-Audio-TTS 共用一套 |
| Qwen-TTS | `qwen3-tts-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | 独立参数结构 |
| MiniMax | `MiniMax/speech-2.8-hd`、`MiniMax/speech-02-hd`、`MiniMax/speech-2.8-turbo`、`MiniMax/speech-02-turbo` | `/api/v1/services/aigc/multimodal-generation/generation` | 独立参数结构 |

**选型含义**：Qwen-Audio-TTS 与 CosyVoice 的 SDK 接口**完全一致**，二者之间切换基本只需改 `model` 与 `voice`，是做 A/B 音色评测最省事的一组。Qwen-TTS 与 MiniMax 虽同走多模态端点，但**参数结构各不相同**，跨这两者迁移需要改写请求体。

### 3.2 语音识别侧

| 模型系列 | 典型模型 ID | 调用范式 | 接口路径 |
| --- | --- | --- | --- |
| Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` | 同步 / SSE | `multimodal-generation/generation` |
| Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步 / SSE | `multimodal-generation/generation` |
| Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务 | `audio/asr/transcription` |
| Fun-ASR | `fun-asr` | 异步任务 | `audio/asr/transcription` |
| Paraformer | `paraformer-v2` | 异步任务 | `audio/asr/transcription` |
| Qwen-ASR | 千问3-ASR-Flash / 千问3-ASR-Flash-Filetrans | OpenAI 兼容 + DashScope 同步；Filetrans 仅异步 | `/compatible-mode/v1/chat/completions` 或 DashScope 路径 |
| 定制热词 | `speech-biasing` | 同步管理接口 | `audio/asr/customization` |

**选型含义**：ASR 的第一决策点不是"选哪个模型"，而是**"选同步还是异步"**——名字里带 `filetrans` / 不带 `flash` 的模型基本锁定了异步范式，选错范式会导致模型不可用。

---

## 四、调用范式与工程复杂度对比

| 工程关注点 | TTS（非流式） | TTS（SSE 流式） | ASR（同步/SSE） | ASR（异步任务） |
| --- | --- | --- | --- | --- |
| 交互步骤 | 1 次请求 | 1 次请求 + 分片消费 | 1 次请求 | 提交 → 轮询 `GET /api/v1/tasks/{task_id}` → 下载 `transcription_url` |
| 是否需要任务状态机 | 否 | 否 | 否 | **是**（需持久化 `task_id`、处理排队/失败/超时） |
| 首包延迟敏感度 | 需等整段合成 | 低，可边收边播 | 需等整段识别 | 不敏感，吞吐优先 |
| 输入体积限制压力 | 文本长度 | 文本长度 | 音频 URL / Base64 体积 | 长音视频文件，压力最小 |
| 结果落地 | 音频字节或 URL（有 `expiresAt`） | 音频分片拼接 | 文本 JSON | 下载 JSON 后入库 |
| 典型踩坑 | URL 过期后才下载 | 未判断分片是否含音频 | Base64 过大 | 漏传 `X-DashScope-Async`、漏传 `parameters` |

Java 侧 TTS 的三种返回形态值得单独记住：

- `callAndReturnAudio(param)` → `ByteBuffer`，**直接拿完整音频字节**，最适合"合成即落盘/即播放"。
- `call(param)` → `HttpSpeechSynthesisResult`，通过 `getAudioInfo().getUrl()` / `getExpiresAt()` 拿下载地址与过期时间，适合交给下游异步搬运。
- `streamCall(param, callback)` → 异步流式，回调 `onEvent` / `onComplete` / `onError`，需用 `result.hasAudioData()` 判断分片是否含音频（**不要假设每个分片都有音频**）。

Python 侧 TTS 统一为 `client.audio.tts.http` 的 `synthesize(...)`（非流式，返回 URL）与 `stream(...)`（SSE 逐片）。ASR 异步侧则必须自建轮询逻辑，这是两类 API 在接入成本上最大的差距。

---

## 五、参数体系差异

| 参数 / 请求头 | TTS | ASR |
| --- | --- | --- |
| `model` | 必填 | 必填 |
| 主输入 | `input.text`（必填，支持纯文本 / SSML / LaTeX） | 音频 URL / Base64 Data URI / 文件 URL |
| 音色 / 发音 | `voice`（必填）、`format`、`sample_rate` | 不适用 |
| 语种控制 | `language_type`（Qwen-Audio-TTS 具名参数；Qwen-TTS 通过 `parameter("language_type", ...)`） | 依模型而定 |
| 准确率增强 | 不适用 | `input_text` / `assistant.text` 附加对话上下文；热词列表 ID |
| 说话人分离 | 不适用 | `diarization_enabled`、`speaker_count`（部分模型） |
| 扩展参数入口 | Java：`parameter(key, value)` / `parameters(Map)`；Python：`extra_input` 字典 | 异步请求体的 `parameters` 对象 |
| `X-DashScope-SSE` | `enable` 开流式，省略则一次性返回 | 同步转写同上 |
| `X-DashScope-Async` | 不适用 | 异步提交固定 `enable`，**遗漏无法提交** |
| `X-DashScope-OssResourceResolve` | 不适用 | 使用文件上传接口生成的临时 `oss://` URL 时设 `enable`（不推荐） |

> **`parameters` 陷阱（ASR 独有）**：使用**新加坡新版域名**提交异步任务时，请求体**必须包含 `parameters` 对象，即使为空也要传 `{}`**，否则任务能提交成功但识别会失败。这类"提交成功、执行失败"的静默错误在 TTS 侧没有对应形态，务必在异步客户端里做成默认行为。

---

## 六、地域、域名与 SDK 覆盖对比

| 项目 | TTS | ASR |
| --- | --- | --- |
| 推荐域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（北京）<br>`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（新加坡）<br>`{WorkspaceId}.eu-central-1.maas.aliyuncs.com`（法兰克福，仅 Qwen-Audio-TTS 列出） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（北京）<br>`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（新加坡） |
| 鉴权 | `Authorization: Bearer <API Key>`，API Key 与地域一一对应，建议存 `DASHSCOPE_API_KEY` | 同上，Key 需与请求地域匹配 |
| SDK 与 HTTP 地域一致性 | **不一致**：HTTP 文档列出多地域，但 Java/Python SDK 文档均声明"仅在华北2（北京）可用" | 移动端使用 `wss://` 前缀的相同路径 |
| 旧域名残留 | Qwen-TTS / MiniMax 的 curl、Java 示例仍用 `dashscope.aliyuncs.com` | 定制热词、Paraformer SDK 建议迁移；Android/iOS 示例仍写 `wss://dashscope.aliyuncs.com/...`；HarmonyOS 已固定专属域名；**Node.js SDK `baseUrl` 默认值仍是 `dashscope.aliyuncs.com`，需显式覆盖** |
| 语言覆盖 | Java（SDK ≥ 2.22.15）、Python（SDK ≥ 2.0.1）；Qwen-TTS Java 走 `MultiModalConversation` + `MultiModalConversationParam` | HTTP、Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS（Paraformer 另有最佳实践） |

**结论性差异**：

- **ASR 的端侧覆盖显著优于 TTS**。若项目是 Android / iOS / HarmonyOS App 需要录音输入，ASR 有官方移动端 SDK 路径；TTS 在目录中未列出移动端 SDK，端侧播放通常需要自建 HTTP 调用 + 本地播放器。
- **TTS 的跨地域一致性风险更高**。HTTP 文档写多地域、SDK 文档写仅北京，跨地域部署时**以 HTTP API 为准，SDK 场景优先按北京地域验证**。
- 两类 API 都存在新旧域名并存问题，**新项目一律直接使用业务空间专属域名**，并把 `baseUrl` / 域名做成显式配置项而非依赖默认值。

---

## 七、适用场景建议

### 7.1 优先选语音合成（TTS）

| 场景 | 推荐主线 | 理由 |
| --- | --- | --- |
| 有声读物、批量配音、离线内容生产 | Qwen-Audio-TTS / CosyVoice 非流式 `call` | 拿 URL 后交给下载队列批量落盘，吞吐优先；注意 `expiresAt` |
| 智能客服 / Agent 的语音回复 | CosyVoice flash 档或 Qwen-Audio-TTS flash + SSE `streamCall` | 首包延迟决定体感，边收边播；flash 档更适合低延迟 |
| 需要多音色横向评测 | Qwen-Audio-TTS ↔ CosyVoice | 共用同一套接口与参数，切换只改 `model` / `voice`，评测代码零改造 |
| 含公式、需精细韵律控制的文本 | 支持 SSML / LaTeX 的 `input.text` | 用标记控制停顿、读法，避免公式被逐字符念出 |
| 需要特定第三方音色风格 | MiniMax（hd / turbo）或 Qwen-TTS | hd 偏音质、turbo 偏速度；但需接受独立参数结构与迁移成本 |
| 已有 Java 服务、只想拿字节直接播放 | `callAndReturnAudio` → `ByteBuffer` | 免去 URL 下载与过期管理 |

### 7.2 优先选语音识别（ASR）

| 场景 | 推荐主线 | 理由 |
| --- | --- | --- |
| 长录音 / 会议视频批量转写 | Filetrans / Fun-ASR / Paraformer 异步任务 | 不受单请求体积与超时约束，吞吐优先 |
| 字幕生成、需要时间轴对齐 | Qwen-Audio-ASR / Fun-ASR-Flash 同步 | 返回**词级时间戳**，可直接生成 SRT/VTT |
| 多人会议纪要、客服质检 | 支持 `diarization_enabled` / `speaker_count` 的异步模型 | 需要区分说话人角色 |
| 专业领域术语多（医疗、法律、产品名） | 任意 ASR + **定制热词** `speech-biasing` | 先建热词列表，识别请求引用列表 ID；同步模型还可附加对话上下文 |
| 短语音指令、App 内录音输入 | Qwen-Audio-ASR / Fun-ASR-Flash 同步 + 移动端 SDK | 端侧 SDK 齐备，`wss://` 路径直连 |
| 已用 OpenAI SDK 的存量系统 | Qwen-ASR（兼容模式） | 走 `/compatible-mode/v1/chat/completions`，改造量最小；注意 Filetrans 仅异步 |

### 7.3 需要两者组合的链路

| 场景 | 组合方式 |
| --- | --- |
| 语音客服 / 语音 Agent | ASR 同步（短语音、低延迟）→ 文本大模型 → TTS SSE 流式播放 |
| 会议纪要 + 音频摘要播报 | ASR 异步（长录音）→ 摘要 → TTS 非流式批量合成 |
| 视频自动配音 / 多语种内容 | ASR 取词级时间戳 → 翻译 → TTS 合成 → 按时间戳对齐回填 |
| 无障碍读屏 + 语音操作 | TTS 流式输出 + ASR 同步输入，双向都要求低首包延迟 |

**组合链路的关键约束**：ASR 与 TTS 的可用地域交集是**北京 + 新加坡**（法兰克福仅 Qwen-Audio-TTS 列出）。做双向链路时应把两端部署在同一地域并使用同地域 API Key，避免跨地域往返放大端到端延迟。

---

## 八、开发者技术选型参考

### 8.1 决策路径

1. **数据流向**：文本进音频出 → TTS；音频进文本出 → ASR；两者都要 → 组合链路，按下面两条分别决策。
2. **TTS 分支**
   - 是否需要边合成边播？是 → SSE（`X-DashScope-SSE: enable` / `streamCall` / `stream`）；否 → 非流式。
   - 是否要拿字节而非 URL？是 → Java `callAndReturnAudio`；否 → `call` + URL 下载（务必处理 `expiresAt`）。
   - 是否要多音色可替换？是 → 优先 Qwen-Audio-TTS / CosyVoice 这一组（接口一致）；否 → 可按音质/风格需求选 MiniMax / Qwen-TTS。
3. **ASR 分支**
   - 音频是长文件还是短片段？长 → 异步 `audio/asr/transcription`；短 → 同步 `multimodal-generation/generation`。
   - 是否需要说话人分离？是 → 选支持 `diarization_enabled` 的异步模型。
   - 是否有大量专有词？是 → 先接热词管理接口，再在识别请求引用列表 ID。
   - 是否复用 OpenAI SDK？是 → Qwen-ASR 兼容模式（注意 Filetrans 仅异步）。
4. **部署校验**：确认地域（TTS SDK 按北京验证）、确认专属域名、确认 API Key 与地域匹配、确认 SDK 版本（TTS Java ≥ 2.22.15、Python ≥ 2.0.1）。

### 8.2 接入检查清单

**TTS**

- [ ] 域名使用 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 等专属域名，不沿用示例里的 `dashscope.aliyuncs.com`
- [ ] `model`、`input.text`、`voice` 三个必填项齐备
- [ ] 流式场景已加 `X-DashScope-SSE: enable`，并用 `hasAudioData()` 过滤空分片
- [ ] 非流式 URL 结果有下载重试与过期兜底（`getExpiresAt()`）
- [ ] 无专用 Builder 方法的参数走 `parameter(key, value)` / `parameters(Map)` / `extra_input`，不要拼错层级
- [ ] 跨地域部署以 HTTP API 为准，SDK 先在北京验证

**ASR**

- [ ] 异步提交必带 `X-DashScope-Async: enable`
- [ ] 新加坡新版域名下，请求体必带 `parameters`（空也要 `{}`）
- [ ] 有 `task_id` 持久化 + 轮询退避 + 超时/失败告警
- [ ] `transcription_url` 结果及时下载入库，不依赖长期可访问
- [ ] 尽量避免临时 `oss://` URL；必须用时才开 `X-DashScope-OssResourceResolve`
- [ ] Node.js 显式覆盖 `baseUrl`；移动端确认使用专属域名而非示例中的旧 `wss://` 域名
- [ ] 专有词场景已创建热词列表并在请求中引用

### 8.3 成本与容量规划提示

- **计量对象不同**：TTS 的成本随**输出文本量**增长，ASR 的成本随**输入音频时长**增长。组合链路中，"长录音 → 长纪要 → 全文播报"会同时放大两端成本，建议对播报内容做摘要裁剪而非全文合成。
- **档位选择**：TTS 侧 flash / turbo 偏速度与成本，plus / hd 偏质量；ASR 侧 flash 偏低延迟同步、filetrans 偏批量吞吐。先用 flash 档跑通链路，再对质量敏感环节升档，是较稳的成本路径。
- **准确单价与免费额度请以控制台定价页与账单为准**，本页不提供价格数字。

---

## 九、小结

| 一句话结论 | 说明 |
| --- | --- |
| TTS 选"接口主线"，ASR 选"调用范式" | TTS 的两条主线参数体系不同但都是单次请求；ASR 的同步与异步是两套完全不同的工程形态 |
| TTS 工程更轻，ASR 工程更重 | ASR 异步需要任务状态机、轮询与结果下载，接入成本明显高于 TTS |
| ASR 端侧覆盖更广，TTS 地域一致性风险更高 | ASR 有 Android/iOS/HarmonyOS/Node.js；TTS 需注意 SDK 仅北京与 HTTP 多地域的口径差异 |
| 两者共用的规范 | 业务空间专属域名 + 同地域 API Key + `Authorization: Bearer` + `Content-Type: application/json` |
| 组合部署首选同地域 | 北京 / 新加坡是两类 API 的地域交集，双向链路避免跨地域往返 |

进一步阅读：语音合成侧参见《[audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)》及其下 Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax 的 HTTP / SDK 文档；语音识别侧参见《[audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)》及其下 Qwen-Audio-ASR、Fun-ASR、Paraformer、Qwen-ASR 与定制热词文档。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


