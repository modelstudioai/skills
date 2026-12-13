# audio api directory speech recognition api reference

本页汇总百炼平台**非实时语音识别（录音文件/音频转写）**的 API 目录，覆盖 Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR、Fun-ASR-Flash、Qwen-ASR、Paraformer 以及定制热词服务。这些接口分为两种调用范式：基于 `multimodal-generation/generation` 的同步/SSE 转写，以及基于 `audio/asr/transcription` 的「提交—轮询—下载」异步任务。下文按模型能力、接口地址、关键参数、各语言 SDK 用法和限制事项组织，便于快速定位所需文档。

## 1. 模型与文档矩阵

目录入口见 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) 与 [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md)。

| 模型系列 | 典型模型 ID | 调用范式 | 接口路径 | 可用 SDK |
| --- | --- | --- | --- | --- |
| Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` | HTTP、C#、Ruby、Android、iOS、HarmonyOS |
| Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务 | `/api/v1/services/audio/asr/transcription` | HTTP、Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS |
| Fun-ASR | `fun-asr` | 异步任务 | `/api/v1/services/audio/asr/transcription` | HTTP、Python、Java、C#、Ruby、Android、iOS、HarmonyOS |
| Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` | HTTP、C#、Ruby、Android、iOS、HarmonyOS |
| Qwen-ASR | 千问3-ASR-Flash / 千问3-ASR-Flash-Filetrans | OpenAI 兼容 + DashScope 同步；Filetrans 仅异步 | `/compatible-mode/v1/chat/completions` 或 DashScope 路径 | HTTP |
| Paraformer | `paraformer-v2` | 异步任务 | `/api/v1/services/audio/asr/transcription` | HTTP、Python、Java、C#、Ruby、Android、iOS、HarmonyOS（含最佳实践） |
| 定制热词 | `speech-biasing` | 同步管理接口 | `/api/v1/services/audio/asr/customization` | HTTP、Python、Java |

能力要点：

- **Qwen-Audio-ASR / Fun-ASR-Flash**：输入音频公网 URL 或 Base64 Data URI，返回转写文本与**词级时间戳**；支持在音频前附加对话上下文（`input_text` / `assistant` 的 `text`）以提升专有词汇准确率。
- **Filetrans / Fun-ASR / Paraformer**：输入服务端可访问的音视频文件 URL，异步返回 `transcription_url`，下载 JSON 结果获取文本与时间戳；部分模型支持说话人分离（`diarization_enabled`、`speaker_count`）。
- **Qwen-ASR**：接入方式因模型而异，详见 [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) 的「模型接入方式」表。
- **定制热词**：通过热词列表的创建/查询/更新/删除提升识别准确率，识别请求中引用热词列表 ID。

## 2. 接口地址与地域

所有 HTTP 接口均推荐使用**业务空间专属域名**，`{WorkspaceId}` 替换为真实业务空间 ID，并使用**同地域**的 API Key。

| 地域 | 域名 |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |

- 同步/SSE 转写：`POST {域名}/api/v1/services/aigc/multimodal-generation/generation`
- 异步提交：`POST {域名}/api/v1/services/audio/asr/transcription`
- 异步查询：`GET {域名}/api/v1/tasks/{task_id}`
- 热词管理：`POST {域名}/api/v1/services/audio/asr/customization`
- 移动端 SDK 使用 `wss://` 前缀的相同路径。

> **注意**：新旧域名并存。[定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md)、Paraformer Python/Java SDK 明确建议从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移到业务空间专属域名（旧域名仍可用）；但 Android/iOS 系列文档（如 Fun-ASR、Fun-ASR-Flash、Qwen-Audio-ASR 移动端）的 JSON 示例仍默认写 `wss://dashscope.aliyuncs.com/...`，而 HarmonyOS 文档已固定为专属域名。新项目请统一使用专属域名，Node.js SDK 的 `baseUrl` 默认值也仍是 `dashscope.aliyuncs.com`，需显式覆盖。

> **注意**：使用新加坡新版域名提交异步任务时，请求体**必须包含 `parameters` 对象**，即使为空也要传 `{}`，否则任务能提交但识别会失败（见 [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md)）。

## 3. 关键参数

### 3.1 请求头

| 请求头 | 适用接口 | 说明 |
| --- | --- | --- |
| `Authorization` | 全部 | `Bearer <API Key>`，需与请求地域匹配 |
| `Content-Type` | 全部 | 固定 `application/json` |
| `X-DashScope-SSE` | 同步转写 | `enable` 开启流式；`disable` 或不传则一次返回最终结果 |
| `X-DashScope-Async` | 异步提交 | 固定 `enable`，**遗漏将无法提交任务** |
| `X-DashScope-OssResourceResolve` | 异步提交 | 使用文件上传接口生成的临时 `oss://` URL 时设为 `enable`（不推荐） |

SSE 开启后需按响应的 `Content-Type` 选择解析方式：`text/event-stream` 逐事件解析 `data:` 后的 JSON；`application/json` 则按单个 JSON 对象解析整个响应。

