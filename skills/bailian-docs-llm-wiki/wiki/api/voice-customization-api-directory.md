# voice customization api directory

百炼平台的音色定制 API 提供两类能力：**音色复刻**（基于参考音频克隆音色）和**音色设计**（基于文本描述生成音色）。两者共用同一个 HTTP 端点 `/api/v1/services/audio/tts/customization`，通过 `input.action` 区分操作类型。本页汇总各接入方式的入口、关键参数与限制，便于开发者快速定位所需文档。

## 功能与支持模型

| 功能 | 说明 | 支持模型系列 |
| --- | --- | --- |
| 音色复刻 | 上传参考音频，提取音色特征生成可复用音色 | Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice；另有 Qwen-Omni/Livetranslate、MiniMax 独立接口 |
| 音色设计 | 通过自然语言描述（如"沉稳的中年男性"）生成音色，并返回预览音频 | Qwen-Audio-TTS、CosyVoice |

具体模型 ID 示例：`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.1-realtime-plus`、`cosyvoice-v3.5-plus`、`cosyvoice-v3-flash` 等。完整目录见 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 与 [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)。

> **注意**：Qwen-Omni/Livetranslate 与 MiniMax 的音色复刻使用各自独立的 API，不适用本页描述的 `voice-enrollment` 接口，请参考官方对应文档。

## 接入方式

### 音色复刻（Qwen-Audio / CosyVoice）

三种等价接入方式，详见 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)：

- **HTTP API**：[Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)，支持创建、查询列表、查询详情、更新、删除五种 action。
- **Python SDK**：[Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)，核心资源为 `client.audio.voices`，方法包括 `create()` / `list()` / `get()` / `update()` / `delete()`。
- **Java SDK**：[Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)，核心类为 `com.alibaba.dashscope.audio.ttsv2.enrollment.VoiceEnrollmentService`，可选参数通过 `VoiceEnrollmentParam.builder().parameter(...)` 传入。

### 音色设计

仅提供 HTTP API，支持创建、查询列表、查询详情、删除四种操作（无更新），详见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)。

## 接口地址与鉴权

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization   # 华北2（北京）
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization  # 新加坡
```

- `{WorkspaceId}` 替换为百炼控制台**业务空间详情**页中的 Workspace ID。
- 请求头：`Authorization: Bearer <API_KEY>`、`Content-Type: application/json`。
- **不同地域的 API Key 不通用**；使用不同 API（HTTP/SDK）管理同一音色时须使用同一账号。
- Python SDK 通过 Client 构造参数 `workspace` / `region` 设置地域（Client 级生效）；Java SDK 通过 `Constants.baseHttpApiUrl` 设置（全局生效）。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至业务空间专属域名以获得更好的性能与稳定性。另外，音色设计文档目前仅列出华北2（北京）地域，新加坡地域的支持情况以音色复刻文档为准。

## 关键参数

### 公共参数

| 参数 | 说明 |
| --- | --- |
| `model` | 固定为 `voice-enrollment` |
| `input.action` | `create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice`（音色设计不支持 update） |
| `input.target_model` | 创建时必填。**必须与后续语音合成调用时的模型一致，否则调用失败** |
| `input.prefix` | 创建时必填，仅数字和英文字母，≤10 字符。复刻音色名格式 `{target_model}-{prefix}-{唯一标识}`；设计音色名格式 `{target_model}-vd-{prefix}-{唯一标识}` |
| `input.voice_id` | 查询详情、更新、删除时必填 |
| `input.page_index` / `page_size` | 查询列表分页参数，默认 0 / 10 |

### 音色复刻专有参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `audio` | string | 参考音频，公网 URL 或 Base64 Data URI（`data:audio/wav;base64,...`）。创建/更新时使用 |
| `language_hints` | array[string] | 长度必须为 1，辅助语种识别；与实际音频语种不符时自动忽略。默认 `["zh"]`。Qwen-Audio 系列支持 16 种语言，cosyvoice-v3-plus 支持 7 种，v3.5 系列及 v3-flash 支持 11 种 |
| `max_prompt_audio_length` | float | 复刻用参考音频最大时长（秒），范围 [3.0, 30.0]，默认 10.0 |
| `enable_preprocess` | boolean | 音频预处理（降噪、增强、音量规整），默认 false。有噪音建议开启，安静环境建议关闭 |
| `enable_volume_normalization` | string | 音量归一化，取值 `"true"` / `"false"`，默认 `"false"` |

> **注意**：HTTP API 中旧参数 `url` 与 `audio` 兼容并存，`url` 将逐步废弃，新代码建议使用 `audio`；但当前 Python/Java SDK 的方法签名仍以 `url` 为参数名（同样接受 URL 或 Data URI）。此外 `enable_volume_normalization` 在 HTTP/Java 中为字符串 `"true"/"false"`，Python SDK 中通过 `extra_input` 字典传入布尔值，注意类型差异。

### 音色设计专有参数

| 参数 | 说明 |
| --- | --- |
| `input.voice_prompt` | 声音描述文本（必选），中英文，≤500 字符 |
| `input.preview_text` | 预览音频文本（必选），15–200 字符，中英文 |
| `input.language_hints` | 仅支持 `zh` / `en`，须与 `preview_text` 语种一致，默认 `["zh"]` |
| `parameters.sample_rate` | 预览音频采样率：16000 / 24000 / 48000，默认 24000 |
| `parameters.response_format` | 预览音频格式：pcm / wav / mp3，默认 wav |

创建成功后返回 `output.voice_id` 和 Base64 编码的 `output.preview_audio.data`。

## 使用示例

HTTP 创建复刻音色（北京地域）：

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

Python SDK 创建复刻音色：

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
    url="https://your-audio-file-url",
)
print(voice.voice_id)
```

本地音频可转为 Data URI 传入：

```python
import base64
from pathlib import Path
audio = "data:audio/wav;base64," + base64.b64encode(Path("sample.wav").read_bytes()).decode("ascii")
```

## 限制与注意事项

- **模型绑定**：音色与 `target_model` 强绑定，跨模型使用会导致合成失败。
- **配额**：每次 `create_voice` 都会创建新音色，达到配额上限后无法继续创建，避免频繁重复调用；数量限制与计费详见声音复刻用户指南（Qwen-Audio-Realtime 创建音色免费，按目标模型调用计费）。
- **参数适用范围**：`language_hints`、`max_prompt_audio_length`、`enable_preprocess` 仅适用于 qwen-audio-3.x 系列及 cosyvoice-v3/v3.5 系列的部分型号，旧模型不支持。
- **返回体差异**：更新和删除操作的 `output` 为空对象；查询列表项中 Java SDK 的 `getTargetModel()` 可能返回 `null`，需回退到 `voice.getData().get("target_model")` 读取。
- **音色状态**：查询返回的 `status` 字段（如 `OK`）用于判断音色是否可用，合成前建议确认状态。

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)


