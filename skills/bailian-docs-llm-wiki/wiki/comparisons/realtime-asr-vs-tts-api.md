# 实时语音识别与实时语音合成 API 对比

## 背景与目的

百炼平台提供了两大类实时语音处理能力：**实时语音识别（Realtime ASR）** 将音频流转换为文字，**实时语音合成（Realtime TTS）** 将文本流转换为音频。两者在智能客服、语音助手、实时字幕、有声内容生产等场景中经常协同使用，但在数据流向、协议细节、模型体系和接入方式上存在显著差异。

本文从开发者技术选型的角度，对两类 API 的核心维度进行系统对比，帮助团队快速判断应选用哪类接口、哪个模型系列，以及如何在架构中合理组合二者。

---

## 核心维度对比

| 对比维度 | 实时语音识别（Realtime ASR） | 实时语音合成（Realtime TTS） |
|---------|--------------------------|--------------------------|
| **数据流向** | 音频 → 文字 | 文字 → 音频 |
| **输入格式** | 音频流（PCM 等编码，具体采样率因模型而异） | 纯文本（`PlainText`），支持分段流式发送或一次性提交 |
| **输出格式** | 识别文本（含中间结果与最终结果） | 音频帧（PCM / WAV / MP3 / Opus），可配置采样率（8000–48000 Hz） |
| **通信协议** | WebSocket 双向通信 | WebSocket（主流）/ AOQ（Audio over QUIC，移动端低延迟） |
| **支持模型** | Qwen-Audio-ASR-Streaming、Qwen-Audio-ASR-Message 及其他模型 | Qwen-Audio-TTS（flash/plus）、CosyVoice（v3-flash/v3-plus）、Qwen-TTS-Realtime、Sambert |
| **交互模式** | Streaming（持续流式）vs Message（按消息粒度请求-响应） | 双向流式（continue-task 分段发文本）vs 一次性输入（Sambert）vs Realtime API（session.update + commit） |
| **API 端点示例** | 各模型子页面定义，基于 WebSocket | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`（task 协议）；`wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=...`（Realtime API 协议） |
| **鉴权方式** | 以各模型文档为准 | `Authorization: Bearer <API_KEY>`，可选 `X-DashScope-WorkSpace` |
| **地域覆盖** | 以各模型文档为准 | 北京、新加坡（Sambert 仅限北京） |
| **计费方式** | 通常按音频时长计费（详见各模型定价页） | 通常按合成字符数计费（详见各模型定价页） |
| **典型延迟要求** | 端到端数百毫秒级（首包识别结果） | 端到端数百毫秒级（首包音频帧） |
| **SDK 覆盖** | 参见各模型子页面 | Python / Java / 移动端 AOQ SDK 等，覆盖程度因模型而异 |

---

## 模型体系详细对比

### 实时语音识别模型

| 模型 | 模式 | 适用场景 | 关键特点 |
|------|------|---------|---------|
| **Qwen-Audio-ASR-Streaming** | 持续流式 | 长音频连续识别：会议转写、直播字幕、电话录音实时分析 | 持续输入音频，实时返回中间结果与最终结果 |
| **Qwen-Audio-ASR-Message** | 消息式 | 短音频片段识别：语音指令、单句问答、按键说话（PTT） | 明确的请求-响应边界，适合离散交互 |

> **选型要点**：Streaming 与 Message 模式不可混用。若业务中存在"用户按住说话、松手识别"的交互，优先选择 Message 模式；若需要"边说边出字"的连续体验，选择 Streaming 模式。

### 实时语音合成模型

| 模型系列 | 流式输入 | 协议 | 音色体系 | 适用场景 |
|---------|---------|------|---------|---------|
| **Qwen-Audio-TTS** | ✅ 双向流式 | WebSocket / AOQ | 独立 `voice` 参数，多音色可选 | 实时对话、LLM 流式输出转语音、高并发播报 |
| **CosyVoice** | ✅ 双向流式 | WebSocket / AOQ | 独立 `voice` 参数，支持音量/语速调节 | 有声读物、导航播报、情感化语音交互 |
| **Qwen-TTS-Realtime** | ✅ ServerCommit / Commit | WebSocket（Realtime API） | 系统音色，支持 10 种语言自动检测 | 多语种实时对话、与 Realtime API 生态集成 |
| **Sambert** | ❌ 一次性输入 | WebSocket | 模型名即发音人（如 `sambert-zhichu-v1`） | 离线批量合成、固定文本播报、对延迟不敏感的场景 |

> **选型要点**：若上游是 LLM 流式输出的 token，需要"边生成文字边合成语音"，必须选择支持双向流式的模型（Qwen-Audio-TTS / CosyVoice / Qwen-TTS-Realtime）。Sambert 不支持流式输入，仅适合文本已完整就绪的场景。

---

## 协议与交互流程对比

### 实时语音识别（ASR）典型流程

```
客户端                              服务端
  │── WebSocket 建连 ──────────────→│
  │── 发送音频帧（持续） ──────────→│
  │←── 返回中间识别结果 ───────────│
  │←── 返回最终识别结果 ───────────│
  │── 关闭连接 / 发送结束信号 ────→│
```

### 实时语音合成（TTS）典型流程（Task 协议）

```
客户端                              服务端
  │── WebSocket 建连 ──────────────→│
  │── run-task（模型/音色/格式）──→│
  │←── task-started ───────────────│
  │── continue-task（文本片段1）──→│
  │←── result-generated + 音频帧 ──│
  │── continue-task（文本片段2）──→│
  │←── result-generated + 音频帧 ──│
  │── finish-task ────────────────→│
  │←── task-finished ──────────────│