> **注意**：独享部署若返回 `current user api does not support asynchronous calls`，需将 `X-DashScope-Async` 改为 `disable` 走同步请求（见 [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)）。

### 3.2 同步/SSE 转写请求体

```
model            string  必填  模型 ID
input.messages   array   必填  消息列表，含音频的 user 消息必须放在最后
  role           string  必填  user（必须含 input_audio）/ assistant（历史回复）
  content[].type string  必填  input_audio | input_text（user 上下文）| text（assistant 上下文）
  input_audio    object  条件必填  音频 URL 或 Base64 Data URI
```

每个请求至少包含一项 `input_audio`。上下文仅用于提升专有词汇识别效果，不改变转写任务性质。

### 3.3 异步转写请求体

```
model              string        必填  模型 ID
input.file_urls    array[string] 必填  每次提交一个 HTTP/HTTPS URL
input.context      array[object] 可选  对话上下文
parameters         object        新版域名下必传（可为 {}）
```

任务状态：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`；每个文件对应一个子任务（`subtask_status`），成功子任务通过 `transcription_url` 下载 JSON 结果。

### 3.4 SDK 侧常用参数

| 语言 | 关键参数 |
| --- | --- |
| Python | `dashscope.Client(api_key, workspace, region)`；`client.audio.asr.jobs.create / wait / fetch`，或一步式 `transcribe` |
| Java | `Constants.baseHttpApiUrl`（全局，影响所有 DashScope 调用）；`Transcription.asyncCall / wait / fetch` |
| C# | `FileTranscriberOptions.Url`、`FileTranscriptionRequest.Model / FileUrls`；`SubmitAsync / WaitForCompletionAsync / QueryAsync / DownloadTranscriptionAsync`；Flash 系列用 `FlashFileTranscriberOptions` + `FlashTranscriptionRequest.Audio / Format / SampleRate` |
| Ruby | `url`、`model`、`file_urls`（异步）或 `audio`、`format`、`sample_rate`（Flash）；`poll_interval`、`completion_timeout`、`http_timeout`（秒） |
| Node.js | `apiKey`、`workspaceId`、`baseUrl`、`model`、`pollIntervalMs`（默认 3000）、`pollTimeoutMs`（默认 600000）、`requestTimeoutMs` |
| 移动端 | JSON 字符串参数：`url`、`apikey`、`device_id`、`service_mode`（非实时固定 `"1"`）、`async_request` |

裸 PCM 输入必须显式提供实际 `sample_rate` / `SampleRate`；`format` 必须与音频真实格式一致。

## 4. 使用方式

### 4.1 异步文件转写（Python）

```python
import os, json, dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
job = client.audio.asr.jobs.create(
    model="qwen-audio-3.1-asr-flash-filetrans",
    file_urls=["{YOUR_AUDIO_URL}"],
)
job = client.audio.asr.jobs.wait(job=job)
print(job.results)  # transcription_url 为结果下载地址
```

同一套 `client.audio.asr` 资源也适用于 `fun-asr`、`paraformer-v2`，只需替换 `model`。Java 侧对应 `Transcription.asyncCall` + `wait`，返回 `TranscriptionResult`。

### 4.2 同步转写（C# / Ruby）

```csharp
using var client = new FunAsrFlashFileTranscriber(new FlashFileTranscriberOptions {
    Url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
});
var result = await client.TranscribeAsync(new FlashTranscriptionRequest {
    Model = "qwen-audio-3.1-asr-flash",
    Audio = "https://.../hello_world_female2.wav",
    Format = "wav",
});
Console.WriteLine(result.Text);
```

需要中间结果时改用 `TranscribeStreamingAsync`（C#，`await foreach`）或 `transcribe_streaming`（Ruby，从每个 `Result` 读 `text` / `sentence`）。`Audio` 支持公网 URL、Data URI 或本地文件路径（SDK 自动转 Data URI）。

### 4.3 Node.js 异步转写

需 Node.js 18+，安装 SDK 0.1.0 包后：

```javascript
import { TranscriptionClient } from 'dashscope-sdk-nodejs/asr'
const client = new TranscriptionClient({ model: 'qwen-audio-3.1-asr-flash-filetrans' })
const job = await client.transcribe('https://.../welcome.mp3')
for (const r of job.results) {
  if (r.subtaskStatus === 'SUCCEEDED') console.log(r.text)
  else console.error(r.code, r.message)
}
```

### 4.4 移动端（Android / iOS / HarmonyOS）

统一流程：初始化 SDK（`initialize` / `nui_initialize` / `initializeFileTrans`，传入 JSON 参数）→ 配置参数 → 启动任务 → 监听回调 → 释放资源。

| 平台 | 启动 | 查询 | 释放 | 示例文件 |
| --- | --- | --- | --- | --- |
| Android | `startFileTranscriber` | `queryFileTranscriber` | `release` | `DashFunAsrFileTranscriberActivity.java` / `DashFunAsrFlashFileTranscriberActivity.java` / `DashParaformerFileTranscriberActivity.java` |
| iOS | `nui_file_trans_start` | `nui_file_trans_query` | `nui_release` | `DashFunAsr*FileTranscriberViewController.m` |
| HarmonyOS | `startFileTranscriber` | `queryFileTranscriber` | `release` | `DashFunAsr*FileTranscriberPage.ets` |

回调事件：`EVENT_FILE_TRANS_QUERY_RESULT`（查询进度）、`EVENT_FILE_TRANS_RESULT`（最终结果），均在 `onFileTransEventCallback` 中监听。

- **异步任务型模型**（Filetrans / Fun-ASR / Paraformer）：`async_request=false` 为同步等待模式，`true` 为主动查询模式。
- **Flash 型模型**（Qwen-Audio-ASR / Fun-ASR-Flash）：文档仅给出同步模式，无 `async_request` 分支。

集成包：Android 取 `app/libs` 下 AAR（C++ 接入用 `android_libs` + `android_include`）；HarmonyOS 取 `neonui` 下 HAR（C++ 用 `native/libs` + `native/include`）；iOS 将 framework 设为 **Embed & Sign**。

> **注意**：iOS 集成描述在不同文档中不一致——Qwen-Audio-ASR / Fun-ASR 系列写「添加 `nuisdk.framework`」但后续步骤要求链接 `nuisdk.xcframework`，而 Paraformer iOS 全程使用 `nuisdk.framework`。请以实际下载包内的产物名为准。

### 4.5 定制热词

`model` 固定 `speech-biasing`，通过 `input.action` 区分操作（如 `create_vocabulary`），并指定 `target_model` 绑定识别模型。Python 用 `client.audio.vocabularies`，Java 用 `com.alibaba.dashscope.audio.asr.vocabulary.VocabularyService`。接口细节见 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md)。

## 5. 限制与注意事项

**输入与存储**

- 音频格式、文件大小、时长上限统一参见「音频规格」文档（`asr-model.md#asr_audio_spec02`），各模型差异以该页为准。
- 异步接口每次仅提交**一个** HTTP/HTTPS URL；生产、高并发与压测场景建议使用阿里云 OSS 等稳定存储。
- 临时 `oss://` URL 有效期 **48 小时**，上传凭证接口限流 **100 QPS 且不支持扩容**，不推荐使用。

