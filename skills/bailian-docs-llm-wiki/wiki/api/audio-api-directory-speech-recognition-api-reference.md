# audio api directory speech recognition api reference

本页汇总百炼平台**非实时语音识别（录音文件/音频转写）**相关 API 的模型清单、接口地址、关键参数与调用方式，覆盖 Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR、Fun-ASR-Flash、Qwen-ASR、Paraformer 以及定制热词管理接口。识别调用分为两类：走 `multimodal-generation/generation` 的同步/SSE 接口，以及走 `audio/asr/transcription` 的异步「提交—轮询—下载」接口。各模型的音频格式、文件大小与时长限制统一参见音频规格文档，本页不重复列举。

## 支持的模型与接入方式

| 模型系列 | 典型模型 ID | 调用模式 | 接口路径 | 文档入口 |
| --- | --- | --- | --- | --- |
| Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` | [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) |
| Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步任务 | `/api/v1/services/audio/asr/transcription` | [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) |
| Fun-ASR | `fun-asr` | 异步任务 | `/api/v1/services/audio/asr/transcription` | [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) |
| Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` | [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) |
| Qwen-ASR | 千问3-ASR-Flash / 千问3-ASR-Flash-Filetrans | Flash：OpenAI 兼容 + DashScope 同步；Filetrans：仅 DashScope 异步 | `/compatible-mode/v1/chat/completions` 或 DashScope 路径 | [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) |
| Paraformer | `paraformer-v2` | 异步任务 | `/api/v1/services/audio/asr/transcription` | [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) |
| 定制热词 | `speech-biasing`（管理接口） | 同步 CRUD | `/api/v1/services/audio/asr/customization` | [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) |

SDK 覆盖情况：

- **HTTP API**：全部系列均提供。
- **Python / Java SDK**：异步系列（Qwen-Audio-ASR-Filetrans、Fun-ASR、Paraformer）与定制热词提供。
- **Node.js SDK**：仅 Qwen-Audio-ASR-Filetrans 提供（需 Node.js 18+）。
- **C# / Ruby SDK**：全部识别系列提供，同步系列用 `FlashFileTranscriber`，异步系列用 `FileTranscriber`。
- **Android / iOS / HarmonyOS SDK**：全部识别系列提供，统一基于 NUI SDK（AAR / xcframework / HAR）。

## 接口地址与地域

推荐使用业务空间专属域名，`{WorkspaceId}` 替换为对应地域的业务空间 ID，并使用**同地域**的 API Key。

| 地域 | 域名 |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |

异步任务的查询接口为 `GET /api/v1/tasks/{task_id}`。移动端 SDK 使用 `wss://` 前缀的对应路径。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但部分文档与 SDK 默认值不一致——例如 [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) 的 `baseUrl` 默认仍为 `dashscope.aliyuncs.com`，而 C#/Ruby/移动端示例已使用专属域名。新项目建议显式指定专属域名。

## 关键参数

### 同步 / SSE 接口（Qwen-Audio-ASR、Fun-ASR-Flash）

请求头：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <API Key>` |
| `Content-Type` | 是 | `application/json` |
| `X-DashScope-SSE` | 否 | `enable` 开启流式；`disable` 或不传则一次返回最终结果 |

请求体核心字段：`model`、`input.messages`。`messages` 中可携带对话上下文以提升专有词汇识别率，**包含音频的 `user` 消息必须放在最后**。`content` 项的 `type` 取值：

- `input_audio`：待识别音频（每个请求至少一项），配套 `input_audio` 对象；
- `input_text`：`user` 侧上下文文本；
- `text`：`assistant` 侧历史回复。

开启 SSE 后需按响应 `Content-Type` 解析：`text/event-stream` 逐条读取 `data:` 后的 JSON；`application/json` 则按单个 JSON 对象解析整个响应。

### 异步文件转写接口

请求头额外需要 `X-DashScope-Async: enable`（仅提交任务时传，遗漏会导致提交失败）。

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID |
| `input.file_urls` | 音视频文件 URL 数组，**每次提交一个 HTTP/HTTPS URL** |
| `input.context` | 可选对话上下文 |
| `parameters` | 说话人分离等能力开关（如 `diarization_enabled`、`speaker_count`），仅在模型支持时生效 |

任务状态：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`；结果通过 `results[].transcription_url` 下载 JSON（含文本与时间戳），需逐个检查 `subtask_status`。

