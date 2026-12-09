# model experience speech and audio

百炼平台的语音与音频能力覆盖六大方向：语音识别（ASR）、语音合成（TTS）、音频理解、音频打标、音频生成和语音转语音（S2S）。各方向提供不同模型系列，支持实时流式和非实时文件两种处理模式，开发者可根据延迟要求、音频输入方式和业务场景选择合适的模型与接入协议。

---

## 功能总览

| 方向 | 核心能力 | 推荐模型系列 |
|------|----------|-------------|
| 语音识别 | 实时/非实时转写、多语言方言、热词、说话人分离 | Qwen-Audio-3.1-ASR |
| 语音合成 | 文本转语音、音色复刻/设计、SSML、情感控制 | Qwen-Audio-3.1-TTS / CosyVoice |
| 音频理解 | 基于提示词的音频问答、分角色转写、声音事件定位 | qwen-audio-3.1-understanding |
| 音频打标 | 异步全要素标注（语音+音效+环境声+时间戳） | qwen-audio-3.1-captioner |
| 音频生成 | 文本描述生成多人对话、播客、音效场景 | — |
| 语音转语音 | 端到端实时语音对话、同传翻译、工具调用 | Qwen-Audio-Realtime / Live |

详细功能目录参见 [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md)。

---

## 语音识别（ASR）

### 模型选型

根据音频输入方式选择模型，推荐使用 Qwen-Audio 3.1 系列：

| 类型 | 场景 | 模型 ID | 特点 |
|------|------|---------|------|
| 实时-持续转写 | 会议记录、实时字幕 | `qwen-audio-3.1-asr-flash-streaming` | 返回中间结果与最终结果 |
| 实时-短段输入 | 语音输入法、语音消息 | `qwen-audio-3.1-asr-flash-message` | 默认返回句子最终结果，可开启润色 |
| 非实时-短音频 | ≤5 分钟录音 | `qwen-audio-3.1-asr-flash` | 同步调用，可选 SSE 流式输出 |
| 非实时-长音频 | 长录音、后台转写 | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务，≤12 小时 / ≤2 GB |

完整模型能力对比参见 [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md)。

### 关键参数

**实时识别（WebSocket）**：

```java
RecognitionParam param = RecognitionParam.builder()
    .apiKey(System.getenv("DASHSCOPE_API_KEY"))
    .model("qwen-audio-3.1-asr-flash-streaming")
    .format("wav")
    .sampleRate(16000)
    .build();
```

