# audio api directory speech recognition api reference

百炼平台语音识别 API 提供多种模型的非实时语音转写能力，支持将音频文件转换为文本并获取词级时间戳。本页汇总了 Qwen-Audio-ASR、Qwen-Audio-ASR-Filetrans、Fun-ASR、Fun-ASR-Flash、Paraformer 及定制热词等核心接口的调用方式、关键参数和使用限制，帮助开发者快速选择适合的模型和接入方案。

## 支持的模型与功能概览

根据 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) 目录，平台提供以下模型系列：

| 模型系列 | 调用模式 | 典型模型 ID | 适用场景 |
|---------|---------|------------|---------|
| **Qwen-Audio-ASR** | 同步（支持 SSE 流式） | `qwen-audio-3.1-asr-flash` | 短音频即时转写，支持上下文增强 |
| **Qwen-Audio-ASR-Filetrans** | 异步提交+轮询 | `qwen-audio-3.1-asr-flash-filetrans` | 长音频/批量文件转写 |
| **Fun-ASR** | 异步提交+轮询 | `fun-asr` | 通用录音文件转写 |
| **Fun-ASR-Flash** | 同步（支持 SSE 流式） | `fun-asr-flash-2026-06-15` | 短音频即时转写 |
| **Qwen-ASR** | OpenAI 兼容 / DashScope 同步或异步 | 千问3-ASR-Flash / 千问3-ASR-Flash-Filetrans | 兼容 OpenAI SDK 的集成场景 |
| **Paraformer** | 异步提交+轮询 | `paraformer-v2` | 传统非实时语音识别 |
| **定制热词** | 管理接口（CRUD） | `speech-biasing` | 提升专有词汇识别准确率 |

各模型均提供 HTTP API 及多语言 SDK（Python、Java、C#、Ruby、Node.js、Android、iOS、HarmonyOS），具体覆盖范围因模型而异。

## 两种核心调用模式

### 同步调用（Qwen-Audio-ASR / Fun-ASR-Flash）

通过一次 POST 请求提交音频数据，立即返回转写结果。适用于短音频场景。

- **接口地址**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
- **输入方式**：公网 URL 或 Base64 Data URI
- **流式返回**：设置请求头 `X-DashScope-SSE: enable` 开启 SSE 流式输出

详细协议参见 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md)。

> **注意**：`qwen-audio-3.0-asr-flash` 仅当音频时长不少于 1 分钟时才会以 SSE 流式方式分多次返回结果；`qwen-audio-3.1-asr-flash` 无此限制说明，但 Fun-ASR-Flash 同样存在 1 分钟门槛。开发时应根据实际模型版本确认流式行为。

### 异步调用（Qwen-Audio-ASR-Filetrans / Fun-ASR / Paraformer）

采用"提交任务 → 轮询状态 → 下载结果"的三步流程，适合长音频或批量处理。

- **提交任务**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription`
- **查询任务**：`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`
- **必须请求头**：`X-DashScope-Async: enable`（提交任务时必传）

详细协议参见 [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)。

任务状态流转：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`。排队时间取决于队列长度和文件时长，通常在数分钟内；任务开始处理后以数百倍加速完成。

## 关键参数

### 同步调用请求体结构

```json
{
  "model": "qwen-audio-3.1-asr-flash",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          { "type": "input_audio", "input_audio": { "data": "<URL或Base64 Data URI>" } }
        ]
      }
    ]
  }
}
```

- `messages` 中可添加对话上下文（`input_text` / `text`），提高专有词汇识别率
- 包含音频的 `user` 消息必须放在最后
- 每个请求至少包含一项 `input_audio`

### 异步调用请求体结构

```json
{
  "model": "qwen-audio-3.1-asr-flash-filetrans",
  "input": {
    "file_urls": ["https://example.com/audio.wav"]
  },
  "parameters": {}
}
```

- `file_urls`：每次提交一个 HTTP/HTTPS URL
- `context`（可选）：对话上下文，格式同同步调用的 messages
- `parameters`：模型特定参数（如说话人分离等）

> **注意**：使用新加坡地域新版域名提交 Fun-ASR 任务时，请求参数中**必须包含 `parameters` 对象**，即使无需设置任何参数也须传入空对象 `{}`，否则任务可正常提交但识别将失败。详见 [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md)。

### 移动端 SDK 连接参数

Android / iOS / HarmonyOS SDK 通过 JSON 字符串初始化：

