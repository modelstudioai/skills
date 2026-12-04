# voice customization api directory

百炼平台的音色定制 API 提供两类能力：**音色复刻**（基于参考音频克隆音色）和**音色设计**（基于文本描述生成音色）。两者共用同一 HTTP 端点 `/api/v1/services/audio/tts/customization`，通过 `input.action` 区分操作类型。本页汇总各接口的入口、关键参数与调用方式，便于开发者快速定位所需文档。

## 功能与支持模型

根据 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 目录，音色定制分为两条主线：

| 能力 | 说明 | 支持模型系列 |
| --- | --- | --- |
| 音色复刻 | 上传参考音频，提取音色特征生成可复用音色 | Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice；另有 Qwen-Omni/Livetranslate、MiniMax 独立接口 |
| 音色设计 | 用自然语言描述目标音色，直接生成音色并返回预览音频 | Qwen-Audio-TTS / CosyVoice（`model=voice-enrollment`） |

[音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) 下按模型族拆分：Qwen-Audio/Cosyvoice 提供 HTTP、Python SDK、Java SDK 三种接入方式；Qwen-Omni/Livetranslate 与 MiniMax 使用各自独立的复刻接口，不在本页详述。

具体可用的 `target_model` ID（如 `qwen-audio-3.1-tts-plus`、`cosyvoice-v3.5-plus` 等）以用户指南中的"支持模型"列表为准。

## 接口地址与鉴权

所有请求均为 `POST`，请求头固定：

- `Authorization: Bearer <your_api_key>`
- `Content-Type: application/json`

推荐使用业务空间专属域名（需将 `{WorkspaceId}` 替换为控制台"业务空间详情"中的真实 ID）：

