# 语音合成与语音识别 API 对比

## 对比目的与背景

百炼平台的音频能力主要分为两条产品线：**语音合成（TTS，Text-to-Speech）** 与 **语音识别（ASR，Automatic Speech Recognition）**。二者在业务上经常成对出现（例如智能客服、语音助手、有声内容生产），但在接口形态上差异很大：

- TTS 是「**文本进、音频出**」，核心诉求是音色、音质与首包延迟；
- ASR 是「**音频进、文本出**」，核心诉求是识别准确率、音频规格兼容性与长音频处理能力。

两条产品线各自又包含多个模型系列（TTS 有 Qwen-Audio-TTS / CosyVoice / Qwen-TTS / MiniMax；ASR 有 Qwen-Audio-ASR / Filetrans / Fun-ASR / Fun-ASR-Flash / Qwen-ASR / Paraformer），端点、参数结构、SDK 覆盖并不统一，容易在选型和排错时踩坑。

本页从**开发者技术选型**视角，把两类 API 的关键维度放在同一张表里对比，并给出场景建议与常见坑位清单。两类接口在本页范围内均指**非实时（录音文件 / 一次性文本）** 接口，实时双向流式场景请另行查阅实时语音文档。

---

## 一、数据流向与定位差异

```
语音合成 TTS：  文本 (input.text) ──► 模型 ──► 音频（URL / 字节流 / SSE 分片）
语音识别 ASR：  音频 (URL / messages) ──► 模型 ──► 文本（可选时间戳、分句等）
```

| 维度 | 语音合成（TTS） | 语音识别（ASR） |
| --- | --- | --- |
| 能力定位 | 文本转语音，产出可播放音频 | 音频转写，产出结构化文本 |
| 处理对象 | 短文本 / 长文本、SSML | 录音文件、音频 URL |
| 主要质量指标 | 音色自然度、韵律、首包延迟 | 字准率、专有名词命中率、断句 |
| 主要成本变量 | 文本长度 / 合成音频量 | 音频时长 / 文件规模 |
| 典型延迟诉求 | 越低越好（交互式播报） | 可容忍（离线转写可分钟级） |

---

## 二、关键维度总览对比

