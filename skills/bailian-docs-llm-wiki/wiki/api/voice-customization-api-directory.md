# voice customization api directory

百炼平台提供音色定制 API，主要包含**音色复刻**（基于参考音频）和**音色设计**（基于文本描述）两大功能模块。开发者可通过 HTTP API、Python SDK 或 Java SDK 对 Qwen-Audio、CosyVoice 等模型支持的自定义音色进行全生命周期管理（创建、查询、更新、删除）。本文档汇总了各接口的调用方式、关键参数及地域配置要求。

## 1. 功能分类与支持模型

音色定制分为两类核心场景，具体入口参见 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md)：

*   **音色复刻 (Sound Re-engraving)**：
    *   **原理**：上传一段参考音频，提取音色特征生成新音色。
    *   **支持模型**：Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice (v3/v3.5)。
    *   **文档入口**：[音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
*   **音色设计 (Voice Design)**：
    *   **原理**：通过自然语言文本描述（如“沉稳的中年男性”）生成音色，无需参考音频。
    *   **支持模型**：Qwen-Audio-TTS、CosyVoice。
    *   **文档入口**：[音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)

> **注意**：不同模型对 `language_hints`（语种提示）的支持范围不同。例如，Qwen-Audio 系列支持多达 16 种语言，而部分 CosyVoice 版本仅支持中英法德日韩俄等少数几种。调用前请确认目标模型的具体支持列表。

## 2. 接口地址与鉴权

所有音色定制操作均通过统一的 Endpoint 进行，但需根据地域配置正确的域名和 API Key。

### 2.1 地域配置
目前支持华北2（北京）和新加坡两个地域。**强烈建议使用业务空间专属域名**以提升稳定性和性能。

| 地域 | 推荐域名格式 | 旧域名（仍可用） |
| :--- | :--- | :--- |
| **华北2 (北京)** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1` | `dashscope.aliyuncs.com` |
| **新加坡** | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1` | `dashscope-intl.aliyuncs.com` |

*   `{WorkspaceId}` 需在百炼控制台“业务空间详情”中获取。
*   **重要**：不同地域的 API Key 不通用，必须使用对应地域生成的 Key。

### 2.2 请求头
*   `Authorization`: `Bearer <your_api_key>`
*   `Content-Type`: `application/json`

## 3. 核心参数说明

### 3.1 通用参数
无论使用哪种 SDK 或 HTTP API，以下参数在创建音色时至关重要：

*   **model**: 固定为 `voice-enrollment`。
*   **action**: 操作类型，包括 `create_voice`, `list_voice`, `query_voice`, `update_voice`, `delete_voice`。
*   **target_model**: **必填**。指定该音色最终用于哪个语音合成模型（如 `qwen-audio-3.1-tts-plus`）。后续调用 TTS 接口时使用的模型必须与此一致，否则报错。
*   **prefix**: 音色名称前缀。仅允许数字和英文字母，长度不超过 10 字符。生成的完整 ID 格式为 `{target_model}-{prefix}-{唯一标识}`。

### 3.2 音色复刻特有参数
详见 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) 下的子文档：

*   **audio / url**: 参考音频源。支持公网 URL 或 Base64 Data URI (`data:audio/wav;base64,...`)。
    *   > **注意**：HTTP API 中推荐使用 `audio` 字段，`url` 字段已标记为逐步废弃，但在 Python/Java SDK 中通常仍映射为 `url` 参数传入。
*   **language_hints**: 数组，长度必须为 1。辅助识别样本音频语种以提升复刻精度。若设置错误，系统会自动检测。默认值 `["zh"]`。
*   **max_prompt_audio_length**: 用于复刻的参考音频最大时长（秒），范围 `[3.0, 30.0]`，默认 `10.0`。
*   **enable_preprocess**: 布尔值。是否开启降噪、增强和音量规整。有背景噪音建议开启；安静环境建议关闭以保留原始音色细节。默认 `false`。
*   **enable_volume_normalization**: 字符串 `"true"` 或 `"false"`。是否对样本音频进行音量归一化。开启后合成音频音量可能与原声不同。默认 `"false"`。

### 3.3 音色设计特有参数
详见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)：

*   **voice_prompt**: 声音描述文本，最大 500 字符，支持中英文。
*   **preview_text**: 预览音频对应的文本，最小 15 字符，最大 200 字符。
*   **parameters.sample_rate**: 预览音频采样率，支持 16000, 24000, 48000 Hz。默认 24000。
*   **parameters.response_format**: 预览音频格式，支持 pcm, wav, mp3。默认 wav。

## 4. 使用方式示例

### 4.1 Python SDK
使用 `dashscope.Client` 初始化，通过 `client.audio.voices` 资源进行操作。

```python
import os
import dashscope

# 初始化 Client，注意替换 WorkspaceId 和 Region
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 创建音色（复刻）
voice = client.audio.voices.create(
    target_model='qwen-audio-3.1-tts-plus',
    prefix='myvoice',
    url='https://your-audio-file-url.wav', # 或 Base64 Data URI
    language_hints=['zh'],
    max_prompt_audio_length=10.0
)
print(f"Voice ID: {voice.voice_id}")
```

### 4.2 Java SDK
使用 `VoiceEnrollmentService` 类。需先设置全局常量 `Constants.baseHttpApiUrl`。

```java
import com.alibaba.dashscope.audio.ttsv2.enrollment.*;
import com.alibaba.dashscope.utils.Constants;
import java.util.Arrays;

// 设置地域域名
Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";

VoiceEnrollmentService service = new VoiceEnrollmentService(System.getenv("DASHSCOPE_API_KEY"));

Voice myVoice = service.createVoice(
    "qwen-audio-3.1-tts-plus", // targetModel
    "myvoice",                 // prefix
    "https://your-audio-file-url.wav", // url
    VoiceEnrollmentParam.builder()
        .model("voice-enrollment")
        .parameter("language_hints", Arrays.asList("zh"))
        .build()
);
System.out.println("Generated Voice ID: " + myVoice.getVoiceId());
```

### 4.3 HTTP API (cURL)
适用于所有语言，直接 POST JSON 数据。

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
        "language_hints": ["zh"],
        "enable_volume_normalization": "false"
    }
}'
```

## 5. 限制与注意事项

1.  **配额限制**：频繁调用创建接口会消耗配额。达到上限后将无法创建新音色。建议复用已有音色 ID。
2.  **模型一致性**：`target_model` 一旦确定，后续在语音合成接口中调用该 `voice_id` 时，必须使用相同的模型名称。
3.  **音频格式**：参考音频建议为 WAV 格式，确保公网可访问或使用有效的 Base64 编码。
4.  **状态检查**：创建音色是异步过程。返回的 `status` 可能为 `PROCESSING`，需轮询 `query_voice` 直到状态变为 `OK` 后方可用于合成。
5.  **SDK 差异**：
    *   Python SDK 中 `enable_volume_normalization` 通过 `extra_input` 字典传递。
    *   Java SDK 中通过 `VoiceEnrollmentParam.parameter()` 方法传递，且值为字符串 `"true"/"false"`。
    *   HTTP API 中直接在 `input` 对象中传递。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)


