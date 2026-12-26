---
source_url: https://help.aliyun.com/zh/model-studio/qwen-livetranslate-go-sdk
---

# Qwen-LiveTranslate-Realtime Go SDK

使用 Go SDK 通过 WebSocket 调用 Qwen-LiveTranslate-Realtime 进行实时语音翻译。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../model-api-reference/more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

准备 `input.pcm`，格式为 16 kHz、16 位小端、单声道裸 PCM。可用 FFmpeg 转换录音。

<a id="code-block"></a>

```bash
ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm
```

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。SDK 会将 `model` 参数自动拼接到连接 URL 的查询字符串，设置 `WithURL` 时无需附带 `?model=...`。各模型支持地域请参见[实时语音/音视频翻译](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#8f2355abeb4ei)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

WebSocket`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

WebSocket`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime`

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将示例保存为 `main.go`，运行 `go run .`。示例使用 qwen3.5-livetranslate-flash-realtime 将录音翻译成英语。每帧发送 100 毫秒音频（3200 字节）。收到 `session.finished` 后，打印定稿译文并将译音保存为 `reply.pcm`。

<a id="code-block-2"></a>

```go
package main

import (
	"context"
	"fmt"
	"os"
	"sync"
	"time"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

type translateCallback struct {
	mu       sync.Mutex
	audio    []byte
	text     []string
	finished chan struct{}
	closed   chan struct{}
	errors   chan error
}

func (c *translateCallback) OnSessionCreated(string)  {}
func (c *translateCallback) OnSessionUpdated()        {}
func (c *translateCallback) OnInputTranscript(string) {}
func (c *translateCallback) OnTranscriptDelta(string) {}
func (c *translateCallback) OnSpeechStarted()         {}
func (c *translateCallback) OnSpeechStopped()         {}
func (c *translateCallback) OnClosed()                { close(c.closed) }

func (c *translateCallback) OnTranscriptDone(text string) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.text = append(c.text, text)
}

func (c *translateCallback) OnAudioDelta(data []byte) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.audio = append(c.audio, data...)
}

func (c *translateCallback) result() ([]string, []byte) {
	c.mu.Lock()
	defer c.mu.Unlock()
	return append([]string(nil), c.text...), append([]byte(nil), c.audio...)
}

func (c *translateCallback) OnResponseDone(resp *dashscope.RealtimeResponse) {
	if resp.Raw["status"] != "completed" {
		c.OnError(fmt.Errorf("响应 %s 的状态为 %v，详情为 %v", resp.ID, resp.Raw["status"], resp.Raw["status_details"]))
	}
}

func (c *translateCallback) OnRawEvent(ev map[string]interface{}) {
	if ev["type"] == "session.finished" {
		select {
		case <-c.finished:
		default:
			close(c.finished)
		}
	}
}

