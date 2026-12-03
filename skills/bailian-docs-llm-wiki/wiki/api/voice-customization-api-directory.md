# voice customization api directory

本目录汇总百炼平台支持的语音音色定制能力，涵盖音色复刻（Voice Cloning）与音色设计（Voice Design）两类核心 API。所有接口均通过统一的 `audio/tts/customization` 端点提供，支持 HTTP 直调与 Python/Java SDK 两种使用方式，适用于 Qwen-Audio-TTS、Qwen-Audio-Realtime 和 CosyVoice 系列模型。

## 支持的模型/功能

当前支持两大类语音定制能力：

- **音色复刻（Voice Cloning）**：基于参考音频（3–30 秒）克隆目标说话人音色。支持模型包括：
  - `qwen-audio-3.1-tts-plus` / `qwen-audio-3.1-tts-flash` / `qwen-audio-3.0-tts-plus` / `qwen-audio-3.0-tts-flash`
  - `qwen-audio-3.1-realtime-plus` / `qwen-audio-3.1-realtime-flash` / `qwen-audio-3.0-realtime-plus` / `qwen-audio-3.0-realtime-flash`
  - `cosyvoice-v3-plus` / `cosyvoice-v3.5-plus` / `cosyvoice-v3.5-flash` / `cosyvoice-v3-flash`
  
  详细支持模型列表及地域分布见 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)。

- **音色设计（Voice Design）**：基于文本描述（如“沉稳的中年男性，音色低沉浑厚”）生成全新音色，无需参考音频。仅支持 `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash` 等 CosyVoice v3.5 系列模型，不适用于 Qwen-Audio-TTS/Realtime 模型。该能力在 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 中完整定义。

> **注意**：文档 6 中列出的 `Qwen-Omni/Livetranslate` 和 `MiniMax` 链接指向外部文档，**不属于本目录覆盖范围**；其 API 接口、参数和生命周期管理与本目录所述 `voice-enrollment` 模型不兼容，不可混用。

## 关键参数

所有操作（创建/查询/更新/删除）均通过 `input` 对象传递参数，核心字段如下：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `action` | string | 是 | 操作类型：`create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice` |
| `target_model` | string | 创建时必填 | 目标语音合成模型 ID，必须与后续 TTS 调用时一致，否则报错。例如 `cosyvoice-v3.5-plus` |
| `prefix` | string | 创建时必填；查询列表时可选 | 音色名称前缀（≤10 字符，仅字母数字），生成格式为 `{target_model}-{prefix}-{uuid}`（复刻）或 `{target_model}-vd-{prefix}-{uuid}`（设计） |
| `audio` 或 `url` | string | 创建/更新时必填 | 参考音频地址（复刻）：支持公网 URL 或 `data:audio/wav;base64,...` Data URI。<br>**注意**：`url` 为兼容旧参数，已标记为[逐步废弃](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)，请优先使用 `audio` |
| `voice_prompt` | string | 音色设计创建时必填 | 声音描述文本（中/英文，≤500 字符） |
| `preview_text` | string | 音色设计创建时必填 | 用于生成预览音频的文本（15–200 字符，中/英文） |
| `language_hints` | array[string] | 可选 | 语种提示数组（长度必须为 1），如 `["zh"]` 或 `["en"]`。若与实际音频/文本语种不符，系统自动忽略并检测。详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) 中的语言支持列表 |
| `max_prompt_audio_length` | float | 可选（复刻） | 参考音频最大处理时长（秒），范围 `[3.0, 30.0]`，默认 `10.0` |
| `enable_preprocess` | boolean | 可选（复刻） | 是否开启降噪/增强/音量规整，默认 `false`；嘈杂环境建议设为 `true` |
| `enable_volume_normalization` | string（HTTP） / boolean（SDK） | 可选（复刻） | 音量归一化开关，HTTP 传 `"true"`/`"false"`，Python SDK 传 `bool`，Java SDK 传 `String`。默认 `"false"` |

## 使用方式

### 接口地址
统一端点（需替换 `{WorkspaceId}`）：
- 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization`

> **重要**：务必使用业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），而非旧版 `dashscope.aliyuncs.com`。该要求在 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) 和 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) 中均被明确强调。

### 认证与请求头
- `Authorization`: `Bearer <your_api_key>`
- `Content-Type`: `application/json`

### SDK 快速入门
- **Python**：使用 `dashscope.Client(audio.voices)` 操作资源，示例见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- **Java**：使用 `VoiceEnrollmentService` 类，通过 `VoiceEnrollmentParam.builder()` 设置扩展参数，详见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)

## 限制和注意事项

- **配额与计费**：Qwen-Audio-Realtime 复刻音色创建免费，但模型调用按目标模型计费；Qwen-Audio-TTS/CosyVoice 创建与调用均计费。具体配额与费用见 [声音复刻用户指南](../../../../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md)。
- **音频要求**：参考音频需为清晰人声（无严重失真/混响/背景噪音），采样率建议 16–48 kHz，格式支持 WAV/MP3/FLAC。详细要求见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) 的“音频要求与费用”章节。
- **音色状态**：新创建音色初始状态为 `DEPLOYING`（审核中），成功后变为 `OK`；若失败则为 `UNDEPLOYED`。仅 `OK` 状态音色可用于语音合成。
- **地域隔离**：北京与新加坡地域的 Workspace ID 和 API Key **完全独立**，不可跨地域复用。
- **命名冲突**：同一 `target_model` + `prefix` 组合多次调用 `create()` 会生成不同音色（因 UUID 后缀唯一），不会覆盖已有音色。如需更新，请显式调用 `update_voice`。

## 来源文档

- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)