| 地域 | 端点 |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization` |

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至上述专属域名。**不同地域的 API Key 不通用**，跨地域调用需使用对应地域的 Key。此外，[音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 目前仅列出华北2（北京）地域，而音色复刻已支持新加坡——音色设计是否支持新加坡请以最新文档为准。

## 音色复刻

详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。请求体顶层 `model` 固定为 `voice-enrollment`，操作由 `input.action` 指定：`create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice`。

### 关键参数（创建时）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `target_model` | string | 是 | 后续使用该音色的目标模型，**必须与合成时调用的模型一致**，否则失败 |
| `prefix` | string | 是 | 名称前缀，仅数字和英文字母，≤10 字符；生成 ID 格式 `{target_model}-{prefix}-{唯一标识}` |
| `audio` | string | 是* | 参考音频，公网 URL 或 Base64 Data URI（`data:audio/wav;base64,...`） |
| `language_hints` | array[string] | 否 | 辅助语种识别，数组长度必须为 1，默认 `["zh"]`；与实际音频语种不符时自动忽略 |
| `max_prompt_audio_length` | float | 否 | 参考音频最大时长（秒），范围 [3.0, 30.0]，默认 10.0 |
| `enable_preprocess` | boolean | 否 | 音频预处理（降噪/增强/音量规整），默认 false；有噪音时建议开启 |
| `enable_volume_normalization` | string | 否 | 音量归一化，取值 `"true"`/`"false"`，默认 `"false"` |

查询列表用 `prefix` / `page_index` / `page_size`；查询详情、更新、删除均需 `voice_id`。

> **注意**：HTTP API 中 `url` 为兼容旧参数，将逐步废弃，建议改用 `audio`。但 Java/Python SDK 的方法签名仍以 `url` 作为入参名（见下文），二者语义相同，均支持 URL 与 Base64 Data URI。

> **注意**：`language_hints`、`max_prompt_audio_length`、`enable_preprocess` 仅适用于部分较新型号（qwen-audio-3.x 系列、cosyvoice-v3.5-plus/flash、cosyvoice-v3-flash 等）。其中 `max_prompt_audio_length` 与 `enable_preprocess` 的适用列表**不含 cosyvoice-v3-plus**，而 `language_hints` 含该型号，使用前请核对目标模型。

### 使用方式

**HTTP（curl 创建示例）**：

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

**Python SDK**（详见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)）：核心资源为 `client.audio.voices`，方法 `create()` / `list()` / `get()` / `update()` / `delete()`。地域通过 Client 构造参数 `workspace` / `region` 设置（Client 级生效）。

```python
import os, dashscope
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}", region="cn-beijing",
)
voice = client.audio.voices.create(
    target_model="qwen-audio-3.1-tts-plus",
    prefix="myvoice", url="https://your-audio-file-url",
    max_prompt_audio_length=10,
)
print(voice.voice_id)
```

**Java SDK**（详见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)）：核心类 `VoiceEnrollmentService`（包 `com.alibaba.dashscope.audio.ttsv2.enrollment`），方法 `createVoice()` / `listVoice()` / `queryVoice()` / `updateVoice()` / `deleteVoice()`。扩展参数通过 `VoiceEnrollmentParam.builder().parameter(...)` 传入。地域通过全局 `Constants.baseHttpApiUrl` 设置（影响所有 DashScope SDK 调用）。

> **注意**：Python SDK 中 `enable_volume_normalization` 通过 `extra_input` 字典传入且类型为 `bool`（`True`/`False`）；而 HTTP API 与 Java SDK 中该参数为字符串 `"true"`/`"false"`。跨接口迁移时需注意类型差异。

## 音色设计

详见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)。同样使用 `model=voice-enrollment`，支持 `create_voice` / `list_voice` / `query_voice` / `delete_voice`（**无 update 操作**）。

### 关键参数（创建时）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `target_model` | string | 是 | 驱动音色的合成模型，须与后续合成调用一致 |
| `voice_prompt` | string | 是 | 声音描述文本，仅中英文，≤500 字符 |
| `preview_text` | string | 是 | 预览音频文本，15–200 字符，中英文 |
| `prefix` | string | 是 | 前缀，≤10 字符；生成 ID 格式 `{target_model}-vd-{prefix}-{唯一标识}`（含 `vd` 段，区别于复刻） |
| `language_hints` | array[string] | 否 | 语言倾向，仅 `zh`/`en`，须与 `preview_text` 语种一致，默认 `["zh"]` |
| `parameters.sample_rate` | int | 否 | 预览采样率，16000/24000/48000，默认 24000 |
| `parameters.response_format` | string | 否 | 预览格式，pcm/wav/mp3，默认 wav |

创建成功返回 `output.voice_id` 与 `output.preview_audio`（含 Base64 编码的 `data`、`sample_rate`、`response_format`）。

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
-d '{
    "model": "voice-enrollment",
    "input": {
        "action": "create_voice",
        "target_model": "cosyvoice-v3.5-plus",
        "voice_prompt": "沉稳的中年男性，音色低沉浑厚",
        "preview_text": "各位听众朋友们大家好，欢迎收听本期节目",
        "prefix": "announcer",
        "language_hints": ["zh"]
    },
    "parameters": {"sample_rate": 24000, "response_format": "wav"}
}'
```

## 限制与注意事项

- **模型一致性**：`target_model` 必须与后续语音合成/实时对话调用的模型完全一致，否则调用失败。
- **账号一致性**：使用不同 API（HTTP/SDK）管理同一音色时，须使用同一账号。
- **配额**：每次 `create_voice` 都会创建新音色，达到配额上限后无法继续创建，避免频繁重复调用。具体数量限制与计费见用户指南的配额/计费说明。
- **计费**：Qwen-Audio-Realtime 创建音色免费，模型调用按目标模型计费。
- **音频要求**：参考音频的格式、时长等要求见"声音复刻用户指南"；安静环境建议关闭 `enable_preprocess` 以最大程度还原音色。
- **本地音频**：三种接入方式均支持将本地 WAV 转为 `data:audio/wav;base64,...` Data URI 后传入。

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)



