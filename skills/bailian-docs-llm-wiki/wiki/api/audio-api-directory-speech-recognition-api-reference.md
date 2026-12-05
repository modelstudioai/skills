# audio api directory speech recognition api reference

百炼平台语音识别 API 提供多种非实时（录音文件）转写模型，覆盖 Qwen-Audio-ASR、Fun-ASR、Paraformer 等系列，支持 HTTP API 及 Python、Java、C#、Ruby、Node.js、Android、iOS、HarmonyOS 等多语言 SDK。本文汇总各模型的接入方式、关键参数和使用限制，帮助开发者快速选型和集成。

## 支持的模型与功能

| 模型系列 | 典型模型 ID | 调用模式 | 接口路径 |
|---|---|---|---|
| **Qwen-Audio-ASR** | `qwen-audio-3.1-asr-flash` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` |
| **Qwen-Audio-ASR-Filetrans** | `qwen-audio-3.1-asr-flash-filetrans` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| **Fun-ASR** | `fun-asr` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| **Fun-ASR-Flash** | `fun-asr-flash-2026-06-15` | 同步 / SSE 流式 | `/api/v1/services/aigc/multimodal-generation/generation` |
| **Qwen-ASR** | 千问3-ASR-Flash / Filetrans | OpenAI 兼容或 DashScope | `/compatible-mode/v1/chat/completions` 或 DashScope 路径 |
| **Paraformer** | `paraformer-v2` | 异步提交 + 轮询 | `/api/v1/services/audio/asr/transcription` |
| **定制热词** | `speech-biasing` | CRUD 管理 | `/api/v1/services/audio/asr/customization` |

详细目录见 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) 和 [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md)。

### 同步 vs 异步选择

- **同步/流式模型**（Qwen-Audio-ASR、Fun-ASR-Flash）：一次请求直接返回结果，适合短音频或需要中间结果的场景。通过 `X-DashScope-SSE: enable` 开启流式返回。
- **异步模型**（Filetrans、Fun-ASR、Paraformer）：提交任务获取 `task_id`，轮询查询状态直到完成，适合长音频。任务完成后下载 JSON 结果文件。

## 关键参数

### 通用请求头

| 参数 | 说明 |
|---|---|
| `Authorization` | `Bearer <API Key>`，必填 |
| `Content-Type` | `application/json`，必填 |
| `X-DashScope-SSE` | 同步模型可选，`enable` 开启流式返回 |
| `X-DashScope-Async` | 异步模型提交时必填，固定为 `enable` |

### 同步模型核心参数（以 Qwen-Audio-ASR 为例）

参见 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md)：

- **`model`**：模型名称，如 `qwen-audio-3.1-asr-flash`
- **`input.messages`**：消息列表，包含 `input_audio`（音频数据）和可选的 `input_text`（上下文）
- **`input_audio.data`**：支持公网 URL 或 Base64 Data URI（如 `data:audio/wav;base64,...`）
- 可在音频前添加对话上下文以提升专有词汇识别率

### 异步模型核心参数（以 Filetrans 为例）

参见 [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)：

- **`model`**：如 `qwen-audio-3.1-asr-flash-filetrans`
- **`input.file_urls`**：音视频文件 URL 列表，每次提交一个 HTTP(S) URL
- **`input.context`**：可选对话上下文，提高专有词汇准确率
- 任务状态：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`
- 结果通过 `transcription_url` 下载，有效期 **24 小时**

### 移动端 SDK 连接参数

Android / iOS / HarmonyOS SDK 通过 JSON 字符串配置初始化参数：

```json
{
    "url": "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
    "apikey": "<your_api_key>",
    "device_id": "my_device_id",
    "service_mode": "1"
}
```

- `service_mode` 固定为 `"1"`（非实时语音识别）
- 异步模型额外支持 `async_request` 参数控制同步/异步模式

## 使用方式

### HTTP API 调用示例（异步 Filetrans）

