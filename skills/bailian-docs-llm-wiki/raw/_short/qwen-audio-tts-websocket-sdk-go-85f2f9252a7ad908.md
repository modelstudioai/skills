---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-go
---

# Qwen-Audio-TTS Go SDK（WebSocket）

使用 Go SDK 流式调用 Qwen-Audio-TTS，边发送文本边接收合成音频。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../model-api-reference/more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[实时语音合成](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#4a43cc1bb7kxg)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

WebSocket`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

WebSocket`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

WebSocket`wss://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api-ws/v1/inference`

部署范围：欧盟

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将示例保存为 `main.go`，运行 `go run .`。示例分段发送文本，`Finish` 返回后保存 mp3。

<a id="code-block"></a>

```go
package main

import (
	"fmt"
	"os"
	"sync"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

type ttsCallback struct {
	mu    sync.Mutex
	audio []byte
	err   error
}

func (c *ttsCallback) OnStarted(string)                             {}
func (c *ttsCallback) OnSentenceEvent(*dashscope.SynthesisSentence) {}
func (c *ttsCallback) OnCompleted(*dashscope.Usage)                 {}
func (c *ttsCallback) OnClosed()                                    {}

func (c *ttsCallback) OnError(err error) {
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.err == nil {
		c.err = err
	}
}

func (c *ttsCallback) OnAudioData(data []byte) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.audio = append(c.audio, data...)
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run() error {
	c := &ttsCallback{}
	s, err := dashscope.NewSpeechSynthesizer(os.Getenv("DASHSCOPE_API_KEY"), "qwen-audio-4-tts", &dashscope.SynthesisParams{
		Voice:      "longanhuan_v4",
		Format:     "mp3",
		SampleRate: 22050,
	}, c,
		dashscope.WithURL("wss://"+os.Getenv("DASHSCOPE_WORKSPACE_ID")+".cn-beijing.maas.aliyuncs.com/api-ws/v1/inference"),
		dashscope.WithWorkspaceID(os.Getenv("DASHSCOPE_WORKSPACE_ID")),
	)
	if err != nil {
		return err
	}
	defer s.Close()
	if err := s.Start(); err != nil {
		return err
	}
	for _, text := range []string{"您好，", "欢迎使用百炼语音合成。"} {
		if err := s.SendText(text); err != nil {
			return err
		}
	}
	if err := s.Finish(); err != nil {
		return err
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	if c.err != nil {
		return c.err
	}
	if len(c.audio) == 0 {
		return fmt.Errorf("未收到音频")
	}
	return os.WriteFile("output.mp3", c.audio, 0644)
}
```

<a id="请求参数"></a>

## 请求参数

模型的参数取值和限制见[接口参考](qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)，音色见[Qwen-Audio-TTS 音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `apiKey` | `string` | — | 必填。API Key。 |
| `model` | `string` | qwen-audio-3.1-tts-flash | 模型 ID。可选型号见[实时语音合成](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md)。 |
| `cb` | `SynthesisCallback` | — | 必填。任务和音频回调。 |
| `WithURL` | `string` | — | 完整的 [WebSocket 地址](#endpoints)。 |
| `WithWorkspaceID` | `string` | — | 使用与[接口地址](#endpoints)对应的业务空间 ID 和 API Key。 |
| `WithWaitTimeout` | `time.Duration` | `30 * time.Second` | 等待 `Start` 或 `Finish` 完成的超时时间。 |

以下属性属于 `SynthesisParams`。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Voice` | `string` | — | 必填。切换模型时须按[音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)选择与所选模型及地域匹配的音色。 |
| `Format` | `string` | `"mp3"` | 输出音频格式，支持 `pcm`、`wav`、`mp3`、`opus`。保存为 `.wav` 文件时须显式设为 `"wav"`。 |
| `SampleRate` | `int` | `22050` | 采样率，单位为 Hz，支持 `8000`、`16000`、`22050`、`24000`、`44100`、`48000`。 |
| `Volume` | `*int` | `nil` | 音量，取值范围 0～100（服务端默认 50）。 |
| `Rate` | `*float64` | `nil` | 语速倍率，取值范围 0.5～2.0（服务端默认 1.0）。 |
| `Pitch` | `*float64` | `nil` | 音调倍率，取值范围 0.5～2.0（服务端默认 1.0）。 |
| `WordTimestampEnabled` | `bool` | `false` | 是否开启字级别时间戳。默认值：`false`。仅在流式输出模式下可用。支持复刻音色；支持的系统音色请参见[Qwen-Audio-TTS音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)。 |
| `Extra` | `map[string]interface{}` | `nil` | 追加 `parameters`，同名键覆盖具名字段。使用 qwen-audio-4-tts 时，通过 `Extra` 传入 `speaker_timbre`、`speaker_prosody`、`speech_mode`、`duration`。取值和适用条件见[合成参数](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#qwen-tts4-controls)。 |

使用 `Rate` 调节语速，使用 `Pitch` 调节音调。它们分别对应请求参数 `rate` 和 `pitch`。

<a id="extra"></a>

### `Extra`

表中列出服务端默认值。未设置的键不会随请求发送。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Extra["text_type"]` | `string` | — | 固定为 `PlainText`。 |
| `Extra["bit_rate"]` | `int` | `32` | 音频码率（kbps）。音频格式为`mp3`或`opus`时，支持通过`bit_rate`参数调整码率。默认值：32。取值范围：\[6, 510\]。 |
| `Extra["enable_ssml"]` | `bool` | `false` | 是否开启 SSML 功能。默认值：`false`。设为 `true` 后，仅允许发送一次 `continue-task` 指令。SSML 的使用限制（支持的模型、音色和接口），请参见[使用限制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#sl01_constraint_h3)。 |
| `Extra["enable_markdown_filter"]` | `bool` | `false` | 是否启用 Markdown 过滤。启用后，服务会在合成前将 Markdown 转换成适合朗读的文本。默认值：`false`。设为 `true` 启用。 |
| `Extra["seed"]` | `int` | `0` | 随机数种子，取值范围 0～65535（服务端默认 0）。 |
| `Extra["instruction"]` | `string` | — | 设置指令，用于控制情感、语气、角色和表达风格等。具体使用说明请参见[指令控制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#12884a10929p9)。 |
| `Extra["language_hints"]` | `[]string` | — | 指定合成语种或方言，例如 `[]string{"zh"}`。仅数组中的第一个值生效。qwen-audio-4-tts 请参见[语言、方言和口音代码](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts4-languages)，qwen-audio-3.1-tts-flash 请参见[多语种与方言音色的设置方法](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts31-language-hints)。 |
| `Extra["hot_fix"]` | `map[string]interface{}` | — | 文本热修复配置，用于自定义指定词语的发音或对待合成文本进行替换。 |
| `Extra["enable_llm_tn"]` | `bool` | `true` | 是否启用智能文本规范化。默认值为 `true`。 |
| `Extra["enable_aigc_tag"]` | `bool` | `false` | 是否在 WAV、MP3 或 Opus 音频中写入 AIGC 隐性标识。 |
| `Extra["aigc_propagator"]` | `string` | `UID` | AIGC 传播者标识，仅当 `enable_aigc_tag` 为 `true` 时下发。 |
| `Extra["aigc_propagate_id"]` | `string` | `Request ID` | AIGC 传播编号，仅当 `enable_aigc_tag` 为 `true` 时下发。 |

<a id="关键接口"></a>

## 关键接口

| 方法 | 说明 |
| --- | --- |
| `NewSpeechSynthesizer(apiKey, model string, p *SynthesisParams, cb SynthesisCallback, opts ...Option) (*SpeechSynthesizer, error)` | 创建合成客户端。 |
| `Start() error` | 建联并等待 task-started。 |
| `SendText(text string) error` | 可多次分段发送。 |
| `Flush() error` | 请求合成已缓存的文本，保留当前任务。 |
| `Finish() error` | 等待 task-finished。 |
| `Cancel() error` | 只发送取消指令，不等待确认也不关闭连接。 |
| `Call(text string) error` | 在新实例上依次调用 `Start`、`SendText` 和 `Finish`，一次发送整段文本并完成合成。 |
| `Close()` | 幂等释放连接。 |

`SendText`：待合成文本。单次最多 20000 字符，累计最多 200000 字符。发送间隔不得超过 23 秒，否则连接超时。

<a id="回调"></a>

## 回调

| 回调属性 | 触发时机 |
| --- | --- |
| `OnStarted(taskID string)` | 服务端返回 `task-started` 确认任务已启动。 |
| `OnSentenceEvent(*SynthesisSentence)` | 句子事件。 |
| `OnAudioData(data []byte)` | 收到一个二进制音频分片（一段文本可能对应多个音频分片）。 |
| `OnCompleted(*Usage)` | 任务正常结束，返回累计用量。 |
| `OnError(err error)` | 任务失败或连接异常。 |
| `OnClosed()` | 连接关闭后触发的最后一个回调。 |

回调串行执行，只做短小内存操作，不要在回调中写盘、播放或同步调用 `Finish`；`OnClosed` 是最后一次回调。音频只经 `OnAudioData` 交付，SDK 不播放也不保存。示例在 `Finish` 成功后才写文件，仅适合短音频；长音频应边收边写，避免无限缓存。对象一次性，任务完成、失败或关闭后需新建对象。

<a id="结果对象"></a>

## 结果对象

<a id="synthesissentence"></a>

### SynthesisSentence

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Type` | `string` | 子事件类型，取值： `sentence-begin`、`sentence-synthesis`、`sentence-end`。 |
| `Text` | `string` | 合成文本。 |
| `Words` | `[]SynthesisWord` | 开启 `WordTimestampEnabled` 后服务端返回的字级时间戳数组，元素结构见[服务端事件](qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md#h4r9t7v9x3)。 |
| `Raw` | `map[string]interface{}` | 原始响应数据。 |

<a id="synthesisword"></a>

### SynthesisWord

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Text` | `string` | 字的文本内容。 |
| `BeginIndex` | `int` | 字在句子中的开始位置索引，从 0 开始。 |
| `EndIndex` | `int` | 字在句子中的结束位置索引，从 1 开始。 |
| `BeginTime, EndTime` | `int64` | 字级时间戳（毫秒）。 |
| `Raw` | `map[string]interface{}` | 原始响应数据。 |

<a id="usage"></a>

### Usage

qwen-audio-3.1-tts-flash 按输入和输出 Token 计费。qwen-audio-4-tts、qwen-audio-3.1-tts-plus 和 3.0 系列按字符计费。详情请参见[计费说明](../model-user-guide/test-1/model-pricing.md#qattcn002h3)。

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Characters` | `int` | 累计计费字符数。 |
| `Raw` | `map[string]interface{}` | 从 `input_tokens`、`output_tokens` 和 `total_tokens` 读取输入、输出和总 Token 数。 |
