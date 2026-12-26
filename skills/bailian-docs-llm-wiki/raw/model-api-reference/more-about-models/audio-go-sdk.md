---
source_url: https://help.aliyun.com/zh/model-studio/audio-go-sdk
---

# Go SDK 安装说明

安装并配置百炼语音 Go SDK，调用语音识别、语音合成与语音对话模型。

<a id="前提条件"></a>

## 前提条件

-   安装 Go 1.18 或更高版本。
-   [获取 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。使用业务空间专属域名时，另需[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)。

<a id="安装-sdk"></a>

## 安装 SDK

百炼语音 Go SDK 通过 GitHub 仓库 [dashscope/dashscope-sdk-audio-go](https://github.com/dashscope/dashscope-sdk-audio-go) 分发，Go module 为 `github.com/dashscope/dashscope-sdk-audio-go`，第三方依赖仅 `gorilla/websocket` 与 `google/uuid`。按使用场景任选一种安装方式：

<a id="sec-tabs"></a>

<a id="使用-go-get-推荐"></a>

<a id="使用-go-get-推荐-h4"></a>

#### 使用 go get（推荐）

在 Go 项目根目录执行以下命令。如果是新项目，先执行 `go mod init example.com/audio` 初始化模块。

<a id="code-block"></a>

```bash
go get github.com/dashscope/dashscope-sdk-audio-go/dashscope
```

业务代码中导入 SDK 包：

<a id="code-block-2"></a>

```go
import "github.com/dashscope/dashscope-sdk-audio-go/dashscope"
```

如访问 Go 模块代理超时，可设置阿里云镜像后重试：

<a id="code-block-3"></a>

```bash
GOPROXY=https://mirrors.aliyun.com/goproxy/,direct go get github.com/dashscope/dashscope-sdk-audio-go/dashscope
```

<a id="本地源码集成"></a>

<a id="本地源码集成-h4"></a>

#### 本地源码集成

适用于需要修改 SDK 源码或离线构建的场景。先克隆仓库并下载依赖：

<a id="code-block-4"></a>

```bash
git clone https://github.com/dashscope/dashscope-sdk-audio-go.git
cd dashscope-sdk-audio-go
go mod download
```

在与 SDK 仓库同级目录的业务项目中，用 `replace` 指向本地源码：

<a id="code-block-5"></a>

```bash
go mod edit -require=github.com/dashscope/dashscope-sdk-audio-go@v0.0.0
go mod edit -replace=github.com/dashscope/dashscope-sdk-audio-go=../dashscope-sdk-audio-go
go mod tidy
```

`v0.0.0` 仅为本地依赖占位，路径按实际位置修改，构建环境也需包含源码目录。

<a id="配置-api-key-和业务空间"></a>

## 配置 API Key 和业务空间

<a id="code-block-6"></a>

```bash
export DASHSCOPE_API_KEY="<API Key>"
export DASHSCOPE_WORKSPACE_ID="<WorkspaceId>"
```

示例从环境变量读取 API Key 和业务空间 ID。请使用同一地域、同一业务空间的凭证，并将接口地址中的 `{WorkspaceId}` 替换为该业务空间 ID。

<a id="支持的模型与接口"></a>

<a id="model-references"></a>

## 支持的模型与接口

| 模型或功能 | Go 接口 |
| --- | --- |
| [Qwen-Audio-ASR-Streaming](../../_short/qwen-audio-asr-streaming-websocket-sdk-go-b51a5849aa44013b.md) | `NewRecognition` |
| [Qwen-Audio-ASR-Message](../../_short/qwen-asr-message-websocket-sdk-go-96d1fc582128f15b.md) | `NewRecognition` |
| [Fun-ASR-Realtime](../../_short/fun-asr-realtime-go-sdk-14140c0d800b7914.md) | `NewRecognition` |
| [Paraformer (实时)](../../_short/paraformer-realtime-go-sdk-aedcb77fbddba290.md) | `NewRecognition` |
| [Qwen-Audio-ASR](../audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api/qwen-audio-asr-go-sdk.md) | `Transcribe` / `TranscribeStream` |
| [Fun-ASR-Flash](../../_short/fun-asr-flash-go-sdk-6e06c380fc93fcf7.md) | `Transcribe` / `TranscribeStream` |
| [Qwen-Audio-ASR-Filetrans](../../_short/qwen-audio-asr-filetrans-go-sdk-3c1e0e99333eaf9a.md) | `NewTranscriptionService` |
| [Fun-ASR](../../_short/fun-asr-recorded-speech-recognition-go-sdk-e3d14d9286f8401f.md) | `NewTranscriptionService` |
| [Paraformer (录音文件)](../../_short/paraformer-recorded-speech-recognition-go-sdk-c09b45ef4d325f9c.md) | `NewTranscriptionService` |
| [热词管理](../audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-go-sdk.md) | `NewVocabularyService` |
| [Qwen-Audio-TTS (WebSocket)](../../_short/qwen-audio-tts-websocket-sdk-go-85f2f9252a7ad908.md) | `NewSpeechSynthesizer` |
| [CosyVoice (WebSocket)](../../_short/cosyvoice-websocket-sdk-go-c7b41e6ab618a34e.md) | `NewSpeechSynthesizer` |
| [Qwen-Audio-TTS (HTTP)](../../_short/qwen-audio-tts-http-go-sdk-627df9e9143788a2.md) | `Synthesize` / `SynthesizeStream` |
| [CosyVoice (HTTP)](../../_short/cosyvoice-tts-go-sdk-96553db1a86b1357.md) | `Synthesize` / `SynthesizeStream` |
| [声音复刻](../../_short/voice-clone-go-sdk-b9a710411d4428d0.md) | `NewVoiceEnrollment` |
| [Qwen-Omni-Realtime](../../_short/omni-realtime-go-sdk-896a6ed1b7a3ec49.md) | `NewRealtime` |
| [Qwen-Audio-Realtime](../../_short/qwen-audio-realtime-go-sdk-c05780a36b6ebf5d.md) | `NewRealtime` |
| [Qwen-LiveTranslate-Realtime](../../_short/qwen-livetranslate-go-sdk-fcb7824d54c96d7b.md) | `NewRealtime` |
| [Qwen-Audio-Live](../../_short/qwen-audio-live-go-sdk-90bc95eafc279ad5.md) | `NewAudioLive` |

<a id="错误处理"></a>

<a id="errors"></a>

## 错误处理

检查方法返回的 `error`。使用 WebSocket 时，同时在 `OnError` 中处理异步错误。排查问题时，请保留错误信息及响应中的请求 ID 或任务 ID。

-   [错误码](../../model-user-guide/get-started-with-models/error-code-start.md)
