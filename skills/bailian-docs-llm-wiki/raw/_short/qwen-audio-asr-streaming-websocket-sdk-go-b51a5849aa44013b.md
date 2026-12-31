---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-go
---

# Qwen-Audio-ASR-Streaming Go SDK

使用 Go SDK 调用 Qwen-Audio-ASR-Streaming，边发送音频边接收实时识别结果。

<a id="前提条件"></a>

## 前提条件

按[安装说明](../model-api-reference/more-about-models/audio-go-sdk.md)安装 Go SDK，设置 `DASHSCOPE_API_KEY` 和 `DASHSCOPE_WORKSPACE_ID`。

将[示例音频](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav)保存至本地（如项目目录下的 `sample.wav`）。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[实时语音识别](../model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md#4a43cc1bb7kxg)。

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

此地域支持 qwen-audio-3.0-asr-flash-streaming，部署范围为欧盟。

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将以下示例保存为 `main.go`，执行 `go run .`。示例每 100 毫秒读取并发送 3200 字节的 WAV 音频，任务完成后打印定稿文本。

<a id="code-block"></a>

```go
package main

import (
	"fmt"
	"io"
	"os"
	"strings"
	"time"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

type callback struct {
	text strings.Builder
}

func (c *callback) OnStarted(string)             {}
func (c *callback) OnCompleted(*dashscope.Usage) {}
func (c *callback) OnError(error)                {}
func (c *callback) OnClosed()                    {}

func (c *callback) OnSentence(s *dashscope.Sentence) {
	if s != nil && s.SentenceEnd && s.Raw["heartbeat"] != true {
		c.text.WriteString(s.Text)
	}
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run() error {
	f, err := os.Open("sample.wav")
	if err != nil {
		return err
	}
	defer f.Close()

	workspace := os.Getenv("DASHSCOPE_WORKSPACE_ID")
	cb := &callback{}
	params := &dashscope.RecognitionParams{
		Format:     "wav",
		SampleRate: 16000,
	}
	r, err := dashscope.NewRecognition(os.Getenv("DASHSCOPE_API_KEY"), "qwen-audio-4-asr-streaming", params, cb,
		dashscope.WithURL("wss://"+workspace+".cn-beijing.maas.aliyuncs.com/api-ws/v1/inference"),
		dashscope.WithWorkspaceID(workspace))
	if err != nil {
		return err
	}
	defer r.Close()
	if err := r.Start(); err != nil {
		return err
	}

	buf := make([]byte, 3200)
	for {
		n, err := f.Read(buf)
		if n > 0 {
			if sendErr := r.SendAudioData(buf[:n]); sendErr != nil {
				return sendErr
			}
			time.Sleep(100 * time.Millisecond)
		}
		if err == io.EOF {
			break
		}
		if err != nil {
			return err
		}
	}
	if err := r.Stop(); err != nil {
		return err
	}
	fmt.Println(cb.text.String())
	return nil
}
```

<a id="请求参数"></a>

## 请求参数

<a id="newrecognition"></a>

### NewRecognition

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `apiKey` | `string` | — | 所选地域的 API Key。 |
| `WithURL` | `string` | — | 完整的 [WebSocket 地址](#endpoints)。 |
| `WithWorkspaceID` | `string` | `""` | 业务空间 ID（`X-DashScope-WorkSpace` 请求头）。 |
| `WithWaitTimeout` | `time.Duration` | `30 * time.Second` | `Start` 和 `Stop` 的等待超时。 |
| `model` | `string` | qwen-audio-3.1-asr-flash-streaming | 模型 ID，可选 qwen-audio-4-asr-streaming、qwen-audio-3.1-asr-flash-streaming 或 qwen-audio-3.0-asr-flash-streaming。 |
| `params` | `*RecognitionParams` | `nil` | 识别参数。通过 `Format` 和 `SampleRate` 指定音频格式和采样率。 |
| `cb` | `RecognitionCallback` | — | 识别结果回调。 |

<a id="recognitionparams"></a>

### RecognitionParams

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Format` | `string` | `"pcm"` | 音频格式，需与实际输入一致。支持 `pcm`、`wav`、`mp3`、`opus`、`speex`、`aac`、`amr`，格式约束见[客户端事件](qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md#9cae7e7b85ebm)。 |
| `SampleRate` | `int` | `16000` | 音频采样率，单位为 Hz，需与实际音频一致。 |
| `LanguageHints` | `[]string` | `nil` | 识别语种代码列表，如 `[]string{"zh", "en"}`。省略时自动识别语种。使用 qwen-audio-4-asr-streaming 时，中间结果仅支持中文、英语、日语、韩语、葡萄牙语、西班牙语、印尼语及其组合。如果指定的语种中包含其他语种，则只返回最终识别结果。 |
| `VocabularyID` | `string` | `""` | 适用于 qwen-audio-3.1-asr-flash-streaming 和 qwen-audio-3.0-asr-flash-streaming。预编译热词表 ID，可跨请求复用。热词[支持的地域与型号](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#supported-models)目前为华北2（北京）与新加坡，新加坡地域的子业务空间暂不支持热词功能。创建和维护词表的方法见[热词管理](../model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-go-sdk.md)。 |
| `MaxSentenceSilence` | `*int` | `nil` | 触发断句的静音时长阈值，单位为毫秒，取值范围 200～6000（服务端默认 800）。 |
| `Heartbeat` | `*bool` | `nil` | 持续发送静音音频时是否保持连接。开启后服务端可能返回心跳帧，用 `s.Raw["heartbeat"]` 判断并跳过。 |
| `Input` | `map[string]interface{}` | `nil` | 请求体的 `input` 对象。 |
| `Input["context"]` | `[]interface{}` | — | 传入前几轮对话或领域词汇，帮助模型识别专有名词。每轮中 `user` 消息须在 `assistant` 消息之前。`input_text` 和 `text` 类型的上下文消息各最多 5 条，超出时保留最近的 5 条；每轮 `user` 和 `assistant` 的 `text` 总长度不超过 400 个字符，超出部分从末尾截断。详见[上下文增强](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#ctx_enhance_h2)。 |
| `Extra` | `map[string]interface{}` | `nil` | 附加参数，覆盖 `parameters` 中的同名字段。 |
| `Extra["vocabulary"]` | `map[string]int` | — | 当前任务的[即时热词](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)及权重，如 `map[string]int{"启源": 5}`。普通热词权重为 1～5；权重为 50 的超级热词最多 50 个，与预编译热词合并超过 2000 个时随机保留 2000 个。热词支持的地域见[支持的模型与地域](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#supported-models)，新加坡地域的子业务空间暂不支持热词功能。 |
| `Extra["keep_dialect"]` | `bool` | — | 是否保留方言表达，仅适用于 qwen-audio-4-asr-streaming 和 qwen-audio-3.1-asr-flash-streaming。设为 `true` 时保留方言，默认转写为普通话。使用 qwen-audio-4-asr-streaming 时，该参数仅在最终结果中生效。 |
| `Extra["vad_model"]` | `string` | — | 仅适用于 qwen-audio-4-asr-streaming 和 qwen-audio-3.1-asr-flash-streaming。近讲使用 `near_meeting_16k`，远场使用默认值 `far_field_meeting_16k`。 |
| `Extra["multi_threshold_mode_enabled"]` | `bool` | — | 适用于 qwen-audio-3.1-asr-flash-streaming 和 qwen-audio-3.0-asr-flash-streaming。是否启用多阈值 VAD 断句。连续说话导致单句过长时可设为 `true`。 |
| `Extra["speech_noise_threshold"]` | `float64` | — | 语音与噪声判定阈值，取值范围 -1.0～1.0。值越高越容易将弱语音判为噪声。 |
| `Extra["special_word_filter"]` | `string` | — | 仅适用于 qwen-audio-3.1-asr-flash-streaming 和 qwen-audio-3.0-asr-flash-streaming。敏感词过滤规则的 JSON 字符串，用于替换或移除指定词语。 |
| `Extra["intermediate_result_enabled"]` | `bool` | — | 仅适用于 qwen-audio-4-asr-streaming。是否返回中间结果，默认值为 `true`。 |
| `Extra["pre_end_enabled"]` | `bool` | — | 适用于 qwen-audio-4-asr-streaming。是否开启预判停，默认值为 `false`。设为 `true` 后，模型会在正式断句前预判当前句是否结束。 |
| `Extra["disfluency_removal_enabled"]` | `bool` | — | 仅适用于 qwen-audio-4-asr-streaming。是否开启文本润色，默认值为 `false`。开启后，可按等级或提示词润色。两者都不传时使用默认润色。 |
| `Extra["smooth_level"]` | `int` | — | 仅适用于 qwen-audio-4-asr-streaming。润色等级，取值为整数 1～4。仅在开启文本润色时生效，不能与非空白的 `smooth_prompt` 同时使用。 |
| `Extra["smooth_prompt"]` | `string` | — | 仅适用于 qwen-audio-4-asr-streaming。润色提示词，描述期望的改写方式。仅在开启文本润色时生效。 |
| `Extra["speaker_diarization_enabled"]` | `bool` | — | 仅适用于 qwen-audio-4-asr-streaming。是否开启实时说话人分离（邀测中），默认值为 `false`。不能与文本润色同时开启。 |

模型的参数取值和限制见[接口参考](qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

<a id="关键接口"></a>

## 关键接口

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `NewRecognition(apiKey, model, params, cb, opts...)` | `*Recognition, error` | 创建识别客户端。 |
| `Start()` | `error` | 启动任务并等待 `task-started`。 |
| `SendAudioData(data []byte)` | `error` | 发送一帧音频，识别结果通过回调返回。 |
| `UpdateContext(input map[string]interface{})` | `error` | 仅适用于 qwen-audio-4-asr-streaming 和 qwen-audio-3.1-asr-flash-streaming。发送 `continue-task`，更新后续音频的上下文。 |
| `Stop()` | `error` | 发送 `finish-task`，等待最终结果和 `task-finished`。 |
| `Close()` | — | 释放连接。 |

<a id="回调"></a>

## 回调

`OnSentence` 同时包含中间结果和最终结果，以 `SentenceEnd` 区分，不要把每次更新都追加为全文。回调串行执行且须快速返回，打印、写盘等 I/O 放在业务协程；会话为一次性生命周期，任务结束或关闭后需新建实例。

示例在调用 `Start`、`SendAudioData` 和 `Stop` 后检查返回的错误。如需异步接收任务失败通知，请在 `OnError` 中处理。

<a id="recognitioncallback"></a>

### RecognitionCallback

| 回调方法 | 触发时机 |
| --- | --- |
| `OnStarted(taskID string)` | 服务端返回 `task-started` 确认任务已启动。 |
| `OnSentence(s *dashscope.Sentence)` | 当前句的识别结果。`SentenceEnd` 为 `true` 时是定稿。 |
| `OnCompleted(usage *dashscope.Usage)` | 收到 `task-finished` 任务正常结束。`Usage.Duration` 为服务端返回的累计音频处理时长（秒）；qwen-audio-3.1-asr-flash-streaming 按输入和输出 Token 计费，Token 用量从 `Usage.Raw` 读取，qwen-audio-3.0-asr-flash-streaming 按音频时长计费。<br>qwen-audio-4-asr-streaming：仅按音频时长（`Usage.Duration`）计费。 |
| `OnError(err error)` | 任务失败或连接异常中断。 |
| `OnClosed()` | 连接已关闭。 |

如需读取完整识别帧，可额外实现 `RecognitionResultCallback` (`OnRecognitionResult(result *dashscope.RecognitionResult)`)。

<a id="结果对象"></a>

## 结果对象

输入和输出 Token 用量分别从 `Usage.Raw["input_tokens"]` 和 `Usage.Raw["output_tokens"]` 读取。

qwen-audio-4-asr-streaming：`input_tokens` 仅统计上下文 Token，`output_tokens` 固定为 `0`。

<a id="recognitionresult"></a>

### RecognitionResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Sentence` | `*Sentence` | 当前句的识别结果。`SentenceEnd` 为 `true` 时是定稿。 |
| `RequestID` | `string` | 请求 ID。 |
| `Usage` | `*Usage` | `Usage.Duration` 为处理的音频时长（秒），`Usage.Raw` 保存用量明细。 |
| `Raw` | `map[string]interface{}` | 服务端返回的原始 `payload` 对象。 |

<a id="sentence"></a>

### Sentence

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Text` | `string` | 当前句的文本会随识别进度更新。 |
| `SentenceEnd` | `bool` | 是否为句末定稿。 |
| `BeginTime` | `int64` | 起始时间，单位为毫秒。 |
| `EndTime` | `int64` | 结束时间，单位为毫秒。 |
| `Words` | `[]Word` | `Word` 数组，包含字词及其时间戳。 |
| `Stash` | `*Sentence` | 下一句的暂存结果。 |
| `Raw` | `map[string]interface{}` | 服务端返回的原始 `output.sentence` 对象。 |

<a id="word"></a>

### Word

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `Text` | `string` | 字词文本。 |
| `Punctuation` | `string` | 字词后的标点符号。 |
| `BeginTime` | `int64` | 起始时间，单位为毫秒。 |
| `EndTime` | `int64` | 结束时间，单位为毫秒。 |
| `Raw` | `map[string]interface{}` | 原始数据，包含 `fixed`。 |
