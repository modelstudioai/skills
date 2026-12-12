# voice customization api directory

百炼平台的音色定制（Voice Customization）能力分为两类：**音色复刻**（基于参考音频克隆真人音色）和**音色设计**（基于文本描述生成音色）。两类能力共用同一个 HTTP 端点 `/api/v1/services/audio/tts/customization`，通过 `model` 与 `input.action` 区分操作，生成的 `voice_id` 可直接用于后续语音合成或实时语音对话调用。本页汇总目录结构、关键参数、三种调用方式及已知限制。

## 目录与适用范围

[音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 下分为两个分支：

| 分支 | 说明 | 参考文档 |
| --- | --- | --- |
| 音色复刻 | 上传/引用参考音频，提取音色特征 | [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) |
| 音色设计 | 用自然语言描述目标音色，同时返回预览音频 | [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) |

音色复刻按模型族划分为三条独立链路：

- **Qwen-Audio / CosyVoice**：见 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)，提供 HTTP、Python SDK、Java SDK 三种接入方式，是本页重点。
- **Qwen-Omni / LiveTranslate**：独立文档（`qwen-omni-voice-cloning`）。
- **MiniMax**：独立文档（`mini-clone-api`）。

Qwen-Audio/CosyVoice 链路适用于 `Qwen-Audio-TTS`、`Qwen-Audio-Realtime`、`CosyVoice` 三类目标模型，具体可选型号如 `qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.1-realtime-plus`、`cosyvoice-v3.5-plus`、`cosyvoice-v3-flash` 等。

## 接口地址与鉴权

统一端点（POST）：

```
华北2（北京）：https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization
新加坡：      https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization
```

- `{WorkspaceId}` 为业务空间 ID，可在百炼控制台「业务空间详情」页查看。
- 请求头：`Authorization: Bearer <api_key>`、`Content-Type: application/json`。
- **不同地域的 API Key 不通用**；跨地域调用需同时更换域名和 Key。
- 使用 HTTP 与 SDK 管理同一音色时，必须使用同一账号。

> **注意**：官方已推出业务空间专属域名，建议从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至上述 `{WorkspaceId}.*.maas.aliyuncs.com`；旧域名仍可用。另外，[音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 目前仅列出华北2（北京）地域，而音色复刻文档同时列出北京与新加坡，音色设计是否支持新加坡需以控制台实际可用性为准。

## 关键参数

### 公共参数

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 固定 `voice-enrollment`（复刻与设计共用） |
| `input.action` | string | 是 | `create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice` |
| `input.target_model` | string | 创建时是 | 后续驱动该音色的模型 ID，**必须与合成时使用的模型完全一致**，否则调用失败 |
| `input.prefix` | string | 创建时是 | 仅数字与英文字母，≤10 字符；列表查询时用作筛选条件 |
| `input.voice_id` | string | 查详情/更新/删除时是 | 目标音色 ID |
| `input.page_index` / `page_size` | integer | 否 | 列表分页，SDK 默认 `0` / `10` |

音色 ID 命名规则：
- 复刻：`{target_model}-{prefix}-{唯一标识}`
- 设计：`{target_model}-vd-{prefix}-{唯一标识}`（含 `vd` 段，可据此区分来源）

### 音色复刻专有参数

详见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `audio` | string | — | 参考音频，公网 URL 或 Base64 Data URI（`data:audio/wav;base64,...`）。创建/更新时未传 `url` 则必选 |
| `language_hints` | array[string] | `["zh"]` | 辅助语种识别，**数组长度必须为 1**；与实际音频语种不符时会被忽略并自动检测 |
| `max_prompt_audio_length` | float | `10.0` | 预处理后用于复刻的参考音频最大秒数，范围 `[3.0, 30.0]` |
| `enable_preprocess` | boolean | `false` | 降噪/增强/音量规整。有噪音时开启，安静录音建议关闭以保留音色细节 |
| `enable_volume_normalization` | string | `"false"` | 音量归一化，取值 `"true"` / `"false"`（字符串） |

语种支持随目标模型不同：Qwen-Audio 系列支持 16 种（zh/en/fr/de/ja/ko/ru/pt/th/id/vi/it/es/ms/fil/ar）；`cosyvoice-v3-plus` 支持 7 种（zh/en/fr/de/ja/ko/ru）；`cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-flash` 支持 11 种（前者基础上增加 pt/th/id/vi）。

`max_prompt_audio_length` 与 `enable_preprocess` 不适用于 `cosyvoice-v3-plus`，仅对 Qwen-Audio 3.0/3.1 系列与 cosyvoice-v3.5-plus/flash、cosyvoice-v3-flash 生效。

### 音色设计专有参数

| 参数 | 类型 | 必选 | 约束 |
| --- | --- | --- | --- |
| `input.voice_prompt` | string | 是 | 音色描述文本，中英文，≤500 字符 |
| `input.preview_text` | string | 是 | 预览音频文本，中英文，15–200 字符 |
| `input.language_hints` | array[string] | 否 | 仅 `zh` / `en`，默认 `["zh"]`；须与 `preview_text` 语种一致 |
| `parameters.sample_rate` | int | 否 | 16000 / 24000 / 48000，默认 24000 |
| `parameters.response_format` | string | 否 | `pcm` / `wav` / `mp3`，默认 `wav` |

设计接口创建成功时返回 `output.preview_audio`（`data` 为 Base64 音频、`sample_rate`、`response_format`）与 `output.voice_id`；列表查询额外返回 `voice_prompt`、`preview_text`。设计接口支持创建、列表、详情、删除四个操作，**不提供 `update_voice`**。

> **注意**：`language_hints` 语义在两条链路中不同——复刻要求数组长度严格为 1，设计文档描述为"仅处理第一个元素"；且设计仅支持 zh/en，复刻支持更多语种。跨链路复用代码时不要直接沿用同一份语种列表。

## 使用方式

### HTTP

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

返回体统一包含 `request_id`、`output`、`usage.count`（固定 1）。创建返回 `voice_id`；列表返回 `voice_list`（含 `target_model`、`gmt_create`、`gmt_modified`、`status`）；详情返回 `resource_link`（参考音频 URL）等；更新与删除的 `output` 为空对象。

本地音频转 Data URI：

```python
import base64
from pathlib import Path
audio = "data:audio/wav;base64," + base64.b64encode(Path("sample.wav").read_bytes()).decode("ascii")
```

### Python SDK

资源入口为 `client.audio.voices`，地域由 Client 构造参数决定（Client 级设置，影响该 Client 的所有 DashScope 调用）。参见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",   # 新加坡改为 ap-southeast-1
)