```bash
# 1. 提交任务
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{"model":"qwen-audio-3.1-asr-flash-filetrans","input":{"file_urls":["https://example.com/audio.wav"]}}'

# 2. 查询任务（用返回的 task_id）
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### Python SDK（DashScope 2.0）

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
job = client.audio.asr.jobs.create(
    model="qwen-audio-3.1-asr-flash-filetrans",
    file_urls=["https://example.com/audio.wav"],
)
job = client.audio.asr.jobs.wait(job=job)
# job.results 中 transcription_url 为结果下载地址
```

详见 [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md)。

### C# SDK（同步 Flash 模型）

```csharp
using DashScope.Transcription;

using var client = new FunAsrFlashFileTranscriber(new FlashFileTranscriberOptions {
    Url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
});
var request = new FlashTranscriptionRequest {
    Model = "qwen-audio-3.1-asr-flash",
    Audio = "https://example.com/audio.wav",
    Format = "wav",
};
var result = await client.TranscribeAsync(request);
Console.WriteLine(result.Text);
```

如需流式接收，改用 `TranscribeStreamingAsync`。详见 [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md)。

### Node.js SDK（异步 Filetrans）

需 Node.js 18+，安装 SDK 后：

```javascript
import { TranscriptionClient } from 'dashscope-sdk-nodejs/asr'

const client = new TranscriptionClient({
  apiKey: process.env.DASHSCOPE_API_KEY,
  workspaceId: process.env.DASHSCOPE_WORKSPACE_ID,
  model: 'qwen-audio-3.1-asr-flash-filetrans',
})
const job = await client.transcribe('https://example.com/audio.mp3')
```

默认轮询间隔 3 秒，超时 10 分钟。详见 [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md)。

### 定制热词

通过 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) 管理热词列表（创建/查询/更新/删除），模型固定为 `speech-biasing`。Python SDK 使用 `client.audio.vocabularies` 资源，Java SDK 使用 `VocabularyService` 类。

## 地域与域名

推荐使用业务空间专属域名：

| 地域 | 域名格式 |
|---|---|
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但建议迁移。不同地域的 API Key 不互通。

> **注意**：部分移动端 SDK 文档中仍使用旧域名 `wss://dashscope.aliyuncs.com/...` 作为默认示例地址，而 HarmonyOS SDK 已统一使用新域名格式。开发时请根据实际地域替换为对应的业务空间专属域名。

## 限制和注意事项

1. **SSE 流式返回条件**：`qwen-audio-3.0-asr-flash` 和 Fun-ASR-Flash 仅在音频时长 ≥ 1 分钟时才分多次返回中间结果；短音频即使开启 SSE 也仅返回最终结果。

2. **异步任务结果有效期**：任务完成后，识别结果和下载 URL 有效期为 **24 小时**，过期后无法查询或下载。

3. **文件输入要求**：异步模型每次仅支持提交一个 HTTP(S) URL；生产环境建议使用阿里云 OSS 等稳定存储。临时 `oss://` URL 有效期 48 小时，上传凭证限流 100 QPS。

4. **新加坡地域限制**：子业务空间暂不支持热词功能；美国地域不支持 OpenAI 兼容模式。

5. **新版域名必须传 parameters**：使用新加坡新版域名提交 Fun-ASR 异步任务时，请求体必须包含 `parameters` 对象（即使为空 `{}`），否则识别将失败。

> **注意**：Fun-ASR C# SDK 和 Paraformer C# SDK 的 `Model` 属性默认值均为 `qwen-audio-3.1-asr-flash-filetrans`，而非各自系列的模型 ID。调用时必须显式指定正确的模型（如 `fun-asr` 或 `paraformer-v2`），否则将调用错误的模型。

6. **API Key 安全**：建议配置到环境变量，不要硬编码。移动端场景推荐使用有效期 60 秒的临时 API Key。

7. **独享部署异步限制**：调用独享部署时若返回 `current user api does not support asynchronous calls`，需将 `X-DashScope-Async` 设为 `disable` 改用同步请求。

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


