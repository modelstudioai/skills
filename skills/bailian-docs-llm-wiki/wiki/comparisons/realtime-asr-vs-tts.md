# 实时语音识别与实时语音合成对比

## 背景与目的

百炼平台提供了两大类实时语音处理能力：**实时语音识别（Realtime ASR）** 和 **实时语音合成（Realtime TTS）**。两者分别解决"语音→文本"和"文本→语音"的转换需求，在智能客服、会议转写、语音助手、有声内容生产等场景中经常协同使用。

本文从输入输出格式、支持模型、协议交互、接入方式、计费逻辑和典型场景等维度进行系统对比，帮助开发者快速理解两类 API 的核心差异，做出合理的技术选型。

---

## 核心维度对比

| 对比维度 | 实时语音识别（Realtime ASR） | 实时语音合成（Realtime TTS） |
|---|---|---|
| **数据流向** | 音频 → 文本 | 文本 → 音频 |
| **输入格式** | 音频流（PCM、WAV 等），需指定采样率 | 纯文本（PlainText），通过事件逐步或一次性提交 |
| **输出格式** | 识别文本（含中间结果 partial 与最终结果 final） | 音频流（PCM、WAV、MP3、Opus），可配置采样率 |
| **支持模型系列** | Qwen-Audio-ASR-Streaming、Qwen-Audio-ASR-Message 及其他 ASR 模型 | Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime、Sambert |
| **交互模式** | Streaming（持续推送音频帧）、Message（按片段请求-响应） | 双向流式（run-task / continue-task / finish-task）、Realtime 会话式（session.update / commit）、单向流式（Sambert，一次性提交文本） |
| **主要协议** | WebSocket（Streaming）、HTTP/WebSocket（Message） | WebSocket（全系列）、AOQ/QUIC（Qwen-Audio-TTS、CosyVoice） |
| **API 端点风格** | 各模型子页面定义，详见实时语音识别目录 | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`（Qwen-Audio-TTS / CosyVoice / Sambert）；`wss://dashscope.aliyuncs.com/api-ws/v1/realtime`（Qwen-TTS-Realtime） |
| **地域覆盖** | 以各模型子页面为准 | 北京、新加坡（Sambert 仅北京） |
| **音色/发音人配置** | 不涉及 | 通过 `voice` 参数选择系统音色、复刻音色或设计音色；Sambert 通过 `model` 隐含发音人 |
| **关键可调参数** | 音频格式、采样率、单次最大时长、语言等（因模型而异） | `voice`、`format`、`sample_rate`、`volume`、`rate`（语速）、`language_type` 等 |
| **计费方式** | 通常按音频时长计费，具体以各模型子页面为准 | 通常按合成字符数或音频时长计费，具体以各模型子页面为准 |
| **并发限制** | 有并发连接数限制，超出需申请扩容 | 有并发连接数限制，具体配额参见控制台 |
| **SDK 覆盖** | 参见各模型子页面 | Python（`client.audio.tts`）、C#（`CosyVoiceSpeechSynthesizer`）等，Qwen-Audio-TTS 与 CosyVoice 共用接口类 |
| **断线保活** | 需注意心跳保活和断线重连，避免无数据超时 | WebSocket 长连接同样需关注保活机制 |

---

## 协议交互模式详细对比

### ASR 侧：两种模式

| 模式 | 连接方式 | 数据提交 | 结果返回 | 适用场景 |
|---|---|---|---|---|
| **Streaming** | WebSocket 长连接 | 持续推送音频帧 | 实时返回 partial + final | 直播字幕、实时会议转写、语音助手唤醒后持续监听 |
| **Message** | HTTP 或 WebSocket 请求-响应 | 按片段提交完整音频 | 返回该片段的识别结果 | 短语音指令、分段录音转写、语音搜索 |

### TTS 侧：三种协议风格

| 协议风格 | 代表模型 | 文本提交方式 | 音频返回方式 | 特点 |
|---|---|---|---|---|
| **run-task 事件流** | Qwen-Audio-TTS、CosyVoice | `continue-task` 逐步追加文本 | `result-generated` 流式返回音频帧 | 双向流式，适合 LLM 逐 token 输出场景 |
| **Realtime 会话式** | Qwen-TTS-Realtime | `input_text_buffer.append` + `commit` 或 `server_commit` | 服务端自动判断合成时机并返回 | 独立协议，支持最低延迟的 commit 模式 |
| **一次性提交** | Sambert | `run-task` 中 `input.text` 一次性发送 | 单向流式输出音频 | 不支持流式输入，适合已知完整文本的场景 |

> **关键区别**：ASR 的 Streaming 模式是"客户端持续推音频，服务端持续返文本"；TTS 的双向流式是"客户端持续推文本，服务端持续返音频"。数据流方向完全相反，但 WebSocket 长连接的运维要点（心跳、重连、超时处理）是共通的。

---

## 适用场景建议

### 实时语音识别（ASR）典型场景