| 对比维度 | 语音合成（TTS） | 语音识别（ASR） |
| --- | --- | --- |
| **输入格式** | JSON 文本：`input.text`（纯文本；SSML 需配套开关参数）；Qwen-TTS / MiniMax 走多模态生成结构，参数命名不同 | 同步：`input.messages`（可携带对话上下文提升专有词识别率）；异步：提交音频文件 URL 任务 |
| **输出格式** | 非流式：音频下载 URL（含 `expires_at` 过期时间）或直接返回音频字节；流式：SSE 音频分片。音频容器与采样率由 `format` / `sample_rate` 控制 | 非流式：一次性返回最终识别文本；流式：SSE 增量文本；异步：任务结果文件（下载后解析） |
| **支持模型** | Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax 四大系列 | Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR、Fun-ASR-Flash、Qwen-ASR、Paraformer，另有定制热词管理接口 |
| **API 端点** | ① `/api/v1/services/audio/tts/SpeechSynthesizer`（Qwen-Audio-TTS、CosyVoice）<br>② `/api/v1/services/aigc/multimodal-generation/generation`（Qwen-TTS、MiniMax） | ① `/api/v1/services/aigc/multimodal-generation/generation`（Qwen-Audio-ASR、Fun-ASR-Flash）<br>② `/api/v1/services/audio/asr/transcription`（Filetrans、Fun-ASR、Paraformer）<br>③ `/compatible-mode/v1/chat/completions`（Qwen-ASR Flash，OpenAI 兼容）<br>④ `/api/v1/services/audio/asr/customization`（热词 CRUD） |
| **调用模式** | 一次性返回 / SSE 流式（`X-DashScope-SSE: enable`），**无异步任务模式** | 同步 / SSE 流式 **与** 异步「提交—轮询—下载」两类并存；异步查询 `GET /api/v1/tasks/{task_id}` |
| **流式开关** | 请求头 `X-DashScope-SSE: enable` | 同步系列同样使用 `X-DashScope-SSE: enable`；异步系列不适用 |
| **鉴权** | `Authorization: Bearer <API Key>`，Key 需与地域匹配 | 同左，Key 需与地域匹配 |
| **地域覆盖** | 北京 `cn-beijing`；Qwen-Audio-TTS 另支持新加坡 `ap-southeast-1`、法兰克福 `eu-central-1`；CosyVoice HTTP 文档仅列北京 | 北京 `cn-beijing`、新加坡 `ap-southeast-1` |
| **推荐域名** | `https://{WorkspaceId}.<region>.maas.aliyuncs.com` | 同左；旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用但部分 SDK 默认值不一致 |
| **SDK 覆盖** | Java（`HttpSpeechSynthesizer`，≥ 2.22.15）、Python（`client.audio.tts.http`，≥ 2.0.1）；Qwen-TTS / MiniMax 参数结构独立 | HTTP 全覆盖；Python/Java 覆盖异步系列 + 热词；Node.js 仅 Filetrans（18+）；C#/Ruby 全覆盖；Android/iOS/HarmonyOS 基于 NUI SDK |
| **配套管理接口** | 无独立管理接口（音色通过 `voice` 参数选择） | 有：定制热词 `speech-biasing`，同步 CRUD，用于提升专有名词识别率 |
| **规格限制** | 文本长度、音色与采样率组合限制，见各模型 API 文档 | 音频格式、文件大小、时长限制统一见音频规格文档 |
| **计费方式** | 按合成用量计费（文本量 / 音频量维度），不同模型系列单价不同 | 按识别用量计费（音频时长维度），同步与异步、Flash 与标准版单价不同 |
| **典型场景** | 语音播报、有声读物、视频配音、语音助手回复、IVR 提示音 | 会议转写、客服质检、字幕生成、语音搜索、语音指令解析 |

> **计费说明**：上表计费一栏仅描述计费**维度差异**，两类接口的具体单价、免费额度、并发与 QPS 配额均以百炼控制台计费页与各模型计费文档为准，本页不给出具体数值，避免与实际价格脱节。

---

## 三、模型与端点对照明细

### 3.1 语音合成侧

| 模型系列 | 模型 ID（示例） | HTTP 端点 | 特点 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash` | `/api/v1/services/audio/tts/SpeechSynthesizer` | 多地域（北京 / 新加坡 / 法兰克福），与 CosyVoice 共用 SDK 资源 |
| CosyVoice | `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-plus`、`cosyvoice-v3-flash`、`cosyvoice-v2` | 同上 | 版本梯度丰富，plus 重质量、flash 重速度 |
| Qwen-TTS | `qwen3-tts-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | 多模态生成端点，参数结构与上两者不同 |
| MiniMax | `MiniMax/speech-2.8-hd`、`MiniMax/speech-02-hd`、`MiniMax/speech-2.8-turbo`、`MiniMax/speech-02-turbo` | 同 Qwen-TTS | 第三方模型，hd 重音质、turbo 重速度 |

### 3.2 语音识别侧

