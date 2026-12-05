# voice customization api directory

百炼平台的音色定制能力分为**音色复刻**（基于参考音频克隆音色）和**音色设计**（基于文本描述生成音色）两类，统一通过 `voice-enrollment` 模型和 `/api/v1/services/audio/tts/customization` 端点管理音色的创建、查询、更新与删除。本页汇总各接入方式的文档入口、关键参数与调用约束，便于开发者快速定位所需接口。

## 功能与文档导航

| 能力 | 适用模型 | 接入方式 | 参考文档 |
| --- | --- | --- | --- |
| 音色复刻 | Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice | HTTP / Python SDK / Java SDK | [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) |
| 音色复刻 | Qwen-Omni / LiveTranslate、MiniMax | 独立 API（见官方帮助中心对应页面） | [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) |
| 音色设计 | Qwen-Audio-TTS、CosyVoice | HTTP | [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) |

整体目录结构见 [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md)。

## 接口地址与鉴权

所有操作均为 `POST`，请求体固定 `model: "voice-enrollment"`，通过 `input.action` 区分操作类型。

- 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization`

请求头：`Authorization: Bearer <your_api_key>`、`Content-Type: application/json`。

注意事项：

- `{WorkspaceId}` 为业务空间 ID，可在百炼控制台**业务空间详情**页查看；北京与新加坡的 API Key **不通用**。
- 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但建议迁移至业务空间专属域名。
- 使用不同 API（HTTP / SDK）管理同一音色时，必须使用同一账号。

> **注意**：[音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 目前仅列出华北2（北京）地域，而音色复刻已支持新加坡。跨地域部署前请确认音色设计的地域可用性。

## 音色复刻

完整参数与示例见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

### action 取值

| action | 说明 | 必选字段 |
| --- | --- | --- |
| `create_voice` | 创建音色 | `target_model`、`prefix`、`audio`（或 `url`） |
| `list_voice` | 查询列表 | 可选 `prefix`、`page_index`、`page_size` |
| `query_voice` | 查询详情 | `voice_id` |
| `update_voice` | 更新参考音频 | `voice_id`、`audio`（或 `url`） |
| `delete_voice` | 删除音色 | `voice_id` |

### 关键参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `target_model` | string | 后续驱动该音色的模型，**必须与合成/实时对话调用时的模型一致**，否则调用失败 |
| `prefix` | string | 仅数字与英文字母，≤10 字符；音色 ID 格式 `{target_model}-{prefix}-{唯一标识}` |
| `audio` | string | 公网可访问 URL 或 Base64 Data URI（`data:audio/wav;base64,...`） |
| `language_hints` | array[string] | 长度必须为 1，默认 `["zh"]`；语种与音频不符时系统忽略并自动检测 |
| `max_prompt_audio_length` | float | 预处理后参考音频最大时长，范围 `[3.0, 30.0]`，默认 `10.0` |
| `enable_preprocess` | boolean | 降噪 / 增强 / 音量规整，默认 `false`；嘈杂环境建议开启，安静环境建议关闭 |
| `enable_volume_normalization` | string | `"true"` / `"false"`，默认 `"false"`；开启后合成音量会变化 |

`language_hints`、`max_prompt_audio_length`、`enable_preprocess` 仅适用于 qwen-audio-3.0/3.1 的 tts 与 realtime 系列（plus/flash）及 cosyvoice-v3-plus、v3-flash、v3.5-plus、v3.5-flash。各模型支持的语种范围不同：Qwen-Audio 系列覆盖 16 种语言，cosyvoice-v3-plus 仅 7 种，v3.5 系列与 v3-flash 为 11 种。

> **注意**：HTTP API 已将参考音频参数更名为 `audio`，旧参数 `url` 兼容但将逐步废弃；而 [Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) 与 [Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) 的方法签名仍使用 `url`。此外 `enable_volume_normalization` 在 HTTP/Java 中为字符串 `"true"/"false"`，Python SDK 文档中标注为 `bool` 并通过 `extra_input` 传入，集成时请以实际 SDK 版本为准。

### 返回体要点

- `output.voice_id`：创建成功返回的音色 ID。
- `output.voice_list[]`：含 `voice_id`、`target_model`、`gmt_create`、`gmt_modified`、`status`。
- 查询详情额外返回 `resource_link`（参考音频 URL）。
- 更新 / 删除返回空 `output`；`usage.count` 固定为 1。

### 调用示例（创建）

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

## SDK 使用方式

### Python

核心资源为 `client.audio.voices`，地域由 Client 构造参数决定（Client 级设置，影响该 Client 的所有 DashScope 调用）。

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
    max_prompt_audio_length=10,
)
print(voice.voice_id)
```