**非实时识别（HTTP）**：

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "model": "qwen-audio-3.1-asr-flash",
  "input": {
    "messages": [{"role": "user", "content": [
      {"type": "input_audio", "input_audio": {"data": "<音频URL或Base64>"}}
    ]}]
  },
  "parameters": {"format": "wav", "sample_rate": "16000"}
}'
```

### 准确率优化

三种增强方式可按需组合：

| 方式 | 适用情况 | 使用方法 |
|------|----------|----------|
| 即时热词 | 随请求变化的少量术语 | `parameters.vocabulary` 传入 `{"词语": 权重}` |
| 预编译热词 | 跨请求复用的业务词库 | 先创建热词列表，识别时引用列表 ID |
| 上下文增强 | 已有对话历史或业务说明 | 将相关文本作为上下文消息随音频传入 |

详见 [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)。

### 连接复用

Qwen-Audio-ASR-Message/Streaming 支持在同一 WebSocket 连接上串行复用：`run-task` → 发送音频 → `finish-task` → 等待 `task-finished` → 新 `task_id` 发起下一任务。同一连接不可并行运行多个任务。

---

## 语音合成（TTS）

### 模型选型

| 需求 | 推荐模型 | 说明 |
|------|----------|------|
| 低延迟交互（语音助手、客服） | `qwen-audio-3.1-tts-flash` | 支持系统音色、复刻、设计、指令控制 |
| 高音质内容制作（有声书、配音） | `qwen-audio-3.1-tts-plus` | 侧重自然度和细节表现 |

CosyVoice 系列（v3.5-flash/plus、v3-flash/plus、v2）也可用于合成，但 v3.5 版本**不提供系统音色**，必须先通过音色复刻或设计创建音色。

### 合成方式

| 方式 | 文本输入 | 音频输出 | 典型场景 |
|------|----------|----------|----------|
| 非流式 | 一次完整文本 | 合成完成后返回完整音频 | 离线内容制作 |
| 单向流式 | 一次完整文本 | 边合成边分段返回 | 文本已就绪，尽早播放 |
| 双向流式 | 持续发送文本片段 | 边合成边分段返回 | 对接大模型的实时交互 |

非实时合成通过 HTTP 调用，实时合成通过 WebSocket 调用。详见 [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md)。

### 快速调用示例（非实时 HTTP）

```python
import os, requests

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
audio_url = response.json()["output"]["audio"]["url"]
# URL 有效期 24 小时，需及时下载
```

流式输出时添加 Header `"X-DashScope-SSE": "enable"`，返回的 `output.audio.data` 为 Base64 编码音频片段。

### 音色体系

- **系统音色**：直接通过 `voice` 参数指定，如 `longanhuan_v3.1`、`Cherry`、`Serena` 等。不同模型系列的音色不可混用。
- **音色复刻**：提供目标说话人音频样本，创建绑定到 `target_model` 的自定义音色。
- **音色设计**：通过自然语言描述（`voice_prompt`）创建音色，无需音频样本。

> **注意**：复刻音色和设计音色在创建时绑定到 `target_model`，不能跨模型使用。如需多个模型使用同一声音，须为每个模型分别创建音色。

### SSML 与 LaTeX

- SSML 支持模型：qwen-audio-3.1-tts-plus/flash、cosyvoice-v3.5/v3/v2 系列
- 使用时需设置 `enable_ssml: true`，且 SSML 文本必须一次完整提交，不支持分段输入
- LaTeX 公式朗读仅 CosyVoice 系列支持，仅限中文

### 表现力控制

- **指令控制**（`instruction` 字段）：自然语言调整语速、情感、方言
- **情感与富语言标签**：在文本中插入标签控制表达
- **Markdown 过滤**：自动将表格等结构转为适合朗读的内容

---

## 音频理解

模型 `qwen-audio-3.1-understanding` 通过提示词驱动，支持分角色转写、内容描述、问答和声音事件定位。

**输入限制**：
- 单次一个音频文件（URL 或 Base64）
- 时长 ≤10 分钟，大小 ≤2 GB
- 当前仅支持单轮交互

**调用方式**：HTTP POST，与非实时 ASR 共用 multimodal-generation 端点，通过 `messages` 中的 `text` 字段传入分析指令。

> **注意**：旧版 `qwen-audio-turbo` 模型仅供免费体验（10 万 Token），额度用完不可调用且不支持付费。生产应用应使用 `qwen-audio-3.1-understanding` 或 Qwen-Omni 替代。

---

## 音频打标

模型 `qwen-audio-3.1-captioner` 对音视频文件进行异步全要素标注，输出带毫秒级时间戳的语音、音效、背景声及场景描述。

**输入限制**：
- 公网可下载的文件 URL
- 大小 ≤2 GB，时长 ≤5 分钟
- 采样率 ≥8 kHz
- 支持语种：中、英、日、韩、法、德、西

**调用方式**：异步 HTTP，Header 添加 `"X-DashScope-Async": "enable"`，提交后轮询任务状态，完成后从 `transcription_url` 下载 JSON 结果。

---

## 音频生成

通过详细的文本描述一次生成包含语音、音效和环境音的完整声音场景，适用于播客、有声书、广播剧和游戏配音。提示词中可指定多个角色的声音特征、语气变化和背景声。

与 TTS 的区别：TTS 将固定文本转为人声；音频生成围绕场景同时描述人物和其他声音元素。

---

## 语音转语音（S2S）

### 架构选择

| 路线 | 优势 | 适用场景 |
|------|------|----------|
| S2S 单模型 | 低延迟、端到端感知语调情绪 | 实时对话、语音助手 |
| Pipeline（ASR+LLM+TTS） | 各阶段可独立选最优模型 | 需要精细控制各环节 |

### 模型选型

| 场景 | 推荐模型 | API |
|------|----------|-----|
| 语音助手/客服 | `qwen-audio-3.1-realtime-plus` | Realtime API |
| 成本敏感对话 | `qwen-audio-3.1-realtime-flash` | Realtime API |
| 对话中委派任务 | `qwen-audio-3.1-live` | Realtime API |
| 同声传译/直播翻译 | `qwen3.8-livetranslate-flash-realtime` | Realtime API |
| 视频配音/播客翻译 | `qwen3-livetranslate-flash` | Chat Completions |

详见 [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md)。

### Qwen-Audio-Realtime 关键特性

- **接入协议**：WebSocket、WebRTC、AOQ（客户端优先推荐 AOQ，弱网表现更好）
- **交互模式**：声学 VAD（`server_vad`）、语义轮次（`smart_turn_v2`，推荐）、手动控制（push-to-talk）
- **说话人增强**：传入目标用户预录音频，可在双工对话中锁定目标说话人
- **Function Calling + 联网搜索**：可同时启用
- **音频规格**：输入 PCM 16kHz/16bit/单声道，输出 PCM 24kHz/16bit/单声道

### Qwen-Audio-Live 关键特性

前台模型负责语音对话，遇到需要调用业务接口的任务时可委派给应用（Client 模式）或后台模型（Responses 模式），委派期间继续与用户对话。

> **注意**：Qwen-Audio-Live 旧 WebSocket 路径 `/api-ws/v1/realtime` 仍可用但不再维护，应迁移到 `/api-ws/v1/live`。

---

## 通用使用方式

### 前置准备

1. 在百炼控制台获取 API Key，配置环境变量 `DASHSCOPE_API_KEY`
2. 获取业务空间 ID（`{WorkspaceId}`），用于构造接入域名
3. 安装 DashScope SDK（Python ≥2.0.1，Java ≥2.20.3）或直接使用 HTTP/WebSocket

### 接入域名格式

- HTTP：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...`
- WebSocket：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`

### 音频准备建议

```bash
# 检查音频格式
ffprobe -v error -show_entries format=format_name \
  -show_entries stream=codec_name,sample_rate,channels \
  -of default=noprint_wrappers=1 input.mp3

