# voice customization api directory

百炼平台的音色定制 API 提供两种创建自定义音色的方式：**音色复刻**（基于参考音频克隆音色）和**音色设计**（基于文本描述生成音色）。两者共用同一 HTTP 端点 `/api/v1/services/audio/tts/customization`，通过 `input.action` 区分操作类型。本文汇总支持的模型、关键参数、调用方式及注意事项，帮助开发者快速集成。

## 功能概览

| 功能 | 说明 | 详细文档 |
|------|------|----------|
| 音色复刻 | 上传参考音频，提取音色特征生成可复用的音色 ID | [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) |
| 音色设计 | 通过自然语言描述（如"沉稳的中年男性"）生成音色 | [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) |

音色复刻还支持 Qwen-Omni/Livetranslate 和 MiniMax 系列模型，具体参见[音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)目录页。

## 支持的模型

### 音色复刻目标模型

创建音色时通过 `target_model` 指定，后续合成时必须使用同一模型：

- **Qwen-Audio-TTS**：`qwen-audio-3.1-tts-plus`、`qwen-audio-3.1-tts-flash`、`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-tts-flash`
- **Qwen-Audio-Realtime**：`qwen-audio-3.1-realtime-plus`、`qwen-audio-3.1-realtime-flash`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`
- **CosyVoice**：`cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-plus`、`cosyvoice-v3-flash`

### 音色设计目标模型

同样通过 `target_model` 指定，支持 Qwen-Audio-TTS 和 CosyVoice 系列。

## 接口地址与鉴权

所有操作统一使用 POST 请求：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization   # 华北2（北京）
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization  # 新加坡
```

将 `{WorkspaceId}` 替换为百炼控制台中的业务空间 ID。请求头需包含：

- `Authorization: Bearer <your_api_key>`
- `Content-Type: application/json`

> **注意**：北京和新加坡地域的 API Key 不同，不可混用。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。

## 关键参数

### 公共参数

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 固定为 `voice-enrollment` |
| `input.action` | string | 是 | `create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice` |
| `input.target_model` | string | 创建时必选 | 目标合成模型，必须与后续调用一致 |
| `input.prefix` | string | 创建时必选 | 音色前缀，仅数字和英文字母，≤10 字符 |

### 音色复刻专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `input.audio` | string | 参考音频，支持公网 URL 或 Base64 Data URI |
| `input.language_hints` | array[string] | 语种提示，长度必须为 1，默认 `["zh"]` |
| `input.max_prompt_audio_length` | float | 参考音频最大时长（秒），范围 [3.0, 30.0]，默认 10.0 |
| `input.enable_preprocess` | boolean | 音频预处理（降噪/增强），默认 false |
| `input.enable_volume_normalization` | string | 音量归一化，取值 `"true"` / `"false"`，默认 `"false"` |

生成的音色 ID 格式：`{target_model}-{prefix}-{唯一标识}`

### 音色设计专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `input.voice_prompt` | string | 声音描述文本，中英文，≤500 字符 |
| `input.preview_text` | string | 预览文本，15–200 字符 |
| `input.language_hints` | array[string] | 语言倾向，仅支持 `zh` / `en`，须与 preview_text 语种一致 |
| `parameters.sample_rate` | int | 预览音频采样率：16000 / 24000 / 48000，默认 24000 |
| `parameters.response_format` | string | 预览音频格式：pcm / wav / mp3，默认 wav |

生成的音色 ID 格式：`{target_model}-vd-{prefix}-{唯一标识}`

> **注意**：音色复刻的 `language_hints` 支持多达 16 种语言（因模型而异），而音色设计仅支持中文和英文。两者的 `language_hints` 语义也不同——复刻用于辅助识别样本语种，设计用于指定生成音色的语言倾向。

## 使用方式

### HTTP API

详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。创建音色示例：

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
        "audio": "https://your-audio-url.wav",
        "language_hints": ["zh"]
    }
}'
```

### Python SDK

通过 `client.audio.voices` 资源管理音色生命周期：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

voice = client.audio.voices.create(
    target_model="qwen-audio-3.1-tts-plus",
    prefix="myvoice",
    url="https://your-audio-url.wav",
)
print(voice.voice_id)
```

完整方法列表：`create()` / `list()` / `get()` / `update()` / `delete()`。详见 [Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。

### Java SDK

通过 `VoiceEnrollmentService` 类操作，包路径 `com.alibaba.dashscope.audio.ttsv2.enrollment`：

```java
Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
VoiceEnrollmentService service = new VoiceEnrollmentService(apiKey);
Voice voice = service.createVoice(targetModel, prefix, fileUrl,
    VoiceEnrollmentParam.builder()
        .model("voice-enrollment")
        .parameter("language_hints", Arrays.asList("zh"))
        .build());
```

完整方法列表：`createVoice()` / `listVoice()` / `queryVoice()` / `updateVoice()` / `deleteVoice()`。详见 [Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

> **注意**：HTTP API 中参考音频字段已更名为 `audio`（兼容旧字段 `url`，`url` 将逐步废弃），但 Python SDK 和 Java SDK 的方法签名中仍使用 `url` 作为参数名。开发者在混合使用 HTTP 和 SDK 时需注意这一差异。

## 限制和注意事项

1. **模型绑定**：创建音色时指定的 `target_model` 必须与后续语音合成调用时的模型完全一致，否则合成失败。
2. **配额限制**：每次 `create_voice` 调用都会创建新音色，达到账号配额上限后无法继续创建。避免在循环或重试逻辑中重复创建。
3. **音频要求**：参考音频需满足格式和时长要求，具体见声音复刻用户指南。`max_prompt_audio_length` 控制预处理后实际使用的最大时长。
4. **地域隔离**：不同地域的 API Key、Workspace ID 和音色资源相互独立。使用不同 API（HTTP/SDK）管理同一音色时，须使用同一账号。
5. **音色设计无更新操作**：音色设计仅支持创建、查询列表、查询详情和删除，不支持 `update_voice`。如需调整，需删除后重新创建。
6. **`enable_preprocess` 适用范围**：该参数不适用于 `cosyvoice-v3-plus`，仅适用于 v3.5 系列、v3-flash 及 Qwen-Audio 系列。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)
- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)