func (c *translateCallback) OnError(err error) {
	select {
	case c.errors <- err:
	default:
	}
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run() error {
	workspace := os.Getenv("DASHSCOPE_WORKSPACE_ID")
	if workspace == "" {
		return fmt.Errorf("请设置 DASHSCOPE_WORKSPACE_ID")
	}
	pcm, err := os.ReadFile("input.pcm")
	if err != nil {
		return err
	}
	if len(pcm) == 0 || len(pcm)%2 != 0 {
		return fmt.Errorf("input.pcm 需为非空 16 位裸 PCM")
	}
	c := &translateCallback{
		finished: make(chan struct{}),
		closed:   make(chan struct{}),
		errors:   make(chan error, 1),
	}
	s, err := dashscope.NewRealtime(os.Getenv("DASHSCOPE_API_KEY"), "qwen3.5-livetranslate-flash-realtime", &dashscope.RealtimeConfig{
		Voice:                   "Tina",
		TurnDetection:           &dashscope.TurnDetection{Type: "server_vad", Threshold: 0.2, SilenceDurationMS: 1000},
		InputAudioTranscription: map[string]interface{}{"model": "qwen3-asr-flash-realtime"},
		Translation:             map[string]interface{}{"language": "en"},
	}, c,
		dashscope.WithURL("wss://"+workspace+".cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime"),
		dashscope.WithWorkspaceID(workspace),
	)
	if err != nil {
		return err
	}
	defer s.Close()
	if err := s.Connect(); err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(context.Background(), 90*time.Second)
	defer cancel()

	ticker := time.NewTicker(100 * time.Millisecond)
	defer ticker.Stop()
	for offset := 0; offset < len(pcm); offset += 3200 {
		select {
		case err := <-c.errors:
			return err
		case <-c.closed:
			return fmt.Errorf("上传时连接已关闭")
		case <-ctx.Done():
			return ctx.Err()
		case <-ticker.C:
		}
		end := offset + 3200
		if end > len(pcm) {
			end = len(pcm)
		}
		frame := make([]byte, 3200)
		copy(frame, pcm[offset:end])
		if err := s.AppendAudio(frame); err != nil {
			return err
		}
	}
	if err := s.SendRawEvent(map[string]interface{}{"type": "session.finish"}); err != nil {
		return err
	}
	select {
	case <-c.finished:
	case err := <-c.errors:
		return err
	case <-c.closed:
		select {
		case <-c.finished:
		default:
			return fmt.Errorf("收到 session.finished 前连接已关闭")
		}
	case <-ctx.Done():
		return ctx.Err()
	}
	select {
	case err := <-c.errors:
		return err
	default:
	}
	texts, audio := c.result()
	if len(texts) == 0 || len(audio) == 0 {
		return fmt.Errorf("未收到完整的译文和译音")
	}
	for _, text := range texts {
		fmt.Println(text)
	}
	return os.WriteFile("reply.pcm", audio, 0644)
}
```

示例输出的音频为 24 kHz、16 位小端、单声道裸 PCM。

<a id="请求参数"></a>

## 请求参数

`func NewRealtime(apiKey, model string, cfg *RealtimeConfig, cb RealtimeCallback, opts ...Option) (*OmniRealtime, error)`

表中列出 SDK 使用的默认值。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `apiKey` | `string` | — | 必填。与接口地址同地域的 API Key。 |
| `model` | `string` | qwen-audio-3.1-realtime-flash | 传 qwen3.5-livetranslate-flash-realtime 或 qwen3.8-livetranslate-flash-realtime。为空时使用 Realtime 默认模型，不是翻译模型。 |
| `cfg` | `*RealtimeConfig` | `nil` | 会话配置。字段见下表。 |
| `cb` | `RealtimeCallback` | — | 必填。实现回调接口的对象。 |
| `WithURL` | `string` | — | 完整 WebSocket 地址。URL 中的 `model` 优先。 |
| `WithWorkspaceID` | `string` | — | 业务空间 ID。 |
| `WithWaitTimeout` | `time.Duration` | `30 * time.Second` | `Connect` 等待 `session.updated` 的超时时间。 |

<a id="realtimeconfig"></a>

### `RealtimeConfig`

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Modalities` | `[]string` | `["text", "audio"]` | 指定 3.5 的输出模态。仅需文本时，设为 `[]string{"text"}`。 |
| `OutputModalities` | `[]string` | `nil` | qwen3.8-livetranslate-flash-realtime 使用嵌套协议：设置 `OutputModalities` 为 `["text"]` 或 `["text","audio"]`，格式与音色写入 `audio.input`、`audio.output`，`turn_detection` 随之移入 `audio.input`。 |
| `Voice` | `string` | `longanqian_v3.1` | 显式指定 `Voice`，例如 `Tina`。SDK 补充的默认音色适用于 Qwen-Audio-Realtime。 |
| `InputFormat` | `string` | `pcm` | 输入音频格式（16 kHz）。 |
| `OutputFormat` | `string` | `pcm` | 输出音频格式（24 kHz）。 |
| `Audio` | `map[string]interface{}` | `nil` | 嵌套的音频输入与输出配置（`audio.input`、`audio.output`）。 |
| `Translation` | `map[string]interface{}` | `nil` | 下发 `session.translation`。`language` 为目标语言代码，默认 `en`；`corpus.phrases` 为热词映射，key 为源语言词汇、value 为目标译文。 |
| `InputAudioTranscription` | `map[string]interface{}` | `nil` | 使用 3.5 时，将此字段设为 `{"model": "qwen3-asr-flash-realtime"}`，即可通过 `OnInputTranscript` 单独接收源语种的识别结果。可通过 `input_audio_transcription.language` 指定源语种。3.8 自动识别源语种。 |
| `TurnDetection` | `*TurnDetection` | `Type: "server_vad"` | 设置语音活动检测模式和断句参数，详见下表。 |
| `Extra` | `map[string]interface{}` | `nil` | 覆盖初始 session 字段，例如 qwen3.8-livetranslate-flash-realtime 的 `input_modalities`（`["audio"]` 或 `["audio","video"]`）、`enable_voice_clone` 和 `voice_clone_options`。 |

<a id="turndetection"></a>

### `TurnDetection`

以下为 `TurnDetection` 为 `nil` 时 SDK 补充的配置。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Type` | `string` | `server_vad` | 3.5 使用 `server_vad`。3.8 在 `audio.input.turn_detection` 中使用 `speaker_detection`（服务端默认）或 `server_vad`。使用 `speaker_detection` 时将 `Threshold` 设为 `0.5`。 |
| `Threshold` | `float64` | `0.5` | 语音检测阈值。3.5 服务端默认值为 `0.2`。 |
| `SilenceDurationMS` | `int` | `800` | 语音结束后的最短静音时长。3.5 服务端默认值为 1000 毫秒。 |

3.8 的目标语种和输出模态在 `Connect` 发送的首次 `session.update` 中设置。需要变更时，请新建会话。将快速开始的模型 ID 改为 qwen3.8-livetranslate-flash-realtime，并使用以下 `RealtimeConfig`。

<a id="code-block-3"></a>

```go
&dashscope.RealtimeConfig{
	Voice:            "Tina",
	OutputModalities: []string{"text", "audio"},
	TurnDetection:    &dashscope.TurnDetection{Type: "speaker_detection", Threshold: 0.5},
	Translation:      map[string]interface{}{"language": "en"},
}
```

连接与鉴权参见 [WebSocket 接入](livetranslate-realtime-websocket-access-c83c6ed44456849c.md)，事件字段参见[客户端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)和[服务端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)，支持的语种和音色参见 [Qwen3.5-LiveTranslate-Flash-Realtime](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。

<a id="关键接口"></a>

## 关键接口

发送方法返回的错误表示序列化或写入失败。通过回调接收服务端结果和错误。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `Connect()` | `error` | 发送 `session.update` 并等待 `session.updated`。失败或关闭后请新建实例。 |
| `AppendAudio(pcm []byte)` | `error` | `input_audio_buffer.append`，传入裸 PCM，SDK 自动 Base64 编码。 |
| `AppendImage(img []byte)` | `error` | 原始 JPG 或 JPEG 图片。发送图片前，在 3.8 的 `Extra["input_modalities"]` 中设置 `[]string{"audio","video"}`。 |
| `CommitAudio()` | `error` | 在 3.5 的手动模式下，通过 `Extra` 将 `turn_detection` 设为 `null`，并在每轮结束时调用 `CommitAudio`。服务端会自动开始翻译。 |
| `ClearAudio()` | `error` | `input_audio_buffer.clear`，清空尚未提交的音频缓冲区。 |
| `SendRawEvent(v interface{})` | `error` | 音频发送完毕后，通过 `SendRawEvent` 发送 `session.finish`。继续接收剩余译文和译音，收到 `session.finished` 后关闭连接。 |
| `Close()` | — | 释放本地连接，可重复调用。 |

<a id="回调"></a>

## 回调

<a id="realtimecallback"></a>

### `RealtimeCallback`

回调串行执行。请在回调中缓存数据或发送非阻塞通知，在其他 goroutine 中处理播放、写盘和工具调用。

| 回调 | 对应服务端事件 |
| --- | --- |
| `OnSessionCreated(sessionID string)` | 收到 `session.created` 时触发，参数为新会话的 ID。 |
| `OnSessionUpdated()` | 服务端更新会话配置后触发，对应 `session.updated` 事件。 |
| `OnSpeechStarted()`, `OnSpeechStopped()` | 服务端检测到语音开始和结束时，分别返回 `input_audio_buffer.speech_started` 和 `input_audio_buffer.speech_stopped`。 |
| `OnInputTranscript(text string)` | `conversation.item.input_audio_transcription.completed`，输入音频的转写结果。 |
| `OnAudioDelta(data []byte)` | `response.audio.delta`，已解码的音频字节，不带 `response_id`。 |
| `OnTranscriptDelta(text string)` | 3.8 通过 `response.audio_transcript.delta` 返回新增的译文片段。 |
| `OnTranscriptDone(text string)` | 从 `response.audio_transcript.done` 的 `transcript` 字段获取本轮定稿译文。 |
| `OnResponseDone(resp *dashscope.RealtimeResponse)` | `response.done`，`RealtimeResponse.Raw` 为完整 `response` 对象，须检查 `status` 与 `status_details` 再使用音频。 |
| `OnError(err error)` | `error` 事件，以及连接、解码等本地错误。 |
| `OnClosed()` | 连接关闭，恰好一次且为最后一次回调。 |
| `OnRawEvent(ev map[string]interface{})` | 实现 `RawEventCallback` 可读取完整事件。 |

3.5 在 `OnRawEvent` 中通过 `response.audio_transcript.text` 的 `text` 和 `stash` 读取当前译文。纯文本模式下，3.5 的实时译文来自 `response.text.text`，3.8 的增量来自 `response.text.delta`。

仅输出文本时，在 `OnRawEvent` 中读取 `response.text.done` 的 `text`，无需等待或保存音频。

多轮对话可用 `OnRawEvent` 按 `response_id` 区分不同轮次的音频。

<a id="结果对象"></a>

## 结果对象

<a id="realtimeresponse"></a>

### `RealtimeResponse`

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `ID` | `string` | 本轮响应 ID。 |
| `Raw` | `map[string]interface{}` | 完整的 `response` 对象。 |

从 `Raw["usage"]` 读取服务端返回的 Token 用量 (`input_tokens`, `output_tokens`, `total_tokens`)。
