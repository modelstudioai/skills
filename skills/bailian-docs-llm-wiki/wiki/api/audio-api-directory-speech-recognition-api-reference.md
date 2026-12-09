# audio api directory speech recognition api reference

百炼平台语音识别 API 提供多种非实时语音转写模型，支持将音频文件转换为带时间戳的文本。本页汇总各模型的接口地址、关键参数、SDK 接入方式及使用限制，帮助开发者快速选型和集成。

---

## 支持的模型与功能概览

| 模型系列 | 典型模型 ID | 调用模式 | 核心能力 |
|---|---|---|---|
| **Qwen-Audio-ASR** | `qwen-audio-3.1-asr-flash` | 同步 / SSE 流式 | 短音频即时转写，词级时间戳，上下文增强 |
| **Qwen-Audio-ASR-Filetrans** | `qwen-audio-3.1-asr-flash-filetrans` | 异步提交 + 轮询 | 长录音文件批量转写，说话人分离 |
| **Fun-ASR** | `fun-asr` | 异步提交 + 轮询 | 通用录音文件转写 |
| **Fun-ASR-Flash** | `fun-asr-flash-2026-06-15` | 同步 / SSE 流式 | 短音频即时转写（FunAudio 引擎） |
| **Paraformer** | `paraformer-v2` | 异步提交 + 轮询 | 经典非实时转写，多语言支持 |
| **Qwen-ASR** | — | HTTP API | 其他 Qwen 语音识别变体 |
| **定制热词** | `speech-biasing` | CRUD 管理接口 | 创建/更新/删除热词列表，提升专有词汇识别率 |

详细目录结构见 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md)。

---

## 两类调用模式

### 1. 同步 / 流式模式（Flash 系列）

适用于 **Qwen-Audio-ASR** 和 **Fun-ASR-Flash**。一次请求直接返回结果，或通过 SSE 逐步获取中间识别文本。

**接口地址（华北2-北京）：**

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

**关键请求头：**

| Header | 说明 |
|---|---|
| `Authorization` | `Bearer <API Key>`，必填 |
| `Content-Type` | `application/json`，必填 |
| `X-DashScope-SSE` | `enable` 开启流式；`disable` 或不传则一次返回 |

**请求体核心字段：**

- `model`：模型 ID（如 `qwen-audio-3.1-asr-flash`）
- `input.messages`：消息数组，包含 `input_audio`（音频 URL 或 Base64 Data URI）和可选的 `input_text` 上下文
- 音频输入支持公网 URL 和 Base64 Data URI 两种方式

> **注意**：`qwen-audio-3.0-asr-flash` 仅在音频时长 ≥ 1 分钟时才以 SSE 分多次返回结果；`qwen-audio-3.1-asr-flash` 无此限制。详见 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md)。

### 2. 异步提交 + 轮询模式（Filetrans / Fun-ASR / Paraformer）

适用于长音频文件。流程为：提交任务 → 获取 `task_id` → 轮询状态 → 下载结果 JSON。

**接口地址（华北2-北京）：**

```
提交：POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription
查询：GET  https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

**关键请求头：**

| Header | 说明 |
|---|---|
| `Authorization` | `Bearer <API Key>`，必填 |
| `Content-Type` | `application/json`，必填 |
| `X-DashScope-Async` | `enable`，提交任务时必填 |

**请求体核心字段：**

- `model`：模型 ID
- `input.file_urls`：音频文件 URL 数组（每次一个 HTTP/HTTPS URL）
- `input.context`（可选）：对话上下文，提高专有词汇准确率
- `parameters`（部分模型可选）：说话人分离等控制参数

任务状态流转：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`。

> **注意**：使用新加坡地域新版域名提交 Fun-ASR 任务时，请求体中必须包含 `parameters` 对象（即使为空 `{}`），否则任务可提交但识别会失败。详见 [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md)。

---

## SDK 支持矩阵

