# voice customization api directory

本目录汇总百炼平台支持的音色定制（Voice Customization）相关 API，涵盖音色复刻（Voice Cloning）与音色设计（Voice Design）两大能力。所有接口均基于统一的 `voice-enrollment` 模型调用，通过 `input.action` 区分操作类型，并严格绑定目标语音合成模型（如 `qwen-audio-3.1-tts-plus` 或 `cosyvoice-v3.5-plus`）。开发者需先[获取 API Key](../../raw/model-api-reference/preparations/get-api-key.md)并配置业务空间专属域名，方可调用。

## 支持的模型与功能

当前支持两类音色定制方式：

- **音色复刻**：基于参考音频（WAV/MP3 等）提取声学特征，生成高保真复刻音色。支持模型包括：
  - Qwen-Audio-TTS 系列（`qwen-audio-3.x-tts-plus/flash`）
  - Qwen-Audio-Realtime 系列（`qwen-audio-3.x-realtime-plus/flash`）
  - CosyVoice 系列（`cosyvoice-v3/v3.5-plus/flash`）
  
  详细支持模型与地域分布见 [音色复刻 (raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)。

- **音色设计**：通过文本描述（`voice_prompt`）和预览文本（`preview_text`）生成全新音色，无需原始音频。仅支持 `qwen-audio-*` 和 `cosyvoice-*` 的 TTS 模型，不适用于 Realtime 模型。该能力在 [音色设计 API 参考 (raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 中完整定义。

> **注意**：文档 1 中列出的 `Qwen-Omni/Livetranslate` 和 `MiniMax` 链接已失效或迁移；其音色复刻能力**不再由百炼平台原生支持**。当前唯一受支持的复刻路径是 Qwen-Audio/CosyVoice 系列，旧 MiniMax 接口说明已归档至 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考 (raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) 的“旧版 MiniMax 复刻接口说明”小节，仅作兼容性参考。

## 关键参数

所有操作共用以下核心参数（位于 `input` 对象内）：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `action` | string | 是 | 操作类型：`create_voice`、`list_voice`、`query_voice`、`update_voice`、`delete_voice` |
| `target_model` | string | 创建/更新时必填 | 目标语音合成模型 ID，必须与后续 TTS 调用时一致，否则失败。取值范围见 [HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) |
| `prefix` | string | 创建时必填 | 音色名称前缀（10 字符内，仅字母数字），生成格式为 `{target_model}-{prefix}-{uuid}`（复刻）或 `{target_model}-vd-{prefix}-{uuid}`（设计） |

**音色复刻特有参数**（`create_voice`/`update_voice`）：
- `audio`（或兼容的 `url`）：参考音频，支持公网 URL 或 `data:audio/wav;base64,...` 格式。
- `language_hints`: `["zh"]` 等单元素数组，用于辅助语种识别（详见 [HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)）。
- `max_prompt_audio_length`: 浮点数（3.0–30.0），控制有效音频时长，默认 10.0。
- `enable_preprocess`: 布尔值，是否开启降噪/增强，默认 `false`。
- `enable_volume_normalization`: 字符串 `"true"`/`"false"`，是否音量归一化，默认 `"false"`。

**音色设计特有参数**（`create_voice`）：
- `voice_prompt`: 描述性文本（≤500 字符），如 `"沉稳的中年男性，音色低沉浑厚"`。
- `preview_text`: 用于生成预览音频的文本（15–200 字符），需与 `language_hints` 语种一致。
- `parameters.sample_rate` / `parameters.response_format`: 控制预览音频采样率（16k/24k/48k）与格式（pcm/wav/mp3）。

## 使用方式

### 1. 接口地址与鉴权
- **域名**：必须使用业务空间专属域名，格式为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/audio/tts/customization`，其中 `{WorkspaceId}` 和 `{region}`（如 `cn-beijing` 或 `ap-southeast-1`）需从控制台获取。
- **请求头**：
  - `Authorization: Bearer <your_api_key>`
  - `Content-Type: application/json`
- **SDK 初始化**：Python SDK 通过 `workspace` 和 `region` 参数指定；Java SDK 需预先设置 `Constants.baseHttpApiUrl`。两地域名 API Key **不互通**。

### 2. 主要操作示例（HTTP）
- **创建复刻音色**：
  ```bash
  curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
      "model": "voice-enrollment",
      "input": {
        "action": "create_voice",
        "target_model": "cosyvoice-v3.5-plus",
        "prefix": "myvoice",
        "audio": "https://example.com/ref.wav",
        "language_hints": ["zh"]
      }
    }'
  ```

- **创建设计音色**：
  ```bash
  curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
      "model": "voice-enrollment",
      "input": {
        "action": "create_voice",
        "target_model": "cosyvoice-v3.5-plus",
        "prefix": "announcer",
        "voice_prompt": "专业新闻播音员，语速适中，吐字清晰",
        "preview_text": "今日新闻头条，人工智能取得重大突破"
      }
    }'
  ```

- **查询列表/详情/更新/删除**：参见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) 中的对应章节。

### 3. SDK 封装
- **Python SDK**：使用 `client.audio.voices.create()` 等方法，参数名与 HTTP 一致（如 `target_model`, `prefix`, `url`），`enable_volume_normalization` 需通过 `extra_input` 传入。
- **Java SDK**：使用 `VoiceEnrollmentService` 类，`createVoice()` 接收 `targetModel`, `prefix`, `url`，扩展参数通过 `VoiceEnrollmentParam.builder().parameter("key", value)` 设置。

## 限制和注意事项

- **地域隔离**：华北2（北京）与新加坡地域的 Workspace ID 和 API Key **完全独立**，不可混用。
- **配额与计费**：Qwen-Audio-Realtime 复刻免费，但模型调用按目标模型计费；其他模型复刻与设计均计入配额。具体限额见 [声音复刻用户指南](../../raw/model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md)。
- **音频要求**：复刻音频需为清晰人声（无严重噪音/混响），时长建议 10–30 秒；设计模式无需音频。
- **状态流转**：新创建音色状态为 `DEPLOYING`，审核通过后变为 `OK`，方可用于合成；`UNDEPLOYED` 表示审核失败。
- **参数兼容性**：HTTP API 中 `url` 字段已标记为“将逐步废弃”，**强烈建议统一使用 `audio` 字段**。Java SDK 的 `createVoice` 方法签名仍保留 `url`，但 Python SDK 的 `create()` 已明确使用 `url` 参数（实际传输时映射为 `audio`），此差异属 SDK 层封装，不影响服务端逻辑。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)