voice = client.audio.voices.create(
    target_model="qwen-audio-3.1-tts-plus",
    prefix="myvoice",
    url="https://your-audio-file-url",
    max_prompt_audio_length=10,
    # extra_input={'enable_preprocess': False, 'enable_volume_normalization': True}
)
print(voice.voice_id, voice.request_id)
```

方法映射：`create()` → `Voice`、`list(prefix, page_index, page_size)` → `VoiceList`（`voices` 为字典列表，用 `voice.get("target_model")`）、`get(voice_id)` → `Voice`（`voice.target_model`）、`update(voice_id, url=...)` / `delete(voice_id)` → `JobStatus`。

### Java SDK

核心类 `com.alibaba.dashscope.audio.ttsv2.enrollment.VoiceEnrollmentService`，参数通过 `VoiceEnrollmentParam.builder()` 构建。地域为**全局设置**，需在初始化前修改 `Constants.baseHttpApiUrl`。参见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

```java
Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
VoiceEnrollmentService service = new VoiceEnrollmentService(System.getenv("DASHSCOPE_API_KEY"));

Voice myVoice = service.createVoice(
        "qwen-audio-3.1-tts-plus", "myvoice", "https://your-audio-file-url",
        VoiceEnrollmentParam.builder()
                .model("voice-enrollment")
                .parameter("language_hints", Arrays.asList("zh"))
                // .parameter("max_prompt_audio_length", 10.0f)
                // .parameter("enable_preprocess", false)
                // .parameter("enable_volume_normalization", "false")
                .build());
```

方法映射：`createVoice` → `Voice`（`getVoiceId()`）、`listVoice(prefix, pageIndex, pageSize)` → `Voice[]`、`queryVoice(voiceId)` → `Voice`、`updateVoice(voiceId, url[, customParam])`、`deleteVoice(voiceId)`。请求 ID 通过 `service.getLastRequestId()` 获取；列表项若 `getTargetModel()` 返回 `null`，改用 `voice.getData().get("target_model")`。日志示例依赖 `com.google.gson.Gson`。

> **注意**：参数命名与类型在 HTTP 与 SDK 之间存在不一致：
> - HTTP 已改用 `audio`，并声明 `url` 为兼容旧参数、将逐步废弃；但 Python/Java SDK 的 `create`/`update` 仍以 `url` 作为必选形参名（同样接受 Data URI）。封装通用逻辑时需做名称映射。
> - `enable_volume_normalization` 在 HTTP 与 Java 中为字符串 `"true"`/`"false"`，而 Python SDK 文档标注为 `bool` 且需通过 `extra_input` 传入。建议按各接口文档的实际类型传值，不要跨语言复用同一常量。

## 限制与注意事项

1. **模型绑定**：`target_model` 在创建时固定，音色只能被该模型驱动；换模型需重新创建音色。
2. **配额与重复创建**：每次 `create_voice` 都会生成新音色，达到配额上限后无法继续创建。避免在循环或重试逻辑中无节制调用创建接口，优先复用已有 `voice_id`，并及时 `delete_voice` 清理。
3. **计费**：Qwen-Audio-Realtime 创建音色免费，费用产生在后续模型调用阶段；具体计费与数量配额见声音复刻用户指南的计费/配额章节。
4. **音频质量**：参考音频要求（格式、时长、采样等）以声音复刻用户指南为准；安静环境录音建议关闭 `enable_preprocess`，嘈杂环境开启。开启音量归一化会改变合成音频的响度表现。
5. **地域隔离**：北京与新加坡的 API Key、业务空间域名相互独立，音色资源不跨地域共享；Java SDK 的地域切换是全局副作用，多地域并存场景需自行隔离。
6. **能力差异**：音色设计不支持更新操作，且预览音频以 Base64 内联返回，注意响应体大小与解码处理。
7. **状态字段**：列表与详情返回的 `status`（如 `OK`）用于判断音色是否可用，取值含义参见原文"音色状态说明"。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)


