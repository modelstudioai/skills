---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-go-sdk
---

# Qwen-Audio-ASR-Filetrans Go SDK

使用 Go SDK 调用 Qwen-Audio-ASR-Filetrans，提交录音文件转写任务并获取结果。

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
> `WithURL` 只需填写基础地址（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），SDK 自动拼接接口路径。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/asr/transcription`

<a id="快速开始"></a>

## 快速开始

以下示例使用华北2（北京）地域的[接口地址](#endpoints)。

将以下示例保存为 `main.go`，执行 `go run .`。示例提交一个音频 URL，等待任务完成后下载结果文件并打印各音轨的转写文本。

<a id="code-block"></a>

```go
package main

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"time"

	"github.com/dashscope/dashscope-sdk-audio-go/dashscope"
)

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func run() error {
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Minute)
	defer cancel()
	workspace := os.Getenv("DASHSCOPE_WORKSPACE_ID")
	svc, err := dashscope.NewTranscriptionService(os.Getenv("DASHSCOPE_API_KEY"),
		dashscope.WithURL("https://"+workspace+".cn-beijing.maas.aliyuncs.com"),
		dashscope.WithWorkspaceID(workspace))
	if err != nil {
		return err
	}
	task, err := svc.Call(ctx, &dashscope.TranscriptionRequest{
		Model:    "qwen-audio-3.1-asr-flash-filetrans",
		FileURLs: []string{"https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav"},
	}, time.Second)
	if task != nil {
		fmt.Println("任务 ID：", task.ID, "状态：", task.Status)
	}
	if err != nil {
		return err
	}
	if len(task.Results) == 0 {
		return fmt.Errorf("任务 %s 没有返回转写结果", task.ID)
	}

	for _, file := range task.Results {
		if file.Status != "SUCCEEDED" || file.TranscriptionURL == "" {
			return fmt.Errorf("子任务状态为 %s，错误码为 %s，错误信息为 %s", file.Status, file.Code, file.Message)
		}
		if err := printText(ctx, file.TranscriptionURL); err != nil {
			return err
		}
	}
	return nil
}

