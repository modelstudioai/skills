---
source_url: https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk
---

# Fun-ASR-Flash Ruby SDK

使用 Ruby SDK 调用 Fun-ASR-Flash，转写本地录音并获取识别文本。

<a id="前提条件"></a>

## 前提条件

按 [Ruby SDK 安装说明](https://help.aliyun.com/zh/model-studio/ruby-sdk) 安装 SDK 并配置 API Key。将示例中的 `WorkspaceId` 替换为华北2（北京）的业务空间 ID，使用同地域的 API Key。

<a id="快速开始"></a>

## 快速开始

将示例保存为 `example.rb`，运行 `bundle exec ruby example.rb`。

<a id="code-block"></a>

```ruby
require 'dashscope'

client = DashScope::Transcription::FlashFileTranscriber.new(
  url: 'https://WorkspaceId.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation'
)
request = DashScope::Transcription::FlashFileTranscriber::Request.new(
  model: 'fun-asr-flash-2026-06-15',
  audio: 'input.wav',
  format: 'wav'
)
puts client.transcribe(request).text
```

<a id="接口说明"></a>

## 接口说明

| 参数 | 说明 |
| --- | --- |
| `url`, `http_timeout` | HTTPS 接口及 HTTP 超时，单位为秒。 |
| `model`, `audio` | 请求中的模型 ID 和音频输入。 |
| `format`, `sample_rate` | 音频格式及采样率。裸 PCM 输入需要提供实际采样率。 |

模型的参数取值和限制见[接口参考](fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md)。

`transcribe` 等待句终结果。需要接收中间结果时调用 `transcribe_streaming`，从每个 `Result` 读取 `text` 和 `sentence`。

`audio` 可填文件路径。示例使用 WAV。其他输入格式及限制见同目录的模型接口文档。
