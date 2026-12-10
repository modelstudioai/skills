# voice customization api directory

百炼平台的音色定制能力分为两类：**音色复刻**（基于参考音频克隆音色）和**音色设计**（基于文字描述生成音色）。两者共用同一个 HTTP 端点 `/api/v1/services/audio/tts/customization`，通过 `model` 与 `input.action` 区分操作，生成的 `voice_id` 可直接用于后续语音合成或实时语音对话调用。本页汇总目录结构、关键参数与调用方式，便于开发者快速定位所需接口。

## 目录结构与支持范围

[音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) 下分为两个子目录：

| 能力 | 入口文档 | 支持模型 |
| --- | --- | --- |
| 音色复刻 | [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) | Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice；另有 Qwen-Omni/Livetranslate、MiniMax 独立文档 |
| 音色设计 | [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) | Qwen-Audio-TTS、CosyVoice（`model=voice-enrollment`） |

Qwen-Audio/CosyVoice 复刻提供三种接入方式，见 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)：HTTP API、Python SDK、Java SDK。

## 接口地址与鉴权

统一使用 `POST`，请求头 `Authorization: Bearer <api_key>`、`Content-Type: application/json`。

- 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/customization`

`{WorkspaceId}` 为业务空间 ID，可在控制台**业务空间详情**页查看。**不同地域的 API Key 不通用**；管理同一音色时须使用同一账号。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移到业务空间专属域名。另外，[音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) 仅列出北京地域，而复刻接口同时支持新加坡，跨地域使用音色设计前请先确认支持情况。

## 音色复刻

### 关键参数（`input` 对象）

`model` 固定为 `voice-enrollment`。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `action` | string | `create_voice` / `list_voice` / `query_voice` / `update_voice` / `delete_voice` |
| `target_model` | string | 创建时必选，**必须与后续合成调用的模型完全一致**，否则调用失败 |
| `audio` | string | 参考音频，公网 URL 或 Base64 Data URI（`data:audio/wav;base64,...`） |
| `prefix` | string | 创建时必选，仅数字与英文字母，≤10 字符；音色名格式 `{target_model}-{prefix}-{唯一标识}` |
| `voice_id` | string | 查询详情/更新/删除时必选 |
| `language_hints` | array[string] | 长度必须为 1，默认 `["zh"]`；与音频实际语种不符时会被忽略并自动检测 |
| `max_prompt_audio_length` | float | 预处理后参考音频最大时长，范围 [3.0, 30.0]，默认 10.0 |
| `enable_preprocess` | boolean | 降噪/增强/音量规整，默认 false；嘈杂音频建议开启，安静录音建议关闭 |
| `enable_volume_normalization` | string | `"true"` / `"false"`，默认 `"false"` |
| `page_index` / `page_size` | integer | 列表分页，索引从 0 开始 |

`language_hints`、`max_prompt_audio_length`、`enable_preprocess` 仅对部分模型生效（qwen-audio-3.0/3.1 的 tts 与 realtime plus/flash、cosyvoice-v3.5-plus/flash、cosyvoice-v3-flash 等）。语种覆盖范围也随模型不同：Qwen-Audio 系列支持 16 种语言，cosyvoice-v3-plus 仅 7 种，cosyvoice-v3.5 系列与 v3-flash 为 11 种。完整清单见 [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md)。

> **注意**：HTTP API 已将参考音频参数更名为 `audio`，旧参数 `url` 兼容但将逐步废弃；而 [Java SDK](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) 与 [Python SDK](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) 的方法签名仍使用 `url`。二者语义相同（均接受 URL 或 Data URI），新代码直连 HTTP 时请用 `audio`。

> **注意**：`enable_volume_normalization` 在 HTTP/Java 文档中为字符串 `"true"/"false"`，Python SDK 文档中标注为 `bool` 并通过 `extra_input` 传入。按所用接入方式传值，避免类型不匹配。

### HTTP 调用示例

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

返回 `output.voice_id`、`usage.count`（固定 1）与 `request_id`。列表返回 `output.voice_list`（含 `voice_id`、`target_model`、`gmt_create`、`gmt_modified`、`status`）；详情额外返回 `resource_link`；更新与删除返回空 `output`。

### SDK 调用

- **Java**：`com.alibaba.dashscope.audio.ttsv2.enrollment.VoiceEnrollmentService`，方法 `createVoice / listVoice / queryVoice / updateVoice / deleteVoice`；可选参数通过 `VoiceEnrollmentParam.builder().parameter("language_hints", Arrays.asList("zh"))` 设置。地域通过全局 `Constants.baseHttpApiUrl` 配置（影响所有 DashScope 调用）。列表项若 `getTargetModel()` 为 `null`，改用 `voice.getData().get("target_model")`。
- **Python**：`dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")`，资源为 `client.audio.voices`，方法 `create / list / get / update / delete`。地域为 Client 级配置。`enable_preprocess`、`enable_volume_normalization` 通过 `extra_input` 字典传入。

本地音频统一转为 Data URI：

```python
import base64
from pathlib import Path
url = "data:audio/wav;base64," + base64.b64encode(Path("sample.wav").read_bytes()).decode("ascii")
```

## 音色设计

`model` 同为 `voice-enrollment`，但 `input` 使用描述文本而非音频：

| 参数 | 约束 |
| --- | --- |
| `action` | `create_voice` / `list_voice` / `query_voice` / `delete_voice` |
| `target_model` | 必选，须与后续合成模型一致 |
| `voice_prompt` | 必选，声音描述文本，中英文，≤500 字符 |
| `preview_text` | 必选，预览文本，中英文，15–200 字符 |
| `prefix` | 必选，≤10 字符数字/字母；音色名格式 `{target_model}-vd-{prefix}-{唯一标识}` |
| `language_hints` | 可选，仅 `zh`/`en`，默认 `["zh"]`，须与 `preview_text` 语种一致 |
| `parameters.sample_rate` | 16000 / 24000 / 48000，默认 24000 |
| `parameters.response_format` | `pcm` / `wav` / `mp3`，默认 `wav` |

创建成功返回 `output.voice_id`、`output.target_model` 及 `output.preview_audio`（Base64 `data` + `sample_rate` + `response_format`）。列表项额外返回 `voice_prompt`、`preview_text`。

> **注意**：音色设计**不提供 `update_voice`**，只有创建、列表、详情、删除四个操作；需要更换音色时请重新创建。此外其 `language_hints` 虽为数组，但当前版本仅处理第一个元素，且取值范围仅 zh/en，与复刻接口的多语种列表不同。

## 限制与注意事项

- **模型绑定**：音色与 `target_model` 强绑定，跨模型使用会调用失败；迁移模型需重新创建音色。
- **配额**：每次 `create_voice` 都会生成新音色，达到配额上限后无法继续创建，避免在循环或重试逻辑中反复创建；不再使用的音色应及时 `delete_voice`。
- **计费**：Qwen-Audio-Realtime 创建音色免费，费用发生在目标模型调用阶段。
- **音频质量**：参考音频要求（时长、格式、录音环境）参见声音复刻用户指南；`max_prompt_audio_length` 是预处理后的截取上限，不是原始文件时长限制。
- **命名规则**：`prefix` 只允许数字和英文字母，超限或含其他字符会导致创建失败；可通过 `prefix` 在列表中筛选自建音色。
- **地域一致性**：北京与新加坡的 API Key、业务空间域名相互独立，音色资源不跨地域共享。

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)


