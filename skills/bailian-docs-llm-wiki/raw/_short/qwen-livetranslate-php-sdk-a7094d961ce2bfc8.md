---
source_url: https://help.aliyun.com/zh/model-studio/qwen-livetranslate-php-sdk
---

# Qwen-LiveTranslate-Realtime PHP SDK

通过 PHP SDK 调用 Qwen-LiveTranslate-Realtime 流式输入语音，实时获取目标语种的译文与合成译音。

<a id="前提条件"></a>

## 前提条件

-   [安装 PHP 语音 SDK](../model-api-reference/more-about-models/php-sdk.md) 并配置 API Key。
    
-   准备 16 kHz、16 位小端、单声道裸 PCM 音频文件 `input.pcm`。例如下载[示例音频](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav)保存为 `sample.wav` 后，使用 FFmpeg 转换：
    
    <a id="code-block"></a>
    
    ```bash
    ffmpeg -i sample.wav -ar 16000 -ac 1 -f s16le input.pcm
    ```
    

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。SDK 会将 `model` 参数自动拼接到连接 URL 的查询字符串，设置 `url` 时无需附带 `?model=...`。各模型支持地域请参见[实时语音/音视频翻译](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#8f2355abeb4ei)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

WebSocket`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

WebSocket`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime`

<a id="快速开始"></a>

## 快速开始

以下示例以华北2（北京）地域为例，使用 qwen3.8-livetranslate-flash-realtime（自动识别源语种，示例指定输出音色 `Serena`），将 `input.pcm` 实时翻译为英文：等待 `session.updated` 确认后，按 20 毫秒一帧（640 字节）发送音频，随后调用 `finish()` 等待服务端输出最后一段译文与译音，终端打印完整英文译文并将译音保存为 `translated.pcm`。

<a id="code-block-2"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Qwen\QwenLiveTranslateOptions;
use DashScope\Qwen\QwenLiveTranslator;

$options = new QwenLiveTranslateOptions();
$options->url = 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime';
$options->model = 'qwen3.8-livetranslate-flash-realtime';
$options->voice = 'Serena';
$options->targetLanguage = 'en';

$translator = new QwenLiveTranslator($options);
$output = fopen(__DIR__ . '/translated.pcm', 'wb');
if ($output === false) {
    throw new RuntimeException('无法创建 translated.pcm');
}

$ready = false;
$translator->onRawEvent = function (?string $type) use (&$ready) {
    if ($type === 'session.updated') {
        $ready = true;
    }
};
$translator->onTranslationCompleted = function (string $text) {
    echo $text, PHP_EOL;
};
$translator->onTranslatedAudioChunk = function (string $pcmBytes) use ($output) {
    fwrite($output, $pcmBytes);
};
$translator->onError = function ($error) {
    fwrite(STDERR, ($error->serverErrorMessage ?? '翻译会话错误') . PHP_EOL);
};

$input = fopen(__DIR__ . '/input.pcm', 'rb');
if ($input === false) {
    fclose($output);
    throw new RuntimeException('无法打开 input.pcm');
}

try {
    $translator->connect();
    $translator->pumpUntil(function () use (&$ready) {
        return $ready;
    }, 10.0);
    if (!$ready) {
        throw new RuntimeException('等待 session.updated 超时');
    }

    while (!feof($input)) {
        $frame = fread($input, 640);
        if ($frame === false || $frame === '') {
            break;
        }
        $deadline = microtime(true) + 0.02;
        $translator->appendAudio($frame);
        while (($remaining = $deadline - microtime(true)) > 0) {
            $translator->pump($remaining);
        }
    }

    $translator->finish();
} finally {
    fclose($input);
    fclose($output);
}
```

`QwenLiveTranslator` 在 `connect()` 内自动下发一次 `session.update`：调用 qwen3.5-livetranslate-flash-realtime 及其快照版且仅需文本译文时，可在建连前将 `$options->modalities` 设为 `['text']`；通过 `QwenLiveTranslator` 调用 qwen3.8-livetranslate-flash-realtime 时采用默认的文本和音频输出模态，且同一会话不接受二次 `session.update`，无法切换为仅文本输出（译音仅适用于支持音频输出的目标语种）。此外，`QwenLiveTranslator` 未在会话配置中构造 `session.input_modalities`，调用 qwen3.8-livetranslate-flash-realtime 时暂不支持启用图像输入；如需使用 3.8 视觉增强翻译，请直接通过 [WebSocket 接入](livetranslate-realtime-websocket-access-c83c6ed44456849c.md)并在首次 `session.update` 中将 `session.input_modalities` 设为 `["audio", "video"]`。

<a id="请求参数"></a>

## 请求参数

创建 `DashScope\Qwen\QwenLiveTranslator` 时传入 `QwenLiveTranslateOptions`。3.8 与 3.5 型号的语种、音色和会话字段差异见 [WebSocket 接入](livetranslate-realtime-websocket-access-c83c6ed44456849c.md)与[客户端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'wss://dashscope.aliyuncs.com/api-ws/v1/realtime'` | 模型所在地域的 [WebSocket 接入地址](#endpoints)（不含 `model` 查询参数，SDK 自动拼接）。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `model` | `string` | qwen3.5-livetranslate-flash-realtime | 模型 ID，可选 qwen3.8-livetranslate-flash-realtime、qwen3.5-livetranslate-flash-realtime 或 qwen3.5-livetranslate-flash-realtime-2026-05-19。 |
| `modalities` | `array` | `['text', 'audio']` | 输出模态（写入 `session.modalities`）。调用 3.5 系列模型且仅需译文文本时设为 `['text']`；qwen3.8-livetranslate-flash-realtime 使用 `session.output_modalities`，本属性对其不生效，采用默认的文本和音频输出模态（译音仅在 `targetLanguage` 支持音频输出时返回）。 |
| `voice` | `?string` | `null` | 输出译音使用的[音色](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#0a5bde7593gdk)。`null` 时 SDK 不下发 `voice` 字段（采用服务端默认音色）；调用 qwen3.8-livetranslate-flash-realtime 且未启用实时声音复刻时，建议显式指定受支持的系统音色（如 `'Serena'`）；启用实时声音复刻时需按 `voiceCloneFrequency` 组合规则设置。 |
| `enableVoiceClone` | `?bool` | `null` | 是否启用实时声音复刻播报译音，详见[声音复刻](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#8q75hr4eu55j0)。 |
| `voiceCloneFrequency` | `string` | `'once'` | 实时声音复刻频率：`enableVoiceClone` 为 `true` 时，SDK 将本属性写入 `session.voice_clone_options.frequency`。设为 `'once'`（会话开头提取一次）或 `'always'`（每次生成译音前重新提取音色）时，须将 `voice` 设为 `'default'`；设为 `'never'` 时，须将 `voice` 设为预先创建的复刻音色 ID。各型号支持范围见[客户端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。 |
| `sampleRate` | `int` | `16000` | 输入音频采样率（写入 `session.sample_rate`，适用于 3.5 系列模型，支持 `8000` 或 `16000` Hz）；通过 `QwenLiveTranslator` 调用 qwen3.8-livetranslate-flash-realtime 时采用默认的 16 kHz 输入。 |
| `inputAudioFormat` | `string` | `'pcm'` | 输入音频格式（写入 `session.input_audio_format`，适用于 3.5 系列模型，支持 `'pcm'` 或 `'opus'`）；通过 `QwenLiveTranslator` 调用 qwen3.8-livetranslate-flash-realtime 时采用默认的裸 PCM 输入（如需配置 3.8 的 Opus 输入请直接接入 WebSocket 并将 `session.audio.input.format.type` 设为 `'opus'`）。 |
| `outputAudioFormat` | `?string` | `null` | 输出译音格式（写入 `session.output_audio_format`，适用于 3.5 系列模型，支持 `'pcm'`）；`null` 时采用服务端默认（24 kHz、单声道、16 位小端裸 PCM）。 |
| `transcriptionModel` | `?string` | qwen3-asr-flash-realtime | 3.5 系列模型的源语音识别模型（写入 `session.input_audio_transcription.model`）；与 `sourceLanguage` 同时设为 `null` 时省略该配置块。qwen3.8-livetranslate-flash-realtime 始终开启内置原文识别并自动检测源语种。 |
| `sourceLanguage` | `?string` | `null` | 3.5 系列模型的源语言代码（如 `'zh'`）；`null` 时自动检测源语种（调用 qwen3.8-livetranslate-flash-realtime 时保持 `null`）。支持的语种代码见[支持的语种](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#4ffd192226f0s)。 |
| `targetLanguage` | `string` | `'en'` | 目标翻译语言代码（如 `'en'`、`'ja'`）。仅部分目标语种支持音频输出，支持范围见[支持的语种](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#4ffd192226f0s)。 |
| `skipSameLanguageText` | `?bool` | `null` | 源语种与目标语种相同时是否跳过译文输出，仅适用于支持该能力的 3.5 系列模型且 `targetLanguage` 为 `'zh'` 或 `'en'` 时生效（不支持 qwen3.8-livetranslate-flash-realtime）。 |
| `skipSameLanguageAudio` | `?bool` | `null` | 源语种与目标语种相同时是否跳过译音输出，仅适用于支持该能力的 3.5 系列模型且 `targetLanguage` 为 `'zh'` 或 `'en'` 时生效（不支持 qwen3.8-livetranslate-flash-realtime）。 |
| `corpusPhrases` | `?array` | `null` | 翻译热词关联数组（源词映射到目标词，如 `['玄枢' => 'Xuanshu']`），对应 `translation.corpus.phrases`。 |
| `vadThreshold` | `?float` | `0.5` | 3.5 系列模型的服务端 VAD 检测阈值（写入 `session.turn_detection.threshold`），取值范围 -1.0～1.0；设为 `null` 时省略该字段（服务端默认 `0.2`）。 |
| `vadSilenceMs` | `int` | `1000` | 3.5 系列模型的服务端 VAD 句尾静音时长（写入 `session.turn_detection.silence_duration_ms`），单位为毫秒。 |
| `enableDebugInfo` | `?bool` | `null` | 非 `null` 时向会话配置写入 `session.enable_debug_info`；公开客户端事件协议未定义该字段，保持默认 `null` 即可。 |
| `finishMode` | `?string` | `null` | 会话收尾策略。`null` 时默认发送 `session.finish` 并等待 `session.finished`（`'finish_and_wait'`）。 |
| `connectTimeout` | `float` | `10.0` | 建立 WebSocket 连接的超时时间，单位为秒。 |
| `startTimeout` | `float` | `10.0` | 等待 `session.created` 事件的超时时间，单位为秒。 |
| `stopTimeout` | `float` | `10.0` | `'finish_and_wait'` 模式下 `finish()` 等待 `session.finished` 的超时时间，单位为秒。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `QwenLiveTranslator`。连接建立后须在发送间隙调用 `pump()` 或 `pumpUntil()` 读取并分发服务端事件。参数校验、建连或底层通信失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）；会话建立后服务端返回的 `error` 事件通过 `onError` 回调分发（`pump()` 本身不因该事件抛出异常），调用 `pumpUntil()` 返回后请同时检查等待条件是否满足。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `connect()` | `void` | 建立连接、等待 `session.created` 并自动发送 `session.update`。 |
| `appendAudio(string $pcm)` | `void` | 发送一帧二进制音频数据（SDK 自动 Base64 编码并通过 `input_audio_buffer.append` 发送）。 |
| `appendImage(string $imageBase64)` | `void` | 发送音频帧后通过 `input_image_buffer.append` 发送一帧 Base64 编码的图像数据，用于 3.5 系列模型的视觉增强翻译（图像规格与发送频次见[客户端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)）。当前 SDK 未为 qwen3.8-livetranslate-flash-realtime 配置 `session.input_modalities`，3.8 视觉增强请直接接入 WebSocket 并在首次 `session.update` 中设为 `["audio", "video"]`。 |
| `sendRawEvent(string $frameJson)` | `void` | 原样发送一条完整的客户端事件 JSON 字符串，用于下发 SDK 未单独封装的协议字段。 |
| `pump(float $timeout = 0.05)` | `void` | 读取并分发至多一帧服务端事件，最多阻塞 `$timeout` 秒。 |
| `pumpUntil(callable $pred, float $timeout)` | `void` | 循环调用 `pump()` 直至 `$pred()` 返回 `true` 或超过 `$timeout` 秒。 |
| `finish()` | `void` | 按 `finishMode` 结束会话：默认 `'finish_and_wait'` 模式下发送 `session.finish`，继续接收剩余译文与译音回调，并在收到 `session.finished` 后关闭连接（无需在音频末尾额外补发静音）。 |
| `abort()` | `void` | 立即断开连接并放弃在途译文和译音。 |
| `sessionId()` | `?string` | 获取当前会话 ID（`connect()` 成功后可用）。 |

<a id="回调"></a>

## 回调

在调用 `connect()` 前为客户端属性赋值回调函数，服务端事件的详细字段见[服务端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)。

| 回调属性 | 触发时机 |
| --- | --- |
| `onSessionReady(?string $sessionId)` | 收到 `session.created` 并下发 `session.update` 后触发。 |
| `onSourceTranscriptUpdated(string $text, ?string $itemId)` | 收到源语音识别的中间转写事件：3.5 系列模型优先返回已确定前缀 `text`（为空时返回未确定片段 `stash`）；qwen3.8-livetranslate-flash-realtime 的增量字段为 `delta`，当前 SDK 在该回调中传入空字符串，请通过 `onSourceTranscriptCompleted` 获取每句完整原文（如需 3.8 原文流式增量请直接接入 WebSocket）。 |
| `onSourceTranscriptCompleted(string $text, ?string $itemId)` | 收到一句源语音的最终转写文本。 |
| `onTranslationTextDelta(string $delta, ?string $itemId)` | 收到目标语种译文的 `.delta` 增量事件（适用于 qwen3.8-livetranslate-flash-realtime）。3.5 系列模型的流式译文通过 `response.audio_transcript.text` 或 `response.text.text` 事件返回，可在 `onRawEvent` 中读取 `$root['text']` 和 `$root['stash']`；获取各型号通用的完整定稿译文请订阅 `onTranslationCompleted`。 |
| `onTranslationCompleted(string $text, ?string $itemId)` | 收到一句完整的目标语种定稿译文。 |
| `onTranslatedAudioChunk(string $pcmBytes)` | 收到解码后的目标语种译音分片（仅在 `targetLanguage` 支持音频输出且启用音频输出模态时触发，默认 24 kHz、单声道、16 位小端裸 PCM）。 |
| `onAudioCompleted()` | 当前句的译音分片下发完毕。 |
| `onRawEvent(?string $type, array $root)` | 收到其他服务端事件（如 `session.updated`、3.5 系列模型的 `.text` 流式译文事件或携带累计 Token 用量的 `response.done`），参数为事件类型和原始 JSON 数组。 |
| `onError($error)` | 服务端返回 `error` 事件或连接异常，参数为 [ErrorEventArgs](#error)。 |

<a id="结果对象"></a>

## 结果对象

<a id="会话用量"></a>

### 会话用量

翻译会话的累计 Token 用量随每轮 `response.done` 事件返回，可在 `onRawEvent` 中当 `$type === 'response.done'` 时从 `$root['response']['usage']` 读取。

<a id="erroreventargs"></a>

<a id="error"></a>

### ErrorEventArgs

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `code` | `int` | [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)。 |
| `serverErrorCode` | `?string` | 服务端错误码。 |
| `serverErrorMessage` | `?string` | 服务端错误信息。 |
| `taskId` | `?string` | 发生错误的会话 ID。 |
| `innerException` | `?Throwable` | 触发错误的原始异常。 |
