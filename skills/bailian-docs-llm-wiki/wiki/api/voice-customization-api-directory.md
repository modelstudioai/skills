# voice customization api directory

百炼平台提供音色定制 API，主要包含**音色复刻**（基于参考音频）和**音色设计**（基于文本描述）两大功能模块。开发者可通过 HTTP API、Python SDK 或 Java SDK 对 Qwen-Audio、CosyVoice 等模型支持的自定义音色进行全生命周期管理（创建、查询、更新、删除）。本文档汇总了各接口的核心参数、调用方式及注意事项，旨在帮助开发者快速集成个性化语音能力。

## 1. 功能概览与支持模型

音色定制服务分为两个子目录，分别对应不同的技术实现路径：

*   **音色复刻 (Sound Reengraving)**：通过上传参考音频提取音色特征。支持 Qwen-Audio-TTS、Qwen-Audio-Realtime、CosyVoice 以及 MiniMax 等模型。详见 [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md)。
*   **音色设计 (Voice Design)**：通过自然语言描述生成音色，无需参考音频。目前主要支持 Qwen-Audio-TTS 和 CosyVoice 系列模型。详见 [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md)。

> **注意**：不同子功能对应的底层模型列表可能随版本迭代变化，请以控制台最新发布的[支持模型](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)为准。

## 2. 关键接口与参数说明

所有音色定制操作均通过统一的入口地址发起，具体行为由请求体中的 `action` 字段控制。

### 2.1 通用请求结构

*   **Endpoint**: `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/customization` (以华北2为例)
*   **Headers**:
    *   `Authorization`: `Bearer <your_api_key>`
    *   `Content-Type`: `application/json`
*   **Body Model**: 固定为 `"model": "voice-enrollment"`

### 2.2 音色复刻核心参数

在创建音色 (`action: create_voice`) 时，需关注以下关键字段：

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `target_model` | string | 是 | 后续合成使用的目标模型 ID（如 `qwen-audio-3.1-tts-plus`）。必须与调用 TTS 时的模型一致。 |
| `prefix` | string | 是 | 音色名称前缀，仅允许数字和英文字母，不超过 10 字符。生成的 ID 格式为 `{target_model}-{prefix}-{唯一标识}`。 |
| `audio` | string | 是 | 参考音频 URL 或 Base64 Data URI。兼容旧参数 `url`，但建议优先使用 `audio`。 |
| `language_hints` | array | 否 | 辅助识别语种以提升效果，长度必须为 1。若设置错误，系统会自动检测。默认 `["zh"]`。 |
| `enable_preprocess` | boolean | 否 | 是否开启降噪、增强等预处理。有背景噪音建议开启，安静环境建议关闭以还原细节。默认 `false`。 |
| `max_prompt_audio_length` | float | 否 | 用于复刻的最大音频时长（秒），范围 [3.0, 30.0]。默认 `10.0`。 |

详细参数定义及示例代码请参考 [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md)。

### 2.3 音色设计核心参数

在创建音色 (`action: create_voice`) 时，需关注以下关键字段：

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `target_model` | string | 是 | 驱动音色的语音合成模型。 |
| `voice_prompt` | string | 是 | 声音描述文本（如“沉稳的中年男性”），最大 500 字符，支持中英文。 |
| `preview_text` | string | 是 | 预览音频对应的文本，最小 15 字符，最大 200 字符。 |
| `prefix` | string | 是 | 音色名称前缀。生成的 ID 格式为 `{target_model}-vd-{prefix}-{唯一标识}`。 |
| `parameters.sample_rate` | int | 否 | 预览音频采样率，支持 16000, 24000, 48000 Hz。默认 24000。 |

## 3. 使用方式与 SDK 支持

除了直接调用 HTTP API，百炼提供了官方 SDK 简化开发流程。

### Python SDK
使用 `dashscope.Client` 初始化后，通过 `client.audio.voices` 资源进行操作。
*   **创建**: `client.audio.voices.create(target_model=..., prefix=..., url=...)`
*   **查询**: `client.audio.voices.list(prefix=..., page_index=0)`
*   **详情**: `client.audio.voices.get(voice_id=...)`
*   **更新/删除**: `client.audio.voices.update(...)` / `delete(...)`

更多代码示例见 [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md)。

### Java SDK
使用 `VoiceEnrollmentService` 类进行管理。
*   **初始化**: `new VoiceEnrollmentService(apiKey)`
*   **创建**: `service.createVoice(targetModel, prefix, url, customParam)`
*   **查询**: `service.listVoice(prefix, pageIndex, pageSize)`

更多代码示例见 [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md)。

## 4. 限制与注意事项

1.  **地域与域名迁移**：
    阿里云百炼已推出业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），相比旧的 `dashscope.aliyuncs.com` 具有更高的稳定性和性能。**强烈建议**新接入项目直接使用新域名。旧域名仍可用，但未来可能逐步废弃。

2.  **API Key 隔离**：
    不同地域（如北京与新加坡）的 API Key 不互通。切换地域时需同时更换 Endpoint 和 API Key。

3.  **模型一致性约束**：
    创建音色时指定的 `target_model` 必须与实际调用语音合成接口时使用的模型完全一致。例如，用 `qwen-audio-3.1-tts-plus` 创建的音色，不能用于 `cosyvoice-v3` 的合成请求，否则会导致调用失败。

4.  **配额与计费**：
    *   **数量限制**：每个账号下的自定义音色数量存在上限，达到配额后将无法创建新音色。
    *   **费用**：Qwen-Audio-Realtime 创建音色免费，但后续模型调用按目标模型计费。具体计费规则参见用户指南中的[计费说明](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)。

5.  **参数兼容性警告**：
    在 HTTP API 中，`audio` 字段用于替代旧的 `url` 字段。虽然当前版本两者均可用，但 `url` 将逐步废弃，建议在代码中统一使用 `audio` 字段传入公网 URL 或 Base64 Data URI。

## 来源文档

- [音色定制](../../raw/model-api-reference/voice-customization-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-customization-api-directory)
- [音色复刻](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving.md) · [官网](https://help.aliyun.com/zh/model-studio/sound-reengraving)
- [Qwen-Audio/Cosyvoice](../../raw/model-api-reference/voice-customization-api-directory/sound-reengraving/audio-voice-cloning-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-voice-cloning-api-directory)
- [Qwen-Audio 与 CosyVoice 音色复刻 HTTP API 参考](../../raw/_short/voice-clone-design-http-api-b6a5abbe2d5d2730.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-design-http-api)
- [Qwen-Audio 与 CosyVoice 音色复刻 Python SDK 参考](../../raw/_short/voice-clone-python-sdk-e1dda5eb4e730d8e.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-python-sdk)
- [Qwen-Audio 与 CosyVoice 音色复刻 Java SDK 参考](../../raw/_short/voice-clone-java-sdk-d83b31cde2e2050b.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-clone-java-sdk)
- [音色设计 API 参考](../../raw/model-api-reference/voice-customization-api-directory/voice-design-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-design-api-references)


