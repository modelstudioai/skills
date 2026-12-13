# voice customization api directory

百炼平台的音色定制分为两条路径：**音色复刻**（基于参考音频克隆真人音色）和**音色设计**（基于文本描述生成音色）。两者共用同一个 HTTP 端点 `/api/v1/services/audio/tts/customization`，通过 `model` 与 `input.action` 区分操作，创建出的 `voice_id` 可直接用于语音合成接口的 `voice` 参数。本页汇总目录结构、关键参数、调用方式与已知差异，便于开发者快速定位所需接口文档。

## 目录结构

[音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 下分为两个子目录：

| 能力 | 入口文档 | 说明 |
| --- | --- | --- |
| 音色复刻 | [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) | 按模型族拆分为 Qwen-Audio/CosyVoice、Qwen-Omni/Livetranslate、MiniMax 三套独立 API |
| 音色设计 | [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) | 文本描述生成音色，含创建、列表、详情、删除四个操作 |

其中 Qwen-Audio/CosyVoice 复刻提供三种接入方式，见 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)：HTTP API、Python SDK、Java SDK。Qwen-Omni/Livetranslate 与 MiniMax 的复刻接口为独立文档，参数不通用。

## 支持的模型与功能

- **音色复刻**（`model: voice-enrollment`）适用于 Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice。文档中出现的具体型号包括 `qwen-audio-3.1-tts-plus/flash`、`qwen-audio-3.0-tts-plus/flash`、`qwen-audio-3.1-realtime-plus/flash`、`qwen-audio-3.0-realtime-plus/flash`、`cosyvoice-v3.5-plus/flash`、`cosyvoice-v3-plus/flash`。
- **音色设计**（`model: voice-enrollment`）适用于 Qwen-Audio-TTS / CosyVoice，示例目标模型为 `cosyvoice-v3.5-plus`。
- 支持的操作（`input.action`）：复刻支持 `create_voice`、`list_voice`、`query_voice`、`update_voice`、`delete_voice`；设计仅支持 `create_voice`、`list_voice`、`query_voice`、`delete_voice`。

> **注意**：音色设计文档未提供 `update_voice`，如需更换音色描述需重新创建；不要按复刻的五操作假设设计接口也可更新。

## 关键参数

### 公共参数

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 固定 `voice-enrollment` |
| `input.action` | string | 是 | 操作类型，见上节 |
| `input.target_model` | string | 创建时是 | 后续驱动音色的模型，**必须与合成时使用的模型一致**，否则调用失败 |
| `input.prefix` | string | 创建时是 | 仅数字和英文字母，≤10 字符；列表查询时用作筛选条件 |
| `input.voice_id` | string | 查询详情/更新/删除时是 | 目标音色 ID |
| `input.page_index` / `page_size` | integer | 否 | 列表分页，SDK 默认 `0` / `10` |

音色 ID 命名规则：复刻为 `{target_model}-{prefix}-{唯一标识}`，设计为 `{target_model}-vd-{prefix}-{唯一标识}`（多出 `vd` 段，可据此区分来源）。

### 复刻专有参数

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `audio` | string | — | 参考音频，公网 URL 或 Base64 Data URI（`data:audio/wav;base64,...`）；创建/更新时未传 `url` 则必选 |
| `language_hints` | array[string] | `["zh"]` | 辅助语种识别，**数组长度必须为 1**；与音频实际语种不符时被忽略并自动检测 |
| `max_prompt_audio_length` | float | `10.0` | 预处理后参考音频最大时长（秒），范围 `[3.0, 30.0]` |
| `enable_preprocess` | boolean | `false` | 降噪/增强/音量规整；有噪音时开启，安静环境关闭以保留音色细节 |
| `enable_volume_normalization` | string | `"false"` | 样本音量归一化，取值 `"true"` / `"false"` |

`language_hints`、`max_prompt_audio_length`、`enable_preprocess` 仅对上文列出的 3.x 系列 Qwen-Audio 与 v3/v3.5 CosyVoice 型号生效。语种覆盖范围随模型不同：Qwen-Audio 3.x 支持 16 种语言（zh/en/fr/de/ja/ko/ru/pt/th/id/vi/it/es/ms/fil/ar）；`cosyvoice-v3-plus` 仅 7 种（zh/en/fr/de/ja/ko/ru）；`cosyvoice-v3.5-plus/flash`、`cosyvoice-v3-flash` 支持 11 种。完整参数定义见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

### 设计专有参数