| 模型系列 | 典型模型 ID | 调用模式 | 接口路径 |
| --- | --- | --- | --- |
| Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` | 同步 / SSE | `multimodal-generation/generation` |
| Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务 | `audio/asr/transcription` |
| Fun-ASR | `fun-asr` | 异步任务 | `audio/asr/transcription` |
| Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步 / SSE | `multimodal-generation/generation` |
| Qwen-ASR | 千问3-ASR-Flash / 千问3-ASR-Flash-Filetrans | Flash：OpenAI 兼容 + DashScope 同步；Filetrans：仅异步 | `/compatible-mode/v1/chat/completions` 或 DashScope 路径 |
| Paraformer | `paraformer-v2` | 异步任务 | `audio/asr/transcription` |
| 定制热词 | `speech-biasing` | 同步 CRUD | `audio/asr/customization` |

**关键结论**：`multimodal-generation/generation` 是两类能力的**共用端点**（Qwen-TTS、MiniMax、Qwen-Audio-ASR、Fun-ASR-Flash 都走它），因此端点相同不代表参数结构相同——排错时务必先确认 `model` 属于哪一侧。

---

## 四、调用模式对比：流式 vs 异步

| 模式 | TTS 是否支持 | ASR 是否支持 | 交互形态 | 适用诉求 |
| --- | --- | --- | --- | --- |
| 一次性返回（同步非流式） | ✅ | ✅ | 请求 → 完整结果 | 离线批处理、短文本播报 |
| SSE 流式 | ✅（音频分片） | ✅（增量文本） | 请求 → 多帧 → 结束 | 首包延迟敏感、边合成边播 / 边识别边显 |
| 异步任务 | ❌ | ✅ | 提交 → `task_id` → 轮询 `GET /api/v1/tasks/{task_id}` → 下载结果 | 长音频、大批量录音文件转写 |

TTS 侧的三种 Java 调用方式对应关系：

| 方法 | 返回 | 语义 |
| --- | --- | --- |
| `callAndReturnAudio(param)` | `ByteBuffer` | 非流式，直接拿音频字节，`remaining()` 取大小 |
| `call(param)` | `HttpSpeechSynthesisResult` | 非流式，`getAudioInfo().getUrl()` 取下载链接，`getExpiresAt()` 取过期时间 |
| `streamCall(param, callback)` | void（异步回调） | 流式，`onEvent` / `onComplete` / `onError`，用 `hasAudioData()`、`getAudioDataSize()` 判断分片 |

> 注意术语陷阱：TTS 的 `streamCall` 虽名为「异步回调」，但**本质仍是 SSE 流式**，不是 ASR 那种「提交任务后轮询」的异步任务模式，二者不可混为一谈。

Python 侧对照：

```python
# TTS：一次调用拿音频 URL
result = client.audio.tts.http.synthesize(text, model="qwen3-tts-flash", voice="Cherry")
print(result.audio_url, result.audio_id, result.expires_at)

# TTS：流式分片
# client.audio.tts.http.stream(...)

# ASR 异步：提交 → 轮询 GET /api/v1/tasks/{task_id} → 下载结果文件
```

---

## 五、SDK 与语言覆盖对比

| 语言 / 平台 | 语音合成（TTS） | 语音识别（ASR） |
| --- | --- | --- |
| HTTP | 全系列支持 | 全系列支持 |
| Java | `com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer`，SDK ≥ 2.22.15，参数用 `HttpSpeechSynthesisParam` Builder | 异步系列（Filetrans / Fun-ASR / Paraformer）+ 定制热词 |
| Python | DashScope ≥ 2.0.1，`client.audio.tts.http`，具名参数 `model/text/voice/format/sample_rate`，其余走 `extra_input` | 异步系列 + 定制热词 |
| Node.js | 文档未列出 | 仅 Qwen-Audio-ASR-Filetrans（Node.js 18+） |
| C# / Ruby | 文档未列出 | 全系列：同步用 `FlashFileTranscriber`，异步用 `FileTranscriber` |
| Android / iOS / HarmonyOS | 文档未列出 | 全系列，统一基于 NUI SDK（AAR / xcframework / HAR），移动端走 `wss://` |

**选型含义**：

- 若项目是 **Node.js / C# / Ruby / 移动端**，ASR 侧有官方 SDK 可用，TTS 侧则需优先走 HTTP 自行封装。
- 若项目是 **Java / Python 服务端**，两侧都有 SDK，但要注意 TTS 的 SDK 最低版本要求（Java ≥ 2.22.15、Python ≥ 2.0.1），版本过低会出现「类不存在 / 资源路径不存在」类错误。

