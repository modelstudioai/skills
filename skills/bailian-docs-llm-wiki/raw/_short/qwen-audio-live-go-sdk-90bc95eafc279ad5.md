---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-live-go-sdk
---

# Qwen-Audio-Live Go SDK

使用 Go SDK 通过 WebSocket 建立 Qwen-Audio-Live 全双工语音会话，并处理工具委托。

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
> Qwen-Audio-Live 仅支持业务空间专属域名。将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。支持的地域和型号见[支持的模型](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-supported-models)，鉴权方式见 [WebSocket 接入](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。
>
> 使用 `WithURL` 时，请在地址中显式指定 `?model=qwen-audio-4-live`。省略查询参数时，SDK 默认连接 qwen-audio-3.1-live。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

WebSocket`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-4-live`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

WebSocket`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-4-live`

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将示例保存为 `main.go`，运行 `go run .`。示例每帧发送 100 毫秒音频（3200 字节），在录音结束后继续发送 10 秒静音，随后挂断并将回复保存为 `reply_live.pcm`。示例使用 `responses` 委托后端执行任务。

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

type liveCallback struct {
	mu            sync.Mutex
	audio         []byte
	errors        chan error
	closed        chan struct{}
	sessionClosed chan struct{}
}

func (c *liveCallback) OnSessionCreated(string)                       {}
func (c *liveCallback) OnSessionUpdated()                             {}
func (c *liveCallback) OnInputTranscriptDelta(string)                 {}
func (c *liveCallback) OnOutputTranscriptDelta(string)                {}
func (c *liveCallback) OnDelegationCreated(*dashscope.DelegationTask) {}
func (c *liveCallback) OnClosed()                                     { close(c.closed) }

func (c *liveCallback) OnAudioDelta(data []byte) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.audio = append(c.audio, data...)
}

func (c *liveCallback) OnError(err error) {
	select {
	case c.errors <- err:
	default:
	}
}

