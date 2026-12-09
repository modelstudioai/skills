# voice customization api directory

百炼平台的音色定制 API 提供两类能力：**音色复刻**（基于参考音频克隆音色）和**音色设计**（基于文本描述生成音色）。两者共用同一 HTTP 端点，通过 `input.action` 和请求参数区分操作类型。本页汇总各接口的模型支持、关键参数、调用方式及注意事项，供开发者快速查阅。

---

## 功能与支持模型

### 音色复刻

通过上传参考音频提取音色特征，生成可用于语音合成的自定义音色。详见 [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)。

支持的模型系列：

| 系列 | 代表模型 | 说明 |
|------|---------|------|
| Qwen-Audio-TTS | qwen-audio-3.1-tts-plus/flash, qwen-audio-3.0-tts-plus/flash | 语音合成 |
| Qwen-Audio-Realtime | qwen-audio-3.1-realtime-plus/flash, qwen-audio-3.0-realtime-plus/flash | 实时语音对话 |
| CosyVoice | cosyvoice-v3.5-plus/flash, cosyvoice-v3-plus/flash | 语音合成 |
| Qwen-Omni/Livetranslate | — | 独立接口，参见官方文档 |
| MiniMax | — | 独立接口，参见官方文档 |

Qwen-Audio/CosyVoice 系列提供 HTTP API、Python SDK、Java SDK 三种接入方式，详见 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)。

### 音色设计

通过自然语言描述（如"沉稳的中年男性，音色低沉浑厚"）生成全新音色，无需参考音频。支持 Qwen-Audio-TTS 和 CosyVoice 模型。详见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)。

---

## 统一接口地址

所有音色定制操作使用同一端点：

```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/services/audio/tts/customization
```

| 地域 | region 值 |
|------|-----------|
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |

将 `{WorkspaceId}` 替换为百炼控制台中的业务空间 ID。**不同地域的 API Key 不通用**。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。

---

## 关键参数

### 公共参数

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 固定为 `voice-enrollment` |
| `input.action` | string | 是 | 操作类型：`create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice` |
| `input.target_model` | string | 创建时必选 | 目标模型 ID，必须与后续合成调用一致 |
| `input.prefix` | string | 创建时必选 | 音色前缀，仅数字和英文字母，≤10 字符 |

### 音色复刻专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `input.audio` | string | 参考音频 URL 或 Base64 Data URI |
| `input.language_hints` | array[string] | 语种提示，长度必须为 1，默认 `["zh"]` |
| `input.max_prompt_audio_length` | float | 参考音频最大时长（秒），范围 [3.0, 30.0]，默认 10.0 |
| `input.enable_preprocess` | boolean | 音频预处理（降噪/增强），默认 false |
| `input.enable_volume_normalization` | string | 音量归一化，取值 `"true"` / `"false"`，默认 `"false"` |

完整参数定义见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

> **注意**：HTTP API 中 `enable_volume_normalization` 类型为 **string**（`"true"`/`"false"`），而 Python SDK 中对应参数类型为 **bool**（`True`/`False`），通过 `extra_input` 字典传入。跨接口使用时需注意类型差异。

### 音色设计专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `input.voice_prompt` | string | 声音描述文本，中英文，≤500 字符 |
| `input.preview_text` | string | 预览文本，15–200 字符 |
| `input.language_hints` | array[string] | 仅支持 `zh`/`en`，须与 preview_text 语种一致 |
| `parameters.sample_rate` | int | 预览音频采样率：16000/24000/48000，默认 24000 |
| `parameters.response_format` | string | 预览音频格式：pcm/wav/mp3，默认 wav |

音色设计生成的 voice_id 格式为 `{target_model}-vd-{prefix}-{唯一标识}`，区别于复刻的 `{target_model}-{prefix}-{唯一标识}`。

---

## 使用方式

### HTTP API（curl）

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

```python
import dashscope

client = dashscope.Client(
    api_key="sk-xxx",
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

核心资源为 `client.audio.voices`，提供 `create()` / `list()` / `get()` / `update()` / `delete()` 方法。详见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。

### Java SDK

```java
Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
VoiceEnrollmentService service = new VoiceEnrollmentService(apiKey);
Voice voice = service.createVoice(targetModel, prefix, fileUrl,
    VoiceEnrollmentParam.builder()
        .model("voice-enrollment")
        .parameter("language_hints", Arrays.asList("zh"))
        .build());
```

核心类为 `VoiceEnrollmentService`，提供 `createVoice()` / `listVoice()` / `queryVoice()` / `updateVoice()` / `deleteVoice()` 方法。详见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

> **注意**：Python SDK 的地域配置为 Client 级别（影响该 Client 的所有调用），Java SDK 的地域配置为全局设置（`Constants.baseHttpApiUrl`，影响所有 SDK 调用）。混合使用多地域时需注意隔离。

---

## 限制与注意事项

1. **target_model 一致性**：创建音色时指定的 `target_model` 必须与后续语音合成调用使用的模型完全一致，否则合成失败。
2. **配额管理**：每次 `create_voice` 调用都会创建新音色，达到配额上限后无法继续创建。避免在循环或重试逻辑中重复创建。
3. **音频参数废弃**：HTTP API 中旧参数 `url` 将逐步废弃，建议改用 `audio` 字段。SDK 中目前仍使用 `url` 参数名。
4. **language_hints 适用范围**：`max_prompt_audio_length` 和 `enable_preprocess` 不适用于 cosyvoice-v3-plus，仅适用于 v3-flash 及 v3.5 系列和 Qwen-Audio 系列。
5. **音色设计不支持更新**：音色设计仅提供创建、查询列表、查询详情和删除操作，不支持 `update_voice`。
6. **跨账号限制**：使用不同 API（HTTP/SDK）管理同一音色时，必须使用同一账号的 API Key。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)


