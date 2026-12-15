# audio api directory speech recognition api reference

百炼平台提供丰富的非实时语音识别（ASR）API，涵盖 Qwen-Audio、Fun-ASR 及 Paraformer 等系列模型。开发者可通过 HTTP API 或多种语言 SDK（Python, Java, C#, Node.js, Ruby, Android, iOS, HarmonyOS）提交音频文件或 URL，获取包含文本、时间戳及说话人分离信息的转写结果。本文档汇总了各模型的接口规范、参数配置及最佳实践，旨在帮助开发者快速集成高精度语音转文字能力。

## 支持的模型与功能分类

根据处理机制和适用场景，语音识别 API 主要分为以下几类：

### 1. Qwen-Audio 系列
该系列支持同步/流式返回以及异步文件转写两种模式，适用于不同延迟要求的场景。
*   **Qwen-Audio-ASR (Flash)**：支持通过 HTTP API 提交公网 URL 或 Base64 Data URI，可一次性返回结果或通过 SSE 流式返回中间结果。详见 [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md)。
*   **Qwen-Audio-ASR-Filetrans**：专为长音频设计的异步任务接口，采用“提交-轮询”模式，适合批量处理录音文件。详见 [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md)。

### 2. Fun-ASR 系列
*   **Fun-ASR**：标准的异步录音文件识别服务，支持说话人分离等功能。
*   **Fun-ASR-Flash**：轻量级版本，同样支持 SSE 流式返回（需音频时长不少于 1 分钟）。详见 [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md)。

### 3. Paraformer 系列
*   **Paraformer**：经典的非实时语音识别模型，提供广泛的 SDK 支持和最佳实践指南。详见 [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md)。

### 4. 定制热词
所有主要 ASR 模型均支持通过“定制热词”功能提升专有词汇的识别准确率。用户需先创建热词列表，然后在识别请求中引用。详见 [定制热词 HTTP API](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words/vocabulary-http-api.md)。

## 关键参数与调用方式

### 通用请求头
无论使用哪种模型，HTTP 请求通常包含以下必填头部：
*   `Authorization`: `Bearer <API Key>`
*   `Content-Type`: `application/json`
*   `X-DashScope-SSE`: 可选。设为 `enable` 时开启流式返回（仅部分 Flash 模型支持）；设为 `disable` 或不传则一次性返回。
*   `X-DashScope-Async`: 对于 Filetrans 类异步接口，提交任务时必须设为 `enable`。

### 核心输入参数
*   **model**: 指定模型 ID，如 `qwen-audio-3.1-asr-flash`, `fun-asr`, `paraformer-v2` 等。
*   **input**:
    *   **messages** (Qwen/Fun-Flash): 消息列表，包含 `user` 角色的音频输入 (`input_audio`) 和可选的上下文文本。
    *   **file_urls** (Filetrans/Paraformer): 音视频文件的公网 URL 列表。生产环境建议使用阿里云 OSS 提供的稳定链接。
*   **parameters**:
    *   **diarization_enabled**: 是否开启说话人分离。
    *   **speaker_count**: 指定说话人数量（若已知）。
    *   **vocabulary_id**: 引用已创建的定制热词列表 ID。

### SDK 调用示例 (C#)
以 Qwen-Audio-ASR Flash 为例，SDK 封装了底层 HTTP 逻辑：
```csharp
using DashScope.Transcription;

using var client = new FunAsrFlashFileTranscriber(new FlashFileTranscriberOptions
{
    Url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation",
});
var request = new FlashTranscriptionRequest
{
    Model = "qwen-audio-3.1-asr-flash",
    Audio = "https://example.com/audio.wav", // 支持 URL, Data URI 或本地路径
    Format = "wav",
};
var result = await client.TranscribeAsync(request);
Console.WriteLine(result.Text);
```
更多语言 SDK 细节请参考对应文档，如 [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md)。

## 限制与注意事项

> **注意**：
> 1. **地域与域名迁移**：阿里云百炼为华北2（北京）和新加坡地域推出了业务空间专属域名（格式为 `{WorkspaceId}.{region}.maas.aliyuncs.com`），建议从旧域名 `dashscope.aliyuncs.com` 迁移至新域名以获得更高稳定性。现有旧域名仍可正常使用，但新接入项目强烈推荐使用新域名。
> 2. **SSE 流式限制**：对于 `qwen-audio-3.0-asr-flash` 和 `fun-asr-flash` 等模型，仅当音频时长**不少于 1 分钟**时，服务端才会以 SSE 流式方式分多次返回中间结果；短音频将直接返回最终结果。
> 3. **异步任务时效性**：Filetrans 类异步任务完成后，识别结果下载链接有效期通常为 **24 小时**。超时后无法查询任务或通过先前链接下载结果，请及时处理。
> 4. **临时 URL 限制**：虽然 HTTP API 支持上传文件生成临时 `oss://` URL，但该方式不推荐用于生产环境。临时 URL 有效期仅 48 小时，且上传凭证接口限流为 100 QPS，不支持扩容。
> 5. **视频预处理**：虽然 API 兼容视频文件，但视频文件体积大、传输耗时。建议参考 [Paraformer 最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md)，使用 ffmpeg 提取音轨并压缩为 Opus/WAV 格式后再提交，以显著提升吞吐效率。
> 6. **热词地域限制**：新加坡地域的子业务空间暂不支持热词功能。

## 来源文档

