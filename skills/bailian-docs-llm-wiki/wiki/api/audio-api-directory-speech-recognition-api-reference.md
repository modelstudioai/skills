# audio api directory speech recognition api reference

百炼平台语音识别 API 提供多种非实时（录音文件）转写模型，覆盖从短音频同步识别到长音频异步批量转写的场景。本文汇总各模型的接口地址、核心参数、SDK 接入方式及使用限制，帮助开发者快速选型和集成。

## 支持的模型与调用模式

平台当前提供以下语音识别模型系列，按调用模式可分为两类：

| 模型系列 | 典型模型 ID | 调用模式 | 接口路径 |
|---|---|---|---|
| **Qwen-Audio-ASR** | `qwen-audio-3.1-asr-flash` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` |
| **Qwen-Audio-ASR-Filetrans** | `qwen-audio-3.1-asr-flash-filetrans` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| **Fun-ASR** | `fun-asr` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| **Fun-ASR-Flash** | `fun-asr-flash-2026-06-15` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` |
| **Qwen-ASR** | 千问3-ASR-Flash / Filetrans | OpenAI 兼容或 DashScope | 视子模型而定 |
| **Paraformer** | `paraformer-v2` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |

详细目录结构见 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md)。

### 同步 vs 异步的选择

- **同步/流式模型**（Qwen-Audio-ASR、Fun-ASR-Flash）：适合较短音频，一次请求即返回结果；开启 SSE 后可获取中间识别结果。
- **异步模型**（Filetrans、Fun-ASR、Paraformer）：适合长音频或批量处理，采用"提交任务 → 轮询状态 → 下载结果"的三步流程，避免长连接超时。

> **注意**：Qwen-ASR 系列中，千问3-ASR-Flash-Filetrans 仅支持 DashScope 异步调用，而千问3-ASR-Flash 同时支持 OpenAI 兼容和 DashScope 同步两种方式。美国地域不支持 OpenAI 兼容模式。详见 [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md)。

## 接口地址与鉴权

所有接口均使用业务空间专属域名，格式为：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...   # 华北2（北京）
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/... # 新加坡
```

将 `{WorkspaceId}` 替换为控制台中的业务空间 ID，并使用**同地域**的 API Key。

请求头统一要求：

| Header | 值 | 说明 |
|---|---|---|
| `Authorization` | `Bearer <API_KEY>` | 必填 |
| `Content-Type` | `application/json` | 必填 |
| `X-DashScope-SSE` | `enable` / `disable` | 同步模型可选，控制流式返回 |
| `X-DashScope-Async` | `enable` | 异步模型提交任务时必填 |

> **注意**：旧域名 `dashscope.aliyuncs.com` 和 `dashscope-intl.aliyuncs.com` 仍可使用，但官方建议迁移至业务空间专属域名以获得更好的性能和稳定性。移动端 SDK（Android/iOS/HarmonyOS）部分文档示例仍使用旧域名的 WebSocket 地址（`wss://dashscope.aliyuncs.com/...`），实际开发时应优先使用新域名。

## 关键参数

### 同步模型（Qwen-Audio-ASR / Fun-ASR-Flash）

核心请求体结构如下（以 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) 为例）：

```json
{
  "model": "qwen-audio-3.1-asr-flash",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "input_audio",
            "input_audio": {
              "data": "https://example.com/audio.wav"
            }
          }
        ]
      }
    ]
  }
}
```

- **`input_audio.data`**：支持公网 URL 或 Base64 Data URI（如 `data:audio/wav;base64,...`）。
- **上下文增强**：可在音频消息前添加 `input_text` 类型的 user 消息或 assistant 消息，提高专有词汇识别率。
- **SSE 流式**：设置 `X-DashScope-SSE: enable` 后，`qwen-audio-3.0-asr-flash` 仅在音频时长 ≥ 1 分钟时才分多次返回中间结果。

### 异步模型（Filetrans / Fun-ASR / Paraformer）

核心请求体结构（以 [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) 为例）：

```json
{
  "model": "qwen-audio-3.1-asr-flash-filetrans",
  "input": {
    "file_urls": ["https://example.com/recording.mp3"]
  },
  "parameters": {}
}
```

- **`file_urls`**：每次提交一个 HTTP/HTTPS URL。生产环境建议使用阿里云 OSS 等稳定存储。
- **`parameters`**：可配置说话人分离（`diarization_enabled`）、说话人数（`speaker_count`）等，具体取决于模型支持情况。
- **`context`**：可选对话上下文，用于提升专有词汇准确率。

