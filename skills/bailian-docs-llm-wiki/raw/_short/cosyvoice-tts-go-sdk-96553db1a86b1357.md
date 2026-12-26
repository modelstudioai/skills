---
source_url: https://help.aliyun.com/zh/model-studio/cosyvoice-tts-go-sdk
---

# CosyVoice Go SDK（HTTP）

使用 Go SDK 通过 HTTP 调用非实时语音合成 CosyVoice，支持非流式返回音频 URL 和 SSE 流式返回音频数据。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../model-api-reference/more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[非实时语音合成](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md#4a43cc1bb7kxg)。
>
> `BaseURL` 只需填写基础地址（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），SDK 自动拼接接口路径。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将示例保存为 `main.go`，运行 `go run .`。

<a id="sec-tabs-2"></a>

<a id="非流式"></a>

<a id="非流式-h4"></a>

#### 非流式

`Synthesize` 等待合成完成，返回音频 URL，由应用自行下载。

<a id="code-block"></a>

```go
package main

import (
	"context"
	"fmt"
	"os"
	"time"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	res, err := dashscope.Synthesize(ctx, os.Getenv("DASHSCOPE_API_KEY"), &dashscope.SynthesizeRequest{
		Model:       "cosyvoice-v3-flash",
		Text:        "今天是个好日子，适合构建人们喜爱的产品。",
		Voice:       "longanhuan_v3",
		Format:      "wav",
		SampleRate:  24000,
		BaseURL:     "https://" + os.Getenv("DASHSCOPE_WORKSPACE_ID") + ".cn-beijing.maas.aliyuncs.com",
		WorkspaceID: os.Getenv("DASHSCOPE_WORKSPACE_ID"),
	})
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println(res.AudioURL)
	fmt.Println(res.ExpiresAt)
}
```

<a id="流式-sse"></a>

<a id="流式-sse-h4"></a>

#### 流式（SSE）

`SynthesizeStream` 逐片接收音频。未传入 `onAudio` 回调时，SDK 将完整音频保存在 `res.AudioData` 中。

<a id="code-block-2"></a>

```go
package main

import (
	"context"
	"fmt"
	"os"
	"time"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	res, err := dashscope.SynthesizeStream(ctx, os.Getenv("DASHSCOPE_API_KEY"), &dashscope.SynthesizeRequest{
		Model:        "cosyvoice-v3-flash",
		Text:         "今天是个好日子，适合构建人们喜爱的产品。",
		Voice:        "longanhuan_v3",
		Format:       "wav",
		SampleRate:   24000,
		BaseURL:      "https://" + os.Getenv("DASHSCOPE_WORKSPACE_ID") + ".cn-beijing.maas.aliyuncs.com",
		WorkspaceID:  os.Getenv("DASHSCOPE_WORKSPACE_ID"),
	}, nil)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	if err := os.WriteFile("output.wav", res.AudioData, 0644); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println(res.RequestID)
}
```

<a id="请求参数"></a>

## 请求参数

调用 CosyVoice 时，请显式指定相互匹配的模型和音色。

模型的参数取值和限制见[接口参考](cosyvoice-tts-http-api-63e05680db50f996.md)，音色见[CosyVoice 音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)。更换模型时须同步更换对应版本的音色，例如 cosyvoice-v2 使用 `longxiaochun_v2` 等 v2 音色。

<a id="synthesizerequest"></a>

### SynthesizeRequest

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Model` | `string` | qwen-audio-3.1-tts-flash | 调用 CosyVoice 时，请显式指定相互匹配的模型和音色。 |
| `Text` | `string` | — | 必填。待合成文本。可直接传入纯文本。传入 SSML 文本时，将 `enable_ssml` 设为 `true`。 |
| `Voice` | `string` | `"longanhuan_v3.1"` | 调用 CosyVoice 时，请显式指定相互匹配的模型和音色。 |
| `Format` | `string` | `"mp3"` | 音频编码格式，可选 `mp3`、`pcm`、`wav` 或 `opus`。 |
| `SampleRate` | `int` | `22050` | 音频采样率（Hz）。可选 8000、12000、16000、22050、24000、44100、48000。默认值：`22050`。当 `format` 为 `opus` 时，采样率仅支持 8000、12000、16000、24000 和 48000 Hz。 |
| `BaseURL` | `string` | — | 仅填[接口地址](#endpoints)中的 `https://` 和域名，省略路径。 |
| `WorkspaceID` | `string` | — | 使用与[接口地址](#endpoints)对应的业务空间 ID 和 API Key。 |
| `Protocol` | `SynthesizeProtocol` | `"tts"` | 留空即可使用本模型的默认协议 `SynthesizeProtocolTTS`。 |
| `Extra` | `map[string]interface{}` | `nil` | 追加 `parameters`，同名键覆盖具名字段。 |
| `Input` | `map[string]interface{}` | `nil` | 扩展 `input` 并覆盖同名项。例如通过 `Input["rate"]` 调节语速。 |
| `OnEvent` | `func(map[string]interface{})` | `nil` | 每收到一个 SSE 事件时调用。 |
| `CollectAudio` | `bool` | `false` | 传入 `onAudio` 回调时，设为 `true` 可在逐片处理音频的同时将完整音频保存在 `res.AudioData` 中。 |

<a id="input"></a>

### `Input`

表中列出服务端默认值。未设置的键不会随请求发送。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Input["bit_rate"]` | `int` | `32` | 仅在 `format` 为 `opus` 时生效。音频码率（kbps），取值范围 \[6, 510\]。 |
| `Input["volume"]` | `int` | `50` | 音量，取值范围 \[0, 100\]。 |
| `Input["rate"]` | `float64` | `1.0` | 语速，取值范围 \[0.5, 2.0\]。 |
| `Input["pitch"]` | `float64` | `1.0` | 音调，取值范围 \[0.5, 2.0\]。 |
| `Input["word_timestamp_enabled"]` | `bool` | `false` | 仅适用于流式输出。是否返回字级时间戳。设为 `true` 时，可从 `output.sentence.words` 读取每个字的起止时间。复刻音色支持此功能。使用系统音色时，请在[音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)中查看所选音色是否支持时间戳。 |
| `Input["enable_ssml"]` | `bool` | — | 使用 SSML 时，将 `enable_ssml` 设为 `true`。支持的模型、音色与标签见[SSML](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#sl01_constraint_h3)。 |
| `Input["enable_markdown_filter"]` | `bool` | `false` | 是否先过滤输入文本中的 Markdown 标记再进行朗读合成（cosyvoice-v2 不支持）。 |
| `Input["seed"]` | `int` | `0` | 随机数种子，取值范围 0～65535（服务端默认 0）。 |
| `Input["instruction"]` | `string` | — | 控制方言、情感或角色等合成效果的指令。适用模型、音色与写法参见[指令控制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md#nrt_instruct_h3)。 |
| `Input["language_hints"]` | `[]string` | — | 通过 `Input["language_hints"]` 指定合成语种，例如 `[]string{"zh"}`。仅数组中的第一个值生效。 |
| `Input["enable_aigc_tag"]` | `bool` | `false` | 是否在 WAV、MP3 或 Opus 音频中写入 AIGC 隐性标识，仅适用于 cosyvoice-v3-plus、cosyvoice-v3-flash 和 cosyvoice-v2。 |
| `Input["aigc_propagator"]` | `string` | `UID` | AIGC 传播者标识，仅适用于 cosyvoice-v3-plus、cosyvoice-v3-flash 和 cosyvoice-v2，且仅当 `enable_aigc_tag` 为 `true` 时下发。 |
| `Input["aigc_propagate_id"]` | `string` | `Request ID` | AIGC 传播编号，仅适用于 cosyvoice-v3-plus、cosyvoice-v3-flash 和 cosyvoice-v2，且仅当 `enable_aigc_tag` 为 `true` 时下发。 |

<a id="关键接口"></a>

## 关键接口

| 方法 | 说明 |
| --- | --- |
| `Synthesize(ctx context.Context, apiKey string, req *SynthesizeRequest) (*SynthesizeResult, error)` | `Synthesize` 等待合成完成，返回音频 URL，由应用自行下载。 |
| `SynthesizeStream(ctx context.Context, apiKey string, req *SynthesizeRequest, onAudio func([]byte)) (*SynthesizeResult, error)` | 通过 `onAudio` 逐片处理已解码的音频，或传入 `nil` 获取完整音频。 |

非流式请求的默认总超时时间为 120 秒。流式请求通过 `ctx` 设置截止时间或取消请求。

<a id="结果对象"></a>

## 结果对象

<a id="synthesizeresult"></a>

### SynthesizeResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `AudioURL` | `string` | 完整音频文件的 URL，有效期 24 小时。 |
| `AudioID` | `string` | 合成音频的标识。 |
| `ExpiresAt` | `int64` | `AudioURL` 的过期时间戳。 |
| `AudioData` | `[]byte` | 解码后的音频数据。 |
| `RequestID` | `string` | 本次请求的唯一标识。 |
| `Sentence` | `map[string]interface{}` | 服务端在 `output.sentence` 中返回的句子信息。 |
| `FinishReason` | `string` | 合成任务的停止原因。 |
| `Usage` | `*Usage` | 用量随合成进度累计。流式调用的最后一个事件包含本次请求的总用量。 |
| `Raw` | `map[string]interface{}` | 原始响应数据。 |

<a id="usage"></a>

### Usage

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Characters` | `int` | 累计计费字符数。 |
| `Raw` | `map[string]interface{}` | 原始响应数据。 |
