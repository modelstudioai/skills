# model experience speech and audio

百炼平台提供涵盖语音识别（ASR）、语音合成（TTS）、音频理解、音频打标、音频生成及语音转语音（S2S）的全链路音频处理能力。开发者可根据实时交互、离线批处理或内容创作等不同场景，选择 Qwen-Audio 系列、CosyVoice 等模型，并通过 API 或 SDK 实现低延迟流式处理或高精度异步转写。

## 核心功能与模型选型

### 1. 语音识别 (ASR)
支持实时流式识别与非实时文件转写，具备多语言检测、热词增强、说话人分离及文本润色能力。

*   **实时识别**：适用于会议记录、实时字幕。推荐 `qwen-audio-3.1-asr-flash-streaming`（持续输入，返回中间/最终结果）和 `qwen-audio-3.1-asr-flash-message`（短段语音，默认返回最终结果）。详见 [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md)。
*   **非实时识别**：适用于已有录音文件。短音频（<5分钟）使用 `qwen-audio-3.1-asr-flash` 同步调用；长音频（最长12小时/2GB）使用 `qwen-audio-3.1-asr-flash-filetrans` 提交异步任务。
*   **准确率优化**：通过“即时热词”或“预编译热词”提升专有名词识别率，或通过上下文增强利用对话历史辅助识别。参见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。

### 2. 语音合成 (TTS)
支持系统音色、音色复刻及音色设计，提供非流式、单向流式和双向流式三种输出模式。

*   **模型推荐**：
    *   `qwen-audio-3.1-tts-flash`：面向低延迟交互场景（如智能客服、语音助手），支持指令控制情感与语速。
    *   `qwen-audio-3.1-tts-plus`：侧重音质与自然度，适合有声书、影视配音等高保真场景。
    *   详见 [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md)。
*   **自定义音色**：
    *   **音色复刻**：基于音频样本创建专属音色，需指定 `target_model`，且音色不可跨模型混用。参见 [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md)。
    *   **音色设计**：通过自然语言描述（如“温暖的低音女声”）生成新音色，无需音频样本。
*   **高级控制**：支持 SSML 标记语言控制停顿、发音及背景音乐，以及 LaTeX 公式朗读（仅部分 CosyVoice 模型支持中文）。

### 3. 语音转语音 (S2S)
端到端实时语音交互模型，支持低延迟对话、工具调用及联网搜索。

*   **Qwen-Audio-Realtime**：支持 WebSocket、WebRTC 和 AOQ 协议。具备声学 VAD、智能语义轮次（smart_turn）及说话人增强功能，能有效屏蔽背景噪声并锁定目标说话人。参见 [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md)。
*   **Qwen-Audio-Live**：专为复杂业务场景设计，支持前台模型与后台任务委派（Client/Responses 模式），在等待外部接口响应时仍可保持流畅的语音交互。

### 4. 其他音频能力
*   **音频理解**：基于 `qwen-audio-3.1-understanding` 模型，通过 Prompt 实现语音转写、分角色转写、音频问答及声音事件定位。
*   **音频打标**：使用 `qwen-audio-3.1-captioner` 对音视频进行异步分析，提取语音、音效、背景声及场景描述，支持音轨分离。
*   **音频生成**：根据文本描述一次性生成包含语音、音效和环境音的完整声音场景，适用于播客、有声剧制作。

## 关键参数与使用方式

### 通用配置
*   **认证**：所有 API 调用需在 Header 中携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。
*   **地域与域名**：示例多基于华北2（北京）地域，URL 格式通常为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...`。需替换 `{WorkspaceId}` 为实际业务空间 ID。
*   **SDK**：推荐使用 DashScope SDK（Python >= 2.0.1, Java >= 2.20.3）简化开发。

### ASR 关键参数
*   `format`: 音频编码格式（如 wav, mp3, pcm）。
*   `sample_rate`: 采样率，常见为 16000 Hz。
*   `vocabulary`: 即时热词列表，JSON 对象格式 `{"词": 权重}`。
*   `enable_speaker_diarization`: 是否开启说话人分离（非实时模型支持）。

### TTS 关键参数
*   `model`: 模型名称（如 qwen-audio-3.1-tts-flash）。
*   `voice`: 音色 ID 或名称（如 longanhuan_v3.1）。注意音色必须属于当前模型支持的列表。
*   `format`: 输出音频格式（mp3, wav, pcm, opus）。
*   `instruction`: 自然语言指令，用于调整情感、语速或方言（如“请讲上海话”）。
*   `enable_ssml`: 若使用 SSML 标签，需设为 true。

### S2S 关键参数
*   `turn_detection`: 设置轮次检测类型，推荐 `smart_turn_v2` 以融合语义理解。
*   `modalities`: 指定输出模态，如 `["text", "audio"]`。
*   `delegation`: 在 Qwen-Audio-Live 中配置任务委派模式（client/responses）。

## 限制与注意事项

> **注意**：
> 1. **音色兼容性**：不同模型系列的音色不互通。例如，CosyVoice 的音色不能用于 Qwen-Audio-TTS 模型，反之亦然。使用复刻音色时，必须确保合成请求中的 `model` 与创建音色时的 `target_model` 完全一致。
> 2. **免费额度限制**：部分早期模型（如 qwen-audio-turbo）仅提供免费体验，额度用完后不可调用且不支持付费，生产环境建议迁移至 Qwen-Omni 或新版 Qwen-Audio 系列。
> 3. **SSML 使用限制**：SSML 功能仅支持特定模型（如 qwen-audio-3.1-tts-plus/flash, cosyvoice-v3/v3.5 等）及标注支持 SSML 的系统音色或复刻音色。WebSocket 模式下，启用 SSML 后只允许发送一次 `continue-task` 事件。
> 4. **长音频处理**：非实时 ASR 处理超过 5 分钟的音频建议使用异步任务接口，以避免 HTTP 超时。异步任务完成后需下载结果文件，URL 有效期有限，请及时保存。
> 5. **协议迁移**：Qwen-Audio-Live 的旧 WebSocket 路径 `/api-ws/v1/realtime` 已不再维护，请尽快切换至 `/api-ws/v1/live`。

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
- [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)
- [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-model)
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
- [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)
- [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)
- [CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-voice-list)
- [Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-list)
- [音色定制](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization)
- [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide)
- [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-user-guide)
- [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/ssml-latex-user-guide)
- [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-high-concurrency-best-practices)
- [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-understanding)
- [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-language-model)
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)


