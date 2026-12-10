# model experience speech and audio

百炼平台的语音与音频能力覆盖六大方向：语音识别（ASR）、语音合成（TTS）、音频理解、音频打标、音频生成和语音转语音（S2S）。各方向提供不同模型系列，支持实时流式与非实时文件两种处理模式，开发者可根据延迟要求、输入方式和业务场景选择对应模型与接入协议。

---

## 一、语音识别（ASR）

将音频中的语音转换为文本，支持多语言与中文方言、热词增强、文本润色、说话人分离等能力。详细模型选型参见 [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md)。

### 1.1 模型选型

| 类型 | 场景 | 推荐模型 | 说明 |
|------|------|----------|------|
| 实时 | 会议字幕、持续转写 | `qwen-audio-3.1-asr-flash-streaming` | 持续发送音频，返回中间结果与最终结果 |
| 实时 | 语音输入法、短段语音 | `qwen-audio-3.1-asr-flash-message` | 默认返回句子最终结果，可开启中间结果和文本润色 |
| 非实时 | ≤5 分钟短音频 | `qwen-audio-3.1-asr-flash` | 同步调用，可选 SSE 流式输出 |
| 非实时 | 长录音 / 后台转写 | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务，完成后下载结果文件；单文件≤12 小时、≤2 GB |

### 1.2 关键参数

- **`format`**：音频格式（wav、mp3、pcm 等），需与实际编码一致。
- **`sample_rate`**：采样率，常见 16000 Hz；8 kHz 电话音频需选择匹配模型。
- **`parameters.vocabulary`**：即时热词，JSON 对象 `{"词语": 权重}`，权重为整数，用于改善人名、品牌名等专有词汇识别。
- **预编译热词**：先创建热词列表获取 ID，识别时引用，适合跨请求复用的固定词库。
- **上下文增强**：将对话历史或业务说明作为上下文消息随音频传入，无需逐词设置权重。

准确率优化方法的完整说明参见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。

### 1.3 使用方式

**实时识别**通过 DashScope SDK 建立 WebSocket 连接，分块发送音频并接收回调结果。连接地址格式：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference
```

**非实时识别**通过 HTTP POST 一次提交完整音频（URL 或 Base64 Data URI）：

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen-audio-3.1-asr-flash",
    "input": {
      "messages": [{
        "role": "user",
        "content": [{"type": "input_audio", "input_audio": {"data": "<音频URL>"}}]
      }]
    },
    "parameters": {"format": "wav", "sample_rate": 16000}
  }'
```

### 1.4 最佳实践要点

- 使用 FFmpeg 统一音频格式：`ffmpeg -i input.mp3 -ac 1 -ar 16000 -sample_fmt s16 output.wav`
- 实时连接支持串行复用：同一 WebSocket 上完成一个 `task_id` 后可发起下一个，不可并行。
- 生产环境建议将音频托管到 OSS，通过 URL 提交，确保公网可达且有效期充足。

详见 [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md)。

---

## 二、语音合成（TTS）

将文本转换为语音，支持系统音色、音色复刻、音色设计，以及语速/情感/发音的精细控制。模型选型与合成方式详见 [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md)。

### 2.1 模型选型

| 场景 | 推荐模型 | 特点 |
|------|----------|------|
| 语音助手、实时对话、智能客服 | `qwen-audio-3.1-tts-flash` | 低延迟，支持指令控制、情感标签 |
| 有声书、影视配音、内容制作 | `qwen-audio-3.1-tts-plus` | 高音质与自然度，丰富表达控制 |

其他可用系列包括 CosyVoice（v3.5-flash/plus、v3-flash/plus、v2）和 Qwen-TTS（qwen3-tts-flash-realtime）。

> **注意**：`cosyvoice-v3.5-flash` 和 `cosyvoice-v3.5-plus` **不支持系统音色**，必须先通过音色复刻或音色设计创建自定义音色后才能调用。这与 cosyvoice-v3 及更早版本的行为不同。

### 2.2 合成方式

| 方式 | 文本输入 | 音频输出 | 适用场景 |
|------|----------|----------|----------|
| 非流式 | 一次完整文本 | 合成完成后返回完整音频 | 离线内容制作 |
| 单向流式 | 一次完整文本 | 边合成边分段返回 | 文本已就绪，尽早播放 |
| 双向流式 | 持续发送文本片段 | 边合成边分段返回 | 对接 LLM 的实时交互 |

### 2.3 关键参数