| 场景 | 推荐模式 | 说明 |
|---|---|---|
| **实时会议转写** | Streaming | 持续音频流输入，要求低延迟输出中间结果供前端展示 |
| **直播字幕** | Streaming | 对延迟敏感，partial 结果可即时渲染 |
| **语音助手 / 智能客服（用户侧）** | Streaming 或 Message | 持续监听用 Streaming；按键说话（PTT）用 Message |
| **短语音指令识别** | Message | 音频片段短且完整，请求-响应模式更简单 |
| **离线录音分段转写** | Message | 按段提交，无需维持长连接 |

### 实时语音合成（TTS）典型场景

| 场景 | 推荐模型系列 | 说明 |
|---|---|---|
| **LLM 对话语音播报** | Qwen-Audio-TTS / CosyVoice（双向流式） | LLM 逐 token 生成文本，TTS 同步流式合成，首包延迟低 |
| **超低延迟语音交互** | Qwen-TTS-Realtime（commit 模式） | 客户端手动控制合成时机，适合对延迟极致敏感的场景 |
| **移动端语音播报** | Qwen-Audio-TTS / CosyVoice（AOQ 接入） | QUIC 协议抗弱网，适合移动网络环境 |
| **有声读物 / 通知播报** | Sambert 或 CosyVoice | 文本已完整，一次性提交即可；Sambert 支持字级时间戳，适合字幕对齐 |
| **多音色 / 音色定制** | Qwen-Audio-TTS / CosyVoice | 支持系统音色、复刻音色和音色设计音色，灵活度高 |
| **多语种混合播报** | Qwen-TTS-Realtime | `language_type` 设为 `Auto` 自动检测，或指定单一语种提升质量 |

### ASR + TTS 联合场景

在智能客服、语音助手等端到端语音交互系统中，ASR 和 TTS 通常串联使用：

```
用户语音 → [ASR Streaming] → 识别文本 → [LLM 推理] → 回复文本 → [TTS 双向流式] → 语音播报
```

此时建议：
- ASR 选用 Streaming 模式以降低用户感知的等待时间。
- TTS 选用双向流式模型（Qwen-Audio-TTS / CosyVoice），与 LLM 的流式输出对接，实现"边生成边合成边播放"。
- 两端均使用 WebSocket 长连接，统一心跳和重连策略。

---

## 技术选型参考

### 选型决策流程

```
你的需求是什么？
├── 语音 → 文本（识别）
│   ├── 持续音频流、低延迟 → ASR Streaming（Qwen-Audio-ASR-Streaming）
│   └── 短片段、请求-响应 → ASR Message（Qwen-Audio-ASR-Message）
│
└── 文本 → 语音（合成）
    ├── 文本逐步生成（如 LLM 输出）
    │   ├── 需要 AOQ / 移动端优化 → Qwen-Audio-TTS 或 CosyVoice
    │   ├── 需要极致低延迟控制 → Qwen-TTS-Realtime（commit 模式）
    │   └── 通用双向流式 → Qwen-Audio-TTS 或 CosyVoice（run-task 协议）
    │
    └── 文本已完整
        ├── 需要字级时间戳 → Sambert
        ├── 需要丰富音色定制 → Qwen-Audio-TTS / CosyVoice
        └── 简单播报、仅北京地域 → Sambert
```

### 关键注意事项

| 事项 | ASR | TTS |
|---|---|---|
| **音频格式约束** | 各模型支持的格式、采样率、最大时长不同，务必查阅子页面 | 输出格式可选 pcm/wav/mp3/opus，采样率范围因模型而异（注意 Qwen-Audio-TTS 与 CosyVoice 的 48000Hz 支持差异） |
| **域名迁移** | 以最新文档为准 | Qwen-Audio-TTS / CosyVoice 已迁移至 `{WorkspaceId}` 专属域名；Qwen-TTS-Realtime 仍使用 `dashscope.aliyuncs.com`，关注后续统一迁移公告 |
| **鉴权方式** | API Key，具体方式参见子页面 | WebSocket 握手阶段通过 `Authorization: Bearer <api_key>` 验证，失败返回 401/403 |
| **并发与配额** | 有连接数上限，超出需扩容 | 同样有并发限制，生产环境需提前评估并申请配额 |
| **SDK 复用** | 各模型独立接口 | Qwen-Audio-TTS 与 CosyVoice 共用 SDK 接口类，切换模型只需改 `model` 和 `voice` 参数 |

### 快速上手建议

1. **明确数据流向**：先确定是"听"（ASR）还是"说"（TTS），或两者兼有。
2. **确定交互模式**：持续流式 vs. 片段式，直接影响协议选择和架构设计。
3. **查阅模型子页面**：本文及目录页为索引性质，具体参数定义、计费方式和错误码以各模型子页面为准。
4. **获取 API Key**：在百炼控制台创建应用并获取 API Key。
5. **原型验证**：先用 WebSocket 客户端工具（如 wscat）或官方 SDK 跑通最小示例，再集成到业务系统。
6. **生产加固**：补充心跳保活、断线重连、异常降级和并发监控机制。

---

## 来源文档

- 实时语音识别 API 目录 · 官网：https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis
- 实时语音合成 API 目录 · 官网：https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)


