---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby
---

# Qwen-Audio-TTS Ruby SDK

使用 Ruby SDK 调用 Qwen-Audio-TTS，将文本合成为语音并保存为 WAV 文件。

<a id="前提条件"></a>

## 前提条件

按 [Ruby SDK 安装说明](https://help.aliyun.com/zh/model-studio/ruby-sdk) 安装 SDK 并配置 API Key。将示例中的 `WorkspaceId` 替换为华北2（北京）的业务空间 ID，使用同地域的 API Key。

<a id="快速开始"></a>

## 快速开始

将示例保存为 `example.rb`，运行 `bundle exec ruby example.rb`。

<a id="code-block"></a>

```ruby
require 'dashscope'

client = DashScope::Speech::CosyVoiceSpeechSynthesizer.new(
  model: 'qwen-audio-3.1-tts-flash',
  url: 'wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference',
  voice: 'longanfengyue_v3.1',
  format: 'wav',
  sample_rate: 16_000
)
File.binwrite('output.wav', client.synthesize(['您好，欢迎使用百炼。']))
```

<a id="接口说明"></a>

## 接口说明

| 参数 | 说明 |
| --- | --- |
| `model`, `url`, `voice` | 模型 ID、WebSocket 地址和模型支持的音色。 |
| `format`, `sample_rate` | 返回音频的格式和采样率。 |

模型的参数取值和限制见[接口参考](qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)。

`synthesize` 接收文本分段并返回完整音频。需要边发送边接收时，通过 `on_audio` 接收音频，依次调用 `start`、`send_text` 和 `stop`。

`voice` 必须适用所选模型。`format` 和 `sample_rate` 取值须符合模型要求。合成完成后可读取 `usage` 或 `usage_text`。
