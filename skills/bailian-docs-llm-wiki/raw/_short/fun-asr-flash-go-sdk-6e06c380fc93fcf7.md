---
source_url: https://help.aliyun.com/zh/model-studio/fun-asr-flash-go-sdk
---

# Fun-ASR-Flash Go SDK

使用 Go SDK 调用 Fun-ASR-Flash，转写录音并获取识别文本。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../model-api-reference/more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[非实时语音识别](../model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md#4a43cc1bb7kxg)。
>
> `BaseURL` 只需填写基础地址（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），SDK 自动拼接接口路径。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将示例保存为 `main.go`，运行 `go run .`。示例使用公网 WAV 音频，`Audio` 也可填本地文件路径或 Base64 Data URI。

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
	workspace := os.Getenv("DASHSCOPE_WORKSPACE_ID")
	apiKey := os.Getenv("DASHSCOPE_API_KEY")
	req := &dashscope.TranscribeRequest{
		Model:       "fun-asr-flash-2026-06-15",
		Audio:       "https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav",
		Language:    "zh",
		SampleRate:  16000,
		BaseURL:     "https://" + workspace + ".cn-beijing.maas.aliyuncs.com",
		WorkspaceID: workspace,
	}

	res, err := dashscope.Transcribe(ctx, apiKey, req)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println(res.Text)
}
```

<a id="流式获取识别结果-sse"></a>

### 流式获取识别结果（SSE）

fun-asr-flash-2026-06-15 在音频时长不少于 1 分钟时分多次返回识别结果；短音频通常仅返回一次最终帧（详见[流式输出](../model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md#nrt03_streaming_h3)）。

将示例中调用 `Transcribe` 的一行替换为以下代码，保留后续错误处理和 `res.Text` 输出。

<a id="code-block-2"></a>

```go
res, err := dashscope.TranscribeStream(ctx, apiKey, req, func(text string) {
    fmt.Println(text)
})
```

<a id="请求参数"></a>

## 请求参数

每次请求处理一个文件，时长不超过 5 分钟，大小不超过 2 GB。

<a id="transcribe-transcribestream"></a>

### Transcribe / TranscribeStream

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `ctx` | `context.Context` | — | 控制请求超时和取消。 |
| `apiKey` | `string` | — | 所选地域的 API Key。 |
| `req` | `*TranscribeRequest` | — | 请求参数。 |
| `onDelta` | `func(string)` | `nil` | 通过 `onDelta` 回调接收流式文本。 |

<a id="transcriberequest"></a>

### TranscribeRequest

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Model` | `string` | qwen-audio-3.1-asr-flash | 模型 ID。调用本系列时须显式设为 fun-asr-flash-2026-06-15。 |
| `BaseURL` | `string` | — | [接口地址](#endpoints)中的 HTTPS 基础 URL，不含接口路径。 |
| `WorkspaceID` | `string` | `""` | 业务空间 ID（`X-DashScope-WorkSpace` 请求头）。 |
| `Audio` | `string` | — | 必填。待识别音频的公网/预签名 HTTP(S) URL、服务端本地文件路径（SDK 自动编码为 Data URI）或包含 MIME 类型的 Base64 Data URI。 |
| `Protocol` | `TranscribeProtocol` | `TranscribeProtocolASR` | 留空即可使用本模型的默认协议 `TranscribeProtocolASR`。 |
| `SampleRate` | `int` | `16000` | 音频采样率，单位为 Hz，设置时需与输入音频实际采样率一致。 |
| `Language` | `string` | `""` | 识别语种代码，对应 `language_hints`。留空时自动识别。 |
| `Input` | `map[string]interface{}` | `nil` | `Input["messages"]` 会替换整个消息列表。添加上下文时，含 `input_audio` 的 `user` 消息必须放在最后。 |
| `Extra` | `map[string]interface{}` | `nil` | 附加参数，覆盖 `parameters` 中的同名字段。 |
| `OnEvent` | `func(map[string]interface{})` | `nil` | 原始 SSE 事件的回调。 |
| `Extra["format"]` | `string` | — | 音频格式，需与输入音频一致。支持范围见[音频输入要求](../model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md#asr_audio_spec02)。 |
| `Extra["language_hints"]` | `[]string` | — | 识别语种代码列表，如 `[]string{"zh"}`。传入多个值时仅第一个生效；省略时自动识别。 |
| `Extra["vocabulary_id"]` | `string` | — | 预编译[热词表](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) ID，可跨请求复用。新加坡地域的子业务空间暂不支持热词功能。 |

模型的参数取值和限制见[接口参考](fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md)，音频格式与大小要求见[音频规格](../model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md#asr_audio_spec02)。本模型可转写 5 分钟以内的音频，支持 30 个语种，能力说明见 [fun-asr-flash-2026-06-15](fun-asr-flash-260d0286f39bb8d4.md)。

本地文件不超过 10 MiB 时自动转为 Base64 Data URI，SDK 不转码、不重采样；公网 URL 和 Data URI 原样发送，不受该大小检查限制。普通 JSON 请求默认总超时 120 秒，SSE 由 `ctx` 控制截止与取消。

<a id="关键接口"></a>

## 关键接口

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `Transcribe(ctx, apiKey, req)` | `*TranscribeResult, error` | 返回完整转写文本。 |
| `TranscribeStream(ctx, apiKey, req, onDelta)` | `*TranscribeResult, error` | 通过 `onDelta` 回调接收流式文本。 |

当前句的文本在上次结果末尾续写时，`onDelta` 只返回新增部分。如果已返回的文本发生修订，`onDelta` 会返回修订后的当前句全文。回调只传递非空文本。调用结束后，从 `res.Text` 读取完整转写结果。

<a id="结果对象"></a>

## 结果对象

<a id="transcriberesult"></a>

### TranscribeResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Text` | `string` | 本次响应中的累计转写文本。 |
| `RequestID` | `string` | 请求 ID。 |
| `Usage` | `*Usage` | `Usage.Duration` — 服务端返回的计费音频时长，单位为秒。 |
| `Raw` | `map[string]interface{}` | 完整 JSON 响应。流式调用时为最后一个事件。 |