| SDK | Qwen-Audio-ASR (Flash) | Qwen-Audio-ASR-Filetrans | Fun-ASR | Fun-ASR-Flash | Paraformer | 定制热词 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| HTTP API | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Python | — | ✅ | ✅ | — | ✅ | ✅ |
| Java | — | ✅ | ✅ | — | ✅ | ✅ |
| Node.js | — | ✅ | — | — | — | — |
| C# | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Ruby | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Android | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| iOS | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| HarmonyOS | ✅ | ✅ | ✅ | ✅ | ✅ | — |

移动端 SDK（Android / iOS / HarmonyOS）统一通过 WebSocket 连接，初始化时传入 JSON 配置（`url`、`apikey`、`service_mode` 等），调用 `startFileTranscriber` 发起请求，在 `onFileTransEventCallback` 回调中监听 `EVENT_FILE_TRANS_RESULT` 获取结果。

---

## 关键参数速查

### 音频输入

- **格式**：WAV、MP3、PCM 等（具体支持列表参见各模型的音频规格文档）
- **输入方式**：公网 URL、Base64 Data URI（Flash 系列）、本地文件路径（部分 SDK 自动转换）
- **裸 PCM**：需额外指定 `sample_rate`（实际采样率）

### 上下文增强

Flash 系列通过 `messages` 中的 `input_text` 传入上下文；Filetrans 系列通过 `input.context` 传入。可提高专有名词识别准确率。

### 定制热词

通过独立的管理接口（`/api/v1/services/audio/asr/customization`）进行 CRUD 操作，模型固定为 `speech-biasing`。支持 HTTP API、Python SDK 和 Java SDK。

> **注意**：新加坡地域的子业务空间暂不支持热词功能。详见 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md)。

### 说话人分离

Filetrans / Fun-ASR / Paraformer 的部分模型支持 `diarization_enabled` 和 `speaker_count` 参数，需在模型支持时开启。

---

## 地域与域名

| 地域 | 推荐域名 | 旧域名（仍可用） |
|---|---|---|
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` | `dashscope.aliyuncs.com` |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` | `dashscope-intl.aliyuncs.com` |

- `{WorkspaceId}` 替换为真实的业务空间 ID
- 不同地域的 API Key 不互通，须使用对应地域的 Key
- 建议迁移至新版业务空间专属域名以获得更好的性能和稳定性

---

## 限制与注意事项

1. **结果有效期**：异步任务完成后，识别结果和下载 URL 有效期为 **24 小时**，超时后无法查询或下载。
2. **排队时间**：异步任务提交后进入 `PENDING` 状态，排队时间取决于队列长度和文件时长，通常数分钟内开始处理。
3. **临时 oss:// URL**：仅 HTTP API 支持，有效期 48 小时，上传凭证接口限流 100 QPS，不推荐生产使用。建议使用阿里云 OSS 等稳定存储。
4. **独享部署**：若返回 `current user api does not support asynchronous calls`，需将 `X-DashScope-Async` 设为 `disable` 改用同步请求。
5. **API Key 安全**：推荐配置到环境变量，避免硬编码。移动端场景建议使用临时 API Key（有效期 60 秒）。

> **注意**：C# SDK 中 Fun-ASR 和 Paraformer 的 `Model` 属性默认值为 `qwen-audio-3.1-asr-flash-filetrans`，调用这两个系列时**必须显式指定**正确的模型 ID（如 `fun-asr` 或 `paraformer-v2`），否则会使用错误的模型。参见 [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) 和 [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md)。

## 来源文档

- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)
- [Qwen-Audio-ASR-Filetrans iOS SDK](../../raw/_short/qwen-audio-asr-filetrans-ios-sdk-ac5cc79341721cdd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ios-sdk)
- [Qwen-Audio-ASR-Filetrans HarmonyOS SDK](../../raw/_short/qwen-audio-asr-filetrans-harmonyos-sdk-bca7ed5502ce3fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-harmonyos-sdk)
- [定制热词](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-hot-words)
- [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-http-api)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-python-sdk)
- [定制热词 Java SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-java-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-asr-other-models)
- [Fun-ASR](../../raw/_short/fun-asr-recorded-speech-recognition-api-referenc-b0273c90bb44d4cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-api-reference)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-http-api)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)


