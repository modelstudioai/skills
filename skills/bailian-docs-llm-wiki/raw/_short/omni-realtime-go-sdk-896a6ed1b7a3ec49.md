---
source_url: https://help.aliyun.com/zh/model-studio/omni-realtime-go-sdk
---

# Qwen-Omni-Realtime Go SDK

使用 Go SDK 通过 WebSocket 与 Qwen-Omni-Realtime 进行端到端语音对话。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../model-api-reference/more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

准备 `input.pcm`，格式为 16 kHz、16 位小端、单声道裸 PCM，不是 WAV 或 MP3。可用 FFmpeg 转换录音。

<a id="code-block"></a>

```bash
ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm
```

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。SDK 会将 `model` 参数自动拼接到连接 URL 的查询字符串，设置 `WithURL` 时无需附带 `?model=...`。各模型支持地域请参见 [Qwen3.8-Omni-Flash-Realtime](../model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md)。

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

将示例保存为 `main.go`，运行 `go run .`。示例使用 qwen3.8-omni-flash-realtime 和 server\_vad，按 100 ms 一帧（3200 字节）上传音频，末尾补 1.5 秒静音触发本轮结束，收到首个 `response.done` 后保存 `reply.pcm`。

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

type realtimeCallback struct {
	mu       sync.Mutex
	audio    []byte
	response *dashscope.RealtimeResponse
	done     chan struct{}
	closed   chan struct{}
	errors   chan error
}

func (c *realtimeCallback) OnSessionCreated(string)  {}
func (c *realtimeCallback) OnSessionUpdated()        {}
func (c *realtimeCallback) OnInputTranscript(string) {}
func (c *realtimeCallback) OnTranscriptDelta(string) {}
func (c *realtimeCallback) OnTranscriptDone(string)  {}
func (c *realtimeCallback) OnSpeechStarted()         {}
func (c *realtimeCallback) OnSpeechStopped()         {}
func (c *realtimeCallback) OnClosed()                { close(c.closed) }

func (c *realtimeCallback) OnAudioDelta(data []byte) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.response == nil {
		c.audio = append(c.audio, data...)
	}
}

func (c *realtimeCallback) OnResponseDone(resp *dashscope.RealtimeResponse) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.response == nil {
		c.response = resp
		close(c.done)
	}
}

