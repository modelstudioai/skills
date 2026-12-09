# 实时语音识别与实时语音合成对比

## 背景与目的

百炼平台提供了两大核心实时语音能力：**实时语音识别（Realtime ASR）** 和 **实时语音合成（Realtime TTS）**。两者分别解决"语音→文本"和"文本→语音"的转换需求，在智能客服、语音助手、直播字幕、有声内容生产等场景中经常组合使用。然而，它们在接入协议、模型体系、参数设计和计费逻辑上存在显著差异，开发者在技术选型时容易混淆。

本文从输入输出格式、支持模型、接入协议、关键参数、典型场景等维度进行系统对比，帮助开发者快速理解两套能力的边界，做出合理的架构决策。

---

## 核心维度对比

| 对比维度 | 实时语音识别（Realtime ASR） | 实时语音合成（Realtime TTS） |
|---|---|---|
| **数据流向** | 音频 → 文本 | 文本 → 音频 |
| **输入格式** | PCM / WAV / Opus 等音频流；通常要求 16kHz 单声道 PCM | 纯文本（PlainText），支持逐段流式送入或一次性提交 |
| **输出格式** | 文本转写结果（含中间结果 partial transcript）、时间戳、断句信息 | 音频流（PCM / WAV / MP3 / Opus），附带句子级/字级时间戳元数据 |
| **支持模型系列** | Qwen-Audio-ASR-Streaming、Qwen-Audio-ASR-Message、其他历史/第三方模型 | Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime、Sambert |
| **接入协议** | WebSocket（Streaming 长连接）、HTTPS POST（Message 请求-响应） | WebSocket（task 协议 / session 协议）、AOQ（WebRTC/MoQ） |
| **交互模式** | Streaming：持续推送音频帧，实时返回识别结果；Message：按片段提交，获取完整结果 | Duplex 双向流式：边送文本边收音频；Out 单向：一次性提交文本后接收全部音频 |
| **事件协议风格** | 各模型独立定义，无统一事件命名规范 | task 协议（`run-task` / `continue-task` / `finish-task`）与 session 协议（OpenAI Realtime 风格）两套体系 |
| **采样率** | 输入侧：通常固定 16kHz（部分模型支持 8kHz） | 输出侧：8000 / 16000 / 22050 / 24000 / 44100 / 48000 Hz 可选 |
| **语言支持** | 多语言及方言识别，部分模型支持自动语种检测 | 多语言合成（中/英/日/韩/法/德/意/葡/西/俄），可显式指定或 Auto 检测 |
| **音色/发音人** | 不涉及 | 系统音色、音色复刻定制、音色设计定制；音色必须与模型匹配 |
| **VAD / 断句** | 支持静音检测阈值、最大语句时长配置 | 不涉及（由客户端控制文本分段节奏） |
| **热词 / 上下文偏置** | 支持自定义词汇表提升特定领域识别准确率 | 不涉及 |
| **地域部署** | 以各子文档为准 | 北京、新加坡（Sambert 仅北京） |
| **并发与配额** | 独立的 QPS / 并发连接数限制，与离线 ASR 不共享 | 独立的并发连接数限制，详见各模型子文档 |
| **计费方式** | 按音频时长计费（具体费率见控制台） | 按合成字符数或音频时长计费（因模型而异，见控制台） |

---

## 模型体系详细对比

### 实时 ASR 模型矩阵

| 模型分类 | 交互模式 | 适用场景 |
|---|---|---|
| **Qwen-Audio-ASR-Streaming** | WebSocket 长连接，持续推送音频帧 | 直播字幕、会议实时记录、语音助手持续监听 |
| **Qwen-Audio-ASR-Message** | HTTPS POST，按片段提交 | 短语音指令识别、语音搜索、分段上传转写 |
| **其他模型** | 视具体模型而定 | 历史兼容、特定语种或垂直领域 |

### 实时 TTS 模型矩阵