**任务与结果时效**

- 异步任务遵循尽力服务原则，`PENDING` 排队时长取决于队列长度与文件时长，通常数分钟；开始处理后以数百倍加速完成。
- 任务完成后，识别结果与下载 URL 有效期 **24 小时**，超时后无法查询任务或下载结果，请及时落盘。

**流式返回**

> **注意**：SSE 的分片行为与模型版本相关。[Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) 与 C# SDK 说明仅对 `qwen-audio-3.0-asr-flash` 标注「音频时长 ≥ 1 分钟才流式返回」，而 [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) 将「≥1 分钟」写为通用约束。短音频场景不要依赖中间结果，务必以最终结果为准。

**SDK 默认值陷阱**

> **注意**：C# SDK 中 `FileTranscriptionRequest.Model` 的默认值在 Fun-ASR、Paraformer、Qwen-Audio-ASR-Filetrans 三份文档里**都是** `qwen-audio-3.1-asr-flash-filetrans`。调用 Fun-ASR（`fun-asr`）或 Paraformer（`paraformer-v2`）时必须显式设置 `Model`，否则会误调用其他模型。同理，Node.js SDK 的 `model` 默认值为 `qwen-audio-3.1-asr-flash-filetrans`。

**地域与功能可用性**

- 各地域 API Key 不通用；Java 的 `Constants.baseHttpApiUrl` 是全局设置，会影响进程内所有 DashScope 调用。
- **新加坡地域的子业务空间暂不支持热词功能**。
- **美国地域不支持 OpenAI 兼容模式**（Qwen-ASR）。
- 千问3-ASR-Flash-Filetrans 仅支持 DashScope 异步调用，不能用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

**鉴权安全**

- API Key 应配置到环境变量（`DASHSCOPE_API_KEY`），禁止硬编码。
- 面向第三方应用或需严格管控高风险操作时，使用临时 API Key / 临时鉴权 Token，有效期 **60 秒**，过期需重新获取；移动端示例中的 `st-****` 即此类 Key。

## 来源文档

- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)
- [Qwen-Audio-ASR-Filetrans iOS SDK](../../raw/_short/qwen-audio-asr-filetrans-ios-sdk-ac5cc79341721cdd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ios-sdk)
- [Qwen-Audio-ASR-Filetrans HarmonyOS SDK](../../raw/_short/qwen-audio-asr-filetrans-harmonyos-sdk-bca7ed5502ce3fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-harmonyos-sdk)
- [定制热词](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-hot-words)
- [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-http-api)
- [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-python-sdk)
- [定制热词 Java SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-java-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk)
- [Fun-ASR](../../raw/_short/fun-asr-recorded-speech-recognition-api-referenc-b0273c90bb44d4cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-api-reference)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-asr-other-models)
- [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-http-api)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)