- **`voice`**：音色标识，必须属于当前 `model` 支持的音色列表，不能跨模型混用。
- **`format`** / **`sample_rate`**：输出音频格式与采样率，最高支持 48 kHz。
- **`instruction`**：自然语言指令，控制语速、情感、方言等（如 `"请讲上海话。"`）。
- **`enable_ssml`**：设为 `true` 启用 SSML 标记控制停顿、发音等。

### 2.4 音色定制

| 方式 | 输入 | 用途 |
|------|------|------|
| 系统音色 | 直接选择已有 voice 参数 | 快速集成 |
| 音色复刻 | 目标说话人的音频样本 | 品牌声音、个性化助手 |
| 音色设计 | 自然语言描述（如"沉稳的中年男性播音员"） | 无录音素材时创建新音色 |

复刻和设计音色在创建时绑定 `target_model`，**不能跨模型使用**。如需多个模型共用同一声音，须为每个模型分别创建。

音色设计示例（Python SDK）：

```python
designed = client.audio.voice_design.create(
    target_model="qwen-audio-3.1-tts-flash",
    voice_prompt="沉稳的中年男性播音员，音色低沉浑厚...",
    preview_text="各位听众朋友，大家好。",
    prefix="announcer",
    language_hints=["zh"],
)
voice_id = designed.voice_id  # 后续合成时传入此 ID
```

### 2.5 SSML 与 LaTeX

- **SSML** 支持模型：qwen-audio-3.1-tts-plus/flash、qwen-audio-3.0-tts-plus/flash、cosyvoice-v3.5/v3/v2 系列。仅限标注支持 SSML 的系统音色和复刻音色。WebSocket 调用时需设 `enable_ssml=true`，且只允许发送一次 `continue-task`。
- **LaTeX 公式朗读**仅 CosyVoice 系列支持，语种限中文。

详见 [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)。

### 2.6 非实时合成示例

```python
response = requests.post(
    'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer',
    headers={"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"},
    json={
        "model": "qwen-audio-3.1-tts-flash",
        "input": {
            "text": "你好，欢迎使用阿里云百炼。",
            "voice": "longanhuan_v3.1",
            "format": "wav",
            "sample_rate": 24000
        }
    },
)
audio_url = response.json()["output"]["audio"]["url"]  # 有效期 24 小时
```

流式输出时添加 Header `X-DashScope-SSE: enable`，音频片段通过 `output.audio.data`（Base64）逐段返回。

---

## 三、音频理解

通过提示词对录音进行分析，支持语音转写（ASR）、分角色转写（SD）、语音翻译（S2TT）和音频问答（AU）。

### 3.1 模型

- **`qwen-audio-3.1-understanding`**：当前推荐的音频理解模型，通过 multimodal-generation 接口调用，支持提示词驱动的多种分析任务。

> **注意**：旧版 `qwen-audio-turbo` / `qwen-audio-turbo-latest` 仅供免费体验，免费额度用完后不可调用且不支持付费。生产应用应使用 `qwen-audio-3.1-understanding` 或 Qwen-Omni 系列替代。详见 [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md)。

### 3.2 使用方式

通过 HTTP POST 提交音频 URL 和文本提示词：

```json
{
  "model": "qwen-audio-3.1-understanding",
  "input": {
    "messages": [{
      "role": "user",
      "content": [
        {"type": "text", "text": "语音转写："},
        {"type": "input_audio", "input_audio": {"data": "<音频URL>", "format": "wav"}}
      ]
    }]
  },
  "parameters": {"sample_rate": 16000}
}
```

可通过提示词指定转写语种、是否润色、是否归一化等要求。

---

## 四、音频打标

对录制好的音频/视频文件进行异步全要素标注，输出带时间戳的语音转写、说话人信息、音效、背景声及场景描述。

### 4.1 模型与限制

- **模型**：`qwen-audio-3.1-captioner`（华北2北京地域）
- **输入**：公网可下载的音频/视频 URL，≤2 GB，≤5 分钟，采样率≥8 kHz
- **支持格式**：aac、amr、avi、flac、flv、m4a、mkv、mov、mp3、mp4、mpeg、ogg、opus、wav、webm、wma、wmv
- **支持语种**：中文、英语、日语、韩语、法语、德语、西班牙语

### 4.2 使用方式

提交异步任务后轮询状态，完成后下载标注结果 JSON：

```python
body = {
    "model": "qwen-audio-3.1-captioner",
    "input": {"file_url": "<音频URL>"},
    "parameters": {"channel_id": [0]},
}
# POST .../services/audio/asr/transcription (Header: X-DashScope-Async: enable)
# 轮询 GET .../tasks/{task_id} 直到 SUCCEEDED
# 下载 transcription_url 获取标注结果
```

