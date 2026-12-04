# voice customization api directory

百炼平台的音色定制能力分为两类：**音色复刻**（基于参考音频克隆真实人声）和**音色设计**（基于文字描述生成全新音色）。两者共用同一个 HTTP 端点 `/api/v1/services/audio/tts/customization`，通过 `model=voice-enrollment` 与 `input.action` 区分操作。本页汇总支持的模型、关键参数、调用方式与限制，便于开发者快速定位到对应的 API 参考文档。

## 功能与支持范围

| 能力 | 输入 | 支持模型系列 | 主要参考文档 |
| --- | --- | --- | --- |
| 音色复刻 | 参考音频（URL / Base64 Data URI） | Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice | [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) |
| 音色设计 | 声音描述文本 + 预览文本 | Qwen-Audio-TTS、CosyVoice | [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) |

[音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) 目录下还包含 Qwen-Omni/Livetranslate 与 MiniMax 两条独立链路，它们使用各自的接口规范，不复用本页描述的 `voice-enrollment` 协议。旧版 MiniMax 复刻接口说明已从 Qwen-Audio HTTP 文档中移出，请以 MiniMax 专属文档为准。

具体可用的 `target_model` ID（如 `qwen-audio-3.1-tts-plus`、`cosyvoice-v3.5-plus` 等）及其地域可用性，以声音复刻用户指南中的"支持模型"章节为准。

## 接口地址与鉴权

推荐使用业务空间专属域名：

- 华北2（北京）：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization`
- 新加坡：`POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization`

`{WorkspaceId}` 在百炼控制台**业务空间详情**页查看。请求头固定为：

```
Authorization: Bearer <your_api_key>
Content-Type: application/json
```

> **注意**：北京与新加坡的 API Key 不通用；跨 API（HTTP / Python SDK / Java SDK）管理同一音色时必须使用同一账号。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至专属域名。

> **注意**：[音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 目前仅列出华北2（北京）地域，而音色复刻已同时提供北京与新加坡端点。若需在新加坡使用音色设计，请先确认地域可用性。

## 关键参数

### 公共字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string | 固定 `voice-enrollment` |
| `input.action` | string | `create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice` |
| `input.target_model` | string | 创建时必填，必须与后续语音合成调用的模型完全一致，否则调用失败 |
| `input.prefix` | string | 仅数字与英文字母，≤10 字符 |
| `input.voice_id` | string | 查询详情、更新、删除时必填 |
| `input.page_index` / `page_size` | integer | 列表分页 |

生成的音色 ID 格式存在差异：复刻为 `{target_model}-{prefix}-{唯一标识}`，音色设计为 `{target_model}-vd-{prefix}-{唯一标识}`（多出 `vd` 段），解析 ID 时需注意。

### 音色复刻专有参数

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `audio` | string | — | 参考音频，公网 URL 或 `data:audio/wav;base64,...` |
| `language_hints` | array[string] | `["zh"]` | 数组长度必须为 1；语种与音频不符时系统忽略并自动检测 |
| `max_prompt_audio_length` | float | 10.0 | 取值 [3.0, 30.0] 秒 |
| `enable_preprocess` | boolean | false | 降噪 / 增强 / 音量规整；有噪音时开启，安静录音建议关闭 |
| `enable_volume_normalization` | string | `"false"` | 音量归一化，影响合成音频响度 |

`language_hints`、`max_prompt_audio_length`、`enable_preprocess` 仅对部分型号生效（qwen-audio-3.x 系列、cosyvoice-v3.5-plus/flash、cosyvoice-v3-flash 等）。语言覆盖范围也不同：Qwen-Audio 3.x 支持 16 种语言，cosyvoice-v3.5 系列与 v3-flash 支持 11 种，而 cosyvoice-v3-plus 仅支持 zh/en/fr/de/ja/ko/ru 共 7 种。完整清单见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

> **注意**：HTTP API 已将参考音频参数更名为 `audio`，`url` 作为兼容参数保留并将逐步废弃；但 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) 与 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) 的方法签名仍使用 `url`。新代码走 HTTP 时用 `audio`，走 SDK 时按 SDK 签名传 `url`（同样接受 Data URI）。

> **注意**：`enable_volume_normalization` 在 HTTP / Java SDK 中为字符串 `"true"` / `"false"`，Python SDK 文档中标注为 bool 且需通过 `extra_input` 字典传入。跨语言迁移时不要直接复用字面量。

### 音色设计专有参数

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `input.voice_prompt` | string | 声音描述，中英文，≤500 字符 |
| `input.preview_text` | string | 预览文本，中英文，15–200 字符 |
| `input.language_hints` | array[string] | 仅 `zh` / `en`，只处理第一个元素，须与 `preview_text` 语种一致 |
| `parameters.sample_rate` | int | 16000 / 24000 / 48000，默认 24000 |
| `parameters.response_format` | string | pcm / wav / mp3，默认 wav |

创建成功后返回 `output.preview_audio.data`（Base64 编码的预览音频）、`sample_rate`、`response_format` 及 `voice_id`。

## 使用方式

### HTTP

所有操作均为 POST 同一端点，仅 `input.action` 不同：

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

本地音频转 Data URI：

```python
import base64
from pathlib import Path

