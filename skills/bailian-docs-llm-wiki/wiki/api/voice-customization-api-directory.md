# voice customization api directory

本目录汇总百炼平台支持的语音定制化能力，包括音色复刻（Voice Cloning）与音色设计（Voice Design）两类核心 API。所有接口均通过统一的 `/api/v1/services/audio/tts/customization` 端点提供，通过 `model="voice-enrollment"` 和 `input.action` 参数区分功能类型。开发者需使用业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`）并配置对应地域的 API Key。

## 支持的模型/功能

当前支持两大类语音定制能力：

- **音色复刻（Voice Cloning）**：基于用户提供的参考音频（WAV/MP3 等）提取并复刻特定人声特征。支持模型包括：
  - Qwen-Audio-TTS 系列：`qwen-audio-3.0-tts-plus`、`qwen-audio-3.1-tts-flash` 等
  - Qwen-Audio-Realtime 系列：`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.1-realtime-flash` 等
  - CosyVoice 系列：`cosyvoice-v3-plus`、`cosyvoice-v3.5-flash` 等  
  详细支持模型列表及地域限制见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

- **音色设计（Voice Design）**：基于文本描述（如“沉稳的中年男性”）生成全新音色，无需参考音频。仅支持 `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash` 等 CosyVoice v3.5 系列模型，不支持 Qwen-Audio-TTS/Realtime 模型。该能力在 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 中完整定义。

> **注意**：文档 1 中列出的 `Qwen-Omni/Livetranslate` 和 `MiniMax` 链接已过时或不属于本 API 目录范畴。`Qwen-Omni/Livetranslate` 为独立实时翻译服务，其音色能力不通过本 `voice-enrollment` 接口管理；`MiniMax` 复刻接口已明确标注为旧版并移至外部文档 [MiniMax HTTP API](https://help.aliyun.com/zh/model-studio/mini-clone-api)，不在本目录支持范围内。

## 关键参数

所有操作均需在请求体 `input` 对象中指定以下通用参数：

- `action`（必选）：操作类型，取值为 `create_voice`、`list_voice`、`query_voice`、`update_voice` 或 `delete_voice`。
- `target_model`（创建时必选）：目标语音合成模型 ID，必须与后续 TTS 调用时使用的模型严格一致。
- `prefix`（创建时必选）：音色名称前缀（仅数字/字母，≤10 字符），生成格式为 `{target_model}-{prefix}-{uuid}`（复刻）或 `{target_model}-vd-{prefix}-{uuid}`（设计）。

**音色复刻特有参数**（见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)）：
- `audio`（创建/更新时必选）：参考音频，支持公网 URL 或 `data:audio/wav;base64,...` Base64 Data URI。
- `language_hints`（可选）：语种提示数组（长度必须为 1），如 `["zh"]`、`["en"]`，用于提升特征提取准确率。
- `max_prompt_audio_length`（可选）：参考音频最大有效时长（秒），范围 `[3.0, 30.0]`，默认 `10.0`。
- `enable_preprocess`（可选）：是否开启降噪/增强等预处理，默认 `false`。
- `enable_volume_normalization`（可选）：是否开启音量归一化（字符串 `"true"`/`"false"`），默认 `"false"`。

**音色设计特有参数**（见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)）：
- `voice_prompt`（必选）：中文或英文的声音描述文本（≤500 字符）。
- `preview_text`（必选）：用于生成预览音频的文本（15–200 字符，中英文）。
- `parameters.sample_rate`（可选）：预览音频采样率（16000/24000/48000 Hz），默认 `24000`。
- `parameters.response_format`（可选）：预览音频格式（`pcm`/`wav`/`mp3`），默认 `wav`。

## 使用方式

### 1. 基础配置
- 获取对应地域的 API Key 并设置环境变量 `DASHSCOPE_API_KEY`。
- 在 SDK 或 HTTP 请求中配置业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`），**强烈建议迁移**以获得更优性能和稳定性（[Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) 和 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) 均强调此迁移要求）。

### 2. API 调用示例（HTTP）
```bash
# 创建复刻音色（华北2北京）
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
        "model": "voice-enrollment",
        "input": {
          "action": "create_voice",
          "target_model": "cosyvoice-v3.5-plus",
          "prefix": "myclone",
          "audio": "https://example.com/ref.wav",
          "language_hints": ["zh"]
        }
      }'

# 创建设计音色（华北2北京）
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
        "model": "voice-enrollment",
        "input": {
          "action": "create_voice",
          "target_model": "cosyvoice-v3.5-plus",
          "prefix": "mydesign",
          "voice_prompt": "温柔知性的年轻女性",
          "preview_text": "你好，很高兴认识你"
        },
        "parameters": {"sample_rate": 24000}
      }'
```

### 3. SDK 快速上手
- **Python SDK**：使用 `client.audio.voices.create()` 等方法，参数与 HTTP 一致（详见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)）。
- **Java SDK**：使用 `VoiceEnrollmentService` 类及其 `createVoice()` 等方法，通过 `VoiceEnrollmentParam.builder()` 设置扩展参数（详见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)）。

## 限制和注意事项

- **地域与密钥隔离**：华北2（北京）与新加坡地域的 Workspace ID 和 API Key **完全独立**，不可混用。调用前务必确认地域配置（所有原始文档均强调此点）。
- **配额与计费**：Qwen-Audio-Realtime 复刻创建免费，但模型调用按目标模型计费；其他模型创建与调用均计入配额。具体配额与计费规则见用户指南（文档 2 中提及）。
- **音频要求**：复刻参考音频需清晰、安静、无明显失真。推荐时长 10–30 秒，避免背景音乐/噪音。设计音色无音频输入要求。
- **状态流转**：复刻音色创建后需审核，状态为 `DEPLOYING`（处理中）→ `OK`（可用）或 `UNDEPLOYED`（失败）。设计音色无审核流程，创建即 `OK`。
- **参数兼容性**：`url` 参数在复刻 API 中已标记为“将逐步废弃”，请优先使用 `audio` 字段（文档 2 明确说明）。
- **语言支持差异**：不同模型支持的语言范围不同（如 CosyVoice v3-plus 不支持 `pt`/`th`/`id`/`vi`），务必查阅各模型对应的支持列表（文档 2 和文档 4 均提供完整对照表）。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)


