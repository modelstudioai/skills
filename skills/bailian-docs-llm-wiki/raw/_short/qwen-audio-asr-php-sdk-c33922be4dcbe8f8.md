---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-asr-php-sdk
---

# Qwen-Audio-ASR PHP SDK

通过 PHP SDK 调用 Qwen-Audio-ASR 识别短音频文件，支持单次请求返回全文或通过 SSE 流式返回识别结果。

<a id="前提条件"></a>

## 前提条件

-   [安装 PHP 语音 SDK](../model-api-reference/more-about-models/php-sdk.md) 并配置 API Key。
-   在 `php.ini` 中开启 `allow_url_fopen`（PHP 默认开启，SDK 通过 PHP HTTPS 流发送请求）。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[非实时语音识别](../model-user-guide/model-experience/speech-and-audio/speech-recognition/non-realtime-speech-recognition-user-guide.md#4a43cc1bb7kxg)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`

<a id="快速开始"></a>

## 快速开始

以下示例以华北2（北京）地域为例，调用 `transcribe()` 识别音频 URL，并从返回对象的 `text` 属性获取完整识别文本。

<a id="code-block"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Transcription\FlashFileTranscriberOptions;
use DashScope\Transcription\FlashTranscriptionRequest;
use DashScope\Transcription\FunAsrFlashFileTranscriber;

$options = new FlashFileTranscriberOptions();
$options->url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation';
$client = new FunAsrFlashFileTranscriber($options);

$request = new FlashTranscriptionRequest();
$request->model = 'qwen-audio-3.1-asr-flash';
$request->audio = 'https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav';
$request->format = 'wav';

$result = $client->transcribe($request);
echo $result->text, PHP_EOL;
```

若音频已上传至 PHP 服务端本地（如表单上传临时文件或本地录音文件），可直接将 `$request->audio` 设为本地文件路径（如 `'/path/to/audio.wav'`），SDK 会自动读取文件并编码为 Base64 Data URI 发送。音频较大时优先传入 HTTP 或 HTTPS URL，以减少 PHP 进程内存占用。

<a id="流式获取识别结果-sse"></a>

### 流式获取识别结果（SSE）

将 `transcribe()` 替换为 `transcribeStreaming()` 可通过 SSE 分次接收识别进度。`$result->sentence->sentenceEnd` 为 `true` 仅表示当前句子已定稿（多句音频会触发多次），`$result->text` 为截至当前帧的累计文本；请持续更新累计文本直至 `transcribeStreaming()` 返回：

<a id="code-block-2"></a>

```php
$fullText = '';
$client->transcribeStreaming($request, function ($result) use (&$fullText) {
    $fullText = $result->text;
    if ($result->sentence->sentenceEnd) {
        printf("[句 %d 已定稿] %s\n", $result->sentence->sentenceId, $result->sentence->text);
    }
});
echo '完整文本：', $fullText, PHP_EOL;
```

> **说明**
>
> qwen-audio-3.0-asr-flash 仅在音频时长不少于 1 分钟时返回 SSE 事件流（详见 [HTTP API 请求头](qwen-audio-asr-http-api-90b9d62787e911f4.md#h-fl-stream-logic)）；识别不足 1 分钟的音频请调用 `transcribe()`，调用 `transcribeStreaming()` 不会触发结果回调。

<a id="请求参数"></a>

## 请求参数

<a id="flashfiletranscriberoptions"></a>

### FlashFileTranscriberOptions

创建 `DashScope\Transcription\FunAsrFlashFileTranscriber` 时传入以下连接选项。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation'` | 模型所在地域的 [HTTPS 接口地址](#endpoints)。使用业务空间专属域名时传入完整地址。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `httpTimeout` | `float` | `120.0` | HTTP 请求超时时间，单位为秒。 |

<a id="flashtranscriptionrequest"></a>

### FlashTranscriptionRequest

单次请求支持识别时长不超过 5 分钟、大小不超过 2 GB 的单个音频文件（更长音视频请使用 [Qwen-Audio-ASR-Filetrans](qwen-audio-asr-filetrans-php-sdk-89618346d488d10f.md)）。可选属性为 `null` 时不下发给服务端。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `model` | `string` | qwen-audio-3.1-asr-flash | 模型 ID，可选 qwen-audio-3.1-asr-flash 或 qwen-audio-3.0-asr-flash。 |
| `audio` | `string` | `''` | 必填。待识别音频的公网/预签名 HTTP(S) URL、服务端本地文件路径（SDK 自动编码为 Data URI）或包含 MIME 类型的 Base64 Data URI。 |
| `format` | `string` | `'wav'` | 音频格式，需与输入音频一致。支持范围见[音频输入要求](../model-user-guide/model-experience/speech-and-audio/speech-recognition/asr-model.md#asr_audio_spec02)。 |
| `sampleRate` | `?int` | `null` | 音频采样率，单位为 Hz，设置时需与输入音频实际采样率一致。 |
| `languageHints` | `?array` | `null` | 识别语种代码列表，如 `['zh', 'en']`。最多 4 个生效，省略时自动识别。 |
| `vocabularyId` | `?string` | `null` | 预编译热词表 ID，可跨请求复用。新加坡地域的子业务空间暂不支持热词功能。 |
| `vocabulary` | `?array` | `null` | 即时热词及权重，如 `['启源' => 5]`。普通热词权重为 1～5；权重为 50 的超级热词最多 50 个，与预编译热词合并超过 2000 个时随机保留 2000 个。新加坡地域的子业务空间暂不支持热词功能。 |
| `context` | `?array` | `null` | 上下文消息列表，如 `[['role' => 'user', 'text' => '讨论启源项目']]`（SDK 自动置于音频消息之前）。每轮对话按 `user`、`assistant` 顺序传入，各角色最多保留最近 5 条，每轮文本合计不超过 400 字符。 |
| `keepDialect` | `?bool` | `null` | 是否保留方言表达，仅适用于 qwen-audio-3.1-asr-flash。设为 `true` 时保留方言，默认转写为普通话。 |
| `speakerDiarizationEnabled` | `?bool` | `null` | 是否启用单声道说话人分离，仅适用于 qwen-audio-3.1-asr-flash。开启后 `languageHints` 和 `keepDialect` 不生效，各句说话人编号从返回对象的 `$result->raw['output']['sentences']` 读取。 |
| `extraParametersJson` | `?string` | `null` | 附加协议参数的 JSON 对象字符串，合并至请求体的 `parameters`（同名字段覆盖已有值）。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `FunAsrFlashFileTranscriber`。调用失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `transcribe(FlashTranscriptionRequest $request)` | [FlashTranscriptionResult](#result) | 发送同步识别请求，等待识别完成后返回最终结果。 |
| `transcribeStreaming(FlashTranscriptionRequest $request, callable $onResult)` | `void` | 发送流式识别请求，逐条解析 SSE 事件并调用 `$onResult`，直至响应流结束。 |

<a id="结果回调"></a>

### 结果回调

`transcribeStreaming()` 的 `$onResult` 接收一个 [FlashTranscriptionResult](#result) 对象：通过 `text` 读取截至当前帧的累计文本（在 `transcribeStreaming()` 返回后取最后一次累计文本即为全文），通过 `sentence` 读取当前句的字词与时间戳（`$result->sentence->sentenceEnd === true` 表示当前句定稿；qwen-audio-3.1-asr-flash 未开启说话人分离时，还可通过 [FlashWord](#word) 的 `fixed` 判断词级时间戳是否已固定）。

<a id="结果对象"></a>

## 结果对象

<a id="flashtranscriptionresult"></a>

<a id="result"></a>

### FlashTranscriptionResult

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `requestId` | `string` | 请求 ID。 |
| `text` | `string` | 本次响应中的累计转写文本。 |
| `sentence` | [FlashSentence](#sentence) | 当前句的识别结果。 |
| `usageDurationSeconds` | `?int` | 服务端返回的累计音频处理时长，单位为秒。qwen-audio-3.1-asr-flash 按输入和输出 Token 计费，Token 用量从 `$result->raw['usage']` 读取；qwen-audio-3.0-asr-flash 按音频时长计费。 |
| `raw` | `?array` | 服务端原始 JSON 响应数组。开启 `speakerDiarizationEnabled` 时，可遍历 `$result->raw['output']['sentences']` 读取每句的 `speaker_id` 和 `text`。 |

<a id="flashsentence"></a>

<a id="sentence"></a>

### FlashSentence

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `sentenceId` | `int` | 句子序号。 |
| `sentenceEnd` | `bool` | 当前句是否已到达定稿帧。 |
| `text` | `string` | 当前句的识别文本。 |
| `beginTimeMs` | `int` | 句子起始时间，相对音频开头的毫秒数。 |
| `endTimeMs` | `?int` | 句子结束时间，相对音频开头的毫秒数；未结束时可能为 `null`。 |
| `channelId` | `int` | 声道索引，从 0 开始。 |
| `words` | `array` | [FlashWord](#word) 数组，包含字词及其时间戳。 |

<a id="flashword"></a>

<a id="word"></a>

### FlashWord

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `text` | `string` | 字词文本。 |
| `punctuation` | `string` | 字词后的标点符号。 |
| `beginTimeMs` | `int` | 字词起始时间，单位为毫秒。 |
| `endTimeMs` | `?int` | 字词结束时间，单位为毫秒；未稳定时可能为 `null`。 |
| `fixed` | `?bool` | 字词时间戳是否已固定（适用于 qwen-audio-3.1-asr-flash 且未开启说话人分离时）；服务端未返回时为 `null`。 |