audio = "data:audio/wav;base64," + base64.b64encode(
    Path("sample.wav").read_bytes()
).decode("ascii")
```

### Python SDK

资源入口为 `client.audio.voices`，地域由 Client 构造参数决定（Client 级设置，影响该 Client 的所有 DashScope 调用）：

```python
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
voice = client.audio.voices.create(target_model=..., prefix=..., url=...)
```

方法映射：`create()` / `list()` / `get()` / `update()` / `delete()`。`list()` 返回的列表项为字典，用 `voice.get("target_model")` 读取目标模型；`get()` 返回对象，用 `voice.target_model`。

### Java SDK

核心类 `com.alibaba.dashscope.audio.ttsv2.enrollment.VoiceEnrollmentService`，地域通过全局变量设置（影响所有 DashScope SDK 调用）：

```java
Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
VoiceEnrollmentService service = new VoiceEnrollmentService(apiKey);
Voice v = service.createVoice(targetModel, prefix, fileUrl,
        VoiceEnrollmentParam.builder()
                .model("voice-enrollment")
                .parameter("language_hints", Arrays.asList("zh"))
                .build());
```

方法映射：`createVoice()` / `listVoice()` / `queryVoice()` / `updateVoice()` / `deleteVoice()`。可选参数统一通过 `VoiceEnrollmentParam.parameter(key, value)` 注入。`listVoice()` 中若 `getTargetModel()` 返回 `null`，改用 `voice.getData().get("target_model")`。

> **注意**：Python SDK 的地域是 Client 级配置，Java SDK 的 `Constants.baseHttpApiUrl` 是进程级全局配置。在同一进程中同时访问多地域时，Java 侧需自行隔离调用顺序。

## 返回体与音色状态

响应统一包含 `request_id`、`output`、`usage.count`（固定为 1）。更新与删除操作的 `output` 为空对象。查询详情额外返回 `resource_link`（音频文件 URL）、`gmt_create`、`gmt_modified`、`status`、`target_model`。

音色创建后需经过审核：

| 状态 | 含义 |
| --- | --- |
| `DEPLOYING` | 审核中 / 处理中 |
| `OK` | 审核通过，可正常合成 |
| `UNDEPLOYED` | 审核未通过，不可使用 |

建议在创建后轮询 `query_voice`，确认 `status == OK` 再投入合成调用。

## 限制与注意事项

- **模型绑定**：`target_model` 在创建时固化，合成时使用其他模型会直接失败；换模型需重新创建音色。
- **配额**：每次 `create_voice` 都会生成新音色，达到配额上限后无法继续创建。避免在循环或重试逻辑中无节制调用创建接口，优先复用已有 `voice_id`。
- **计费**：Qwen-Audio-Realtime 创建音色免费，费用发生在目标模型调用阶段；其余型号的计费与配额以声音复刻用户指南的计费/配额章节为准。
- **音频质量**：安静环境下关闭 `enable_preprocess` 可最大程度还原音色；有背景噪音时开启。参考音频有效时长受 `max_prompt_audio_length` 截断（默认 10 秒）。
- **语种提示**：`language_hints` 只是辅助信号，与实际音频不符时会被忽略；音色设计中则要求与 `preview_text` 语种一致。
- **错误排查**：报错请对照平台错误码文档定位，`request_id` 是提工单时的必要信息。

## 来源文档

- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)


