# voice customization api directory

本目录汇总百炼平台支持的语音音色定制（Voice Customization）核心 API，涵盖音色复刻（Voice Cloning）与音色设计（Voice Design）两类能力。所有接口均基于 `voice-enrollment` 模型统一接入，支持通过 HTTP API、Python SDK 和 Java SDK 三种方式调用。开发者需先配置 Workspace ID 与对应地域的 API Key，并注意目标模型与音色的严格绑定关系。

## 支持的模型/功能

当前支持两大类语音定制能力：

- **音色复刻（Voice Cloning）**：基于参考音频（3–30 秒）提取并复刻原始说话人音色，适用于 Qwen-Audio-TTS、Qwen-Audio-Realtime 及 CosyVoice 系列模型。具体支持型号包括：  
  `qwen-audio-3.1-tts-plus`、`qwen-audio-3.1-tts-flash`、`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-tts-flash`、  
  `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.1-realtime-flash`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`、  
  `cosyvoice-v3-plus`、`cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-flash`。  
  详见 [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)。

- **音色设计（Voice Design）**：基于文本描述（如“沉稳的中年男性，音色低沉浑厚”）生成全新音色，并返回预览音频。仅支持 CosyVoice 与 Qwen-Audio-TTS 模型（不支持 Realtime），且 `target_model` 必须与 `voice_prompt` 语种一致。该能力在 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 中完整定义。

> **注意**：文档 1 中列出的 `Qwen-Omni/Livetranslate` 链接已失效（返回 404），且无对应原始文档支撑其音色复刻能力；MiniMax 接口已明确标注为“旧版”，[MiniMax HTTP API](https://help.aliyun.com/zh/model-studio/mini-clone-api) 文档亦未纳入本次结构化范围。因此，**当前生产环境仅推荐使用 Qwen-Audio/CosyVoice 复刻能力**，相关说明请参阅 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)。

## 关键参数

所有音色定制操作均通过 `voice-enrollment` 模型发起，核心参数如下：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target_model` | string | 是 | 驱动音色的目标模型 ID（如 `cosyvoice-v3.5-plus`）。**必须与后续 TTS/Realtime 调用时指定的模型完全一致**，否则合成失败。 |
| `prefix` | string | 是（创建时） | 音色名称前缀，仅限字母数字，≤10 字符。生成格式为 `{target_model}-{prefix}-{uuid}`（复刻）或 `{target_model}-vd-{prefix}-{uuid}`（设计）。 |
| `audio` / `url` | string | 是（复刻创建/更新） | 参考音频源：公网可访问 URL 或 Base64 Data URI（如 `data:audio/wav;base64,...`）。HTTP API 推荐用 `audio` 字段，`url` 已标记为兼容旧参数，将逐步废弃。 |
| `voice_prompt` | string | 是（设计创建） | 声音描述文本（中/英文，≤500 字符），用于生成音色特征。 |
| `preview_text` | string | 是（设计创建） | 用于生成预览音频的文本（中/英文，15–200 字符）。 |
| `language_hints` | array[string] | 否 | 语种提示数组，长度必须为 1（如 `["zh"]`）。影响音色语言特征提取，**设计场景下必须与 `preview_text` 语种一致**。 |
| `max_prompt_audio_length` | float | 否 | 复刻音频最大有效时长（秒），范围 [3.0, 30.0]，默认 10.0。 |
| `enable_preprocess` | boolean | 否 | 是否开启降噪/增强/音量规整预处理。嘈杂环境建议 `true`，安静环境建议 `false`（默认）。 |
| `enable_volume_normalization` | string（HTTP） / bool（SDK） | 否 | 音量归一化开关。HTTP 传 `"true"`/`"false"`，SDK 传 `True`/`False`。默认 `"false"`（HTTP）或 `False`（SDK）。 |

## 使用方式

### 接口地址
统一使用业务空间专属域名（**强烈推荐迁移**）：
- 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization`  
  `{WorkspaceId}` 需替换为控制台获取的真实 ID，各地域 API Key 不互通。

### 调用方式对比
| 操作 | HTTP API | Python SDK | Java SDK |
|--------|-----------|-------------|------------|
| **创建音色** | `POST /customization` + `input.action="create_voice"` + `input.audio` | `client.audio.voices.create(...)` | `VoiceEnrollmentService.createVoice(...)` |
| **查询列表** | `input.action="list_voice"` + `prefix`/`page_index`/`page_size` | `client.audio.voices.list(prefix=..., page_size=...)` | `VoiceEnrollmentService.listVoice(prefix, pageIndex, pageSize)` |
| **查询详情** | `input.action="query_voice"` + `input.voice_id` | `client.audio.voices.get(voice_id)` | `VoiceEnrollmentService.queryVoice(voice_id)` |
| **更新音色** | `input.action="update_voice"` + `input.voice_id` + `input.audio` | `client.audio.voices.update(voice_id, url=...)` | `VoiceEnrollmentService.updateVoice(voice_id, url)` |
| **删除音色** | `input.action="delete_voice"` + `input.voice_id` | `client.audio.voices.delete(voice_id)` | `VoiceEnrollmentService.deleteVoice(voice_id)` |

> **注意**：Java SDK 的 `VoiceEnrollmentParam.parameter()` 方法中 `enable_volume_normalization` 必须传字符串 `"true"`/`"false"`（见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)），而 Python SDK 对应参数为布尔类型 `enable_volume_normalization=True`（见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)）。二者行为一致，但类型不兼容，跨 SDK 迁移时需注意转换。

## 限制和注意事项

- **地域与鉴权**：华北2（北京）与新加坡地域的 Workspace ID 和 API Key **完全隔离**，不可混用。请求头必须携带 `Authorization: Bearer <your_api_key>`。
- **音色状态**：复刻音色创建后进入 `DEPLOYING` 状态，审核通过后变为 `OK` 才可使用；`UNDEPLOYED` 表示审核失败。设计音色无审核流程，创建即 `OK`。
- **配额与计费**：Qwen-Audio-Realtime 复刻免费，但模型调用按目标模型计费；Qwen-Audio-TTS/CosyVoice 复刻与设计均按次计费。详细配额见 [声音复刻用户指南](../../../../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#vc07_quota_h2)。
- **音频要求**：参考音频需为清晰人声（无严重失真/混响/背景噪音），采样率建议 16k/24k/48k Hz，格式支持 WAV/MP3/PCM。设计场景的 `preview_text` 语种必须与 `language_hints` 一致。
- **命名冲突**：同一 `target_model` + `prefix` 组合多次调用 `create` 将生成多个独立音色（ID 不同），不会覆盖。音色 ID 全局唯一，不可重用。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)