支持音轨分离（多人声音/歌声与伴奏），分离后的音轨保存在同一多声道 WAV 文件中。

---

## 五、音频生成

通过文本描述一次生成包含语音、音效和环境音的完整声音场景，适用于播客、有声书、广播剧和游戏场景音效。

与 TTS 的区别：TTS 将固定文本转为人声；音频生成围绕场景同时描述人物特征、台词内容和其他声音元素，生成综合性音频。

提示词中可详细描述说话人特征（性别、年龄、嗓音、语速）、情感变化、背景音效和停顿节奏。同一提示词多次生成结果可能不同。

详见 [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md)。

---

## 六、语音转语音（S2S）

端到端实时语音交互，单模型完成"语音输入→语音输出"，相比 ASR+LLM+TTS 的 Pipeline 方案具有更低延迟和更好的音频感知能力（语调、情绪等）。

### 6.1 模型选型

| 场景 | 推荐模型 | API |
|------|----------|-----|
| 语音助手 / 客服对话 | `qwen-audio-3.1-realtime-plus` | Realtime API |
| 成本敏感对话 | `qwen-audio-3.1-realtime-flash` | Realtime API |
| 实时对话 + 工具调用期间继续对话 | `qwen-audio-3.1-live` | Realtime API |
| 同声传译 / 直播翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 视频配音 / 播客翻译（文件模式） | `qwen3-livetranslate-flash` | Chat Completions |
| 实时音视频对话 | `qwen3.8-omni-flash-realtime` | Realtime API |

### 6.2 接入协议

Realtime API 提供三种接入方式：
- **WebSocket**：通用接入，事件驱动架构
- **WebRTC**：浏览器端直连
- **AOQ（AI over QUIC）**：弱网环境下更稳定的延迟、降噪与回声消除，移动端优先推荐

### 6.3 音频规格

| 方向 | 格式 | 规格 |
|------|------|------|
| 输入（客户端→服务端） | PCM | 16 kHz，16 bit，单声道 |
| 输出（服务端→客户端） | PCM | 24 kHz，16 bit，单声道 |

### 6.4 交互模式

`qwen-audio-3.1-realtime-plus/flash` 支持三种轮次检测模式：
- **`server_vad`**：声学 VAD，基于静音检测
- **`smart_turn_v2`**（推荐）：融合声学与语义理解判断轮次边界，无意义附和声不会打断对话
- **`push-to-talk`**：手动控制

`smart_turn` / `smart_turn_v2` 模式下支持**说话人增强**：传入目标用户预录音频后，可在双工对话中锁定目标说话人，屏蔽旁人声音。

### 6.5 Qwen-Audio-Live 的任务委派

`qwen-audio-3.1-live` 支持在工具调用期间继续与用户对话：
- **Client 模式**：前台模型将任务交给应用处理，应用回传结果
- **Responses 模式**：百炼调用配置的后台模型处理任务，结果自动交给前台模型

> **注意**：Qwen-Audio-Live 的旧 WebSocket 路径 `/api-ws/v1/realtime` 仍可使用但不再维护，应迁移到 `/api-ws/v1/live`。

### 6.6 附带能力

部分 S2S 模型支持 Function Calling、联网搜索和思考模式，可在语音对话中触发外部工具调用或实时信息检索。

---

## 七、通用注意事项

1. **地域与接入域名**：所有示例使用华北2（北京）地域，接入域名格式为 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，需替换为实际业务空间 ID。
2. **API Key**：在百炼控制台获取，配置到环境变量 `DASHSCOPE_API_KEY`。
3. **音色不可跨模型**：系统音色、复刻音色和设计音色均绑定特定模型，`voice` 与 `model` 不匹配时返回 `InvalidParameter` 错误。
4. **音频准备**：优先保证采集质量；使用 FFprobe 检查格式/采样率/声道，必要时用 FFmpeg 转换。
5. **HTTP 非流式音频 URL 有效期 24 小时**，需及时下载保存。
6. **SSML 不支持分段输入**，必须一次提交完整 SSML 文本。

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
- [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-model)
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
- [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)
- [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)
- [Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-list)
- [CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-voice-list)
- [音色定制](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization)
- [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-user-guide)
- [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide)
- [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/ssml-latex-user-guide)
- [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-understanding)
- [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-high-concurrency-best-practices)
- [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-language-model)
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)


