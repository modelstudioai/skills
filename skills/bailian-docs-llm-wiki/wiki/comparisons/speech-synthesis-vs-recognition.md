# 语音合成与语音识别对比

## 背景与目的

百炼平台提供两大类音频处理能力：**语音合成（TTS）**将文本转换为自然语音，**语音识别（ASR）**将音频转写为结构化文本。两者在智能客服、有声内容生产、会议纪要、无障碍辅助等场景中经常协同使用，但在接入方式、参数体系、模型选择和计费逻辑上存在显著差异。

本文从开发者视角出发，系统对比两类 API 的关键维度，帮助团队在技术选型阶段快速明确方向，避免集成过程中的常见陷阱。

---

## 核心维度对比

| 维度 | 语音合成（TTS） | 语音识别（ASR） |
|------|----------------|----------------|
| **数据流向** | 文本 → 音频 | 音频 → 文本 |
| **输入格式** | 纯文本 / SSML / LaTeX；通过 `input.text` 字段传入 | 公网音频 URL 或 Base64 Data URI；通过 `input.messages[].content[].input_audio` 或 `input.file_urls` 传入 |
| **输出格式** | 音频文件链接（mp3/pcm/wav/opus）或 SSE 流式音频分片 | JSON 结构化文本，含词级时间戳（起止毫秒）、说话人标签等 |
| **支持模型系列** | Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax | Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR、Fun-ASR-Flash、Qwen-ASR、Paraformer |
| **API 端点** | Qwen-Audio-TTS / CosyVoice：`/api/v1/services/audio/tts/SpeechSynthesizer`；Qwen-TTS / MiniMax：`/api/v1/services/aigc/multimodal-generation/generation` | 同步：`/api/v1/services/aigc/multimodal-generation/generation`；异步提交：`/api/v1/services/audio/asr/transcription`；异步查询：`/api/v1/tasks/{task_id}` |
| **调用模式** | 同步返回完整音频 + SSE 流式分片 | 同步即时返回（短音频）+ 异步提交-轮询-下载（长音频/批量） |
| **流式机制** | SSE 推送音频二进制分片，可边收边播 | SSE 推送增量文本结果；部分模型要求音频 ≥1 分钟才触发多次返回 |
| **计费方式** | 按合成字符数计费（不同模型单价不同） | 按音频时长计费（秒级精度，不同模型单价不同） |
| **SDK 覆盖** | Python、Java（DashScope SDK）；HTTP 通用 | Python、Java、C#、Ruby、Node.js、Android、iOS、HarmonyOS |
| **特色能力** | 声音复刻/设计、SSML 韵律控制、方言/情感指令、Markdown 过滤、AIGC 隐性标识、LaTeX 朗读 | 上下文增强识别、定制热词（speech-biasing）、说话人分离、[OpenAI 兼容接口](../concepts/openai-compatible-api.md) |
| **典型延迟** | Flash 系列首包 ~200ms（流式）；Plus 系列音质更高但延迟略大 | Flash 系列短音频秒级返回；异步长音频通常数分钟内完成（数百倍加速） |

---

## 参数体系差异速查

两类 API 虽然都基于 DashScope 协议，但参数命名和取值范围完全不同，混用是常见的集成错误来源。

### 语音合成关键参数

| 参数 | 说明 | 注意事项 |
|------|------|----------|
| `voice` | 音色 ID，须与 model 匹配 | CosyVoice v3.5 系列不支持系统音色，必须使用自定义音色 |
| `format` | 输出编码：mp3/pcm/wav/opus | opus 采样率仅支持特定值 |
| `sample_rate` | 默认 22050 Hz | HTTP 文档列出 12000 Hz，但 SDK 未列出，需验证 |
| `rate` / `pitch` | 语速/音调倍率 [0.5, 2.0] | MiniMax 的 pitch 为整数 [-12, 12]，语义完全不同 |
| `volume` | 音量 [0, 100] 整数 | MiniMax 的 vol 为 float (0.0, 10.0]，默认 1.0 |
| `enable_ssml` | 启用 SSML 标记解析 | 仅 Qwen-Audio-TTS / CosyVoice 支持 |
| `word_timestamp_enabled` | 字级时间戳 | 仅流式模式生效 |

### 语音识别关键参数

| 参数 | 说明 | 注意事项 |
|------|------|----------|
| `input.messages` | 对话上下文 + 音频内容 | 包含音频的 user 消息必须放在最后 |
| `input.file_urls` | 异步模式的音频 URL 列表 | 每次提交一个 HTTP/HTTPS URL |
| `parameters` | 模型特定参数对象 | Fun-ASR 新加坡地域即使无参数也须传 `{}`，否则识别失败 |
| `X-DashScope-Async: enable` | 异步提交必传请求头 | 遗漏会导致同步调用报错 |
| `context` | 可选对话上下文 | 提升专有词汇识别率 |

---

## 适用场景建议

### 语音合成（TTS）推荐场景