---

## 六、适用场景建议

### 6.1 语音合成（TTS）选型建议

| 业务场景 | 推荐方向 | 理由 |
| --- | --- | --- |
| 语音助手 / 智能客服实时播报 | flash / turbo 类低延迟模型 + SSE 流式 | 首包延迟决定体验，边合成边播 |
| 有声读物、长文朗读、批量配音 | plus / hd 类高质量模型 + 非流式返回 URL | 质量优先，URL 便于落库与 CDN 分发 |
| 出海业务、多地域部署 | Qwen-Audio-TTS（北京 / 新加坡 / 法兰克福） | 地域覆盖最广，可就近接入降低网络延迟 |
| 需要韵律 / 停顿精细控制 | 支持 SSML 的系列（Qwen-Audio-TTS / CosyVoice） | 通过 SSML 与配套开关参数控制读法 |
| 已有 CosyVoice 存量代码 | 继续用 `audio/tts/SpeechSynthesizer` 端点 | 与 Qwen-Audio-TTS 共用端点与 SDK，切换模型 ID 成本低 |
| 想对比第三方音色 | MiniMax（hd / turbo） | 走多模态端点，需单独适配参数结构 |

### 6.2 语音识别（ASR）选型建议

| 业务场景 | 推荐方向 | 理由 |
| --- | --- | --- |
| 长录音离线转写（会议、访谈、课程） | 异步任务：Filetrans / Fun-ASR / Paraformer | 提交—轮询—下载，不受单请求超时约束 |
| 短音频即时识别（语音指令、语音搜索） | 同步 / SSE：Qwen-Audio-ASR、Fun-ASR-Flash | 一次请求拿结果，链路简单 |
| 已有 OpenAI SDK 生态 | Qwen-ASR Flash（`/compatible-mode/v1/chat/completions`） | 兼容模式改造成本最低 |
| 行业术语、人名、产品名密集 | 任意识别模型 + 定制热词 `speech-biasing`；同步接口还可在 `input.messages` 携带上下文 | 热词与上下文是提升专有词命中率的主要手段 |
| 移动端 App 内置识别 | Android / iOS / HarmonyOS NUI SDK | 官方端侧封装，避免自行处理音频采集与协议 |
| 大批量历史录音归档 | 异步任务 + 批量提交 + 统一轮询调度 | 吞吐优先，配合任务队列做重试与限流 |

### 6.3 什么时候两侧都要用

| 组合场景 | 链路 |
| --- | --- |
| 语音对话机器人 | ASR（同步/SSE）→ LLM → TTS（SSE 流式） |
| 视频自动配音 / 翻译字幕 | ASR（异步 Filetrans）→ 翻译/改写 → TTS（非流式 URL） |
| 会议纪要 + 语音摘要播报 | ASR（异步）→ 摘要 → TTS（非流式） |
| 语音质检与回放 | ASR（异步 + 热词）→ 规则/模型分析 → TTS（提示音生成） |

---

## 七、面向开发者的技术选型参考

### 7.1 选型决策清单

1. **先确定数据流向**：文本→音频选 TTS，音频→文本选 ASR。端点相同（`multimodal-generation/generation`）不代表能力相同。
2. **再确定延迟约束**：
   - 交互式（秒级以内首包）→ 一律选 SSE 流式 + flash/turbo 档模型；
   - 离线批处理 → TTS 用非流式 URL，ASR 用异步任务。