- [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-recognition-api-reference)
- [Qwen-Audio-ASR](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-api)
- [Qwen-Audio-ASR HTTP API](../../raw/_short/qwen-audio-asr-http-api-90b9d62787e911f4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-http-api)
- [Qwen-Audio-ASR C# SDK](../../raw/_short/qwen-audio-asr-csharp-sdk-cb2dcbddee822ab1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-csharp-sdk)
- [Qwen-Audio-ASR Ruby SDK](../../raw/_short/qwen-audio-asr-ruby-sdk-2d03489773b7fde7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ruby-sdk)
- [Qwen-Audio-ASR Android SDK](../../raw/_short/qwen-audio-asr-android-sdk-1e97f1d8b5e9135c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-android-sdk)
- [Qwen-Audio-ASR iOS SDK](../../raw/_short/qwen-audio-asr-ios-sdk-fc08c802d4ff7f08.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-ios-sdk)
- [Qwen-Audio-ASR HarmonyOS SDK](../../raw/_short/qwen-audio-asr-harmonyos-sdk-b1335f47a12054cd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-harmonyos-sdk)
- [Qwen-Audio-ASR-Filetrans](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference/qwen-audio-asr-filetrans-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-api)
- [Qwen-Audio-ASR-Filetrans Java SDK](../../raw/_short/qwen-audio-asr-filetrans-java-sdk-e33c81cb99967d86.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-java-sdk)
- [Qwen-Audio-ASR-Filetrans Node.js SDK](../../raw/_short/qwen-audio-asr-filetrans-nodejs-sdk-6457111def74455c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-nodejs-sdk)
- [Qwen-Audio-ASR-Filetrans HTTP API](../../raw/_short/qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-http-api)
- [Qwen-Audio-ASR-Filetrans Ruby SDK](../../raw/_short/qwen-audio-asr-filetrans-ruby-sdk-73b2b99e9b742db3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-ruby-sdk)
- [Qwen-Audio-ASR-Filetrans Python SDK](../../raw/_short/qwen-audio-asr-filetrans-python-sdk-e244defb9b1288ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-python-sdk)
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
- [Fun-ASR Ruby SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ruby-sdk-8c659523b8fb8d11.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ruby-sdk)
- [Fun-ASR iOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-ios-sdk-e6f16b9236096238.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-ios-sdk)
- [Fun-ASR HarmonyOS SDK](../../raw/_short/fun-asr-recorded-speech-recognition-harmonyos-sd-f2337ad439819fc6.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash](../../raw/_short/non-real-time-speech-recognition-for-fun-asr-fla-650fa37d535f17b4.md) · [官网](https://help.aliyun.com/zh/model-studio/non-real-time-speech-recognition-for-fun-asr-flash)
- [Fun-ASR Android SDK](../../raw/_short/fun-asr-recorded-speech-recognition-android-sdk-f828ab21cfa96d66.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash HTTP API](../../raw/_short/fun-asr-flash-recorded-speech-recognition-http-a-7716e5d27dfd9a7b.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-http-api)
- [Fun-ASR-Flash C# SDK](../../raw/_short/fun-asr-flash-csharp-sdk-30ed6b1a24f7839e.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-csharp-sdk)
- [Fun-ASR-Flash Ruby SDK](../../raw/_short/fun-asr-flash-ruby-sdk-fec08d0b1d1f2605.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-ruby-sdk)
- [Fun-ASR-Flash Android SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-androi-5c29202b31b7bc7c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-android-sdk)
- [Fun-ASR-Flash HarmonyOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-harmon-eee2d6e9b92ea2cc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-harmonyos-sdk)
- [Qwen-ASR](../../raw/_short/qwen-asr-non-realtime-api-da664e843d2e7fef.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-non-realtime-api)
- [Qwen-ASR HTTP API](../../raw/_short/qwen-asr-api-reference-6234af32190b8ba9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-api-reference)
- [Paraformer](../../raw/_short/paraformer-recorded-speech-recognition-api-refer-3f19f98cbb4ce26b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-api-reference)
- [Paraformer HTTP API](../../raw/_short/paraformer-recorded-speech-recognition-restful-a-8b487acdee52d08d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-restful-api)
- [Paraformer Python SDK](../../raw/_short/paraformer-recorded-speech-recognition-python-sd-cec7d242cc0bcda0.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-python-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-recorded-speech-recognition-java-sdk-915d733e99a3db9b.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-java-sdk)
- [Paraformer C# SDK](../../raw/_short/paraformer-recorded-speech-recognition-csharp-sd-4a208eebaece4f38.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-recorded-speech-recognition-ruby-sdk-f09c28d0bd99d986.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/paraformer-recorded-speech-recognition-android-s-13e83d144d148a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-android-sdk)
- [Paraformer iOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-ios-sdk-137ff6eb176e867a.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-ios-sdk)
- [Paraformer HarmonyOS SDK](../../raw/_short/paraformer-recorded-speech-recognition-harmonyos-71907f3ccc6c91c4.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-recorded-speech-recognition-harmonyos-sdk)
- [Fun-ASR-Flash iOS SDK](../../raw/_short/fun-asr-flash-recorded-speech-recognition-ios-sd-ebb52f47ee469aa4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-flash-recorded-speech-recognition-ios-sdk)
- [最佳实践](../../raw/_short/paraformer-best-practices-b5bb2777c9abaf3c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-best-practices)
- [Fun-ASR C# SDK](../../raw/_short/fun-asr-recorded-speech-recognition-csharp-sdk-6cd2c9a296c5f509.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-recorded-speech-recognition-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans C# SDK](../../raw/_short/qwen-audio-asr-filetrans-csharp-sdk-d2fbeeb054bb2c07.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-csharp-sdk)
- [Qwen-Audio-ASR-Filetrans Android SDK](../../raw/_short/qwen-audio-asr-filetrans-android-sdk-a3c0fbd842a710b1.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-android-sdk)


