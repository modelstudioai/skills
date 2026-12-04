# voice customization api directory

百炼平台的音色定制 API 提供两类能力：**音色复刻**（基于参考音频克隆音色）和**音色设计**（基于文本描述生成音色），统一通过 `voice-enrollment` 模型和 `/api/v1/services/audio/tts/customization` 端点调用。本页汇总各接口的支持模型、关键参数、调用方式与限制，便于开发者快速定位所需的 HTTP / Python SDK / Java SDK 文档。

## 功能与支持模型

| 功能 | 输入 | 适用模型系列 | 参考文档 |
| --- | --- | --- | --- |
| 音色复刻 | 参考音频（URL 或 Base64 Data URI） | Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice | [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) |
| 音色设计 | 声音描述文本 + 预览文本 | Qwen-Audio-TTS、CosyVoice | [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) |

复刻支持的典型目标模型：`qwen-audio-3.0/3.1-tts-plus/flash`、`qwen-audio-3.0/3.1-realtime-plus/flash`、`cosyvoice-v3-plus/flash`、`cosyvoice-v3.5-plus/flash`。创建时指定的 `target_model` **必须与后续语音合成/实时对话调用的模型一致**，否则调用失败。

除 Qwen-Audio/CosyVoice 外，[音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) 目录还收录了 Qwen-Omni/Livetranslate 与 MiniMax 的复刻接口（外链至阿里云帮助中心）。旧版 MiniMax 复刻接口已从 Qwen-Audio HTTP API 文档中移出。

## 接口地址与鉴权

所有操作均为 `POST`，请求头需携带 `Authorization: Bearer <API_KEY>` 和 `Content-Type: application/json`。

| 地域 | 端点 |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization` |

- `{WorkspaceId}` 在百炼控制台**业务空间详情**页查看；不同地域的 API Key 不通用。
- 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，官方建议迁移至业务空间专属域名。
- 使用不同 API（HTTP/SDK）管理同一音色时，须使用同一账号。

> **注意**：[音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 目前仅列出华北2（北京）地域端点，而复刻接口同时支持新加坡。音色设计是否支持新加坡地域请以最新用户指南为准。

## 关键参数

### 公共参数

- `model`：固定为 `voice-enrollment`。
- `input.action`：`create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice`（音色设计不支持 `update_voice`）。
- `input.target_model`：创建时必填，绑定目标合成模型。
- `input.prefix`：仅数字和英文字母，≤10 字符。复刻音色 ID 格式为 `{target_model}-{prefix}-{唯一标识}`；音色设计为 `{target_model}-vd-{prefix}-{唯一标识}`。
- `input.voice_id`：查询详情、更新、删除时必填。
- `page_index` / `page_size`：列表分页参数（默认 0 / 10）。

### 复刻专有参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `audio` | string | 参考音频，公网 URL 或 `data:audio/wav;base64,...`。兼容旧参数 `url`（将逐步废弃） |
| `language_hints` | array[string] | 长度必须为 1，辅助语种识别；与音频实际语种不符时自动忽略。默认 `["zh"]` |
| `max_prompt_audio_length` | float | 预处理后参考音频最大时长，范围 [3.0, 30.0] 秒，默认 10.0 |
| `enable_preprocess` | boolean | 降噪/增强/音量规整，有噪音时建议开启，默认 false |
| `enable_volume_normalization` | string | `"true"` / `"false"`，音量归一化，默认 `"false"` |

`language_hints` 可选语种因模型而异：Qwen-Audio 系列支持 16 种语言（含 it/es/ms/fil/ar）；`cosyvoice-v3-plus` 支持 7 种；`cosyvoice-v3.5-plus/flash`、`cosyvoice-v3-flash` 支持 11 种。`max_prompt_audio_length` 与 `enable_preprocess` 不适用于 `cosyvoice-v3-plus`。

### 音色设计专有参数

- `voice_prompt`（必选）：声音描述文本，中英文，≤500 字符。
- `preview_text`（必选）：预览文本，15–200 字符，中英文。
- `language_hints`：仅支持 `zh` / `en`，须与 `preview_text` 语种一致。
- `parameters.sample_rate`：16000 / 24000 / 48000 Hz，默认 24000。
- `parameters.response_format`：pcm / wav / mp3，默认 wav。

创建成功返回 `voice_id` 及 Base64 编码的 `preview_audio`。

## 使用方式

### HTTP

详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。创建示例：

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

核心资源为 `client.audio.voices`，方法：`create()` / `list()` / `get()` / `update()` / `delete()`。地域通过 Client 构造参数 `workspace` / `region` 设置（Client 级配置）。完整签名见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。

```python
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}", region="cn-beijing",
)
voice = client.audio.voices.create(
    target_model="qwen-audio-3.1-tts-plus",
    prefix="myvoice", url=url,
)
```

### Java SDK

核心类为 `com.alibaba.dashscope.audio.ttsv2.enrollment.VoiceEnrollmentService`，方法：`createVoice()` / `listVoice()` / `queryVoice()` / `updateVoice()` / `deleteVoice()`；扩展参数通过 `VoiceEnrollmentParam.builder().parameter(...)` 传入。地域通过全局 `Constants.baseHttpApiUrl` 设置。详见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

> **注意**：HTTP API 已推荐使用 `audio` 字段并声明 `url` 将逐步废弃，但当前 Python / Java SDK 的方法签名仍以 `url` 作为音频入参名（可传 URL 或 Data URI）。此外 `enable_volume_normalization` 在 HTTP / Java 中为字符串 `"true"/"false"`，Python SDK 中为布尔值且需经 `extra_input` 字典传入，跨语言迁移时需注意类型差异。

## 限制与注意事项

- **音色状态**：创建后进入审核流程，`DEPLOYING`（处理中）→ `OK`（可用）或 `UNDEPLOYED`（审核未通过，不可用）。合成前应确认状态为 `OK`。
- **配额**：每次 `create_voice` 都会创建新音色，达到配额上限后无法继续创建，避免频繁重复调用；不再使用的音色应及时 `delete_voice`。数量限制与计费详见声音复刻用户指南（Qwen-Audio-Realtime 创建音色免费，按目标模型调用计费）。
- **模型绑定**：音色与 `target_model` 强绑定，不可跨模型使用。
- **音频要求**：参考音频格式与时长要求见声音复刻用户指南；安静环境建议关闭 `enable_preprocess` 以最大程度还原音色。
- **错误排查**：报错时参见平台错误码文档。

## 来源文档

- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)