```

### 实时语音合成（TTS）Realtime API 协议流程

```
客户端                              服务端
  │── WebSocket 建连 ──────────────→│
  │── session.update（音色/模式）──→│
  │── input_text_buffer.append ───→│
  │←── response.audio.delta ───────│
  │── input_text_buffer.commit ───→│  （commit 模式下手动触发）
  │←── response.audio.done ────────│
```

**关键差异总结**：

- ASR 的交互相对简单——持续推送音频、接收文字，无需显式的任务生命周期管理。
- TTS 的 Task 协议有严格的状态机（`run-task` → `task-started` → `continue-task` → `finish-task`），**必须收到 `task-started` 后才能发送 `continue-task`**，否则行为未定义。
- TTS 的 Realtime API 协议与 Task 协议**不兼容**，事件名称和语义完全不同，选型时需确认上游系统适配哪种协议。

---

## 适用场景建议

### 场景一：智能语音助手 / 实时对话

| 环节 | 推荐方案 | 理由 |
|------|---------|------|
| 用户语音 → 文字 | ASR Streaming | 用户说话过程中即时返回识别结果，降低感知延迟 |
| LLM 生成 → 语音回复 | TTS Qwen-Audio-TTS / CosyVoice（双向流式） | LLM token 流式输出直接喂入 TTS，实现"边想边说" |
| 移动端接入 | TTS AOQ 协议 | QUIC 协议在弱网环境下延迟更低 |

### 场景二：会议转写 / 直播字幕

| 环节 | 推荐方案 | 理由 |
|------|---------|------|
| 持续音频 → 文字 | ASR Streaming | 长时间连续音频，需要中间结果用于实时展示 |
| 无需语音合成 | — | 纯转写场景不涉及 TTS |

### 场景三：语音指令 / 按键说话

| 环节 | 推荐方案 | 理由 |
|------|---------|------|
| 短音频 → 文字 | ASR Message | 明确的请求-响应边界，适合离散短句 |
| 简短语音反馈 | TTS Sambert 或 CosyVoice | 反馈文本通常已完整就绪，一次性合成即可 |

### 场景四：有声内容批量生产

| 环节 | 推荐方案 | 理由 |
|------|---------|------|
| 无需语音识别 | — | 输入已是文本 |
| 文本 → 音频 | TTS Sambert / CosyVoice | 文本完整已知，可选择音色丰富的模型；Sambert 成本可能更低 |

### 场景五：多语种实时翻译播报

| 环节 | 推荐方案 | 理由 |
|------|---------|------|
| 源语言语音 → 文字 | ASR Streaming | 实时获取源语言文本 |
| 翻译后文本 → 目标语言语音 | TTS Qwen-TTS-Realtime | 支持 10 种语言自动检测，`language_type` 设为 `Auto` |

---

## 技术选型决策树

```
你的业务需要什么？
│
├─ 音频 → 文字
│   ├─ 长音频 / 持续说话 → ASR Streaming
│   └─ 短音频 / 离散指令 → ASR Message
│
├─ 文字 → 音频
│   ├─ 文本来自 LLM 流式输出？
│   │   ├─ 是 → Qwen-Audio-TTS / CosyVoice（双向流式）
│   │   │       └─ 移动端弱网？→ 优先 AOQ 协议
│   │   └─ 否（文本已完整）→ Sambert / CosyVoice 均可
│   │
│   ├─ 需要多语种自动切换？→ Qwen-TTS-Realtime
│   ├─ 需要与 Realtime API 生态统一？→ Qwen-TTS-Realtime
│   └─ 仅需北京地域 + 固定音色？→ Sambert（最简接入）
│
└─ 音频 → 文字 → 处理 → 文字 → 音频（全链路）
    └─ ASR Streaming + TTS 双向流式，注意：
        • 两端 WebSocket 连接独立管理
        • ASR 中间结果需做断句后再送入 TTS
        • 端到端延迟 = ASR 延迟 + 业务处理延迟 + TTS 首包延迟
```

---

## 接入注意事项

| 注意项 | ASR | TTS |
|--------|-----|-----|
| **协议状态机** | 相对宽松，持续推送音频即可 | Task 协议有严格时序，违反顺序会导致未定义行为 |
| **音频编码** | 需严格按模型要求设置采样率和编码格式 | 输出格式可配置（pcm/wav/mp3/opus），注意下游播放器兼容性 |
| **并发限制** | 因模型而异，查阅子页面 | 因模型而异，查阅子页面 |
| **地域部署** | 以模型文档为准 | Sambert 仅限北京；其他模型支持北京 + 新加坡 |
| **接口演进** | 模型列表随平台更新变化，定期查阅目录 | 同左，且注意 Task 协议与 Realtime API 协议不可混用 |
| **错误处理** | 关注 WebSocket 断连重连、音频格式校验 | 额外关注 `task-failed` 事件、`continue-task` 时序违规 |

---

## 总结

实时语音识别与实时语音合成是语音交互链路中方向相反的两个环节，二者在百炼平台上均基于 WebSocket 实现低延迟通信，但在模型体系、协议细节和交互模式上各有特点：

- **ASR** 侧重"听得准、听得快"，选型核心在于 Streaming vs Message 模式的匹配。
- **TTS** 侧重"说得自然、说得及时"，选型核心在于是否支持双向流式输入、音色丰富度以及协议兼容性。

在全链路语音交互场景中，建议将 ASR 与 TTS 的 WebSocket 连接独立管理，中间通过业务逻辑层（如 LLM 推理、意图识别）衔接，并重点关注断句策略对端到端延迟的影响。开发前务必阅读对应模型的完整 API 文档，确认音频格式、并发限制和计费等细节。

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)


