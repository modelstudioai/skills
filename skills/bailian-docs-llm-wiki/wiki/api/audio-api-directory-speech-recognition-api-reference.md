# audio api directory speech recognition api reference

百炼平台语音识别 API 目录提供了多种非实时语音识别（ASR）模型的接口参考，涵盖 Qwen-Audio-ASR、Fun-ASR、Paraformer 等主流模型。开发者可通过 HTTP API 或各语言 SDK（Python, Java, C#, Node.js, Ruby, Android, iOS, HarmonyOS）提交音频文件进行转写，支持同步返回结果或异步任务轮询两种模式。本文档汇总了核心调用方式、关键参数配置及地域限制，旨在帮助开发者快速集成语音转文本功能。

## 支持的模型与接入方式

目前主要提供以下几类非实时语音识别模型，不同模型支持的协议和地域有所差异：

1.  **Qwen-Audio-ASR 系列**
    *   **Qwen-Audio-ASR (Flash)**：支持通过 HTTP API 提交公网 URL 或 Base64 Data URI，可一次返回结果或通过 SSE 流式返回。详见 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md)。
    *   **Qwen-Audio-ASR-Filetrans**：专为长音频设计的异步转写服务，需先提交任务获取 `task_id`，再轮询查询状态并下载 JSON 结果。详见 [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)。
    *   **Qwen-ASR**：部分模型（如千问3-ASR-Flash）支持 OpenAI 兼容模式和 DashScope 原生模式，但 Filetrans 版本仅支持 DashScope 异步调用。

2.  **Fun-ASR 系列**
    *   **Fun-ASR / Fun-ASR-Flash**：提供标准的异步“提交-轮询”流程，适用于录音文件转写。Fun-ASR-Flash 同样支持 SSE 流式返回中间结果。

3.  **Paraformer 系列**
    *   **Paraformer-v2**：经典的非实时语音识别模型，主要通过异步任务接口调用，支持说话人分离等功能。

> **注意**：新加坡地域的子业务空间暂不支持定制热词功能，且部分旧版域名（如 `dashscope.aliyuncs.com`）建议迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 以获得更高稳定性。

## 关键参数与请求结构

### 通用请求头
所有 HTTP API 调用均需包含以下头部信息：
*   `Authorization`: `Bearer <API Key>`，必填。
*   `Content-Type`: `application/json`，必填。
*   `X-DashScope-SSE`: 可选。设为 `enable` 时开启流式返回；对于 Qwen-Audio-ASR Flash 模型，仅当音频时长不少于 1 分钟时才以 SSE 方式分多次返回结果。
*   `X-DashScope-Async`: 必填（针对 Filetrans/Paraformer 等异步接口）。固定为 `enable`，否则无法提交异步任务。

### 输入参数 (`input`)
不同模型的输入结构略有差异，核心字段包括：

| 模型类型 | 关键字段 | 说明 |
| :--- | :--- | :--- |
| **Qwen-Audio-ASR (Sync/SSE)** | `messages` | 消息列表。包含 `user` 角色（携带 `input_audio`）和可选的上下文。音频必须放在最后一条 user 消息中。 |
| **Filetrans / Paraformer** | `file_urls` | 音视频文件的公网 HTTP/HTTPS URL 列表。每次提交通常仅支持一个 URL。生产环境建议使用阿里云 OSS 稳定存储。 |
| **SDK 本地文件** | `audio` / `file_path` | 在 Python/C#/Ruby 等 SDK 中，可直接传入本地文件路径，SDK 会自动处理上传或编码。 |

### 高级功能参数
*   **定制热词**：通过独立的 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) 管理热词列表，并在 ASR 请求中引用以提升专有名词识别准确率。
*   **说话人分离**：在 Fun-ASR 和 Paraformer 的异步接口中，可通过 `parameters` 对象设置 `diarization_enabled` 和 `speaker_count`。

## 使用方式与代码示例

### 1. HTTP API 调用（以 Qwen-Audio-ASR-Filetrans 为例）

**步骤一：提交任务**
```bash
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription
Headers:
  Authorization: Bearer YOUR_API_KEY
  Content-Type: application/json
  X-DashScope-Async: enable

Body:
{
  "model": "qwen-audio-3.1-asr-flash-filetrans",
  "input": {
    "file_urls": ["https://example.com/audio.wav"]
  }
}
```
响应将返回 `output.task_id`。