func printText(ctx context.Context, url string) error {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return fmt.Errorf("转写结果的下载地址无效")
	}
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		return fmt.Errorf("无法下载转写结果")
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("下载转写结果失败，HTTP 状态为 %s", resp.Status)
	}
	var result struct {
		Transcripts []struct {
			Text string `json:"text"`
		} `json:"transcripts"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {
		return err
	}
	for _, track := range result.Transcripts {
		fmt.Println(track.Text)
	}
	return nil
}
```

<a id="请求参数"></a>

## 请求参数

每次请求处理一个文件，时长不超过 12 小时，大小不超过 2 GB。

<a id="newtranscriptionservice-call-wait"></a>

### NewTranscriptionService / Call / Wait

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `apiKey` | `string` | — | 所选地域的 API Key。 |
| `WithURL` | `string` | — | [接口地址](#endpoints)中的 HTTPS 基础 URL，不含接口路径。 |
| `WithWorkspaceID` | `string` | `""` | 业务空间 ID（`X-DashScope-WorkSpace` 请求头）。 |
| `ctx` | `context.Context` | — | 控制请求超时和取消。 |
| `req` | `*TranscriptionRequest` | — | 请求参数。 |
| `pollInterval` | `time.Duration` | `time.Second` | 轮询间隔。传入 0 或负值时使用 1 秒。 |

<a id="transcriptionrequest"></a>

### TranscriptionRequest

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `Model` | `string` | qwen-audio-3.1-asr-flash-filetrans | 模型 ID，可选 qwen-audio-3.1-asr-flash-filetrans 或 qwen-audio-3.0-asr-flash-filetrans。 |
| `FileURLs` | `[]string` | — | 必填。服务端可访问的 HTTP(S) 音视频 URL 数组（每次请求传入 1 个 URL；使用 OSS 预签名 URL 时需确保转写期间签名有效）。 |
| `Input` | `map[string]interface{}` | `nil` | 请求体的 `input` 对象。 |
| `Input["context"]` | `[]map[string]interface{}` | — | 传入前几轮对话或领域词汇，帮助模型识别专有名词。每轮中 `user` 消息须在 `assistant` 消息之前。`input_text` 和 `text` 类型的上下文消息各最多 5 条，超出时保留最近的 5 条；每轮 `user` 和 `assistant` 的 `text` 总长度不超过 400 个字符，超出部分从末尾截断。详见[上下文增强](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#ctx_enhance_h2)。 |
| `Parameters` | `map[string]interface{}` | `nil` | 转写参数。 |
| `Parameters["channel_id"]` | `[]int` | — | 待转写的音轨索引，从 0 开始。默认识别第一个音轨，各音轨独立计费。 |
| `Parameters["diarization_enabled"]` | `bool` | — | 是否启用说话人分离（仅支持单声道音频，建议时长不超过 2 小时）。开启后从结果句子的 `speaker_id` 读取说话人编号。 |
| `Parameters["speaker_count"]` | `int` | — | 说话人数量参考值，取值范围 2～100，仅开启 `diarization_enabled` 时生效；省略时自动判断。 |
| `Parameters["language_hints"]` | `[]string` | — | 识别语种代码列表，如 `[]string{"zh", "en"}`。最多 4 个生效，省略时自动识别。 |
| `Parameters["keep_dialect"]` | `bool` | — | 是否保留方言表达，仅适用于 qwen-audio-3.1-asr-flash-filetrans。设为 `true` 时保留方言，默认转写为普通话。 |
| `Parameters["vocabulary_id"]` | `string` | — | 预编译热词表 ID，可跨请求复用。新加坡地域的子业务空间暂不支持热词功能。 |
| `Parameters["vocabulary"]` | `map[string]int` | — | 即时热词及权重，如 `map[string]int{"启源": 5}`。普通热词权重为 1～5；权重为 50 的超级热词最多 50 个，与预编译热词合并超过 2000 个时随机保留 2000 个。新加坡地域的子业务空间暂不支持热词功能。 |
| `Parameters["special_word_filter"]` | `string` | — | 敏感词过滤规则的 JSON 字符串，用于替换或移除指定词语；省略时仍默认启用系统内置敏感词表，如需关闭内置词表可在 JSON 中将 `system_reserved_filter` 设为 `false`。 |

模型的参数取值和限制见[接口参考](qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)。

<a id="关键接口"></a>

## 关键接口

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `NewTranscriptionService(apiKey, opts...)` | `*TranscriptionService, error` | 创建异步转写客户端。 |
| `Create(ctx, req)` | `*TranscriptionTask, error` | 提交任务并返回任务 ID。 |
| `Fetch(ctx, taskID)` | `*TranscriptionTask, error` | 按任务 ID 查询一次。 |
| `Wait(ctx, taskID, pollInterval)` | `*TranscriptionTask, error` | 轮询至任务结束。 |
| `Call(ctx, req, pollInterval)` | `*TranscriptionTask, error` | 提交任务并轮询结果。 |

`Call` 等价于 `Create` 加 `Wait`，会新建任务。只需提交时调用 `Create` 并持久化 `task.ID`，进程重启后可凭该 ID 用 `Fetch` 查询一次或 `Wait` 轮询至终态；`Wait` 的轮询间隔小于等于 0 时使用 1 秒。

<a id="结果对象"></a>

## 结果对象

<a id="transcriptiontask"></a>

### TranscriptionTask

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `ID` | `string` | 任务 ID。 |
| `Status` | `string` | 当前任务状态。 |
| `RequestID` | `string` | 请求 ID。 |
| `Results` | `[]TranscriptionFileResult` | 子任务结果。 |
| `Code` | `string` | 任务失败时的服务端错误码。 |
| `Message` | `string` | 任务失败时的服务端错误信息。 |
| `SubmitTime` | `string` | 任务提交时间。 |
| `ScheduledTime` | `string` | 任务开始调度处理时间。 |
| `EndTime` | `string` | 任务结束时间。 |
| `Usage` | `*Usage` | `Usage.Duration` — 服务端返回的累计音频处理时长，单位为秒。qwen-audio-3.1-asr-flash-filetrans 按输入和输出 Token 计费，Token 用量从 `Usage.Raw` 读取；qwen-audio-3.0-asr-flash-filetrans 按音频时长计费。 |
| `Raw` | `map[string]interface{}` | 原始数据。 |

输入和输出 Token 用量分别从 `Usage.Raw["input_tokens"]` 和 `Usage.Raw["output_tokens"]` 读取。

<a id="transcriptionfileresult"></a>

### TranscriptionFileResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `FileURL` | `string` | 输入音视频文件 URL。 |
| `Status` | `string` | 子任务状态。 |
| `TranscriptionURL` | `string` | 成功子任务的结果 JSON 预签名下载地址。结果文件链接有效期为 24 小时。 |
| `Code` | `string` | 子任务失败时的错误码。 |
| `Message` | `string` | 子任务失败时的错误信息。 |
| `Raw` | `map[string]interface{}` | 原始数据。 |

即使任务状态为 `SUCCEEDED`，也应逐个检查 `Results` 中的 `Status`、`Code` 和 `Message`。应用需自行下载并解析 `TranscriptionURL` 指向的 JSON 文件。

<a id="transcripts"></a>

### transcripts

各声道转写结果数组，每项包含 `channel_id`、`text` 和 `sentences`（句词时间戳字段见[结果文件结构](qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md#5882b67243tcg)）。