| 模型系列 | 代表模型 ID | 流式文本输入 | 接入协议 | 特点 |
|---|---|---|---|---|
| **Qwen-Audio-TTS** | `qwen-audio-3.1-tts-flash` / `-plus` | ✅ Duplex | WebSocket、AOQ | 最新一代，音质与延迟均衡 |
| **CosyVoice** | `cosyvoice-v3-plus` / `-flash` | ✅ Duplex | WebSocket、AOQ | 音色丰富，支持音色复刻与设计 |
| **Qwen-TTS-Realtime** | `qwen3-tts-flash-realtime` | ✅ Session 事件流 | WebSocket（realtime 路径） | OpenAI Realtime 风格，适合对话式 AI |
| **Sambert** | `sambert-zhichu-v1` 等 | ❌ 一次性提交 | WebSocket | 传统方案，发音人由 model 决定，无独立 voice 参数 |

---

## 协议与集成复杂度对比

### ASR 集成要点

```
客户端 ──[音频帧]──▶ WebSocket Server ──[partial/final transcript]──▶ 客户端
```

- **Streaming 模式**：建立 WebSocket 连接后持续发送二进制音频帧，服务端实时返回中间结果和最终结果。需关注 VAD 配置、音频格式对齐（采样率/编码/声道）。
- **Message 模式**：标准 HTTPS POST，请求体携带 Base64 编码音频或音频 URL，同步返回识别结果。集成简单，但不适合持续监听场景。
- **常见陷阱**：音频格式不符可能导致静默失败而非显式报错；不同模型的参数不可互相套用。

### TTS 集成要点

**task 协议（Qwen-Audio-TTS / CosyVoice / Sambert）：**

```
客户端 ──run-task──▶ 服务端
服务端 ──task-started──▶ 客户端
客户端 ──continue-task(文本段)──▶ 服务端
服务端 ──result-generated + 音频二进制帧──▶ 客户端
客户端 ──finish-task──▶ 服务端
服务端 ──task-finished──▶ 客户端
```

- 三步交互顺序严格固定，`task_id` 须全程一致。
- Sambert 例外：`streaming=out`，文本在 `run-task` 中一次性提交，不支持 `continue-task`。

**session 协议（Qwen-TTS-Realtime）：**

```
服务端 ──session.created──▶ 客户端
客户端 ──session.update──▶ 服务端
服务端 ──response.audio.delta(Base64)──▶ 客户端
服务端 ──response.done──▶ 客户端
```

- 采用 OpenAI Realtime 风格事件命名，与 task 协议完全不通用。
- `session.mode` 可选 `server_commit`（自动判断合成时机）或 `commit`（手动触发，最低延迟）。

> **关键区别**：ASR 的协议相对统一（音频进、文本出），而 TTS 存在两套不兼容的事件协议，选型时必须先确定目标模型再选择对应协议栈。

---

## 典型场景与选型建议

### 场景一：智能语音助手 / 对话式 AI

| 环节 | 推荐方案 | 理由 |
|---|---|---|
| 用户语音 → 文本 | Qwen-Audio-ASR-Streaming | 长连接持续监听，低延迟返回中间结果，支持打断检测 |
| AI 回复文本 → 语音 | Qwen-TTS-Realtime（session 协议） | OpenAI Realtime 风格天然适配对话轮次，`server_commit` 模式自动平衡延迟与质量 |

**架构提示**：ASR 与 TTS 使用独立 WebSocket 连接，通过业务层编排串联。注意两端连接的生命周期管理——用户说话时可能需要暂停 TTS 输出（barge-in）。

### 场景二：直播字幕 / 会议实时转写

| 环节 | 推荐方案 | 理由 |
|---|---|---|
| 持续音频流转写 | Qwen-Audio-ASR-Streaming | 专为长连接设计，支持 partial transcript 和时间戳 |
| 不需要 TTS | — | 纯识别场景 |

**注意事项**：确认音频源格式为 16kHz 单声道 PCM；配置合理的 VAD 阈值避免过长断句；利用热词功能提升专业术语识别率。

### 场景三：有声内容批量生产 / 播报系统

