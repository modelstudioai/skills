# 语音合成与语音识别对比

## 1. 背景与目的

在百炼平台的[多模态交互](../concepts/multimodal-interaction.md)场景中，**语音合成（Text-to-Speech, TTS）**与**语音识别（Automatic Speech Recognition, ASR）**是构建智能音频应用的核心能力。TTS 负责将文本转化为自然流畅的语音，而 ASR 则负责将音频转化为结构化文本。

本文档旨在为开发者提供清晰的技术选型参考，通过对比两类 API 在输入输出、模型特性、调用方式及计费逻辑上的差异，帮助开发者根据具体业务场景（如智能客服、有声读物、会议转写等）选择最合适的技术方案。

## 2. 核心维度对比

下表汇总了百炼平台非实时语音合成与非实时语音识别的关键技术差异：

| 对比维度 | 语音合成 (TTS) | 语音识别 (ASR) |
| :--- | :--- | :--- |
| **核心功能** | 文本 → 音频 | 音频 → 文本 |
| **主要支持模型** | **Qwen-Audio-TTS**, **CosyVoice**, Qwen-TTS, MiniMax | **Qwen-Audio-ASR**, **Fun-ASR**, Paraformer |
| **输入格式** | **纯文本**、SSML 标记语言、LaTeX 公式<br>*(最大长度通常约 600 字符)* | **音频文件 URL** (HTTP/HTTPS)、Base64 Data URI<br>*(支持 WAV, MP3, PCM 等常见格式)* |
| **输出格式** | **音频流或文件**<br>格式可选：`mp3` (默认), `pcm`, `wav`, `opus`<br>采样率：8k - 48kHz | **JSON 结构化数据**<br>包含转写文本、时间戳、说话人标签等<br>*(长音频返回结果下载链接)* |
| **API 端点类型** | **同步/流式 HTTP POST**<br>路径示例：`.../audio/tts/SpeechSynthesizer` | **异步任务轮询 / 同步 SSE**<br>路径示例：`.../audio/asr/transcription` (需配合 `/tasks/{id}` 查询) |
| **关键控制参数** | `voice` (音色 ID)<br>`rate` (语速)<br>`pitch` (音调)<br>`instruction` (情感/方言指令)<br>`enable_ssml` | `file_urls` (音频地址)<br>`diarization_enabled` (说话人分离)<br>`vocabulary_id` (定制热词)<br>`language_hints` (语种提示) |
| **SDK 支持** | Python, Java<br>*(推荐 DashScope SDK ≥ 2.0.1 / 2.22.15)* | Python, Java, C#, Node.js, Ruby, Android, iOS, HarmonyOS<br>*(覆盖端侧全栈)* |
| **典型延迟特征** | **低延迟**<br>短文本可秒级返回；支持流式首包快速响应 | **中高延迟**<br>取决于音频时长；长音频采用“提交-轮询”模式，耗时分钟级 |
| **计费依据** | 按**合成字符数**计费 | 按**音频时长**（秒/分钟）计费 |

## 3. 各方案适用场景建议

### 3.1 语音合成 (TTS) 选型指南

*   **追求极致拟真与多语种混合**：
    *   **推荐模型**：**Qwen-Audio-TTS** (`qwen-audio-3.1-tts-flash`)
    *   **理由**：支持声音复刻与设计，对中英混读、数字符号朗读优化较好，支持 SSML 精细控制停顿和发音。
    *   **场景**：智能助手回复、新闻播报、教育课件配音。

*   **需要丰富的情感表达与角色演绎**：
    *   **推荐模型**：**MiniMax** (`speech-2.8-hd`) 或 **CosyVoice v3+**
    *   **理由**：MiniMax 原生支持 `happy`, `sad`, `angry` 等情感标签；CosyVoice 支持通过 `instruction` 参数控制方言和特定语气。
    *   **场景**：有声小说、游戏 NPC 对话、虚拟主播。

*   **低成本、高并发基础播报**：
    *   **推荐模型**：**Qwen-TTS** (`qwen3-tts-flash`)
    *   **理由**：轻量级模型，响应速度快，适合对音质要求不极致的标准化通知。
    *   **场景**：验证码语音、物流状态提醒、IoT 设备反馈音。

### 3.2 语音识别 (ASR) 选型指南

*   **长音频离线转写（会议、访谈、视频字幕）**：
    *   **推荐模型**：**Qwen-Audio-ASR-Filetrans** 或 **Paraformer-v2**
    *   **理由**：专为长音频设计，支持异步处理，具备强大的上下文理解能力和说话人分离（Diarization）功能。
    *   **场景**：会议纪要生成、视频自动打轴、法庭庭审记录。

*   **实时性要求较高的短音频或流式识别**：
    *   **推荐模型**：**Qwen-Audio-ASR (Flash)** 或 **Fun-ASR-Flash**
    *   **理由**：支持 SSE 流式返回中间结果，允许用户在音频未完全结束时看到部分转写内容，提升交互体验。
    *   **场景**：语音输入法、实时字幕直播、车载语音指令解析。

*   **垂直领域专有名词识别**：
    *   **推荐模型**：**Fun-ASR** + **定制热词服务**
    *   **理由**：结合独立的热词管理 API，可显著提升医疗、法律、金融等专业术语的识别准确率。
    *   **场景**：医疗病历听写、金融电话质检、法律笔录整理。

## 4. 开发者技术选型参考

在进行系统集成时，请重点关注以下技术细节：

### 4.1 调用模式差异
*   **TTS** 通常采用 **同步请求** 或 **SSE 流式接收**。对于短文本，直接等待完整音频返回即可；对于长文本，建议使用流式接口以降低首字延迟（TTFT）。
*   **ASR** 对于长音频必须采用 **异步模式**：
    1.  `POST` 提交任务，获取 `task_id`。
    2.  `GET` 轮询 `/api/v1/tasks/{task_id}` 直到状态变为 `SUCCEEDED`。
    3.  下载 `transcription_url` 指向的 JSON 结果。
    *   *注意*：务必设置合理的轮询间隔（如 2-5 秒），避免触发限流。

### 4.2 地域与 Endpoint 配置
*   **北京地域**：推荐使用业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，稳定性优于旧版通用域名。
*   **新加坡/海外地域**：部分高级功能（如 CosyVoice 的系统音色、ASR 的定制热词）可能不可用或存在差异，请在开发前查阅对应模型的“地域可用性”说明。

### 4.3 性能优化建议
*   **TTS 缓存策略**：对于固定话术（如欢迎语、错误提示），建议在服务端缓存生成的音频文件，避免重复调用 API 产生费用。
*   **ASR 预处理**：上传音频前，建议进行降噪和重采样（推荐 16kHz 单声道 WAV/PCM），这能显著降低传输带宽并提高识别准确率。
*   **SDK 版本管理**：
    *   Python SDK 需 ≥ 2.0.1 以支持最新的 TTS 流式接口。
    *   Java SDK 需 ≥ 2.22.15 以兼容 CosyVoice v3 的新参数结构。

### 4.4 错误处理
*   **TTS**：常见错误包括 `InvalidParameter`（音色 ID 不存在或模型不匹配）、`ContentFilter`（文本包含敏感词）。
*   **ASR**：常见错误包括 `FileNotFound`（URL 无法访问）、`AudioFormatError`（编码不支持）、`TaskTimeout`（音频过长导致超时）。建议在代码中实现重试机制，特别是针对网络波动导致的 ASR 任务提交失败。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