| 场景 | 推荐模型 | 理由 |
|------|----------|------|
| 有声读物 / 播客批量生产 | CosyVoice v3.5-plus | 高音质、支持 SSML 精细韵律控制 |
| 实时对话 / 智能客服播报 | Qwen-Audio-TTS flash / CosyVoice v3.5-flash | 低延迟流式输出，首包快 |
| 多语种 / 方言内容 | Qwen-Audio-TTS（instruction + language_hints） | 支持 50+ 小语种、方言指令控制 |
| 品牌专属音色 | CosyVoice v3-plus / MiniMax | 声音复刻能力成熟 |
| 数学/科学内容朗读 | Qwen-Audio-TTS / MiniMax | LaTeX 公式转自然语言朗读 |
| 情感丰富的角色配音 | MiniMax speech-2.8-hd | 8 种情感枚举 + 混合音色权重 |
| 合规标注需求 | Qwen-Audio-TTS / CosyVoice | AIGC 隐性标识嵌入音频文件 |

### 语音识别（ASR）推荐场景

| 场景 | 推荐模型 | 理由 |
|------|----------|------|
| 实时字幕 / 短语音指令 | Qwen-Audio-ASR flash / Fun-ASR-Flash | 同步即时返回，支持 SSE 流式 |
| 会议录音 / 长音频转写 | Qwen-Audio-ASR-Filetrans | 异步处理，数百倍加速，支持说话人分离 |
| 批量音频文件处理 | Fun-ASR / Paraformer | 异步批量提交，成本较低 |
| 已有 OpenAI SDK 集成 | Qwen-ASR（千问3-ASR-Flash） | [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，迁移成本低 |
| 专业领域（医疗/法律/金融） | Qwen-Audio-ASR + 定制热词 | 上下文增强 + speech-biasing 热词表提升准确率 |
| 移动端离线/在线混合 | Paraformer（Android/iOS/HarmonyOS SDK） | 移动端 SDK 覆盖最全 |

---

## 技术选型决策参考

### 第一步：明确数据流向

```
用户输入文本，需要听到语音？ → TTS
用户输入语音，需要得到文字？ → ASR
两者都需要？ → 组合使用，注意端点和参数体系完全独立
```

### 第二步：确定时效性要求

| 时效要求 | TTS 选择 | ASR 选择 |
|----------|----------|----------|
| 实时（<1s 首响应） | Flash 系列 + SSE 流式 | Flash 系列同步调用 |
| 准实时（数秒内完成） | Plus 系列同步调用 | 短音频同步调用 |
| 离线批处理 | 任意模型同步调用 | Filetrans / Fun-ASR 异步调用 |

### 第三步：评估特殊需求

- **需要音色定制？** → TTS 侧选择支持声音复刻的模型（CosyVoice / MiniMax）
- **需要识别专有名词？** → ASR 侧配置定制热词 + 上下文增强
- **需要跨语言？** → TTS 用 `language_hints`；ASR 依赖模型自身多语言能力
- **需要合规水印？** → TTS 开启 `enable_aigc_tag`
- **需要 OpenAI 兼容？** → ASR 选 Qwen-ASR 系列；TTS 暂无 OpenAI 兼容端点

### 第四步：注意集成陷阱

| 陷阱 | 影响范围 | 规避方法 |
|------|----------|----------|
| TTS 的 `sample_rate=12000` SDK 不支持 | Qwen-Audio-TTS / CosyVoice SDK 用户 | 以 HTTP API 为准，或改用其他采样率 |
| ASR 异步提交缺少 `parameters: {}` | Fun-ASR 新加坡地域 | 始终传入 parameters 对象 |
| ASR 异步提交缺少 `X-DashScope-Async` 头 | 所有异步 ASR 模型 | 提交任务时必传该请求头 |
| TTS MiniMax 参数与百炼系混淆 | 跨模型切换时 | 严格区分 volume/vol、pitch 范围和单位 |
| ASR 流式返回的 1 分钟门槛 | qwen-audio-3.0-asr-flash / Fun-ASR-Flash | 短音频不要依赖多次 SSE 事件 |
| CosyVoice v3.5 使用系统音色报错 | cosyvoice-v3.5-plus / flash | 必须先创建自定义音色 |

---

## 组合使用架构示例

典型的语音交互链路中，TTS 与 ASR 串联工作：

```
用户语音 → [ASR 同步/流式] → 文本 → [LLM 推理] → 回复文本 → [TTS 流式] → 语音播放
```

**关键设计要点：**

1. **ASR 与 TTS 使用不同的 API 端点和鉴权参数结构**，不可复用同一请求模板。
2. **流式衔接**：ASR 的 SSE 增量文本可作为 LLM 的流式输入；LLM 的流式输出可逐句喂入 TTS 的流式合成，实现端到端低延迟。
3. **计费独立**：ASR 按音频秒数、TTS 按字符数分别计费，需在成本模型中分开估算。
4. **音色一致性**：若 ASR 侧做了说话人分离，TTS 侧可为不同说话人分配不同 voice ID，保持对话体验连贯。

---

## 总结

语音合成与语音识别是百炼音频能力的两翼，解决的是相反方向的问题。选型时抓住三个核心判断：**数据流向决定 API 类别，时效要求决定模型档位，特殊需求决定具体模型**。两者的参数体系、端点结构和计费逻辑完全独立，集成时务必参照各自的 API 文档，避免跨类混用参数。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