3. **确认音频/文本规格**：ASR 的音频格式、文件大小、时长限制统一查音频规格文档；TTS 的文本长度与 `format` / `sample_rate` 组合查对应模型文档。**不要凭经验假设限制值**。
4. **确认地域与 Key**：TTS 与 ASR 都要求 API Key 与地域匹配；跨地域业务优先选覆盖更广的系列（TTS 侧 Qwen-Audio-TTS 支持三地域）。
5. **确认语言栈**：Node.js / C# / Ruby / 移动端在 ASR 侧有 SDK，TTS 侧需自行封装 HTTP。
6. **确认参数结构归属**：`audio/tts/SpeechSynthesizer` 与 `multimodal-generation/generation` 的请求体结构不同，切换模型系列时不能只改 `model` 字段。
7. **最后核算成本**：TTS 按合成用量、ASR 按音频时长，计费维度不同，混合链路需分别估算；具体单价以计费文档为准。

### 7.2 简化决策路径

```
需要音频输出？
├─ 是 → TTS
│   ├─ 要低延迟交互 → flash/turbo + X-DashScope-SSE: enable
│   └─ 要高质量成品 → plus/hd + 非流式（取 audio_url，注意 expires_at）
└─ 否（需要文本输出）→ ASR
    ├─ 长音频 / 批量 → 异步 audio/asr/transcription + GET /api/v1/tasks/{task_id}
    ├─ 短音频 / 即时 → 同步或 SSE multimodal-generation/generation
    └─ 术语命中差 → 叠加 speech-biasing 热词 / messages 上下文
```

### 7.3 常见坑位对照表

| 现象 | 侧别 | 可能原因与处理 |
| --- | --- | --- |
| 401 / 鉴权失败 | 两侧 | API Key 与地域不匹配；确认使用同地域 Key |
| 请求打到旧域名行为异常 | 两侧（ASR 更常见） | 部分 SDK 默认 `baseUrl` 仍为 `dashscope.aliyuncs.com`（如 Filetrans Node.js SDK），新项目显式指定 `{WorkspaceId}.<region>.maas.aliyuncs.com` |
| 加了 SSE 头仍一次性返回 | 两侧 | 头名/值写错，应为 `X-DashScope-SSE: enable`；异步 ASR 系列本就不支持 SSE |
| Java 找不到 `HttpSpeechSynthesizer` | TTS | SDK 版本 < 2.22.15，需升级 |
| Python 无 `client.audio.tts.http` | TTS | DashScope < 2.0.1，需升级 |
| 参数不生效 | TTS | 无专用 Builder 方法的参数需走 `parameter(key, value)` / `parameters(Map)`（Java）或 `extra_input`（Python） |
| 音频链接过一段时间失效 | TTS | 非流式返回的 URL 带 `expires_at`，需及时下载转存，不要长期存链接 |
| 换了模型 ID 就报参数错误 | 两侧 | 从 `audio/tts/SpeechSynthesizer` 系列换到 Qwen-TTS / MiniMax（或 ASR 同步↔异步）时，端点与请求体结构均需同步调整 |
| 专有名词识别错 | ASR | 使用定制热词 `speech-biasing`，同步接口可在 `input.messages` 中补充上下文 |
| 长音频请求超时 | ASR | 改用异步 Filetrans / Fun-ASR / Paraformer，而非同步接口 |

---

## 八、小结

- **TTS 与 ASR 不是同一套接口的两个方向**：模型清单、端点分组、参数结构、SDK 覆盖都不同，只有 `multimodal-generation/generation` 端点和 SSE 开关是共用的。
- **TTS 只有同步与 SSE 两种模式**，追求的是「多快拿到第一帧音频」；**ASR 额外提供异步任务模式**，追求的是「多稳处理长音频」。
- **选型顺序建议**：数据流向 → 延迟约束 → 音频/文本规格 → 地域与 Key → 语言栈 SDK → 参数结构 → 成本核算。
- 涉及具体单价、配额、音频规格数值时，一律以对应模型 API 文档、音频规格文档与计费文档为准，本页只做结构性对比。

**延伸阅读**：语音合成 API 参考（[audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)）、语音识别 API 参考（[audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)），以及各模型系列下的 HTTP / Java / Python / Node.js / C# / Ruby / 移动端 SDK 子页。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


