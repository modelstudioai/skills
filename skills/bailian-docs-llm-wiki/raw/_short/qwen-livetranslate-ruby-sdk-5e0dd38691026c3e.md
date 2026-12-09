---
source_url: https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk
---

# Qwen-LiveTranslate-Realtime Ruby SDK

使用 Ruby SDK 调用 Qwen-LiveTranslate-Realtime，将中文录音实时翻译成英文并打印译文。

<a id="前提条件"></a>

## 前提条件

按 [Ruby SDK 安装说明](https://help.aliyun.com/zh/model-studio/ruby-sdk) 安装 SDK 并配置 API Key。将示例中的 `WorkspaceId` 替换为华北2（北京）的业务空间 ID，使用同地域的 API Key。

<a id="快速开始"></a>

## 快速开始

将示例保存为 `example.rb`，运行 `bundle exec ruby example.rb`。

<a id="code-block"></a>

```ruby
require 'dashscope'

def send_frame(client, frame, interval)
  deadline = Process.clock_gettime(Process::CLOCK_MONOTONIC) + interval
  client.append_audio(frame)
  while (remaining = deadline - Process.clock_gettime(Process::CLOCK_MONOTONIC)).positive?
    client.pump(remaining)
  end
end

client = DashScope::Qwen::Translator.new(
  model: 'qwen3.5-livetranslate-flash-realtime',
  url: 'wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime',
  source_language: 'zh',
  target_language: 'en'
)
client.on_translation_completed = ->(text, _) { puts text }
session_updated = false
client.on_raw_event = ->(type, _) { session_updated = true if type == 'session.updated' }
client.connect
client.pump_until(10) { session_updated }
unless session_updated
  client.abort
  raise 'Timed out waiting for session.updated.'
end
File.open('input.pcm', 'rb') do |input|
  while (frame = input.read(640))
  send_frame(client, frame, 0.02)
  end
end
client.finish
```

<a id="接口说明"></a>

## 接口说明

| 参数 | 说明 |
| --- | --- |
| `model`, `url` | 翻译模型 ID 和实时 WebSocket 地址。 |
| `source_language`, `target_language` | 源语种和目标语种。 |
| `voice` | 翻译语音使用的音色，按模型支持选择。 |

模型的参数取值和限制见[接口参考](livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。

调用 `connect` 建立连接后，用 `pump` 读取事件。收到 `session.updated` 后，再用 `append_audio` 发送音频。`on_translation_completed` 返回定稿。调用 `finish` 等待最后一段译文。

输入文件使用 16 kHz、16 位、单声道裸 PCM。`source_language` 和 `target_language` 按所选模型支持的语言填写。
