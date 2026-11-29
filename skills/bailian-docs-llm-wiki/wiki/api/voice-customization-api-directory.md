# voice customization api directory

本目录汇总百炼平台支持的音色定制化 API，涵盖音色复刻（基于参考音频）与音色设计（基于文本描述）两大能力。所有接口均通过统一的 `/api/v1/services/audio/tts/customization` 端点提供，使用 `model=voice-enrollment` 进行区分。开发者需先[获取 API Key](../../raw/model-api-reference/preparations/get-api-key.md) 并配置对应地域的 Workspace ID。

## 支持的模型/功能

当前支持两类音色定制方式：

- **音色复刻（Voice Cloning）**：基于用户提供的参考音频（WAV/MP3 等）提取声学特征，生成高保真复刻音色。适用于 Qwen-Audio-TTS、Qwen-Audio-Realtime 和 CosyVoice 系列模型。详细支持模型列表及对应语言见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md#accordion-点击查看各模型支持的语言)。
- **音色设计（Voice Design）**：仅通过文本提示（如“沉稳的中年男性，音色低沉浑厚”）和预览文本生成全新音色，无需原始音频。目前仅支持 CosyVoice 和部分 Qwen-Audio-TTS 模型，具体能力参见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)。

> **注意**：文档 1 中列出的 `Qwen-Omni/Livetranslate` 和 `MiniMax` 链接已失效或迁移；其复刻能力已整合至统一 `voice-enrollment` 接口，旧版 MiniMax 接口说明已归档，详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-mm-endpoint)。

## 关键参数

所有操作均通过 `input` 对象传递参数，核心字段如下：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `action` | string | 是 | 操作类型：`create_voice`、`list_voice`、`query_voice`、`update_voice`、`delete_voice` |
| `target_model` | string | 创建时必填 | 目标语音合成模型 ID（如 `cosyvoice-v3.5-plus`），必须与后续 TTS 调用时一致 |
| `prefix` | string | 创建时必填 | 音色名称前缀（≤10 字符，仅限字母数字），生成格式为 `{target_model}-{prefix}-{id}`（复刻）或 `{target_model}-vd-{prefix}-{id}`（设计） |
| `audio`（复刻） / `voice_prompt` + `preview_text`（设计） | string | 复刻创建时必填（`audio`）；设计创建时必填（`voice_prompt` & `preview_text`） | 复刻：参考音频 URL 或 `data:audio/wav;base64,...`；设计：声音描述文本（≤500 字符）和预览文本（15–200 字符） |
| `language_hints` | array[string] | 否 | 语种提示（如 `["zh"]`），长度必须为 1；对复刻和设计均有效，但设计场景下需与 `preview_text` 语种一致 |
| `max_prompt_audio_length` | float | 复刻创建时可选 | 参考音频最大处理时长（秒），范围 [3.0, 30.0]，默认 10.0 |
| `enable_preprocess` | boolean | 复刻创建时可选 | 是否开启降噪/增强等预处理，默认 `false` |
| `enable_volume_normalization` | string（HTTP） / boolean（SDK） | 复刻创建时可选 | 音量归一化开关，取值 `"true"`/`"false"`（HTTP）或 `true`/`false`（SDK），默认 `"false"` |

## 使用方式

### 接口地址
统一端点：`POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/audio/tts/customization`  
- 华北2（北京）：`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`  
- 新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`  
> **重要**：务必使用业务空间专属域名（而非旧版 `dashscope.aliyuncs.com`），以获得最佳性能与稳定性，详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-url)。

### SDK 支持
官方提供 Python 和 Java SDK 封装，简化调用：
- **Python SDK**：通过 `client.audio.voices.create()` 等方法操作，支持 `url`（含 Data URI）、`language_hints` 等参数，详见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。
- **Java SDK**：通过 `VoiceEnrollmentService` 类调用，`customParam` 支持 Builder 模式设置扩展参数，详见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

## 限制和注意事项

- **地域隔离**：华北2（北京）与新加坡地域的 API Key 和 Workspace ID **完全独立**，不可混用。
- **配额与计费**：Qwen-Audio-Realtime 复刻创建免费，但模型调用按目标模型计费；其他模型创建与调用均计入配额。具体限额见 [声音复刻用户指南](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#vc07_quota_h2)。
- **音色状态**：复刻音色创建后需审核，状态为 `DEPLOYING`（处理中）、`OK`（可用）或 `UNDEPLOYED`（失败）；设计音色无审核流程，创建即 `OK`。
- **音频要求**：复刻参考音频建议为 10–30 秒清晰人声（无背景音乐/噪音），采样率 16k/24k/48k Hz，单声道 WAV 格式优先。
- **参数兼容性**：`url` 参数在 HTTP API 中仍兼容，但已标记为“逐步废弃”，请优先使用 `audio` 字段；`enable_volume_normalization` 在 Python SDK 中为 `bool` 类型，在 HTTP API 中为字符串 `"true"`/`"false"`，使用时需注意类型差异。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)


