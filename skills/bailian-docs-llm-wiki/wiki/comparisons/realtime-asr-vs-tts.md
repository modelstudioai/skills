# 实时语音识别与实时语音合成对比

## 背景与目的

在构建智能语音交互系统（如智能客服、实时会议转录、语音助手等）时，开发者通常同时需要**自动语音识别（ASR）**和**文本转语音（TTS）**能力。百炼平台提供了基于 Realtime API 的流式处理服务，支持低延迟的双向音频/文本转换。

本文档旨在对比 **实时语音识别（Realtime ASR）** 与 **实时语音合成（Realtime TTS）** 的核心差异，帮助开发者根据业务场景选择合适的模型、接入协议及参数配置，优化技术选型与集成效率。

---

## 核心维度对比表

| 对比维度 | 实时语音识别 (Realtime ASR) | 实时语音合成 (Realtime TTS) |
| :--- | :--- | :--- |
| **数据流向** | **输入**: 音频流 → **输出**: 文本流 | **输入**: 文本流 → **输出**: 音频流 |
| **主要功能** | 将用户语音实时转换为文字，支持中间结果返回 | 将文本实时合成为自然流畅的语音，支持流式播放 |
| **推荐模型系列** | Qwen-Audio-ASR-Streaming<br>Qwen-Audio-ASR-Message | Qwen-Audio-TTS<br>CosyVoice<br>Sambert<br>Qwen-TTS-Realtime |
| **接入协议** | WebSocket / HTTP/2 长连接 | WebSocket / AOQ (WebRTC/MOQ) |
| **输入格式要求** | PCM, Opus 等音频编码<br>需指定采样率、声道数 | JSON 文本消息<br>需指定语种、音色 ID |
| **输出格式** | JSON 事件推送<br>(包含中间结果 `interim` 和最终结果 `final`) | 二进制帧 (Binary Frame)<br>(PCM/WAV/MP3/Opus 音频数据) |
| **关键控制参数** | - 分片大小 (Chunk Size)<br>- 超时设置<br>- 语言类型 | - `voice`: 音色 ID<br>- `format`: 输出音频格式<br>- `sample_rate`: 采样率<br>- `mode`: server_commit / commit |
| **典型应用场景** | - 实时字幕生成<br>- 语音指令解析<br>- 会议记录转录<br>- 电话客服质检 | - 虚拟数字人播报<br>- 有声书朗读<br>- 导航语音提示<br>- 游戏角色配音 |
| **地域支持** | 取决于具体子模型，建议查阅最新文档 | Qwen/Cosy: 北京、新加坡<br>Sambert: 仅北京 |
| **SDK 支持** | Python, Java, Node.js 等主流服务端 SDK | Python, Java, Node.js, C#, Ruby<br>**移动端**: Android, iOS, HarmonyOS, Flutter |

---

## 各方案适用场景建议

### 1. 实时语音识别 (ASR) 选型建议

*   **高实时性对话场景（推荐：Qwen-Audio-ASR-Streaming）**
    *   **场景描述**：智能音箱、车载语音助手、实时翻译耳机。
    *   **理由**：Streaming 接口专为持续接收音频流设计，能返回中间识别结果，让用户感知到“正在听”，显著降低交互等待感。
    *   **注意**：需合理设置音频分片大小以平衡延迟与准确率。

*   **离散片段或特定会话模式（推荐：Qwen-Audio-ASR-Message）**
    *   **场景描述**：微信语音消息转文字、录音文件批量处理、非连续性的语音命令。
    *   **理由**：基于消息协议交互，适合处理完整的音频片段或特定会话状态下的识别任务，逻辑更简单。

### 2. 实时语音合成 (TTS) 选型建议

*   **高品质多音色需求（推荐：Qwen-Audio-TTS / CosyVoice）**
    *   **场景描述**：品牌专属音色定制、情感化语音播报、短视频配音。
    *   **理由**：支持系统音色、复刻音色及音色设计，提供高保真音频输出。CosyVoice 与 Qwen-Audio-TTS 共用底层逻辑，可根据具体音色列表选择。
    *   **注意**：必须严格遵循 `run-task` -> `task-started` -> `continue-task` 的事件顺序。

*   **极致低延迟交互（推荐：Qwen-TTS-Realtime）**
    *   **场景描述**：实时语音聊天机器人、直播互动弹幕回复。
    *   **理由**：支持 `commit` 模式（客户端手动触发），可实现最低首包延迟；或使用 `server_commit` 模式平衡质量与速度。
    *   **注意**：使用专用 WebSocket 地址 (`dashscope.aliyuncs.com/api-ws/v1/realtime`)。

*   **传统高性能固定发音人（推荐：Sambert）**
    *   **场景描述**：新闻播报、标准客服应答、对成本敏感且无需动态切换音色的场景。
    *   **理由**：传统模型，性能稳定。但**不支持**通过 `voice` 参数动态切换，每个模型 ID 对应一个固定发音人，且仅支持北京地域。

---

## 开发者技术选型参考指南

### 1. 接入方式选择

*   **后端服务集成**：
    *   优先使用 **WebSocket**。适用于大多数服务器端应用，兼容性好，易于调试。
    *   建议使用百炼平台推荐的**业务空间专属域名**（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），以获得更优的稳定性和性能。

*   **移动端/前端集成**：
    *   推荐使用 **AOQ 协议** 或官方提供的 **移动端 SDK** (Android/iOS/HarmonyOS)。
    *   AOQ 基于 WebRTC/MOQ，网络开销更低，抗弱网能力更强，适合移动场景。
    *   **安全警告**：严禁在客户端硬编码长期 API Key。务必通过服务端下发临时 Token 或使用 AOQ 凭证机制。

### 2. 关键注意事项

*   **事件状态机管理 (TTS)**：
    *   TTS 调用有严格的时序要求。发送 `run-task` 后，必须等待服务端返回 `task-started` 事件，才能开始发送待合成的文本 (`continue-task`)。乱序发送会导致任务失败。
    *   ASR 则相对灵活，主要是建立连接后持续发送音频块并监听结果事件。

*   **参数兼容性检查**：
    *   **TTS**：`voice` 参数必须与所选 `model` 匹配。例如，CosyVoice 的音色不能用于 Qwen-Audio-TTS 模型。请查阅对应模型的音色列表文档。
    *   **ASR**：不同子模型（Streaming vs Message）对音频编码格式、采样率的要求可能不同，切勿直接复用通用配置。

*   **延迟优化策略**：
    *   **ASR**：减小音频分片大小可降低端到端延迟，但过小会增加网络包数量和处理开销，需实测平衡。
    *   **TTS**：对于 `Qwen-TTS-Realtime`，若追求极致响应，可使用 `commit` 模式由客户端控制句子边界；若追求自然度，使用 `server_commit` 让服务端自动分段。

### 3. 文档时效性提醒

所有接口的具体参数定义、支持的模型列表及地域限制，均以百炼平台官网最新的子文档为准。由于模型迭代较快，建议在开发前再次确认目标模型的维护状态（特别是“其他模型”类别）。

## 被对比主题页

- [realtime api directory realtime asr model apis](../api/realtime-api-directory-realtime-asr-model-apis.md)
- [realtime api directory realtime tts model apis](../api/realtime-api-directory-realtime-tts-model-apis.md)


