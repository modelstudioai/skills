# audio api directory speech recognition api reference

本页汇总百炼平台非实时（录音文件）语音识别 API 的模型、端点、关键参数与调用方式，覆盖 Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR / Fun-ASR-Flash、Qwen-ASR、Paraformer 以及定制热词管理接口。所有模型均通过 DashScope 协议调用，部分模型额外支持 OpenAI 兼容协议；接入形态分为「同步/流式一次请求返回」与「异步提交-轮询」两类。目录索引见 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md)。

## 一、模型与接入方式

| 模型系列 | 示例模型 ID | 调用模式 | 服务端点（路径部分） |
| --- | --- | --- | --- |
| Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` | 同步，可选 SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` |
| Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| Fun-ASR | `fun-asr` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步，可选 SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` |
| Qwen-ASR | 千问3-ASR-Flash / 千问3-ASR-Flash-Filetrans | Flash：OpenAI 兼容 + DashScope 同步；Filetrans：仅 DashScope 异步 | `/compatible-mode/v1/chat/completions` 或 DashScope 端点 |
| Paraformer | `paraformer-v2` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| 定制热词 | `speech-biasing` | 同步（列表 CRUD） | `/api/v1/services/audio/asr/customization` |

协议细节分别参见 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md)、[Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)、[Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) 与 [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md)。

### SDK 覆盖

- **Qwen-Audio-ASR（同步）**：HTTP、C#、Ruby、Android、iOS、HarmonyOS。
- **Qwen-Audio-ASR-Filetrans（异步）**：HTTP、Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS。
- **Fun-ASR / Paraformer（异步）**：HTTP、Python、Java、C#、Ruby、Android、iOS、HarmonyOS。
- **Fun-ASR-Flash（同步）**：HTTP、C#、Ruby、Android、iOS、HarmonyOS。
- **定制热词**：HTTP、Python、Java。

## 二、端点与鉴权

推荐使用业务空间专属域名，`{WorkspaceId}` 替换为真实业务空间 ID：

- 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

请求头：

| 头 | 取值 | 说明 |
| --- | --- | --- |
| `Authorization` | `Bearer <API Key>` | 必须使用与端点同地域的 API Key，建议置于环境变量 `DASHSCOPE_API_KEY` |
| `Content-Type` | `application/json` | 固定 |
| `X-DashScope-Async` | `enable` | **仅异步提交任务接口必填**，遗漏将无法提交 |
| `X-DashScope-SSE` | `enable` / `disable` | 同步接口是否流式返回 |
| `X-DashScope-OssResourceResolve` | `enable` | 使用上传接口生成的临时 `oss://` URL 时需要 |

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但部分文档（尤其移动端 SDK 的 `url` 示例、Node.js SDK 的 `baseUrl` 默认值）仍写的是旧域名。新项目请统一使用业务空间专属域名，参见 [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) 中的迁移说明。

## 三、关键参数

### 3.1 同步 / Flash 类（multimodal-generation）

- `model`（必填）：模型 ID。
- `input.messages`（必填）：消息数组。可在待识别音频前追加对话上下文以提升专有词汇准确率；**包含音频的 `user` 消息必须放在最后**。
  - `role`：`user`（必须至少一条含音频）、`assistant`（可选，历史回复）。
  - `content[].type`：`input_audio`（音频，每请求至少一项）、`input_text`（user 上下文）、`text`（assistant 上下文）。
- SDK 侧对应属性：`Model` / `Audio` / `Format` / `SampleRate`（C#），`model` / `audio` / `format` / `sample_rate`（Ruby）。`Audio` 支持公网 URL、Base64 Data URI 或本地文件路径（本地路径由 SDK 读为 Data URI）；裸 PCM 必须显式提供实际采样率。

### 3.2 异步 Filetrans 类（audio/asr/transcription）

- `model`（必填）。
- `input.file_urls`（必填）：音视频文件 URL 数组，**每次请求仅提交一个 HTTP/HTTPS URL**。生产及压测建议使用阿里云 OSS 等稳定存储。
- `input.context`（可选）：对话上下文。
- `parameters`（可选但见下方注意）：说话人分离 `diarization_enabled`、`speaker_count` 等，仅在模型支持时生效。
- 查询任务：`GET /api/v1/tasks/{task_id}`；任务状态 `PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED`；成功子任务通过 `transcription_url` 下载 JSON 结果（含文本与时间戳）。

> **注意**：使用新加坡新域名提交 Fun-ASR 任务时，请求体**必须包含 `parameters` 对象**，即使为空也要传 `{}`，否则任务能提交但识别会失败（见 [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md)）。其他模型文档未强调该约束，跨地域集成时建议统一传 `parameters: {}`。

### 3.3 移动端 / 端侧 SDK 连接参数

通过 `initialize` / `nui_initialize` / `initializeFileTrans` 的 `parameters`（JSON 字符串）配置：

| 参数 | 说明 |
| --- | --- |
| `url` | `wss://` 协议的服务地址，路径与 HTTP 端点一致 |
| `apikey` | API Key，端侧建议使用有效期 60 秒的临时 API Key |
| `device_id` | 设备标识 |
| `service_mode` | 非实时语音识别固定为 `"1"` |
| `async_request` | `false` 同步等待；`true` 需主动调用 `queryFileTranscriber` / `nui_file_trans_query` 查询 |

事件回调统一在 `onFileTransEventCallback` 中监听 `EVENT_FILE_TRANS_RESULT`（最终结果）与 `EVENT_FILE_TRANS_QUERY_RESULT`（查询结果）。