func (c *liveCallback) OnRawEvent(ev map[string]interface{}) {
	if ev["type"] == "session.closed" {
		select {
		case <-c.sessionClosed:
		default:
			close(c.sessionClosed)
		}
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
	c := &liveCallback{
		errors:        make(chan error, 1),
		closed:        make(chan struct{}),
		sessionClosed: make(chan struct{}),
	}
	s, err := dashscope.NewAudioLive(os.Getenv("DASHSCOPE_API_KEY"), workspace, &dashscope.AudioLiveConfig{
		Model:         "beta",
		Voice:         "zhixia",
		TurnDetection: &dashscope.TurnDetection{Type: "duplex"},
		Delegation:    &dashscope.AudioLiveDelegation{Type: "responses", Model: "qwen4-max"},
	}, c,
		dashscope.WithURL("wss://"+workspace+".cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-4-live"),
		dashscope.WithWaitTimeout(15*time.Second),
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
	pcm = append(pcm, make([]byte, 16000*2*10)...)
	ticker := time.NewTicker(100 * time.Millisecond)
	defer ticker.Stop()
	for offset := 0; offset < len(pcm); offset += 3200 {
		select {
		case err := <-c.errors:
			return err
		case <-c.closed:
			return fmt.Errorf("上传时连接已关闭")
		case <-c.sessionClosed:
			return fmt.Errorf("会话提前结束")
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
	if err := s.CloseSession(); err != nil {
		return err
	}
	timer := time.NewTimer(5 * time.Second)
	defer timer.Stop()
	select {
	case <-c.sessionClosed:
	case err := <-c.errors:
		return err
	case <-c.closed:
		select {
		case <-c.sessionClosed:
		default:
			return fmt.Errorf("未收到 session.closed 就断连")
		}
	case <-ctx.Done():
		return ctx.Err()
	case <-timer.C:
		return fmt.Errorf("等待 session.closed 超时")
	}
	s.Close()
	c.mu.Lock()
	defer c.mu.Unlock()
	if len(c.audio) == 0 {
		return fmt.Errorf("未收到回复音频")
	}
	return os.WriteFile("reply_live.pcm", c.audio, 0644)
}
```

示例输出的音频为 24 kHz、16 位小端、单声道裸 PCM。

定时挂断可能截断较长的回复。通话应用应在用户挂断或取消通话时调用 `CloseSession`。

<a id="请求参数"></a>

## 请求参数

`func NewAudioLive(apiKey, workspaceID string, cfg *AudioLiveConfig, cb AudioLiveCallback, opts ...Option) (*AudioLive, error)`

表中列出 SDK 使用的默认值。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `apiKey` | `string` | — | 必填。与接口地址同地域的 API Key。 |
| `workspaceID` | `string` | — | 所选地域的业务空间 ID。 |
| `cfg` | `*AudioLiveConfig` | `nil` | 会话配置。字段见下表。 |
| `cb` | `AudioLiveCallback` | — | 必填。实现回调接口的对象。 |
| `WithURL` | `string` | — | 传入所选地域的[完整 WebSocket 地址](#endpoints)。连接 qwen-audio-4-live 时，地址须包含 `?model=qwen-audio-4-live`。省略 `WithURL` 时，SDK 使用 `workspaceID` 构造北京地域的 qwen-audio-3.1-live 地址。 |
| `WithWaitTimeout` | `time.Duration` | `30 * time.Second` | `Connect` 等待 `session.updated` 的超时时间。 |

<a id="audioliveconfig"></a>

### `AudioLiveConfig`

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Model` | `string` | qwen-audio-4.0-realtime-preview | 对应 `session.model`。连接 qwen-audio-4-live 时传 `beta`，连接 qwen-audio-3.1-live 时可用 SDK 默认值。 |
| `Modalities` | `[]string` | `["text", "audio"]` | 前台模型输出的模态。 |
| `Voice` | `string` | `yunshu` | SDK 默认传入云舒。选择知夏时显式传入 `zhixia`。详见[配置音色](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-configure-voice)。 |
| `Instructions` | `string` | `""` | 前台提示词。`Connect` 建立连接时，如果 `Instructions` 为 `""`，SDK 会省略 `session.instructions`。如需清空 qwen-audio-4-live 的前台基础提示词，请在建立连接时向 `Extra` 添加 `"instructions": ""`，或在后续调用 `UpdateSession` 时传入该键值对。 |
| `TurnDetection` | `*TurnDetection` | `Type: "duplex"` | 调用 qwen-audio-3.1-live 且使用 `duplex` 时，前台模型选择 qwen-audio-4.0-realtime-preview。 |
| `Delegation` | `*AudioLiveDelegation` | `Type: "responses"` | 委托配置。 |
| `Delegation.Type` | `string` | `responses` | `responses` 由后台模型执行任务，`client` 由应用执行。qwen-audio-4-live 还可传 `none` 关闭委派。如需指定人设，可通过 `Instructions` 设置[前台提示词](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-prompts-none)。 |
| `Delegation.Model` | `string` | qwen4-max | `responses` 模式使用的后端模型。 |
| `Extra` | `map[string]interface{}` | `nil` | 补充或覆盖 `session` 中的同名字段。例如 `tools` 和 `transport`。qwen-audio-4-live 的历史消息和待机参数见[管理会话](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-sessions)。 |

`NewAudioLive` 使用独立的 `/live` 协议，与 Realtime 系列的 `/realtime`（含实时翻译）不是同一套事件与轮次流程，不能混用入口或地址。

连接与鉴权参见 [WebSocket 接入](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)，事件字段参见[客户端事件](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)和[服务端事件](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)，能力与限制参见 [Qwen-Audio-Live](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md)。

<a id="关键接口"></a>

## 关键接口

发送方法返回的错误表示序列化或写入失败。通过回调接收服务端结果和错误。

| 方法 | 返回类型 | 协议事件 | 说明 |
| --- | --- | --- | --- |
| `Connect()` | `error` | `session.update` | 发送 `session.update` 并等待 `session.updated`。失败或关闭后请新建实例。 |
| `AppendAudio(pcm []byte)` | `error` | `session.input_audio.append` | 发送一帧裸 PCM 音频。SDK 自动进行 Base64 编码。 |
| `MuteInput()`, `UnmuteInput()` | `error` | `session.input_audio.mute` / `session.input_audio.unmute` | 将音频输入静音或恢复音频输入。 |
| `SendUserText(text string)` | `error` | `session.item.create` | 发送用户输入的文本。 |
| `CreateResponse()` | `error` | `response.create` | 发起后台生成任务。 |
| `SendFunctionResult(callID, output string)` | `error` | `session.item.create` | 通过 `function_call_output` 回传函数调用结果。 |
| `AppendThinking(delegationID, text string)` | `error` | `session.thinking.append` | 更新任务进度。 |
| `AppendInstruction(delegationID, text, taskID string)` | `error` | `session.instruction.append` | 提供需要用户补充的问题。 |
| `AppendCommentary(delegationID, content string)`, `AppendCommentaryWithParams(params map[string]interface{})` | `error` | `session.commentary.append` | 回传本连接受理的任务结果，也可提交用户文本。 |
| `CreateResponseItem(item map[string]interface{})` | `error` | `response.item.create` | 在 Responses 模式中添加后台输入。 |
| `CloseSession()` | `error` | `session.close` | 发送 `session.close`，收到 `session.closed` 后再调用 `Close`。 |
| `Close()` | — | — | 释放本地连接，可重复调用。 |

语音输入静音和取消静音只影响上行音频。提交用户文本时无需调用 `CreateResponse`。主动创建独立的后台任务时，先用 `CreateResponseItem` 提供输入，再调用 `CreateResponse`。

<a id="回调"></a>

## 回调

<a id="audiolivecallback"></a>

### `AudioLiveCallback`

回调串行执行。请在回调中缓存数据或发送非阻塞通知，在其他 goroutine 中处理播放、写盘和工具调用。

| 回调 | 对应服务端事件 | 说明 |
| --- | --- | --- |
| `OnSessionCreated(sessionID string)` | `session.created` | 收到 `session.created` 时触发，参数为新会话的 ID。 |
| `OnSessionUpdated()` | `session.updated` | 服务端更新会话配置后触发，对应 `session.updated` 事件。 |
| `OnInputTranscriptDelta(text string)` | `session.input_transcript.delta` | 收到用户语音的转写。 |
| `OnOutputTranscriptDelta(text string)` | `session.output_transcript.delta` | 收到前台语音回复的字幕。 |
| `OnAudioDelta(data []byte)` | `session.output_audio.delta` | 接收已解码的 16 位小端 PCM 音频分片。 |
| `OnDelegationCreated(task *dashscope.DelegationTask)` | `session.delegation.created` | 前台模型派发任务。 |
| `OnError(err error)` | `error` | `error` 事件，以及连接、解码等本地错误。 |
| `OnClosed()` | — | 连接关闭，恰好一次且为最后一次回调。 |
| `OnRawEvent(ev map[string]interface{})` | — | 实现 `RawEventCallback` 可读取完整事件。 |

`session.usage.updated` 返回累计用量。最终时长见 `session.closed` 的 `usage.seconds`。qwen-audio-4-live 的正常和待机时长分别为 `usage.active_seconds` 和 `usage.paused_seconds`。

<a id="结果对象"></a>

## 结果对象

<a id="delegationtask"></a>

### `DelegationTask`

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `DelegationID` | `string` | 委托任务标识。 |
| `TaskID` | `string` | qwen-audio-3.1-live 的任务标识。qwen-audio-4-live 不下发此字段。 |
| `Summary` | `string` | 任务摘要。 |
| `Arguments` | `map[string]interface{}` | 任务参数。qwen-audio-4-live 的 `arguments` 是可选的 JSON 字符串，需从 `task.Raw["arguments"]` 读取并解析。 |
| `Raw` | `map[string]interface{}` | 包含委托任务信息的完整 `session.delegation.created` 事件。 |

<a id="客户端委托"></a>

## 客户端委托

把 `Delegation.Type` 设为 `client` 后，`OnDelegationCreated` 返回 `DelegationTask`。从 `Summary` 读取任务目标，从 `Raw["context"]` 读取上下文。在回调中按本次操作的 `DelegationID` 去重，再将任务放入应用已有的有界执行队列，队列满时须报错或终止，不能丢任务。以下函数由队列的工作协程调用，`execute` 是应用已有的执行器。

<a id="code-block-3"></a>

```go
func handleTask(ctx context.Context, s *dashscope.AudioLive, task *dashscope.DelegationTask,
	execute func(context.Context, *dashscope.DelegationTask) (string, error)) error {
	if task == nil || task.DelegationID == "" {
		return fmt.Errorf("缺少 delegation_id")
	}
	id := task.DelegationID
	if err := s.AppendThinking(id, "正在处理任务"); err != nil {
		return err
	}
	output, taskErr := execute(ctx, task)
	if err := ctx.Err(); err != nil {
		return err
	}
	params := map[string]interface{}{"delegation_id": id}
	if taskErr != nil {
		params["error"] = map[string]interface{}{"code": "client_task_failed", "message": taskErr.Error()}
	} else {
		params["content"] = output
	}
	return s.AppendCommentaryWithParams(params)
}
```

按本次操作的 `DelegationID` 去重。用 `AppendThinking` 回传进度，需要用户补充信息时调用 `AppendInstruction`（qwen-audio-4-live 的 `taskID` 传空字符串）。用 `AppendCommentary` 或 `AppendCommentaryWithParams` 回传结果或业务错误。修改、查询和取消见[服务端事件](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md#live-delegation-update)。

前台函数调用从 `session.event` 内的 `response.output_item.done` 读取 `function_call`，按 `call_id` 去重后用 `SendFunctionResult` 回传。自动委派的后台任务调用自定义函数时，从 `response.event` 读取调用信息，用 `CreateResponseItem` 回传结果。以上两种情况均无需再调用 `CreateResponse`。