| 参数 | 说明 |
|------|------|
| `url` | WebSocket 服务地址（`wss://...`） |
| `apikey` | API Key，建议使用临时 Key |
| `service_mode` | 固定为 `"1"`（非实时语音识别） |
| `device_id` | 设备标识 |
| `async_request` | `true` 为异步模式，`false` 为同步模式（仅 Filetrans/Fun-ASR/Paraformer 支持） |

## 使用方式示例

### Python SDK（异步文件转写）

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
# job.results 中包含 transcription_url
```

### C# SDK（同步转写）

```csharp
using DashScope.Transcription;

using var client = new FunAsrFlashFileTranscriber(new FlashFileTranscriberOptions
{
    Url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
});
var request = new FlashTranscriptionRequest
{
    Model = "qwen-audio-3.1-asr-flash",
    Audio = "https://example.com/audio.wav",
    Format = "wav",
};
var result = await client.TranscribeAsync(request);
Console.WriteLine(result.Text);
```

### Ruby SDK（异步文件转写）

```ruby
require 'dashscope'

client = DashScope::Transcription::FileTranscriber.new(
  url: 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription'
)
request = DashScope::Transcription::FileTranscriber::Request.new(
  model: 'qwen-audio-3.1-asr-flash-filetrans',
  file_urls: ['https://example.com/audio.wav']
)
client.transcribe(request).each { |result| puts result.file.text }
```

### Node.js SDK（异步文件转写）

需要 Node.js 18+，安装 SDK 后：

```javascript
import { TranscriptionClient } from 'dashscope-sdk-nodejs/asr'

const client = new TranscriptionClient({
  apiKey: process.env.DASHSCOPE_API_KEY,
  workspaceId: process.env.DASHSCOPE_WORKSPACE_ID,
  model: 'qwen-audio-3.1-asr-flash-filetrans',
})
const job = await client.transcribe('https://example.com/audio.wav')
for (const result of job.results) {
  if (result.subtaskStatus === 'SUCCEEDED') console.log(result.text)
}
```

## 定制热词

通过 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) 管理热词列表（创建、查询、更新、删除），模型固定为 `speech-biasing`。热词可显著提升专有名词、行业术语的识别准确率。

- **接口地址**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/customization`
- 提供 Python SDK（`client.audio.vocabularies`）和 Java SDK（`VocabularyService`）

> **注意**：新加坡地域的子业务空间暂不支持热词功能。

## 地域与域名

| 地域 | 推荐域名格式 |
|------|-------------|
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。不同地域的 API Key 不互通，请确保使用对应地域的 Key。

## 限制和注意事项

1. **结果有效期**：异步任务完成后，识别结果和下载 URL 有效期为 **24 小时**，超时后无法查询或下载。
2. **音频规格**：各模型对音频格式、文件大小、时长有具体限制，详见各模型文档中的"音频规格"链接。裸 PCM 输入需额外指定采样率。
3. **临时 oss:// URL**：仅 HTTP API 支持文件上传接口生成的临时 `oss://` URL（有效期 48 小时），需设置 `X-DashScope-OssResourceResolve: enable`。上传凭证接口限流 100 QPS，不支持扩容，生产环境建议使用阿里云 OSS 等稳定存储。
4. **独享部署**：调用独享部署时若返回 `current user api does not support asynchronous calls`，需将 `X-DashScope-Async` 设为 `disable` 改用同步请求。
5. **OpenAI 兼容模式**：Qwen-ASR 的千问3-ASR-Flash 支持 OpenAI 兼容调用，但美国地域不支持此模式。千问3-ASR-Flash-Filetrans 仅支持 DashScope 异步调用。
6. **API Key 安全**：推荐将 API Key 配置到环境变量，移动端场景建议使用有效期 60 秒的临时 API Key。
7. **SDK 默认模型**：部分 SDK（如 Fun-ASR C# SDK、Paraformer C# SDK）的 `Model` 属性默认值为 `qwen-audio-3.1-asr-flash-filetrans`，调用其他模型时须显式指定正确的模型 ID。

## 来源文档

- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [Qwen-Audio-ASR-Filetrans iOS SDK](../../raw/_short/qwen-audio-asr-filetrans-ios-sdk-ac5cc79341721cdd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ios-sdk)
- [Qwen-Audio-ASR-Filetrans HarmonyOS SDK](../../raw/_short/qwen-audio-asr-filetrans-harmonyos-sdk-bca7ed5502ce3fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-harmonyos-sdk)
- [定制热词](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-hot-words)
- [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-http-api)
- [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-python-sdk)
- [定制热词 Java SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-java-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-asr-other-models)
- [Fun-ASR](../../raw/_short/fun-asr-recorded-speech-recognition-api-referenc-b0273c90bb44d4cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-api-reference)
- [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-http-api)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)


