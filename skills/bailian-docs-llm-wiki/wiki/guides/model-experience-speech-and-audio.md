# model experience speech and audio

百炼平台提供涵盖语音识别（ASR）、语音合成（TTS）、音频理解、音频打标及端到端语音转语音（S2S）的全链路音频处理能力。开发者可根据实时交互、离线批处理或内容生成等不同场景，选择 Qwen-Audio 系列、CosyVoice 等模型进行集成。本文档汇总了各模块的核心功能、关键参数配置及使用限制，旨在帮助开发者快速构建高质量的音频应用。

## 核心功能与模型选型

### 1. 语音识别 (ASR)
支持实时流式识别与非实时文件转写，具备多语言检测、热词增强及说话人分离能力。根据输入方式推荐以下模型：

*   **实时识别**：
    *   `qwen-audio-3.1-asr-flash-streaming`：适用于会议记录、实时字幕，持续发送音频并返回中间及最终结果。
    *   `qwen-audio-3.1-asr-flash-message`：适用于输入法、短语音消息，默认返回句子级最终结果，支持开启文本润色。
*   **非实时识别**：
    *   `qwen-audio-3.1-asr-flash`：适用于 5 分钟以内短音频，同步调用获取结果，支持 SSE [流式输出](../concepts/streaming-output.md)。
    *   `qwen-audio-3.1-asr-flash-filetrans`：适用于长录音（最长 12 小时，最大 2 GB），异步任务处理，完成后下载结果文件。

详细模型对比及识别方式说明参见 [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md)。

### 2. 语音合成 (TTS)
支持系统音色、复刻音色及设计音色，提供非流式、单向流式及双向[流式输出](../concepts/streaming-output.md)。

*   **低延迟交互**：推荐使用 `qwen-audio-3.1-tts-flash`，适用于语音助手、智能客服，支持自然语言指令控制情感与语速。
*   **高音质制作**：推荐使用 `qwen-audio-3.1-tts-plus`，侧重音质细节，适用于有声书、影视配音。
*   **音色定制**：可通过音频样本进行 [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md)，或通过文字描述进行音色设计。注意：复刻音色在创建时绑定特定 `target_model`，不可跨模型混用。

### 3. 音频理解与打标
*   **音频理解**：使用 `qwen-audio-3.1-understanding` 模型，通过 Prompt 实现语音转写、分角色转写、音频问答及声音事件定位。
*   **音频打标**：使用 `qwen-audio-3.1-captioner` 模型，对音视频文件进行异步全要素提取，包括语音内容、环境声、音效及场景描述，输出带时间戳的结构化数据。

### 4. 语音转语音 (S2S)
针对“语音输入 → 语音输出”场景，提供端到端解决方案以降低延迟并保留语调情绪信息。

*   **实时对话**：`qwen-audio-3.1-live` 支持工具运行期间继续语音对话；`qwen-audio-3.1-realtime-plus/flash` 适用于成本敏感或标准对话场景。
*   **同传翻译**：`qwen3.8-livetranslate-flash-realtime` 专为同声传译和直播翻译优化。
*   **协议支持**：Realtime API 支持 WebSocket、WebRTC 和 AOQ 接入。对于移动端弱网环境，建议优先评估 AOQ 协议以获取更稳定的降噪与回声消除效果。

## 关键参数与使用方式

### 通用前置条件
所有 API 调用均需配置环境变量 `DASHSCOPE_API_KEY`，并在请求头中携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。部分接口需指定业务空间 ID (`WorkspaceId`) 以构建正确的域名。

### ASR 关键参数
*   **格式与采样率**：常见支持 WAV, MP3, PCM 等格式。示例中常用 `format: "wav"` 和 `sample_rate: 16000`。
*   **准确率优化**：
    *   **即时热词**：在 `parameters.vocabulary` 中传入 JSON 对象，键为词汇，值为权重（如 `"祺元": 4`）。
    *   **上下文增强**：将前几轮对话或业务背景作为文本消息随音频传入，无需预先提取词条。
    *   具体调优方法参见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。

### TTS 关键参数
*   **音色选择**：`input.voice` 必须属于当前 `model` 支持的列表。例如 `longanhuan_v3.1` 仅适用于特定 Qwen-Audio-TTS 模型。
*   **表现力控制**：
    *   **指令控制**：通过 `instruction` 字段指定方言（如“请讲上海话。”）或情感。
    *   **SSML/LaTeX**：支持通过 SSML 标签控制停顿、音高，或使用 LaTeX 朗读数学公式。需注意 SSML 仅支持部分模型及特定音色，且 WebSocket 模式下需设置 `enable_ssml: true`。

### S2S 交互模式
*   **VAD 模式**：支持声学 VAD (`server_vad`) 和智能语义轮次 (`smart_turn_v2`)。后者能融合语义理解判断轮次边界，避免无意义附和声打断对话。
*   **音频规格**：输入通常为 16kHz/16bit/单声道 PCM，输出通常为 24kHz/16bit/单声道 PCM。

## 限制与注意事项

> **注意**：
> 1. **免费额度限制**：千问 Audio 早期版本（如 `qwen-audio-turbo`）目前仅提供免费体验，额度用完后不可调用且不支持付费。生产级应用强烈建议使用 `qwen-audio-3.1` 系列或 [Qwen-Omni](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) 作为替代。
> 2. **音色兼容性**：不同模型系列的音色不互通。例如，CosyVoice v3.5 系列不支持系统音色，必须先通过音色复刻或设计创建自定义音色 ID 后方可使用。
> 3. **连接复用**：在实时 ASR 场景中，同一 WebSocket 连接串行执行多个任务时，需确保上一个任务收到 `task-finished` 后再发起下一个 `run-task`，严禁并行运行多个任务。
> 4. **URL 有效期**：非实时 TTS 返回的音频 URL 有效期通常为 24 小时，需及时下载保存；过期后需重新合成。
> 5. **地域限制**：部分模型（如 Qwen-Audio-Live）仅支持华北2（北京）地域的业务空间专属域名，跨区域调用可能失败。

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
- [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)
- [CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-voice-list)
- [Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-list)
- [音色定制](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization)
- [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide)
- [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-model)
- [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-user-guide)
- [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/ssml-latex-user-guide)
- [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-understanding)
- [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-language-model)
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-high-concurrency-best-practices)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)


