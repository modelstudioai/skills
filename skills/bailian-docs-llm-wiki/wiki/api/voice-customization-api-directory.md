# voice customization api directory

本目录汇总百炼平台支持的音色定制（Voice Customization）相关 API，涵盖音色复刻（Voice Cloning）与音色设计（Voice Design）两大能力。所有接口均基于统一的 `voice-enrollment` 模型调用，通过 `action` 参数区分操作类型，并严格绑定目标语音合成模型（如 `qwen-audio-3.1-tts-plus` 或 `cosyvoice-v3.5-plus`）。开发者需使用业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`）并配置对应地域的 API Key。

## 支持的模型/功能

当前支持两类音色定制方式：

- **音色复刻**：基于参考音频生成高度相似的个性化音色，适用于 Qwen-Audio-TTS、Qwen-Audio-Realtime 和 CosyVoice 系列模型。具体支持型号详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) 中“点击查看各模型支持的语言”小节。
- **音色设计**：通过文本描述（`voice_prompt`）和预览文本（`preview_text`）生成全新音色，仅支持 CosyVoice 和部分 Qwen-Audio-TTS 型号（如 `cosyvoice-v3.5-plus`），不依赖原始音频输入。该能力在 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 中定义。

> **注意**：文档 1 中列出的 `Qwen-Omni/Livetranslate` 和 `MiniMax` 链接已失效或迁移；其复刻能力实际已统一归入 `voice-enrollment` 接口体系，旧版 MiniMax 接口说明已明确标记为“旧版”，应以 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) 为准。

## 关键参数

所有操作共用以下核心参数：

- `model`: 固定为 `"voice-enrollment"`。
- `input.action`: 必填，取值为 `create_voice`、`list_voice`、`query_voice`、`update_voice` 或 `delete_voice`。
- `target_model`: 创建/更新时必填，指定驱动该音色的语音合成模型（如 `"qwen-audio-3.1-tts-plus"`），必须与后续 TTS 调用时的模型完全一致。
- `prefix`: 创建时必填，音色名称前缀（仅字母数字，≤10 字符），生成格式为 `{target_model}-{prefix}-{uuid}`；查询列表时可选，用于前缀筛选。

音色复刻特有参数：
- `audio`: 创建/更新时必填（若未传 `url`），支持公网 URL 或 `data:audio/wav;base64,...` 格式 Base64 Data URI。
- `language_hints`: 数组，长度必须为 1（如 `["zh"]`），用于辅助语种识别。
- `max_prompt_audio_length`: 浮点数，参考音频最大处理时长（秒），范围 `[3.0, 30.0]`，默认 `10.0`。
- `enable_preprocess`: 布尔值，是否开启降噪/增强等预处理，默认 `false`。
- `enable_volume_normalization`: 字符串 `"true"` 或 `"false"`，是否开启音量归一化，默认 `"false"`。

音色设计特有参数（仅 `create_voice`）：
- `voice_prompt`: 必填，中文或英文描述（≤500 字符），如 `"沉稳的中年男性，音色低沉浑厚"`。
- `preview_text`: 必填，用于生成预览音频的文本（15–200 字符），语种须与 `language_hints` 一致。
- `parameters.sample_rate`: 整数，预览音频采样率（16000/24000/48000），默认 `24000`。
- `parameters.response_format`: 字符串，预览音频格式（`pcm`/`wav`/`mp3`），默认 `"wav"`。

## 使用方式

### HTTP API
- **接口地址**：统一为 `POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/audio/tts/customization`，其中 `{WorkspaceId}` 需替换为控制台获取的真实 ID，`{region}` 为 `cn-beijing` 或 `ap-southeast-1`。
- **请求头**：`Authorization: Bearer <your_api_key>` 和 `Content-Type: application/json`。
- **示例（创建复刻音色）**：
  ```bash
  curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
      "model": "voice-enrollment",
      "input": {
        "action": "create_voice",
        "target_model": "qwen-audio-3.1-tts-plus",
        "prefix": "myvoice",
        "audio": "https://example.com/ref.wav",
        "language_hints": ["zh"]
      }
    }'
  ```

### SDK
- **Python SDK**：使用 `client.audio.voices.create()` 等方法，通过 `workspace` 和 `region` 参数指定地域。详细用法见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。
- **Java SDK**：使用 `VoiceEnrollmentService` 类，需预先设置 `Constants.baseHttpApiUrl`。详细用法见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

> **注意**：文档 4 和文档 5 中 Java/Python SDK 的 `url` 参数与文档 3 HTTP API 的 `audio` 参数语义完全一致，且均兼容 URL 和 Data URI；文档 3 明确说明 `url` 参数将逐步废弃，SDK 文档虽未同步标注，但应遵循 `audio` 优先原则，避免未来兼容性风险。

## 限制和注意事项

- **地域隔离**：华北2（北京）与新加坡地域的 Workspace ID 和 API Key **完全独立**，不可混用。SDK 初始化或 HTTP 请求必须匹配对应地域的域名和密钥。
- **配额与计费**：Qwen-Audio-Realtime 复刻音色创建免费，但后续模型调用按目标模型计费；其他模型创建即计费。具体配额与费用见 [声音复刻用户指南](../../../../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#vc07_quota_h2)。
- **音色状态**：新创建音色初始状态为 `DEPLOYING`（审核中），仅当状态变为 `OK` 后方可用于语音合成。状态为 `UNDEPLOYED` 表示审核失败。
- **音频要求**：复刻参考音频需清晰、无严重噪音，时长建议 10–30 秒。使用 `enable_preprocess: true` 可提升嘈杂环境下的效果。
- **命名冲突**：同一 `target_model` + `prefix` 组合多次调用 `create_voice` 会生成多个不同 `voice_id` 的音色，不会覆盖。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)


