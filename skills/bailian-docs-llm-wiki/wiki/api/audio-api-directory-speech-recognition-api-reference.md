# audio api directory speech recognition api reference

百炼平台语音识别 API 提供非实时（录音文件）转写能力，覆盖 Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR / Fun-ASR-Flash、Qwen-ASR、Paraformer 等模型系列，并配套定制热词管理接口。本页汇总各系列的调用协议、关键参数、SDK 覆盖情况与使用限制，便于开发者快速选型和集成。完整的目录结构见 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md)。

## 支持的模型与调用模式

按调用协议可分为三类：

| 模型系列 | 代表模型 ID | 调用模式 | 接口路径 |
| --- | --- | --- | --- |
| Qwen-Audio-ASR | `qwen-audio-3.1-asr-flash`、`qwen-audio-3.0-asr-flash` | 同步 HTTP，可选 SSE 流式返回 | `/api/v1/services/aigc/multimodal-generation/generation` |
| Fun-ASR-Flash | `fun-asr-flash-2026-06-15` | 同步 HTTP，可选 SSE 流式返回 | 同上 |
| Qwen-ASR（千问3-ASR-Flash） | — | OpenAI 兼容 + DashScope 同步 | `/compatible-mode/v1/chat/completions` |
| Qwen-Audio-ASR-Filetrans | `qwen-audio-3.1-asr-flash-filetrans` | 异步「提交-轮询」 | `/api/v1/services/audio/asr/transcription` |
| Fun-ASR | `fun-asr` | 异步「提交-轮询」 | 同上 |
| Paraformer | `paraformer-v2` | 异步「提交-轮询」 | 同上 |

- **同步/Flash 类**：一次请求直接返回转写文本和词级时间戳；设置 `X-DashScope-SSE: enable` 可流式接收中间结果。详见 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md)。
- **异步/Filetrans 类**：先提交任务获得 `task_id`，再轮询 `GET /api/v1/tasks/{task_id}` 直至完成，最后下载 `transcription_url` 指向的 JSON 结果。流程说明见 [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md)。
- **Qwen-ASR**：千问3-ASR-Flash 支持 OpenAI 兼容与 DashScope 同步两种方式；千问3-ASR-Flash-Filetrans 仅支持 DashScope 异步调用。美国地域不支持 OpenAI 兼容模式。详见 [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md)。

## 关键参数

### 同步接口（multimodal-generation）

- `model`（必填）：模型名称。
- `input.messages`（必填）：消息列表，可在音频前添加对话上下文提升专有词汇准确率；包含音频的 `user` 消息必须放在最后。
- `content[].type`：`input_audio`（待识别音频）、`input_text`（用户上下文）、`text`（assistant 上下文）。
- `input_audio.data`：支持公网 URL 或 Base64 Data URI（如 `data:audio/wav;base64,...`，MP3 用 `audio/mpeg`）。Base64 编码会增大数据体积。
- 请求头 `X-DashScope-SSE`：`enable` 开启流式；响应 `Content-Type` 为 `text/event-stream` 时逐事件解析，为 `application/json` 时按单个 JSON 解析。

### 异步接口（asr/transcription）

- 请求头 `X-DashScope-Async: enable`（必填，遗漏则无法提交任务）。
- `input.file_urls`：每次提交一个 HTTP(S) 音视频 URL；生产/高并发场景建议使用阿里云 OSS 等稳定存储。
- `input.context`：可选对话上下文（`input_text` / `text`），用于上下文增强。
- 部分模型支持 `diarization_enabled`、`speaker_count`（说话人分离）。
- 完整字段见 [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)。

### 移动端 SDK 连接参数

Android / iOS / HarmonyOS SDK 通过初始化接口的 `parameters` JSON 配置：`url`（WebSocket 服务地址）、`apikey`、`device_id`、`service_mode`（非实时识别固定为 `"1"`）。异步模型另通过 `async_request` 切换同步等待/主动查询模式。

## 使用方式

### 服务端 SDK

| 语言 | Qwen-Audio-ASR | Filetrans | Fun-ASR | Fun-ASR-Flash | Paraformer | 热词 |
| --- | --- | --- | --- | --- | --- | --- |
| Python | — | ✓ | ✓ | — | ✓ | ✓ |
| Java | — | ✓ | ✓ | — | ✓ | ✓ |
| Node.js | — | ✓ | — | — | — | — |
| C# | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| Ruby | ✓ | ✓ | ✓ | ✓ | ✓ | — |

C# 示例（异步转写，一步完成提交、等待、下载）：

```csharp
using var client = new FunAsrFileTranscriber(new FileTranscriberOptions {
    Url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription",
});
var request = new FileTranscriptionRequest {
    Model = "paraformer-v2",
    FileUrls = ["https://example.com/audio.wav"],
};
var results = await client.TranscribeAsync(request);
```