**步骤二：查询结果**
```bash
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Headers:
  Authorization: Bearer YOUR_API_KEY
```
当任务状态为 `SUCCEEDED` 时，从 `results` 中获取 `transcription_url` 并下载 JSON 结果。

### 2. SDK 调用（以 Python 为例）

DashScope Python SDK 封装了提交、等待和下载的完整流程。

```python
import dashscope
import os

# 配置 API Key 和业务空间 ID
dashscope.api_key = os.environ["DASHSCOPE_API_KEY"]
client = dashscope.Client(workspace="{WorkspaceId}", region="cn-beijing")

# 创建并等待任务完成
job = client.audio.asr.jobs.create(
    model="qwen-audio-3.1-asr-flash-filetrans",
    file_urls=["https://example.com/audio.wav"]
)
job = client.audio.asr.jobs.wait(job=job)

# 获取结果
for result in job.results:
    if result.subtask_status == 'SUCCEEDED':
        print(result.text) # 或解析 transcription_url
```

更多语言的 SDK 实现细节，请参考 [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) 或 [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md)。

## 限制与注意事项

1.  **音频规格**：
    *   支持的格式通常包括 WAV, MP3, AAC, FLAC 等，具体取决于模型。
    *   文件大小和时长限制请参见各模型文档中的“音频规格”章节。例如，Qwen-Audio-ASR Flash 对短音频和长音频的处理逻辑不同（长音频才触发 SSE 流式）。
    *   裸 PCM 数据必须指定正确的采样率 (`sample_rate`)。

2.  **时效性与安全**：
    *   **临时 URL**：通过 HTTP API 上传生成的临时 `oss://` URL 有效期仅为 48 小时，且上传接口限流严格（100 QPS），不推荐用于高并发场景。
    *   **结果有效期**：异步任务完成后，识别结果和下载链接的有效期通常为 **24 小时**。超时后无法再次查询或下载，请及时保存结果。
    *   **API Key 安全**：严禁在前端代码或客户端应用中硬编码长期有效的 API Key。移动端 SDK（Android/iOS/HarmonyOS）强烈建议使用**临时鉴权 Token**（有效期 60 秒）进行初始化。

3.  **地域兼容性**：
    *   华北2（北京）和新加坡是主要支持地域。
    *   美国地域不支持 OpenAI 兼容模式的 Qwen-ASR 调用。
    *   不同地域的 API Key 不互通，请确保使用对应地域的 Key 和 Endpoint。

4.  **错误处理**：
    *   若调用独享部署实例时返回 `current user api does not support asynchronous calls`，请将 `X-DashScope-Async` 设为 `disable` 改用同步请求。
    *   使用新版域名提交任务时，即使无需设置参数，也必须在请求体中包含空的 `parameters: {}` 对象，否则可能导致识别失败。

## 来源文档

- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)
- [Qwen-Audio-ASR-Filetrans iOS SDK](../../raw/_short/qwen-audio-asr-filetrans-ios-sdk-ac5cc79341721cdd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ios-sdk)
- [Qwen-Audio-ASR-Filetrans HarmonyOS SDK](../../raw/_short/qwen-audio-asr-filetrans-harmonyos-sdk-bca7ed5502ce3fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-harmonyos-sdk)
- [定制热词](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-hot-words)
- [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-http-api)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [定制热词 Java SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-java-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/non-realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-asr-other-models)
- [Fun-ASR](../../raw/_short/fun-asr-recorded-speech-recognition-api-referenc-b0273c90bb44d4cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-api-reference)
- [Fun-ASR HTTP API](../../raw/_short/fun-asr-recorded-speech-recognition-http-api-0e04e08da4894bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-http-api)
- [Fun-ASR Python SDK](../../raw/_short/funauidio-asr-recorded-speech-recognition-python-d69dda8f4675042c.md) · [官网](https://help.aliyun.com/zh/model-studio/funauidio-asr-recorded-speech-recognition-python-sdk)
- [Fun-ASR Java SDK](../../raw/_short/fun-asr-recorded-speech-recognition-java-sdk-b2ce5e0f37e9003f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-java-sdk)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [定制热词 Python SDK](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-python-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/vocabulary-python-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)