func (c *realtimeCallback) OnError(err error) {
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
	c := &realtimeCallback{
		done:   make(chan struct{}),
		closed: make(chan struct{}),
		errors: make(chan error, 1),
	}
	s, err := dashscope.NewRealtime(os.Getenv("DASHSCOPE_API_KEY"), "qwen3.8-omni-flash-realtime", &dashscope.RealtimeConfig{
		Audio: map[string]interface{}{
			"input":  map[string]interface{}{"format": map[string]interface{}{"type": "pcm", "sample_rate": 16000}},
			"output": map[string]interface{}{"voice": "Tina", "format": map[string]interface{}{"type": "pcm", "sample_rate": 24000}},
		},
		TurnDetection: &dashscope.TurnDetection{Type: "server_vad"},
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
	pcm = append(pcm, make([]byte, 16000*2*3/2)...)
	ticker := time.NewTicker(100 * time.Millisecond)
	defer ticker.Stop()
upload:
	for offset := 0; offset < len(pcm); offset += 3200 {
		select {
		case <-c.done:
			break upload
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
	select {
	case <-c.done:
	case err := <-c.errors:
		return err
	case <-c.closed:
		return fmt.Errorf("等待回复时连接已关闭")
	case <-ctx.Done():
		return ctx.Err()
	}
	select {
	case err := <-c.errors:
		return err
	default:
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	status, _ := c.response.Raw["status"].(string)
	if status != "completed" {
		return fmt.Errorf("本轮未完成，状态为 %q，详情为 %v", status, c.response.Raw["status_details"])
	}
	if len(c.audio) == 0 {
		return fmt.Errorf("未收到回复音频")
	}
	return os.WriteFile("reply.pcm", c.audio, 0644)
}
```

示例输出的音频为 24 kHz、16 位小端、单声道裸 PCM。

示例只处理首轮回复，请使用一段连续发言。语音中间较长的停顿可能触发提前断句。

<a id="适用模型"></a>

## 适用模型

| 模型 ID | 说明 |
| --- | --- |
| qwen3.8-omni-flash-realtime | 推荐型号，默认音色 `Tina`。接收文本、图片、流式音频与视频输入，返回文本与音频，支持 Function Calling、MCP 和联网搜索。必须使用业务空间专属域名。 |
| qwen3.5-omni-plus-realtime、qwen3.5-omni-flash-realtime | 默认音色 `Tina`。`idle_timeout_ms` 仅在这两个型号生效。 |

可选音色见[音色列表](../model-user-guide/model-experience/omni-modal/omni-voice-list.md)，自定义音色见[声音复刻](../model-user-guide/model-experience/omni-modal/qwen-omni-voice-cloning-user-guide.md)。对于 Qwen3.8-Omni-Flash-Realtime，建议在 `RealtimeConfig.Audio` 中设置 `output.voice`。该值优先于 `Voice`。

<a id="请求参数"></a>

## 请求参数

`func NewRealtime(apiKey, model string, cfg *RealtimeConfig, cb RealtimeCallback, opts ...Option) (*OmniRealtime, error)`

表中列出 SDK 使用的默认值。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `apiKey` | `string` | — | 必填。与接口地址同地域的 API Key。 |
| `model` | `string` | qwen-audio-3.1-realtime-flash | 显式传入下列 Omni 模型 ID，并选择配套音色。 |
| `cfg` | `*RealtimeConfig` | `nil` | 会话配置。字段见下表。 |
| `cb` | `RealtimeCallback` | — | 必填。实现回调接口的对象。 |
| `WithURL` | `string` | — | 完整 WebSocket 地址。URL 中的 `model` 优先。 |
| `WithWorkspaceID` | `string` | — | 业务空间 ID。 |
| `WithWaitTimeout` | `time.Duration` | `30 * time.Second` | `Connect` 等待 `session.updated` 的超时时间。 |

<a id="realtimeconfig"></a>

### `RealtimeConfig`

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Modalities` | `[]string` | `["text", "audio"]` | 输出模态。仅需文本时设为 `[]string{"text"}`。 |
| `Voice` | `string` | `longanqian_v3.1` | 显式指定 `Voice`，例如 `Tina`。SDK 补充的默认音色适用于 Qwen-Audio-Realtime。 |
| `InputFormat` | `string` | `pcm` | 默认写入 `input_audio_format`。当 `Audio` 或 `OutputModalities` 非 `nil` 时，写入 `audio.input.format.type`。 |
| `OutputFormat` | `string` | `pcm` | 默认写入 `output_audio_format`。当 `Audio` 或 `OutputModalities` 非 `nil` 时，写入 `audio.output.format.type`。 |
| `Audio` | `map[string]interface{}` | `nil` | 建议通过 `Audio` 中的 `input.format` 和 `output.format` 指定格式和采样率。显式指定的 `type` 会覆盖对应的格式字段。 |
| `Instructions` | `string` | `""` | 系统提示词。 |
| `EnableSearch` | `*bool` | `nil` | 设置 `enable_search`，控制是否启用联网搜索。 |
| `TranscriptionModel` | `string` | `""` | 将 `input_audio_transcription.model` 设为 qwen3-asr-flash-realtime，启用输入音频转写。 |
| `InputAudioTranscription` | `map[string]interface{}` | `nil` | 输入音频转写配置。覆盖 `TranscriptionModel` 生成的配置。 |
| `TurnDetection` | `*TurnDetection` | `Type: "server_vad"` | 轮次检测配置。 |
| `Extra` | `map[string]interface{}` | `nil` | 补充或覆盖 `session` 中的同名字段。使用 `tools` 配置工具，使用 `video` 配置视频输入。 |

<a id="turndetection"></a>

### `TurnDetection`

以下为 `TurnDetection` 为 `nil` 时 SDK 补充的配置。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Type` | `string` | `server_vad` | 轮次由 `TurnDetection.Type` 决定：`server_vad`（默认）按声学特征检测，`semantic_vad` 按语义有效性检测（Qwen3.8-Omni-Flash-Realtime 与 Qwen3.5-Omni-Realtime 系列支持），`semantic_vad_ec` 面向客服与商务场景（Qwen3.8-Omni-Flash-Realtime 系列支持）。 |
| `Threshold` | `float64` | `0.5` | 语音检测阈值，取值范围为 -1.0 到 1.0。 |
| `SilenceDurationMS` | `int` | `800` | 语音结束后的最短静音时长，取值范围为 200～6000 毫秒。 |

`Threshold` 和 `SilenceDurationMS` 仅在大于 0 时下发。如需设置零或负阈值，在 `Extra["turn_detection"]` 中传入完整对象。

手动提交时，在 `RealtimeConfig` 中用以下配置显式关闭 VAD。只设 `Type: "manual"` 会省略 `turn_detection`，服务端仍会启用 VAD。发送完一轮音频后，依次调用 `CommitAudio` 和 `CreateResponse`。

将下面的 `Extra` 字段加入快速开始中的 `RealtimeConfig`。

<a id="code-block-3"></a>

```go
Extra: map[string]interface{}{"turn_detection": nil},
```

多通道音频（1、2、4 声道，必须为 PCM、16000 Hz、s16le、interleaved）与视频聚合须在首段音频前配置，经 `Audio` 或 `Extra` 传入 `session.audio.input.format`、`session.video.input.representation_compact`，字段约束见[客户端事件](../model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md#session-audio)。Function Calling 与 MCP 可配置在同一会话的 `session.tools` 中，但都不能与联网搜索（`EnableSearch`）同时开启，详见[工具调用与联网搜索](../model-user-guide/model-experience/omni-modal/realtime.md#realtime-tools)。

连接与鉴权参见 [WebSocket 接入](../model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)，事件字段参见[客户端事件](../model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)和[服务端事件](../model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md)，可用模型参见[模型列表](../model-user-guide/get-started-with-models/models.md)。

<a id="关键接口"></a>

## 关键接口

发送方法返回的错误表示序列化或写入失败。通过回调接收服务端结果和错误。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `Connect()` | `error` | 发送 `session.update` 并等待 `session.updated`。失败或关闭后请新建实例。 |
| `AppendAudio(pcm []byte)` | `error` | `input_audio_buffer.append`，传入裸 PCM，SDK 自动 Base64 编码。 |
| `AppendImage(img []byte)` | `error` | `input_image_buffer.append`，传入 JPG/JPEG 原图。编码后不超过 256 KB，建议原图不超过 190 KB，超限本地报错；发送前至少已调用过一次 `AppendAudio`，建议 1 张/秒。 |
| `CommitAudio()` | `error` | `input_audio_buffer.commit`，Manual 模式下一起提交本轮音频与图片。 |
| `ClearAudio()` | `error` | `input_audio_buffer.clear`，清空尚未提交的音频缓冲区。 |
| `SendText(text string)` | `error` | `conversation.item.create`（`input_text`），只创建用户消息，不触发回复。 |
| `CreateItem(item map[string]interface{})`, `RetrieveItem(itemID string)`, `DeleteItem(itemID string)` | `error` | `conversation.item.create` / `conversation.item.retrieve` / `conversation.item.delete`，用于自定义对话项。 |
| `SendFunctionResult(callID, output string)` | `error` | `conversation.item.create`（`function_call_output`），回传工具结果后需再调用 `CreateResponse` 才会续答。 |
| `CreateResponse()`, `CreateResponseWithParams(params map[string]interface{})` | `error` | 发送 `response.create` 请求生成回复。调用 `CreateResponseWithParams` 时，传入 `nil` 可省略 `response` 字段，传入空映射则发送空对象。 |
| `CancelResponse()` | `error` | `response.cancel`，只取消当前生成，不结束会话。 |
| `UpdateSession(patch map[string]interface{})` | `error` | `session.update`，只发送给定 patch，不重新合并初始配置，也不等待确认。 |
| `SendRawEvent(v interface{})` | `error` | 任意事件，用于 SDK 未封装的事件与字段。 |
| `Close()` | — | 释放本地连接，可重复调用。 |

多轮对话可复用连接。收到最后一轮的 `OnResponseDone` 后再调用 `Close`。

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
| `OnTranscriptDelta(text string)`, `OnTranscriptDone(text string)` | `response.audio_transcript.delta` / `response.audio_transcript.done`，文本+音频输出时的应答文本。 |
| `OnResponseDone(resp *dashscope.RealtimeResponse)` | `response.done`，`RealtimeResponse.Raw` 为完整 `response` 对象，须检查 `status` 与 `status_details` 再使用音频。 |
| `OnError(err error)` | `error` 事件，以及连接、解码等本地错误。 |
| `OnClosed()` | 连接关闭，恰好一次且为最后一次回调。 |
| `OnRawEvent(ev map[string]interface{})` | 实现 `RawEventCallback` 可读取完整事件。 |

仅输出文本时，在 `OnRawEvent` 中读取 `response.text.done` 的 `text`，无需等待或保存音频。

其余事件不单独封装，实现可选的 `RawEventCallback.OnRawEvent` 读取完整 JSON：仅输出文本时的 `response.text.delta` / `response.text.done`、`response.audio.done`、`input_audio_buffer.committed` / `input_audio_buffer.cleared`、`conversation.item.created`、输入转写的 `.delta` / `.failed`、`response.output_item.*`、`response.content_part.*`、Function Calling 的 `response.function_call_arguments.*`，以及 [MCP 事件](../model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md#qwen38-server)。

仅输出文本或使用工具时，可按如下方式扩展快速开始中的 `realtimeCallback`。

<a id="code-block-4"></a>

```go
type rawCallback struct {
	*realtimeCallback
	text  string
	calls []string
}

func (c *rawCallback) OnRawEvent(ev map[string]interface{}) {
	c.mu.Lock()
	defer c.mu.Unlock()
	switch ev["type"] {
	case "response.text.done":
		c.text, _ = ev["text"].(string)
	case "response.function_call_arguments.done":
		args, _ := ev["arguments"].(string)
		c.calls = append(c.calls, args)
	}
}
```

将 `rc := &rawCallback{realtimeCallback: c}` 作为回调传给 `NewRealtime`。在 `OnResponseDone` 后，持有 `c.mu` 时读取 `rc.text` 和 `rc.calls`。仅输出文本时，将示例末尾的音频检查和文件写入替换为 `fmt.Println(rc.text)` 和 `return nil`。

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