| 环节 | 推荐方案 | 理由 |
|---|---|---|
| 不需要 ASR | — | 纯合成场景 |
| 长文本高质量合成 | Qwen-Audio-TTS-Plus 或 CosyVoice-v3-Plus | Plus 版本音质更优，支持 duplex 流式降低首包延迟 |
| 大批量低成本合成 | Qwen-Audio-TTS-Flash 或 CosyVoice-v3-Flash | Flash 版本性价比更高 |
| 固定音色传统播报 | Sambert | 成熟稳定，但仅限北京地域且不支持流式文本输入 |

### 场景四：短语音指令 / 语音搜索

| 环节 | 推荐方案 | 理由 |
|---|---|---|
| 短音频识别 | Qwen-Audio-ASR-Message | HTTPS POST 集成简单，无需维护长连接 |
| 简短反馈语音 | Qwen-TTS-Realtime（commit 模式） | 手动触发合成，延迟最低 |

### 场景五：音色定制 / 品牌声音

| 需求 | 推荐方案 | 理由 |
|---|---|---|
| 克隆真人音色 | CosyVoice + 音色复刻 | 支持少量样本复刻，音色自然度高 |
| 设计全新音色 | Qwen-Audio-TTS + 音色设计 | 可通过描述生成独特音色 |
| 使用预置音色 | 任意 TTS 模型 | 注意音色 ID 必须与模型匹配，跨模型使用会报错 |

---

## 技术选型决策树

```
你的核心需求是什么？
│
├─ 语音 → 文本
│   ├─ 持续音频流（直播/会议/助手） → Qwen-Audio-ASR-Streaming (WebSocket)
│   └─ 离散音频片段（指令/搜索）   → Qwen-Audio-ASR-Message (HTTPS POST)
│
├─ 文本 → 语音
│   ├─ 对话式 AI / 需要 OpenAI Realtime 兼容 → Qwen-TTS-Realtime (session 协议)
│   ├─ 流式文本输入 + 高品质音色             → Qwen-Audio-TTS / CosyVoice (task 协议, duplex)
│   ├─ 一次性文本 + 传统稳定方案             → Sambert (task 协议, out)
│   └─ 需要 WebRTC/MoQ 低延迟传输           → Qwen-Audio-TTS / CosyVoice (AOQ 链路)
│
└─ 语音 → 文本 → AI处理 → 文本 → 语音（全双工对话）
    → ASR-Streaming + Qwen-TTS-Realtime 组合
    → 业务层负责 barge-in、轮次管理和连接编排
```

---

## 常见误区与注意事项

| 误区 | 正确理解 |
|---|---|
| ASR 和 TTS 共用同一套 WebSocket 协议 | 两者协议完全独立，事件命名、字段结构均不相同 |
| TTS 的所有模型都支持流式文本输入 | Sambert 仅支持一次性提交（`streaming=out`） |
| 音色可以跨模型通用 | 音色必须与所选模型匹配，如 `longanhuan_v3.1` 仅适用于 Qwen-Audio-TTS |
| ASR 目录页的参数可直接用于开发 | 目录页仅为导航索引，所有参数定义以各模型子文档为准 |
| TTS 的 task 协议和 session 协议可以混用 | 两套协议不通用，选定模型后只能使用对应协议 |
| 音频格式不对会收到明确错误提示 | ASR 部分模型对格式不符的音频可能静默失败，务必预先校验 |
| ASR 和 TTS 的并发配额共享 | 各自独立限额，需分别申请和监控 |

---

## 总结

实时语音识别与实时语音合成是百炼平台语音能力的两翼，互为补充但技术栈独立。选型时应把握三个原则：

1. **先定方向**：明确数据流向（音频→文本 vs 文本→音频），避免在错误的 API 体系中寻找功能。
2. **再选模型**：根据延迟要求、音质需求、音色定制需求和部署地域筛选具体模型，Flash 系列侧重性价比，Plus 系列侧重品质。
3. **最后对齐协议**：ASR 区分 Streaming/Message，TTS 区分 task/session/AOQ，协议决定了客户端 SDK 选择和状态机设计，务必在编码前通读目标模型的专属文档。

对于全双工对话场景，建议将 ASR-Streaming 与 Qwen-TTS-Realtime 组合使用，并在业务层实现完善的轮次管理与打断机制，以获得最接近自然对话的用户体验。

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)