> **注意**：使用新加坡新版域名提交 Fun-ASR 任务时，请求体**必须包含 `parameters` 对象**，即使为空也要传 `{}`，否则任务能提交但识别会失败（见 Fun-ASR HTTP API）。

> **注意**：调用独享部署时若返回 `current user api does not support asynchronous calls`，需将 `X-DashScope-Async` 设为 `disable` 改用同步请求。

### SDK 侧参数映射

| 语言 | 同步系列 | 异步系列 |
| --- | --- | --- |
| C# | `FunAsrFlashFileTranscriber` + `FlashTranscriptionRequest`（`Model`/`Audio`/`Format`/`SampleRate`） | `FunAsrFileTranscriber` + `FileTranscriptionRequest`（`Model`/`FileUrls`） |
| Ruby | `FlashFileTranscriber`（`model`/`audio`/`format`/`sample_rate`/`http_timeout`） | `FileTranscriber`（`model`/`file_urls`/`poll_interval`/`completion_timeout`） |
| Python | — | `client.audio.asr.jobs.create` / `wait` / `fetch`，或一步式 `transcribe` |
| Java | — | `Transcription.asyncCall` / `wait` / `fetch` |
| Node.js | — | `TranscriptionClient`（`apiKey`/`workspaceId`/`baseUrl`/`model`/`pollIntervalMs` 默认 3000ms/`pollTimeoutMs` 默认 600000ms） |

`Audio` 支持公网 URL、Base64 Data URI 或本地文件路径（SDK 自动转 Data URI）；`Format` 必须与实际音频一致，裸 PCM 需显式提供 `SampleRate`。

> **注意**：C# SDK 中 `FileTranscriptionRequest.Model` 与 `FlashTranscriptionRequest.Model` 的默认值统一为 `qwen-audio-3.1-asr-flash-filetrans` / `qwen-audio-3.1-asr-flash`，即使文档属于 Fun-ASR、Fun-ASR-Flash 或 Paraformer 系列。**调用非 Qwen 系列时必须显式指定模型 ID**（如 `fun-asr`、`fun-asr-flash-2026-06-15`、`paraformer-v2`），否则会误调用 Qwen 模型。

### 移动端连接参数

在 `initialize` / `nui_initialize` / `initializeFileTrans` 的 `parameters` 中传入 JSON 字符串：

```json
{
  "url": "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription",
  "apikey": "st-****",
  "device_id": "my_device_id",
  "service_mode": "1"
}
```

- `service_mode`：非实时语音识别固定为 `"1"`。
- `async_request`：`false` 为同步等待结果；`true` 需配合 `queryFileTranscriber` / `nui_file_trans_query` 主动查询。
- 事件回调 `onFileTransEventCallback`：`EVENT_FILE_TRANS_QUERY_RESULT`（中间查询结果）、`EVENT_FILE_TRANS_RESULT`（最终结果）。
- 建议使用有效期 60 秒的临时 API Key / 鉴权 Token 替代长期 Key。

### 定制热词

管理接口 `model` 固定为 `speech-biasing`，通过 `input.action` 区分 `create_vocabulary` 等操作，并用 `target_model` 指定生效的识别模型。Python 用 `client.audio.vocabularies`，Java 用 `com.alibaba.dashscope.audio.asr.vocabulary.VocabularyService`。

## 使用方式

