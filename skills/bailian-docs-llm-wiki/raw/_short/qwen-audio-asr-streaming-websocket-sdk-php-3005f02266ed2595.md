---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-php
---

# Qwen-Audio-ASR-Streaming PHP SDK

通过 PHP SDK 调用 Qwen-Audio-ASR-Streaming 持续输入音频流，按语音停顿自动断句并获取每句话的识别文本与字词时间戳。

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

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

WebSocket`wss://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api-ws/v1/inference`

<a id="快速开始"></a>

## 快速开始

以下示例以华北2（北京）地域为例，通过分块读取本地 WAV 文件模拟实时音频流输入，持续调用 `sendAudio()` 发送音频帧，并通过 `onSentenceEnd` 逐句输出起止时间与最终文本。

<a id="code-block"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Speech\FunAsrTranscriberOptions;
use DashScope\Speech\FunAsrSpeechTranscriber;

$options = new FunAsrTranscriberOptions();
$options->url = 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference';
$options->model = 'qwen-audio-4-asr-streaming';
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

qwen-audio-4-asr-streaming 默认返回中间结果。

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

创建 `DashScope\Speech\FunAsrSpeechTranscriber` 时传入 `FunAsrTranscriberOptions`。可选属性为 `null` 时不下发给服务端。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'wss://dashscope.aliyuncs.com/api-ws/v1/inference'` | 模型所在地域的 [WebSocket 接入地址](#endpoints)。使用业务空间专属域名时传入完整地址。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `model` | `string` | qwen-audio-3.1-asr-flash-streaming | 模型 ID，可选 qwen-audio-4-asr-streaming、qwen-audio-3.1-asr-flash-streaming 或 qwen-audio-3.0-asr-flash-streaming。 |
| `format` | `string` | `'pcm'` | 音频格式，需与实际输入一致。支持 `pcm`、`wav`、`mp3`、`opus`、`speex`、`aac`、`amr`，格式约束见[客户端事件](qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md#9cae7e7b85ebm)。 |
| `sampleRate` | `int` | `16000` | 音频采样率，单位为 Hz，需与实际音频一致。 |
| `languageHints` | `?array` | `null` | 识别语种代码列表，如 `['zh', 'en']`。省略时自动识别语种。使用 qwen-audio-4-asr-streaming 时，中间结果仅支持中文、英语、日语、韩语、葡萄牙语、西班牙语、印尼语及其组合。如果指定的语种中包含其他语种，则只返回最终识别结果。 |
| `vocabularyId` | `?string` | `null` | 适用于 qwen-audio-3.1-asr-flash-streaming 和 qwen-audio-3.0-asr-flash-streaming。预编译热词表 ID，可跨请求复用。热词[支持的地域与型号](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#supported-models)目前为华北2（北京）与新加坡，新加坡地域的子业务空间暂不支持热词功能。 |
| `vocabulary` | `?array` | `null` | 当前任务的[即时热词](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md)及权重，如 `['启源' => 5]`。普通热词权重为 1～5；权重为 50 的超级热词最多 50 个，与预编译热词合并超过 2000 个时随机保留 2000 个。热词支持的地域见[支持的模型与地域](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#supported-models)，新加坡地域的子业务空间暂不支持热词功能。 |
| `multiThresholdModeEnabled` | `?bool` | `null` | 适用于 qwen-audio-3.1-asr-flash-streaming 和 qwen-audio-3.0-asr-flash-streaming。是否启用多阈值 VAD 断句。连续说话导致单句过长时可设为 `true`。 |
| `keepDialect` | `?bool` | `null` | 是否保留方言表达，仅适用于 qwen-audio-4-asr-streaming 和 qwen-audio-3.1-asr-flash-streaming。设为 `true` 时保留方言，默认转写为普通话。使用 qwen-audio-4-asr-streaming 时，该参数仅在最终结果中生效。 |
| `specialWordFilter` | `?string` | `null` | 仅适用于 qwen-audio-3.1-asr-flash-streaming 和 qwen-audio-3.0-asr-flash-streaming。敏感词过滤规则的 JSON 字符串，用于替换或移除指定词语。 |
| `maxSentenceSilence` | `?int` | `null` | 触发断句的静音时长阈值，单位为毫秒，取值范围 200～6000（服务端默认 800）。 |
| `speechNoiseThreshold` | `?float` | `null` | 语音与噪声判定阈值，取值范围 -1.0～1.0。值越高越容易将弱语音判为噪声。 |
| `heartbeat` | `?bool` | `null` | 持续发送静音音频时是否保持连接不断开。开启后服务端可能返回心跳帧，可在句子回调中通过 `!empty($rawPayload['output']['sentence']['heartbeat'])` 跳过。 |
| `extraParametersJson` | `?string` | `null` | 附加协议参数的 JSON 对象字符串，合并至 `run-task` 的 `parameters`（同名字段覆盖已有值）。例如使用 qwen-audio-3.1-asr-flash-streaming 的近讲场景可传 `'{"vad_model":"near_meeting_16k"}'`。 |
| `connectTimeout` | `float` | `10.0` | 建立 WebSocket 连接的超时时间，单位为秒。 |
| `startTimeout` | `float` | `10.0` | 等待 `task-started` 事件的超时时间，单位为秒。 |
| `stopTimeout` | `float` | `30.0` | 等待 `task-finished` 事件的超时时间，单位为秒。快于实时速率发送长音频时建议按音频时长调大。 |
| `intermediateResultEnabled` | `?bool` | `null` | 仅适用于 qwen-audio-4-asr-streaming。是否返回中间结果，默认值为 `true`。 |
| `disfluencyRemovalEnabled` | `?bool` | `null` | 仅适用于 qwen-audio-4-asr-streaming。是否开启文本润色，默认值为 `false`。开启后，可按等级或提示词润色。两者都不传时使用默认润色。 |

qwen-audio-4-asr-streaming：通过 `extraParametersJson` 传入以下参数。

-   `smooth_level`：润色等级，取值为整数 1～4。仅在开启文本润色时生效，不能与非空白的 `smooth_prompt` 同时使用。
-   `smooth_prompt`：润色提示词，描述期望的改写方式。仅在开启文本润色时生效。
-   `speaker_diarization_enabled`：是否开启实时说话人分离（邀测中），默认值为 `false`。不能与文本润色同时开启。
-   `pre_end_enabled`：是否开启预判停，默认值为 `false`。设为 `true` 后，模型会在正式断句前预判当前句是否结束。

<a id="关键接口"></a>

## 关键接口

以下方法属于 `FunAsrSpeechTranscriber`。每次识别任务创建一个客户端实例；调用失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `start()` | `void` | 建立连接并发送 `run-task`，阻塞等待服务端确认任务启动。 |
| `sendAudio(string $pcm)` | `void` | 发送一帧二进制音频数据（如 16 kHz、单声道、16 位音频每 100 毫秒为 3200 字节）。该方法仅发送数据，识别回调在 `stop()` 等待期间触发。 |
| `sendContext(array $context)` | `void` | 仅适用于 qwen-audio-4-asr-streaming 和 qwen-audio-3.1-asr-flash-streaming。任务启动后通过 `continue-task` 更新[对话上下文](../model-user-guide/model-experience/speech-and-audio/speech-recognition/improve-asr-accuracy.md#ctx_enhance_h2)，每项包含 `role` 和对象数组 `content`（`'user'` 使用 `[['type' => 'input_text', 'text' => '...']]`，`'assistant'` 使用 `[['type' => 'text', 'text' => '...']]`）。qwen-audio-3.1-asr-flash-streaming：每轮按 `user`、`assistant` 顺序传入，两类消息各最多保留最近 5 条，每轮文本合计不超过 400 字符。 |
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
| `onCompleted(?float $usageDurationSeconds, ?array $payload)` | 收到 `task-finished` 任务正常结束。`$usageDurationSeconds` 为服务端返回的累计音频处理时长（秒）；qwen-audio-3.1-asr-flash-streaming 按输入和输出 Token 计费，Token 用量从 `$payload['usage']` 读取，qwen-audio-3.0-asr-flash-streaming 按音频时长计费。<br>qwen-audio-4-asr-streaming：仅按音频时长（`$usageDurationSeconds`）计费。`input_tokens` 仅统计上下文 Token，`output_tokens` 固定为 `0`。 |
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