| 参数 | 类型 | 默认 | 约束 |
| --- | --- | --- | --- |
| `input.voice_prompt` | string | — | 声音描述文本，中英文，≤500 字符 |
| `input.preview_text` | string | — | 预览音频文本，中英文，15–200 字符 |
| `input.language_hints` | array[string] | `["zh"]` | 仅 `zh` / `en`，须与 `preview_text` 语种一致 |
| `parameters.sample_rate` | int | `24000` | 16000 / 24000 / 48000 |
| `parameters.response_format` | string | `wav` | pcm / wav / mp3 |

创建成功返回 `output.preview_audio`（`data` 为 Base64 音频、`sample_rate`、`response_format`）与 `output.voice_id`。

> **注意**：`language_hints` 在复刻接口中要求数组长度严格为 1，而音色设计文档说明"当前版本仅处理第一个元素"。跨接口复用代码时统一传单元素数组最安全。

## 使用方式

### HTTP

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization
```

请求头：`Authorization: Bearer <api_key>`、`Content-Type: application/json`。`{WorkspaceId}` 在百炼控制台**业务空间详情**页查看。

复刻创建示例：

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

设计创建示例（在同一端点改用 `voice_prompt` + `preview_text`）：

```bash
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

### Python SDK

资源入口 `client.audio.voices`，方法：`create()` / `list()` / `get()` / `update()` / `delete()`。地域由 Client 构造参数 `workspace` + `region` 决定（Client 级配置，影响该 Client 的所有 DashScope 调用）。

```python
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
    # extra_input={'enable_preprocess': False, 'enable_volume_normalization': True}
)
```

`list()` 返回 `VoiceList`，列表项为字典，用 `voice.get("target_model")` 取值；`get()` 返回 `Voice` 对象，用 `voice.target_model` 取值。详见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。

### Java SDK

类 `com.alibaba.dashscope.audio.ttsv2.enrollment.VoiceEnrollmentService`，方法 `createVoice()` / `listVoice()` / `queryVoice()` / `updateVoice()` / `deleteVoice()`；可选参数通过 `VoiceEnrollmentParam.builder().model("voice-enrollment").parameter(k, v)` 传入。地域为**全局设置**，需在初始化前设置 `Constants.baseHttpApiUrl`。

```java
Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
VoiceEnrollmentService service = new VoiceEnrollmentService(apiKey);
Voice v = service.createVoice(targetModel, prefix, fileUrl,
        VoiceEnrollmentParam.builder()
                .model("voice-enrollment")
                .parameter("language_hints", Arrays.asList("zh"))
                .build());
```

`listVoice()` 中若 `getTargetModel()` 返回 `null`，改用 `voice.getData().get("target_model")`；请求 ID 通过 `service.getLastRequestId()` 获取。详见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

## 返回体要点

- `request_id`：请求唯一标识；`usage.count` 固定为 1。
- 创建返回 `output.voice_id`；列表返回 `output.voice_list`（含 `voice_id`、`target_model`、`gmt_create`、`gmt_modified`、`status`，设计接口额外返回 `voice_prompt`、`preview_text`）；详情返回 `resource_link`（音频 URL）、`target_model`、时间戳与 `status`。
- 更新与删除返回空 `output` 对象。
- `status` 为 `OK` 表示音色可用，具体取值参见原文"音色状态说明"。

## 限制与注意事项

1. **模型绑定**：`target_model` 与后续合成模型必须完全一致，跨模型使用同一 `voice_id` 会失败。
2. **账号一致性**：用 HTTP、Python、Java 不同接口管理同一音色时，必须使用同一账号。
3. **地域隔离**：北京与新加坡的 API Key 不通用；域名已从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` / `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`，旧域名仍可用但建议迁移。
4. **配额**：每次 `create_voice` 都会新建音色，避免频繁调用；达到配额上限后无法继续创建。Qwen-Audio-Realtime 创建音色免费，模型调用按目标模型计费。
5. **音频输入**：参考音频需公网可访问，或使用 Base64 Data URI；具体音频规格见声音复刻用户指南。

> **注意**：HTTP API 已将参考音频参数更名为 `audio`，`url` 为兼容旧参数并将逐步废弃；但 Python SDK 的 `create()` / `update()` 与 Java SDK 的 `createVoice()` / `updateVoice()` 仍以 `url` 作为形参名。直连 HTTP 时请使用 `audio`，使用 SDK 时按 SDK 签名传 `url`（两者均接受 URL 与 Data URI）。

> **注意**：`enable_volume_normalization` 在 HTTP 与 Java SDK 中为字符串 `"true"` / `"false"`，而 Python SDK 文档将其标注为 `bool`（通过 `extra_input` 传入 `True` / `False`）。跨语言迁移时注意类型差异。

> **注意**：音色复刻文档同时列出北京与新加坡两个地域端点，而音色设计文档仅给出华北2（北京）端点。在新加坡地域使用音色设计前，请先确认该能力是否已开放。

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)