### Python：异步提交 + 同步等待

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
print(json.dumps(job.results, ensure_ascii=False))
```

详见 [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md)。Fun-ASR、Paraformer 的 Python/Java 接口形态一致，仅 `model` 不同。

### C#：同步转写（可切换 SSE）

```csharp
using DashScope.Transcription;

using var client = new FunAsrFlashFileTranscriber(new FlashFileTranscriberOptions
{
    Url = "https://WorkspaceId.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
});
var request = new FlashTranscriptionRequest
{
    Model = "qwen-audio-3.1-asr-flash",
    Audio = "https://example.com/hello.wav",
    Format = "wav",
};
var result = await client.TranscribeAsync(request);
Console.WriteLine(result.Text);
```

需要中间结果时改用 `TranscribeStreamingAsync`，以 `await foreach` 读取。

### 异步任务的分步控制

C#：`SubmitAsync` → 保存 `TaskId` → `WaitForCompletionAsync` 或 `QueryAsync` → `DownloadTranscriptionAsync`。
Ruby：`submit` → `wait_completion` → `download`（一步式为 `transcribe`）。
移动端：`startFileTranscriber` / `nui_file_trans_start` → 回调取结果 → `release` / `nui_release`。

## 限制与注意事项

- **SSE 分片门槛**：`qwen-audio-3.0-asr-flash` 与 Fun-ASR-Flash 仅在音频时长 **不少于 1 分钟** 时才会分多次返回中间结果；短音频即使开启 SSE 也只返回一次最终结果。
- **单文件提交**：`file_urls` 虽是数组，但每次请求仅支持一个 URL。
- **结果有效期**：任务完成后识别结果与下载 URL 有效期 **24 小时**，超时后无法查询任务或下载结果，请及时落库。
- **排队时延**：异步任务为尽力服务，`PENDING` 时长取决于队列长度与文件时长，通常数分钟；开始处理后以数百倍加速完成。
- **文件存储**：生产、高并发与压测场景建议使用阿里云 OSS 等稳定存储的 URL。不推荐使用文件上传接口生成的临时 `oss://` URL（需 `X-DashScope-OssResourceResolve: enable`，有效期 48 小时，上传凭证接口限流 100 QPS 且不支持扩容）。
- **热词地域限制**：新加坡地域的**子业务空间**暂不支持热词功能；热词列表数量上限与计费见「提升识别准确率」用户指南。
- **OpenAI 兼容模式**：美国地域不支持；千问3-ASR-Flash-Filetrans 仅支持 DashScope 异步调用。
- **地域与 Key 绑定**：不同地域 API Key 不通用；Java SDK 的 `Constants.baseHttpApiUrl` 为全局设置，会影响进程内所有 DashScope 调用。
- **API Key 安全**：统一通过环境变量 `DASHSCOPE_API_KEY` 注入，避免硬编码；对外授权场景使用 60 秒有效期的临时 Token。

> **注意**：iOS 接入步骤在不同文档中表述不一致——Qwen/Fun-ASR 系列要求链接并 Embed & Sign `nuisdk.xcframework`，而 [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) 仍写作 `nuisdk.framework`。请以实际下载的 SDK 整合包内产物为准。

## 来源文档

- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)
- [Qwen-Audio-ASR-Filetrans iOS SDK](../../raw/_short/qwen-audio-asr-filetrans-ios-sdk-ac5cc79341721cdd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ios-sdk)
- [定制热词](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-hot-words)
- [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-http-api)
- [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-python-sdk)
- [定制热词 Java SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-java-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-asr-other-models)
- [Fun-ASR](../../raw/_short/fun-asr-recorded-speech-recognition-api-referenc-b0273c90bb44d4cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-api-reference)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-http-api)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Qwen-Audio-ASR-Filetrans HarmonyOS SDK](../../raw/_short/qwen-audio-asr-filetrans-harmonyos-sdk-bca7ed5502ce3fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-harmonyos-sdk)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)