如需自行管理任务生命周期，可分步调用 `SubmitAsync` → `WaitForCompletionAsync` / `QueryAsync` → `DownloadTranscriptionAsync`。Ruby SDK 对应 `submit` / `wait_completion` / `download`，并可配置 `poll_interval`、`completion_timeout`。Python SDK 2.0 使用 `client.audio.asr.jobs.create` / `jobs.wait` / `jobs.fetch`。

> **注意**：[Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md)、[Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) 与 Paraformer C# SDK 中 `Model` 属性的 SDK 默认值均为 Qwen 系列模型 ID（如 `qwen-audio-3.1-asr-flash-filetrans`），与文档主题模型不一致。调用这些系列时**必须显式指定模型 ID**（如 `fun-asr`、`fun-asr-flash-2026-06-15`、`paraformer-v2`），不要依赖默认值。

### 移动端 SDK

- Android：AAR 包（`app/libs`），入口 `startFileTranscriber` / `queryFileTranscriber`，回调 `onFileTransEventCallback` 监听 `EVENT_FILE_TRANS_RESULT` / `EVENT_FILE_TRANS_QUERY_RESULT`。
- iOS：`nuisdk.xcframework`（Embed & Sign），入口 `nui_file_trans_start` / `nui_file_trans_query`，释放用 `nui_release`。
- HarmonyOS：HAR 包（`neonui` 目录），初始化接口为 `initializeFileTrans`，其余流程与 Android 一致。

> **注意**：iOS 集成步骤在多数文档中使用 `nuisdk.xcframework`，但 [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) 写的是 `nuisdk.framework`，请以实际下载的 SDK 整合包内容为准。

### 定制热词

通过 `POST /api/v1/services/audio/asr/customization` 管理热词列表（创建、查询、更新、删除），`model` 固定为 `speech-biasing`。Python SDK 使用 `client.audio.vocabularies` 资源，Java SDK 使用 `VocabularyService` 类。详见 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md)。

## 限制和注意事项

- **地域与域名**：支持华北2（北京）与新加坡地域，各地域 API Key 不通用。建议迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` / `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`，旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用。
- **新加坡异步接口的 parameters 必填**：使用新版域名提交 Fun-ASR 任务时，即使无参数也必须传入空对象 `parameters: {}`，否则任务可提交但识别失败。
- **SSE 触发条件**：`qwen-audio-3.0-asr-flash` 及 Fun-ASR-Flash 仅在音频时长 ≥ 1 分钟时才分多次流式返回；短音频即使开启 SSE 也一次性返回。
- **异步任务时效**：任务完成后识别结果及下载 URL 有效期为 24 小时，超时无法查询或下载，请及时保存。排队（`PENDING`）时间取决于队列长度和文件时长，通常数分钟内。
- **临时 oss:// URL**：仅 HTTP API 支持，需请求头 `X-DashScope-OssResourceResolve: enable`；有效期 48 小时，上传凭证接口限流 100 QPS 且不支持扩容，不推荐生产使用。
- **热词地域限制**：新加坡地域的子业务空间暂不支持热词功能。
- **独享部署**：若返回 `current user api does not support asynchronous calls`，将 `X-DashScope-Async` 设为 `disable` 改用同步请求。
- **鉴权安全**：API Key 建议配置到环境变量；移动端和临时授权场景建议使用有效期 60 秒的临时 API Key/Token。
- **视频文件预处理**：Paraformer 兼容视频文件，但建议先用 ffmpeg 提取音轨并压缩（如 `ffmpeg -i input.mp4 -ac 1 -ar 16000 -acodec libopus output.opus`）以提升转写吞吐效率，参见 [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md)。
- **音频规格**：各模型支持的格式、文件大小与时长限制统一参见用户指南中的「音频规格」章节；裸 PCM 输入需在 SDK 中显式指定 `sample_rate`。

## 来源文档

- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)
- [Qwen-Audio-ASR-Filetrans iOS SDK](../../raw/_short/qwen-audio-asr-filetrans-ios-sdk-ac5cc79341721cdd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ios-sdk)
- [Qwen-Audio-ASR-Filetrans HarmonyOS SDK](../../raw/_short/qwen-audio-asr-filetrans-harmonyos-sdk-bca7ed5502ce3fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-harmonyos-sdk)
- [定制热词](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-hot-words)
- [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-http-api)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-python-sdk)
- [定制热词 Java SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-java-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-asr-other-models)
- [Fun-ASR](../../raw/_short/fun-asr-recorded-speech-recognition-api-referenc-b0273c90bb44d4cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-api-reference)
- [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-http-api)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)