> **注意**：使用新加坡地域新版域名提交 Fun-ASR 任务时，请求体中**必须包含 `parameters` 对象**，即使为空 `{}`，否则任务可提交但识别会失败。

### 定制热词

通过独立的热词管理接口（`/api/v1/services/audio/asr/customization`）创建、查询、更新和删除热词列表，模型固定为 `speech-biasing`。热词列表在识别请求中通过参数引用，可显著提升特定领域词汇的识别率。详见 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md)。

> **注意**：新加坡地域的子业务空间暂不支持热词功能。

## SDK 接入方式

各模型提供的 SDK 覆盖范围如下：

| SDK | Qwen-Audio-ASR | Filetrans | Fun-ASR | Fun-ASR-Flash | Paraformer |
|---|:---:|:---:|:---:|:---:|:---:|
| HTTP API | ✅ | ✅ | ✅ | ✅ | ✅ |
| Python | — | ✅ | ✅ | — | ✅ |
| Java | — | ✅ | ✅ | — | ✅ |
| Node.js | — | ✅ | — | — | — |
| C# | ✅ | ✅ | ✅ | ✅ | ✅ |
| Ruby | ✅ | ✅ | ✅ | ✅ | ✅ |
| Android | ✅ | ✅ | ✅ | ✅ | ✅ |
| iOS | ✅ | ✅ | ✅ | ✅ | ✅ |
| HarmonyOS | ✅ | ✅ | ✅ | ✅ | ✅ |

### 服务端 SDK 典型用法

**Python（异步模型）**：通过 `client.audio.asr.jobs.create` 提交任务，`jobs.wait` 阻塞等待完成，从 `job.results` 获取 `transcription_url` 下载结果。

**Java（异步模型）**：使用 `Transcription` 类的 `asyncCall` 提交、`wait` 等待，返回 `TranscriptionResult`。

**C#（同步模型）**：创建 `FunAsrFlashFileTranscriber`，调用 `TranscribeAsync` 获取完整文本；如需流式结果改用 `TranscribeStreamingAsync`。

**Ruby（同步模型）**：`FlashFileTranscriber#transcribe` 返回最终文本；`transcribe_streaming` 可逐步读取中间结果。

**Node.js（Filetrans）**：`TranscriptionClient#transcribe` 一步完成提交、轮询和结果下载，默认轮询间隔 3 秒、超时 10 分钟。

### 移动端 SDK 调用流程

Android / iOS / HarmonyOS SDK 遵循统一模式：

1. 初始化 SDK，传入 JSON 配置（`url`、`apikey`、`service_mode: "1"`）
2. 调用 `startFileTranscriber`（Android/HarmonyOS）或 `nui_file_trans_start`（iOS）
3. 在 `onFileTransEventCallback` 回调中监听 `EVENT_FILE_TRANS_RESULT` 获取结果
4. 异步模型额外支持 `queryFileTranscriber` / `nui_file_trans_query` 主动查询进度
5. 调用 `release` / `nui_release` 释放资源

## 限制与注意事项

### 音频输入规格

各模型对音频格式、文件大小和时长有具体限制，请查阅对应模型的音频规格文档。通用要点：

- 同步模型支持公网 URL 和 Base64 Data URI 两种输入方式；Base64 编码会增大约 33% 的数据体积。
- 异步模型仅接受服务端可访问的 HTTP/HTTPS URL。
- 裸 PCM 输入需显式指定 `sample_rate`。

### 异步任务生命周期

- 任务提交后进入 `PENDING` 排队状态，排队时间取决于队列长度和文件时长，通常数分钟内开始处理。
- 任务状态流转：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`。
- **识别结果和下载 URL 有效期为 24 小时**，超时后无法查询或下载，请及时持久化结果。

### 临时 URL 上传

Filetrans HTTP API 支持通过文件上传接口生成临时 `oss://` URL（需设置 `X-DashScope-OssResourceResolve: enable`），但此方式**不推荐用于生产环境**：临时 URL 有效期 48 小时，上传凭证接口限流 100 QPS 且不支持扩容。

### 独享部署兼容

调用独享部署的 Filetrans 接口时，若返回 `current user api does not support asynchronous calls`，需将 `X-DashScope-Async` 设为 `disable`，改用同步请求。

### 安全建议

- API Key 应配置到环境变量，避免硬编码在代码中。
- 移动端和临时调用场景建议使用时效性短（60 秒）的临时 API Key / Token，降低泄露风险。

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
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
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
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)