方法映射：`create()` / `list(prefix, page_index, page_size)` / `get(voice_id)` / `update(voice_id, url)` / `delete(voice_id)`。列表项为字典，用 `voice.get("target_model")` 读取目标模型；详情为对象，用 `voice.target_model`。

### Java

核心类 `com.alibaba.dashscope.audio.ttsv2.enrollment.VoiceEnrollmentService`，地域通过全局变量 `Constants.baseHttpApiUrl` 设置（影响所有 DashScope SDK 调用）。

```java
Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
VoiceEnrollmentService service = new VoiceEnrollmentService(System.getenv("DASHSCOPE_API_KEY"));
Voice v = service.createVoice("qwen-audio-3.1-tts-plus", "myvoice", fileUrl,
        VoiceEnrollmentParam.builder()
                .model("voice-enrollment")
                .parameter("language_hints", Arrays.asList("zh"))
                .build());
```

方法映射：`createVoice()` / `listVoice()` / `queryVoice()` / `updateVoice()` / `deleteVoice()`；扩展参数通过 `VoiceEnrollmentParam.parameter(key, value)` 传入。`listVoice()` 返回的 `getTargetModel()` 可能为 `null`，此时改用 `voice.getData().get("target_model")`。请求 ID 通过 `service.getLastRequestId()` 获取。

## 音色设计

音色设计不需要参考音频，而是用自然语言描述目标音色，接口同时返回可直接试听的预览音频。详见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)。

支持 `create_voice`、`list_voice`、`query_voice`、`delete_voice`（**无更新操作**）。

创建时的必选参数：

| 参数 | 约束 |
| --- | --- |
| `target_model` | 必须与后续语音合成使用的模型一致 |
| `voice_prompt` | 声音描述文本，中英文，≤500 字符 |
| `preview_text` | 预览音频文本，中英文，15–200 字符 |
| `prefix` | 数字与英文字母，≤10 字符；音色 ID 格式 `{target_model}-vd-{prefix}-{唯一标识}` |

可选参数：`language_hints`（仅 `zh` / `en`，默认 `["zh"]`，须与 `preview_text` 语种一致，数组仅处理首个元素）；`parameters.sample_rate`（16000 / 24000 / 48000，默认 24000）、`parameters.response_format`（pcm / wav / mp3，默认 wav）。

返回体包含 `output.voice_id`、`output.target_model` 与 `output.preview_audio`（`data` 为 Base64 音频、`sample_rate`、`response_format`）；列表查询额外返回 `voice_prompt`、`preview_text`、`status`。

> **注意**：音色设计的音色 ID 含 `-vd-` 段，与音色复刻的命名规则不同；若按 `prefix` 筛选列表，需注意两类音色可能混合返回，建议为设计与复刻使用不同前缀。

## 限制与注意事项

- **模型绑定**：音色与 `target_model` 强绑定，换模型需重新创建音色。
- **配额**：每次 `create_voice` 都会生成新音色，达到配额上限后无法继续创建，避免在循环或重试逻辑中重复调用；不再使用的音色应及时 `delete_voice`。具体配额与计费参见声音复刻用户指南。
- **计费**：Qwen-Audio-Realtime 创建音色免费，费用产生在目标模型调用阶段。
- **音频质量**：参考音频要求（格式、时长、采样等）以声音复刻用户指南为准；`enable_preprocess` 与 `enable_volume_normalization` 会改变最终音色表现，安静环境下建议保持默认关闭。
- **地域隔离**：音色资源、API Key 与域名按地域隔离，切换地域需同步修改 SDK 的 `region`/`workspace`（Python）或 `Constants.baseHttpApiUrl`（Java）。

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)