# 统一转为 16kHz 单声道 WAV
ffmpeg -i input.mp3 -ac 1 -ar 16000 -sample_fmt s16 output.wav
```

---

## 限制与注意事项

| 项目 | 限制 |
|------|------|
| 非实时 ASR 长音频 | ≤12 小时、≤2 GB |
| 音频理解 | ≤10 分钟、≤2 GB、单轮交互 |
| 音频打标 | ≤5 分钟、≤2 GB、采样率 ≥8 kHz |
| TTS 非流式音频 URL | 有效期 24 小时 |
| 音色跨模型 | 不允许，需为每个 target_model 分别创建 |
| SSML 分段输入 | 不支持，必须一次完整提交 |
| cosyvoice-v3.5 系统音色 | 不提供，必须先复刻或设计 |
| qwen-audio-turbo | 仅免费体验，额度耗尽不可付费续用 |

> **注意**：`qwen-audio-turbo` / `qwen-audio-turbo-latest` 文档标注为仅供免费体验且不

## 来源文档

- [语音](../../raw/model-user-guide/model-experience/speech-and-audio.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-and-audio)
- [语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition)
- [语音识别概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md) · [官网](https://help.aliyun.com/zh/model-studio/asr-model)
- [实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition-user-guide)
- [非实时语音识别](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-speech-recognition-user-guide)
- [提升识别准确率](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) · [官网](https://help.aliyun.com/zh/model-studio/improve-asr-accuracy)
- [语音识别最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-recognition/speech-recognition-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-best-practices)
- [实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-user-guide)
- [语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis)
- [语音合成概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-model)
- [非实时语音合成](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-user-guide)
- [音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-voice-list)
- [Qwen-Audio-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-voice-list)
- [CosyVoice音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-voice-list)
- [音色定制](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization)
- [Qwen-TTS音色列表](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-voice-list)
- [音色复刻](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-cloning-user-guide)
- [语音合成最佳实践](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/tts-high-concurrency-best-practices)
- [SSML 与 LaTeX](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/ssml-latex-user-guide)
- [音色设计](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-user-guide)
- [音频理解（Qwen-Audio）](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding/audio-language-model.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-language-model)
- [音频打标](../../raw/model-user-guide/model-experience/speech-and-audio/audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-tagging)
- [音频理解](../../raw/model-user-guide/model-experience/speech-and-audio/audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-understanding)
- [音频生成](../../raw/model-user-guide/model-experience/speech-and-audio/audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation)
- [语音转语音概述](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/s2s-model.md) · [官网](https://help.aliyun.com/zh/model-studio/s2s-model)
- [语音转语音](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-to-speech)
- [Qwen-Audio-Realtime](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-user-guides)
- [Qwen-Audio-Live](../../raw/model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live)