> **注意**：Flash 系列（Qwen-Audio-ASR、Fun-ASR-Flash）的端侧 SDK 文档只描述同步模式，不提供 `async_request` 异步查询流程；异步查询仅适用于 Filetrans / Fun-ASR / Paraformer。

## 四、使用方式

### 4.1 异步转写（Python，DashScope SDK 2.0）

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
job = client.audio.asr.jobs.wait(job=job)   # 阻塞至 SUCCEEDED / FAILED
print(json.dumps(job.results, ensure_ascii=False))
```

同一资源支持「提交 + 同步等待」与「提交 + 异步查询（`jobs.fetch`）」两种编排，详见 [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md)。Java 对应 `Transcription.asyncCall` / `wait` / `fetch`；Node.js 使用 `TranscriptionClient.transcribe`（默认轮询间隔 3000 ms、超时 600000 ms）；C# 使用 `FunAsrFileTranscriber.TranscribeAsync`，或分步 `SubmitAsync` → `WaitForCompletionAsync` / `QueryAsync` → `DownloadTranscriptionAsync`；Ruby 使用 `FileTranscriber.transcribe`，或 `submit` / `wait_completion` / `download`。

### 4.2 同步转写（C#，Flash 系列）

```csharp
using DashScope.Transcription;

using var client = new FunAsrFlashFileTranscriber(new FlashFileTranscriberOptions {
    Url = "https://WorkspaceId.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
});
var request = new FlashTranscriptionRequest {
    Model = "qwen-audio-3.1-asr-flash",
    Audio = "https://.../hello_world_female2.wav",
    Format = "wav",
};
var result = await client.TranscribeAsync(request);
Console.WriteLine(result.Text);
```

需要中间结果时改用 `TranscribeStreamingAsync`（`await foreach`）；Ruby 对应 `transcribe_streaming`，从每个 `Result` 读取 `text` 与 `sentence`。参见 [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md)。

> **注意**：C# SDK 中 `FlashTranscriptionRequest.Model` 与 `FileTranscriptionRequest.Model` 的**默认值统一为 Qwen-Audio 系列**（`qwen-audio-3.1-asr-flash` / `qwen-audio-3.1-asr-flash-filetrans`），即使示例出自 Fun-ASR、Fun-ASR-Flash 或 Paraformer 文档。调用这些模型时**必须显式设置 `Model`**（如 `fun-asr`、`fun-asr-flash-2026-06-15`、`paraformer-v2`），否则会误调用 Qwen 模型。

### 4.3 定制热词

`POST /api/v1/services/audio/asr/customization`，`model` 固定 `speech-biasing`，`input.action` 取 `create_vocabulary` 等操作，配合 `target_model` 指定生效的识别模型。Python 使用 `client.audio.vocabularies`，Java 使用 `com.alibaba.dashscope.audio.asr.vocabulary.VocabularyService`。接口见 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md)。

## 五、限制与注意事项

- **音频规格**：格式、文件大小、时长限制统一以「音频规格」文档为准，各 API 文档不再重复列出；裸 PCM 必须提供采样率。
- **流式返回门槛**：`qwen-audio-3.0-asr-flash` 与 Fun-ASR-Flash 仅在音频时长 **不少于 1 分钟** 时才分多次返回中间结果，短音频即使开启 SSE 也只会一次性返回。

  > **注意**：该门槛在文档中明确绑定 `qwen-audio-3.0-asr-flash`，`qwen-audio-3.1-asr-flash` 未作同样声明；不要假设所有 Flash 模型的流式行为一致。此外开启 SSE 后需按响应 `Content-Type` 分支解析：`text/event-stream` 逐事件解析 `data:`，`application/json` 按单个 JSON 解析。
- **结果有效期**：异步任务完成后，识别结果与 `transcription_url` 下载链接**有效期 24 小时**，超时后无法查询任务或下载结果，需及时落库。
- **临时上传 URL**：`oss://` 临时 URL 仅 HTTP API 支持（不推荐），有效期 48 小时，上传凭证接口限流 100 QPS 且不支持扩容。
- **排队时延**：异步任务按尽力服务原则处理，`PENDING` 时长取决于队列与文件时长，通常数分钟，无 SLA 承诺；开始处理后以数百倍加速完成。
- **地域限制**：新加坡地域的**子业务空间暂不支持热词功能**；Qwen-ASR 的 **OpenAI 兼容模式在美国地域不支持**。各地域 API Key 不通用。
- **独享部署**：若返回 `current user api does not support asynchronous calls`，需将 `X-DashScope-Async` 设为 `disable` 改用同步请求。
- **全局配置副作用**：Java SDK 通过 `Constants.baseHttpApiUrl` 切换地域属于全局设置，会影响进程内所有 DashScope 调用。
- **安全**：API Key 一律走环境变量，勿硬编码；端侧/第三方场景使用 60 秒有效期的临时 API Key（Token）。

## 来源文档

- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [Qwen-Audio-ASR-Filetrans iOS SDK](../../raw/_short/qwen-audio-asr-filetrans-ios-sdk-ac5cc79341721cdd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ios-sdk)
- [定制热词](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-hot-words)
- [Qwen-Audio-ASR-Filetrans HarmonyOS SDK](../../raw/_short/qwen-audio-asr-filetrans-harmonyos-sdk-bca7ed5502ce3fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-harmonyos-sdk)
- [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-http-api)
- [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-python-sdk)
- [定制热词 Java SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-java-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-asr-other-models)
- [Fun-ASR](../../raw/_short/fun-asr-recorded-speech-recognition-api-referenc-b0273c90bb44d4cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-api-reference)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-http-api)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)


