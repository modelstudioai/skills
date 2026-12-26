---
source_url: https://help.aliyun.com/zh/model-studio/live-translator-client-events
---

# Qwen-LiveTranslate-Realtime 客户端事件

本文介绍千问实时语音/音视频翻译 API 的客户端事件，包括事件类型、参数和示例。

> 相关文档：[实时语音/音视频翻译-千问](../../../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。

> **说明**
>
> 本页为 Qwen-LiveTranslate-Realtime 的事件参考，事件定义以 WebSocket 接入为基础。AOQ、WebRTC 通过各自的数据通道收发模型事件，媒体通过媒体轨道传输。请先阅读[WebSocket 接入](../../../_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)、[WebRTC 接入](../../../_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md)或[AOQ 接入](livetranslate-realtime-aoq-access.md)。

WebSocket SDK 用法参见 [Python SDK](../../../_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md)和 [Java SDK](../../../_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md)。型号与协议选择参见[概述](live-translator-api.md)。

<a id="session-update"></a>

<a id="af43722339yva"></a>

## session.update

客户端建立 WebSocket 连接后，需首先发送该事件，用于更新会话的默认配置。

服务端收到 `session.update` 事件后，会校验参数。如果参数不合法，则返回错误；如果参数合法，则更新并返回完整的配置。

`type`string(必选)

事件类型，固定为`session.update`。

`session`object（可选）

会话配置。

<a id="accordion-属性"></a>

属性

`input_modalities`array（可选）

适用于 WebSocket 接入的 `qwen3.8-livetranslate-flash-realtime`。可设为 `["audio"]`（仅音频，默认）或 `["audio", "video"]`（音频和图片）。包含 `video` 时，模型才会处理 `input_image_buffer.append` 发送的图片。

`output_modalities`array（可选）

适用于 `qwen3.8-livetranslate-flash-realtime`。输出模态，可设置为 `["text"]`（仅文本）或 `["text", "audio"]`（文本和音频，默认值）。

`audio`object（可选）

适用于 `qwen3.8-livetranslate-flash-realtime`。音频配置。

<a id="accordion-属性-2"></a>

属性

`input`object

输入音频配置。

<a id="accordion-属性-3"></a>

属性

`format`object（可选）

输入音频格式。

<a id="accordion-属性-4"></a>

属性

`type`string（可选）

音频格式，可选值为 `pcm`（默认）和 `opus`。

`sample_rate`integer（可选）

输入音频的采样率，单位为 Hz，默认为 16000。

`turn_detection`object（可选）

语音检测配置。

> **说明**
>
> 配置 qwen3.8-livetranslate-flash-realtime 的语音检测时，必须将参数放在 `session.audio.input.turn_detection` 下，请勿沿用 qwen3.5-livetranslate-flash-realtime 的顶层 `session.turn_detection` 写法。在 3.8 模型中传入顶层 `session.turn_detection` 时，服务端不会报错，`session.updated` 也会正常回显传入值，但该配置实际不生效，仍按 `session.audio.input.turn_detection` 的默认配置（`speaker_detection`）执行。从 3.5 迁移时，请将原 `session.turn_detection` 中的配置项移至 `session.audio.input.turn_detection` 对象内（不要再嵌套一层 `turn_detection`）。

<a id="accordion-属性-5"></a>

属性

`type`string（可选）

可选值：`speaker_detection`（默认，开启实时说话人分离）、`server_vad`（语音活动检测）。如需通过 `silence_duration_ms` 调整断句所需的静音时长，请将 `type` 设为 `server_vad`。

`threshold`number（可选）

检测阈值。使用 `speaker_detection` 时，用于区分静音和有效人声，低于阈值的声音会被过滤，不输入模型；取值固定为 `0.5`。

`silence_duration_ms`integer（可选）

语音结束后判定断句所需保持静音的最短时长，单位为毫秒（ms）。不同 `type` 模式下的行为不同：

-   `server_vad` 模式：实际有效范围为 `200`～`2000`，不设置时默认按 `1000` 断句。设置大于 `2000`（如 `3000`、`6000`）时服务端不报错，实际按 `2000` 生效；设置小于 `200` 时服务端也不校验报错，仍建议按 `200`～`2000` 范围设置。
-   `speaker_detection` 模式（默认）：请勿设置小于 `3000` 的值。设为 `2900` 及以下时，服务端可能不再响应（无回显、无报错且不处理音频）；设为 `3000` 或省略该参数可正常使用。如需精细控制断句时长，建议改用 `server_vad` 模式。

`output`object（可选）

译音配置。

<a id="accordion-属性-6"></a>

属性

`voice`string（可选）

译音音色。未启用声音复刻时，默认使用 `Tina`。启用实时声音复刻且 `voice_clone_options.frequency` 为 `once` 或 `always` 时，设为 `default`。

`modalities`array（可选）

适用于 `qwen3.5-livetranslate-flash-realtime`。

模型输出模态设置，可选值：

-   \["text"\]
    
    仅输出文本。
    
-   \["text","audio"\]（默认值）
    
    输出文本与音频。
    

`voice`string（可选）

生成音频的音色。未启用声音复刻时，可设置为系统预设音色，可选值参见[支持的音色](../../../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#0a5bde7593gdk)。`qwen3.8-livetranslate-flash-realtime` 和 `qwen3.5-livetranslate-flash-realtime` 的默认音色为 `Tina`。

3.8 也支持在 `audio` 对象的 `output` 中设置音色。

> 启用声音复刻（`enable_voice_clone`为`true`）时，`voice`的取值取决于`voice_clone_options.frequency`：当`frequency`为`once`或`always`时，必须设置为`default`；当`frequency`为`never`时，设置为用户预先复刻的音色 ID。此时不可设置为系统预设音色，否则服务端会返回错误。

`enable_voice_clone`boolean（可选）

是否启用声音复刻。默认值为`false`。启用后，可在翻译时实时复刻输入音频的音色，也可使用预先复刻的音色。此时`voice`不再使用系统预设音色，需设置为`default`或用户预先通过[声音复刻 API](https://help.aliyun.com/zh/model-studio/qwen-omni-voice-cloning#h2-create)复刻的音色 ID。

`voice_clone_options`object（可选）

声音复刻控制参数，仅在`enable_voice_clone`为`true`时生效。

<a id="accordion-属性-7"></a>

属性

`frequency`string（可选）

音色复刻频率，可选值：

-   `never`
    
    不在服务端进行音色复刻，使用用户预先复刻好的音色。此时`voice`需设置为用户的复刻音色 ID。
    
-   `once`
    
    会话开始时基于输入音频进行一次音色复刻，后续输出复用该音色。适合单人演讲场景。此时`voice`需设置为`default`。
    
-   `always`
    
    每次输出前基于输入音频进行实时音色复刻，音色跟随输入动态变化。适合多人对话场景。此时`voice`需设置为`default`。
    

`sample_rate`integer（可选）

适用于 `qwen3.5-livetranslate-flash-realtime`。

输入音频的采样率，单位为Hz。可选值：

-   8000
-   16000（默认）

`input_audio_transcription`object（可选）

适用于 `qwen3.5-livetranslate-flash-realtime`。

`qwen3.8-livetranslate-flash-realtime` 的 ASR 始终开启，不支持关闭，识别结果免费。

输入音频相关配置。

<a id="accordion-属性-8"></a>

属性

`model`string|null（可选）

语音识别模型，默认值为 `qwen3-asr-flash-realtime`，ASR 默认启用。服务端会在翻译的同时返回输入音频的语音识别结果（源语言原文），通过`conversation.item.input_audio_transcription.text`和`conversation.item.input_audio_transcription.completed`事件返回。如需关闭 ASR，请将此参数显式设置为 `null`。

可选值：`qwen3-asr-flash-realtime`（默认，启用 ASR）、`null`（关闭 ASR）。

`language`string（可选）

翻译源语种，可选值：[支持的语种](../../../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#4ffd192226f0s)。默认不填写，此时模型会自动识别源语种。

`input_audio_format`string（可选）

适用于 `qwen3.5-livetranslate-flash-realtime`。

用户输入音频格式，可选值：

-   `pcm`（默认）
    
    未压缩的原始音频数据。
    
-   `opus`
    
    有损压缩音频编码，支持低延迟传输，适用于网络语音场景。
    

`output_audio_format`string（可选）

适用于 `qwen3.5-livetranslate-flash-realtime`。

输出音频格式，当前仅支持设为`pcm`。

`turn_detection`object|null（可选）

仅适用于 qwen3.5-livetranslate-flash-realtime。使用 qwen3.8-livetranslate-flash-realtime 时请改用 `session.audio.input.turn_detection`；在 3.8 模型中传入顶层 `session.turn_detection` 不会报错（`session.updated` 会正常回显），但配置不会生效。

语音活动检测（VAD，Voice Activity Detection）配置，用于控制语音起止的检测方式：

-   设为配置对象（默认值）：启用 VAD 模式。服务端自动检测语音起止，自动提交音频缓冲区并触发翻译响应，客户端无需发送`input_audio_buffer.commit`事件。
-   设为`null`：启用 Manual 模式。由客户端通过`input_audio_buffer.commit`事件手动提交音频缓冲区，服务端收到后自动开始生成翻译响应。

<a id="accordion-属性-9"></a>

属性

`type`string（可选）

VAD 类型，固定为`server_vad`。

`threshold`float（可选）

VAD 检测灵敏度。值越低，越容易将微弱声音（包括背景噪音）识别为语音；值越高，需要更清晰、音量更大的语音才能触发。

取值范围：\[-1.0, 1.0\]，默认值为 0.2。

`silence_duration_ms`integer（可选）

语音结束后需保持静音的最短时长（毫秒）。超过该时长后判定语音结束，服务端自动提交音频缓冲区并触发翻译响应。

取值范围：\[200, 6000\]，默认值为 1000。

`translation`object（可选）

翻译配置。

<a id="accordion-属性-10"></a>

属性

`language`string（可选）

翻译目标语种，可选值：[支持的语种](../../../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#4ffd192226f0s)。默认值为`en`。

`same_language_skip_options`object（可选）

`qwen3.8-livetranslate-flash-realtime` 不支持此参数。

同语种输出配置。当源语种与目标语种相同时，可跳过文本输出、音频输出或两者。仅当翻译目标语种为`zh`或`en`时生效。

<a id="accordion-属性-11"></a>

属性

`skip_text`boolean（可选）

是否在源语种与目标语种相同时跳过文本输出。

`skip_audio`boolean（可选）

是否在源语种与目标语种相同时跳过音频输出。

`corpus`object（可选）

热词配置，用于提升特定词汇的翻译准确性。

<a id="accordion-属性-12"></a>

属性

`phrases`object（可选）

热词映射表。key 为源语言词汇，value 为目标语言对应翻译。

示例：`{"人工智能": "Artificial Intelligence"}`

<a id="sec-tabs"></a>

<a id="qwen3-8-livetranslate-flash-realtime"></a>

<a id="qwen3-8-livetranslate-flash-realtime-h4"></a>

#### qwen3.8-livetranslate-flash-realtime

**默认模式（`speaker_detection`）**

<a id="code-block"></a>

```json
{
  "type": "session.update",
  "session": {
    "input_modalities": [
      "audio",
      "video"
    ],
    "output_modalities": [
      "text",
      "audio"
    ],
    "audio": {
      "input": {
        "format": {
          "type": "pcm",
          "sample_rate": 16000
        },
        "turn_detection": {
          "type": "speaker_detection",
          "threshold": 0.5
        }
      },
      "output": {
        "voice": "default"
      }
    },
    "enable_voice_clone": true,
    "voice_clone_options": {
      "frequency": "once"
    },
    "translation": {
      "language": "en",
      "corpus": {
        "phrases": {
          "人工智能": "Artificial Intelligence",
          "机器学习": "Machine Learning"
        }
      }
    }
  }
}
```

**自定义断句静音时长（`server_vad`）**

<a id="code-block-2"></a>

```json
{
  "type": "session.update",
  "session": {
    "audio": {
      "input": {
        "turn_detection": {
          "type": "server_vad",
          "silence_duration_ms": 1000
        }
      }
    }
  }
}
```

<a id="qwen3-5-livetranslate-flash-realtime"></a>

<a id="qwen3-5-livetranslate-flash-realtime-h4"></a>

#### qwen3.5-livetranslate-flash-realtime

<a id="code-block-3"></a>

```json
{
  "event_id": "event_ToPZqeobitzUJnt3QqtWg",
  "type": "session.update",
  "session": {
    "modalities": [
      "text",
      "audio"
    ],
    "voice": "default",
    "enable_voice_clone": true,
    "voice_clone_options": {
      "frequency": "once"
    },
    "sample_rate": 16000,
    "input_audio_format": "pcm",
    "output_audio_format": "pcm",
    "input_audio_transcription": {
      "model": "qwen3-asr-flash-realtime",
      "language": "zh"
    },
    "turn_detection": {
      "type": "server_vad",
      "threshold": 0.2,
      "silence_duration_ms": 1000
    },
    "translation": {
      "language": "en",
      "same_language_skip_options": {
        "skip_text": false,
        "skip_audio": false
      },
      "corpus": {
        "phrases": {
          "人工智能": "Artificial Intelligence",
          "机器学习": "Machine Learning"
        }
      }
    }
  }
}
```

<a id="input-audio-buffer-append"></a>

<a id="8d11313f2198k"></a>

## input\_audio\_buffer.append

WebSocket 接入时，向输入音频缓冲区追加音频字节。服务端使用此缓冲区检测并决定语音提交时机。

`type`string(必选)

事件类型，固定为`input_audio_buffer.append`。

`audio`string(必选)

Base64 编码的音频数据。

<a id="code-block-4"></a>

```json
{
    "event_id": "event_xxx",
    "type": "input_audio_buffer.append",
    "audio": "xxx"
}
```

<a id="input-audio-buffer-commit"></a>

<a id="ltcommit001h2"></a>

## input\_audio\_buffer.commit

提交输入音频缓冲区。仅在 Manual 模式（`turn_detection`设为`null`）下需要发送此事件；VAD 模式下服务端会自动提交，客户端无需发送。

服务端收到该事件后，会返回`input_audio_buffer.committed`事件确认，并自动开始生成翻译响应（无需再发送其他事件触发响应）。若音频缓冲区为空，服务端将返回错误事件。

`type`string(必选)

事件类型，固定为`input_audio_buffer.commit`。

<a id="code-block-5"></a>

```json
{
    "event_id": "event_xxx",
    "type": "input_audio_buffer.commit"
}
```

<a id="input-audio-buffer-clear"></a>

<a id="ltclear001h2"></a>

## input\_audio\_buffer.clear

清空输入音频缓冲区中尚未提交的音频数据。

`type`string(必选)

事件类型，固定为`input_audio_buffer.clear`。

<a id="code-block-6"></a>

```json
{
    "event_id": "event_xxx",
    "type": "input_audio_buffer.clear"
}
```

<a id="input-image-buffer-append"></a>

<a id="e27908854eaht"></a>

## input\_image\_buffer.append

WebSocket 接入时，将图像数据添加到图像缓冲区。图像可来自本地文件，或从视频流实时采集。

使用 `qwen3.8-livetranslate-flash-realtime` 时，先在 [session.update](#af43722339yva) 中将 `session.input_modalities` 设为 `["audio", "video"]`。旧请求省略此字段时仍可上传图片，但模型不会处理。

目前对图片输入有以下限制：

-   图像格式必须为 JPG 或 JPEG。建议分辨率为 480p 或 720p以获得最佳性能，最高不超过 1080p；
-   单张图片大小不大于500KB（Base64编码前）；
-   图片数据需要经过Base64编码；
-   以不超过每秒 2 张的频率向缓冲区添加图像；
-   发送 input\_image\_buffer.append 事件前，至少发送过一次 input\_audio\_buffer.append 事件。

`type`string(必选)

事件类型，固定为`input_image_buffer.append`。

`image`string(必选）

Base64 编码的图像数据。

<a id="code-block-7"></a>

```json
{
    "event_id": "event_xxx",
    "type": "input_image_buffer.append",
    "image": "xxx"
}
```

<a id="session-finish"></a>

<a id="f8075550b26jf"></a>

## session.finish

用于结束当前会话。发送此事件后，服务端响应流程：

-   已检测到语音：服务端完成剩余翻译；启用原文识别时，通过 [conversation.item.input\_audio\_transcription.completed](live-translator-server-events.md#asr003comph2) 事件返回完整原文。所有音频翻译完成后，发送 [session.finished](live-translator-server-events.md#5369266402pgb) 事件作为会话结束标识。
-   未检测到语音：服务端直接发送`session.finished`事件。

客户端监听到 `session.finished` 事件后，如需播放剩余译音，应先完成本地播放，再主动断开连接。

`type`string(必选)

事件类型，固定为`session.finish`。

<a id="code-block-8"></a>

```json
{
    "event_id": "event_xxx",
    "type": "session.finish"
}
```
