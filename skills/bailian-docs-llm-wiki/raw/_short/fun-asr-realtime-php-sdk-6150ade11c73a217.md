---
source_url: https://help.aliyun.com/zh/model-studio/fun-asr-realtime-php-sdk
---

# Fun-ASR-Realtime PHP SDK

通过 PHP SDK 调用 Fun-ASR-Realtime 持续输入音频流，按句获取实时语音识别文本与字词时间戳。

<a id="前提条件"></a>

## 前提条件

-   [安装 PHP 语音 SDK](../model-api-reference/more-about-models/php-sdk.md) 并配置 API Key。
-   将[示例音频](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav)保存至本地（如项目目录下的 `sample.wav`）。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[实时语音识别](../model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md#4a43cc1bb7kxg)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

WebSocket`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

WebSocket`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

<a id="快速开始"></a>

## 快速开始

调用本系列模型时须显式设置 `model`（如 fun-asr-realtime）。以下示例以华北2（北京）地域为例，通过分块读取本地 WAV 文件模拟实时音频流输入，持续调用 `sendAudio()` 发送音频帧，并通过 `onSentenceEnd` 逐句输出起止时间与最终文本。

<a id="code-block"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Speech\FunAsrTranscriberOptions;
use DashScope\Speech\FunAsrSpeechTranscriber;

$options = new FunAsrTranscriberOptions();
$options->url = 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference';
$options->model = 'fun-asr-realtime';
$options->format = 'wav';
$options->sampleRate = 16000;
$chunkMs = 100;
$chunkBytes = intdiv($options->sampleRate * $chunkMs, 1000) * 2; // 单声道 PCM16

$client = new FunAsrSpeechTranscriber($options);
$client->onSentenceEnd = function ($sentence) {
    printf("[%d-%d ms] %s\n", $sentence->beginTimeMs, $sentence->endTimeMs, $sentence->text);
};

$input = fopen(__DIR__ . '/sample.wav', 'rb');
if ($input === false) {
    throw new RuntimeException('无法打开音频文件');
}

try {
    $client->start();
    while (!feof($input)) {
        $frame = fread($input, $chunkBytes);
        if ($frame === false || $frame === '') {
            break;
        }
        $client->sendAudio($frame);
        usleep($chunkMs * 1000);
    }
    $client->stop();
} finally {
    fclose($input);
    $client->dispose();
}
```

实际接入前端或设备推流时，在收到音频分片后持续调用 `sendAudio()`，音频输入结束后调用 `stop()`。若输入为本地裸 PCM 文件，也可设置 `$options->format = 'pcm'` 后直接调用 `$client->transcribePcmFile($path)` 完成任务启动、分帧发送和收尾。

<a id="获取中间结果"></a>

### 获取中间结果

如需获取同一句话断句前的动态更新，在调用 `start()` 前同时注册 `onSentenceBegin` 和 `onPartialResult`（新句子的首段中间文本可能随句首事件返回），按 `sentenceId` 覆盖当前句文本，并在 `onSentenceEnd` 中保存最终文本：

<a id="code-block-2"></a>

```php
$handlePartial = function ($sentence, $rawPayload) {
    if (!empty($rawPayload['output']['sentence']['heartbeat'])) {
        return;
    }
    printf("[句 %d 中间结果] %s\n", $sentence->sentenceId, $sentence->text);
};
$client->onSentenceBegin = $handlePartial;
$client->onPartialResult = $handlePartial;
```

<a id="请求参数"></a>

## 请求参数

创建 `DashScope\Speech\FunAsrSpeechTranscriber` 时传入 `FunAsrTranscriberOptions`。可选属性为 `null` 时不下发给服务端，协议参数细节见 [WebSocket 接入指南](fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md)。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'wss://dashscope.aliyuncs.com/api-ws/v1/inference'` | 模型所在地域的 [WebSocket 接入地址](#endpoints)。使用业务空间专属域名时传入完整地址。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `model` | `string` | qwen-audio-3.1-asr-flash-streaming | 模型 ID。调用本系列时须显式设为 fun-asr-realtime、fun-asr-flash-8k-realtime、fun-asr-realtime-2026-02-28 或 fun-asr-flash-8k-realtime-2026-01-28。 |
| `format` | `string` | `'pcm'` | 音频格式，需与实际输入一致。支持 `pcm`、`wav`（须为 PCM 编码）、`mp3`、`opus`（须为 Ogg 封装）、`speex`（须为 Ogg 封装）、`aac`、`amr`（仅支持 AMR-NB）。 |
| `sampleRate` | `int` | `16000` | 音频采样率，单位为 Hz，需与实际音频一致。fun-asr-realtime 支持任意采样率；fun-asr-flash-8k-realtime 及其快照版仅支持 `8000` Hz。 |
| `languageHints` | `?array` | `null` | 识别语种代码列表，如 `['zh']`。仅支持设置 1 个值，传入多个时仅第一个生效；省略时自动识别语种。 |
| `vocabularyId` | `?string` | `null` | 预编译[热词表](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md) ID，可跨请求复用。各地域支持热词的型号见[支持的模型与地域](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#supported-models)，新加坡地域的子业务空间暂不支持热词功能。 |
| `maxSentenceSilence` | `?int` | `null` | VAD 断句静音时长阈值，单位为毫秒，取值范围 200～6000（服务端默认 1300）。 |
| `multiThresholdModeEnabled` | `?bool` | `null` | 是否启用多阈值 VAD 断句。连续说话导致单句过长时可设为 `true`。 |
| `speechNoiseThreshold` | `?float` | `null` | 语音与噪声判定阈值，取值范围 -1.0～1.0。值越高越容易将弱语音判为噪声。 |
| `specialWordFilter` | `?string` | `null` | 敏感词过滤规则的 JSON 字符串，用于替换或移除指定词语。 |
| `heartbeat` | `?bool` | `null` | 持续发送静音音频时是否保持连接不断开。开启后服务端可能返回心跳帧，可在句子回调中通过 `!empty($rawPayload['output']['sentence']['heartbeat'])` 跳过。 |
| `extraParametersJson` | `?string` | `null` | 附加协议参数的 JSON 对象字符串，合并至 `run-task` 的 `parameters`（同名字段覆盖已有值）。 |
| `connectTimeout` | `float` | `10.0` | 建立 WebSocket 连接的超时时间，单位为秒。 |
| `startTimeout` | `float` | `10.0` | 等待 `task-started` 事件的超时时间，单位为秒。 |
| `stopTimeout` | `float` | `30.0` | 等待 `task-finished` 事件的超时时间，单位为秒。快于实时速率发送长音频时建议按音频时长调大。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `FunAsrSpeechTranscriber`。每次识别任务创建一个客户端实例；调用失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `start()` | `void` | 建立连接并发送 `run-task`，阻塞等待服务端确认任务启动。 |
| `sendAudio(string $pcm)` | `void` | 发送一帧二进制音频数据（如 16 kHz、单声道、16 位音频每 100 毫秒为 3200 字节）。该方法仅发送数据，识别回调在 `stop()` 等待期间触发。 |
| `stop()` | `void` | 发送 `finish-task` 通知服务端输入结束，持续读取并分发识别结果回调，直至收到 `task-finished`。 |
| `cancel()` | `void` | 立即关闭连接并丢弃未接收的结果。 |
| `transcribePcmFile(string $path, int $frameMilliseconds = 20, bool $realtime = true)` | `array` | 读取本地裸 PCM 文件，自动执行启动、分帧发送和收尾，返回按接收顺序排列的最终定稿句子（[RecognitionSentence](#sentence)）数组（同时触发已注册的回调）。`$realtime` 设为 `false` 时不按帧间隔等待。 |
| `taskId()` | `string` | 获取当前任务 ID，可用于服务端排障。 |
| `dispose()` | `void` | 释放底层连接资源。 |

<a id="回调"></a>

## 回调

在调用 `start()` 或 `transcribePcmFile()` 前为客户端属性赋值回调函数。SDK 采用同步阻塞模型，识别回调在 `stop()`（或 `transcribePcmFile()` 收尾阶段）读取服务端事件期间依次执行；每条句子事件按 `onSentenceEnd`、`onSentenceBegin`、`onPartialResult` 的优先级互斥分发。句子回调的第一个参数为 [RecognitionSentence](#sentence)，第二个参数 `$rawPayload` 为服务端原始 `payload` 数组（可为 `null`）。

| 回调属性 | 触发时机 |
| --- | --- |
| `onStarted()` | 服务端返回 `task-started` 确认任务已启动。 |
| `onSentenceBegin($sentence, $rawPayload)` | 检测到新句子的起始边界（`isBegin` 为 `true` 且未结束），可能同时携带该句的首段中间识别文本。 |
| `onPartialResult($sentence, $rawPayload)` | 收到非句首、非句末的中间识别结果。同一 `sentenceId` 的文本会动态更新，展示时以最新文本覆盖上一条；开启 `heartbeat` 时可通过 `!empty($rawPayload['output']['sentence']['heartbeat'])` 跳过心跳帧。 |
| `onSentenceEnd($sentence, $rawPayload)` | 收到一句话断句后的最终识别结果。 |
| `onCompleted(?float $usageDurationSeconds, ?array $payload)` | 收到 `task-finished` 任务正常结束，参数分别为计费音频时长（秒）和结束事件载荷。 |
| `onFailed($error)` | 任务失败或连接异常中断，参数为 [ErrorEventArgs](#error)。 |

<a id="结果对象"></a>

## 结果对象

<a id="recognitionsentence"></a>

<a id="sentence"></a>

### RecognitionSentence

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `sentenceId` | `int` | 句子序号。 |
| `text` | `string` | 当前句的识别文本。`isEnd` 为 `true` 时为该句最终文本。 |
| `isBegin` | `bool` | 是否为句子开始事件。 |
| `isEnd` | `bool` | 是否为句子结束事件。 |
| `beginTimeMs` | `int` | 句子起始时间，相对音频开头的毫秒数。 |
| `endTimeMs` | `?int` | 句子结束时间，相对音频开头的毫秒数；中间结果可能为 `null`。 |
| `channelId` | `int` | 声道索引，从 0 开始。 |
| `words` | `array` | [RecognitionWord](#word) 数组，包含字词及其时间戳。 |
| `stashText` | `?string` | 断句后暂存的下一句预备文本；服务端未返回时为 `null`。 |
| `speakerId` | `?string` | 说话人标识；服务端未返回时为 `null`。 |

<a id="recognitionword"></a>

<a id="word"></a>

### RecognitionWord

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `text` | `string` | 字词文本。 |
| `punctuation` | `string` | 字词后的标点符号。 |
| `beginTimeMs` | `int` | 字词起始时间，单位为毫秒。 |
| `endTimeMs` | `?int` | 字词结束时间，单位为毫秒；未稳定时可能为 `null`。 |
| `fixed` | `?bool` | 当前字词结果是否已稳定；服务端未返回时为 `null`。 |
| `speakerId` | `?string` | 说话人标识；服务端未返回时为 `null`。 |

<a id="erroreventargs"></a>

<a id="error"></a>

### ErrorEventArgs

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `code` | `int` | [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)。 |
| `serverErrorCode` | `?string` | 服务端错误码。 |
| `serverErrorMessage` | `?string` | 服务端错误信息。 |
| `taskId` | `?string` | 发生错误的任务 ID。 |
| `innerException` | `?Throwable` | 触发错误的原始异常。 |
