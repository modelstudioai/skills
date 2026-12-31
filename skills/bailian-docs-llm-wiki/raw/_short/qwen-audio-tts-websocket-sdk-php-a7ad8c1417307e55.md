---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-php
---

# Qwen-Audio-TTS PHP SDK

通过 PHP SDK 调用 Qwen-Audio-TTS 分段合成语音，支持一次性获取完整音频、按分片流式写入及获取字级时间戳。

<a id="前提条件"></a>

## 前提条件

[安装 PHP 语音 SDK](../model-api-reference/more-about-models/php-sdk.md) 并配置 API Key。

<a id="接口地址"></a>

<a id="endpoints"></a>

## 接口地址

> **说明**
>
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。各模型支持地域请参见[实时语音合成](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#4a43cc1bb7kxg)。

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

以下示例以华北2（北京）地域为例，调用 `CosyVoiceSpeechSynthesizer` 的 `synthesize()` 方法，将分段文本合成为 24 kHz 的 WAV 音频并保存为 `output.wav`。切换 `model` 时，须按[音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)选择同代际支持的音色。

<a id="code-block"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Speech\CosyVoiceSynthesizerOptions;
use DashScope\Speech\CosyVoiceSpeechSynthesizer;

$options = new CosyVoiceSynthesizerOptions();
$options->url = 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference';
$options->model = 'qwen-audio-4-tts';
$options->voice = 'longanfengyue_v4';
$options->format = 'wav';
$options->sampleRate = 24000;

$client = new CosyVoiceSpeechSynthesizer($options);
$segments = ['你好，', '欢迎使用百炼。'];
$audio = $client->synthesize($segments);
file_put_contents(__DIR__ . '/output.wav', $audio);
```

<a id="按分片写入音频"></a>

### 按分片写入音频

将快速开始中的 `$audio = $client->synthesize($segments);` 和 `file_put_contents(...)` 两行替换为 `streamAudio()`，可在接收每个音频分片时直接写入文件，避免在 PHP 内存中拼接整段音频：

<a id="code-block-2"></a>

```php
$file = fopen(__DIR__ . '/output.wav', 'wb');
if ($file === false) {
    throw new RuntimeException('无法创建输出音频文件');
}
try {
    $client->streamAudio($segments, function ($chunk) use ($file) {
        fwrite($file, $chunk);
    });
} finally {
    fclose($file);
}
```

<a id="获取字级时间戳"></a>

### 获取字级时间戳

选择支持时间戳的[音色](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)，在创建客户端前将 `wordTimestampEnabled` 设为 `true`，并在 `onSentence` 回调中读取 `phase === 'end'` 时的 `words`：

<a id="code-block-3"></a>

```php
$options->wordTimestampEnabled = true;
$client = new CosyVoiceSpeechSynthesizer($options);
$client->onSentence = function ($event) {
    if ($event->phase === 'end') {
        echo json_encode($event->words, JSON_UNESCAPED_UNICODE), PHP_EOL;
    }
};
```

<a id="请求参数"></a>

## 请求参数

创建 `DashScope\Speech\CosyVoiceSpeechSynthesizer` 时传入 `CosyVoiceSynthesizerOptions`。可选属性为 `null` 时不下发给服务端。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'wss://dashscope.aliyuncs.com/api-ws/v1/inference'` | 模型所在地域的 [WebSocket 接入地址](#endpoints)。使用业务空间专属域名时传入完整地址。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `model` | `string` | qwen-audio-3.1-tts-flash | 模型 ID。可选型号见[实时语音合成](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md)。 |
| `voice` | `string` | `'longanfengyue_v3.1'` | 音色名称。切换模型时须按[音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)选择与所选模型及地域匹配的音色。 |
| `format` | `string` | `'pcm'` | 输出音频格式，支持 `pcm`、`wav`、`mp3`、`opus`。保存为 `.wav` 文件时须显式设为 `'wav'`。 |
| `sampleRate` | `int` | `22050` | 采样率，单位为 Hz，支持 `8000`、`16000`、`22050`、`24000`、`44100`、`48000`。 |
| `bitRate` | `?int` | `null` | MP3 或 Opus 输出码率，单位为 kbps，取值范围 6～510（服务端默认 32）。 |
| `volume` | `?int` | `null` | 音量，取值范围 0～100（服务端默认 50）。 |
| `rate` | `?float` | `null` | 语速倍率，取值范围 0.5～2.0（服务端默认 1.0）。 |
| `pitch` | `?float` | `null` | 音调倍率，取值范围 0.5～2.0（服务端默认 1.0）。 |
| `instruction` | `?string` | `null` | 控制情感、语调或角色的自然语言指令，适用范围见[指令控制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#12884a10929p9)。 |
| `languageHints` | `?array` | `null` | 指定合成语种或方言，例如 `['zh']`。仅数组中的第一个值生效。qwen-audio-4-tts 请参见[语言、方言和口音代码](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts4-languages)，qwen-audio-3.1-tts-flash 请参见[多语种与方言音色的设置方法](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts31-language-hints)。 |
| `enableSsml` | `?bool` | `null` | 是否开启 SSML 解析。开启后单次任务仅可发送一次完整 SSML 文本（向 `synthesize()` 或 `streamAudio()` 传入单元素数组），详见 [SSML 使用限制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#supported-scope)。 |
| `enableMarkdownFilter` | `?bool` | `null` | 是否先过滤输入文本中的 Markdown 标记再进行朗读合成。 |
| `wordTimestampEnabled` | `?bool` | `null` | 是否在 `onSentence` 回调中返回字级时间戳（须搭配支持字级时间戳的[音色](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)使用）。 |
| `hotFixJson` | `?string` | `null` | 自定义读音或文本替换规则的 JSON 对象字符串，字段结构见[客户端事件](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#h3runtask)中的 `hot_fix`。 |
| `seed` | `?int` | `null` | 随机数种子，取值范围 0～65535（服务端默认 0）。 |
| `enableAigcTag` | `?bool` | `null` | 是否在 WAV、MP3 或 Opus 音频中写入 AIGC 隐性标识。 |
| `aigcPropagator` | `?string` | `null` | AIGC 传播者标识，仅当 `enableAigcTag` 为 `true` 时下发。 |
| `aigcPropagateId` | `?string` | `null` | AIGC 传播编号，仅当 `enableAigcTag` 为 `true` 时下发。 |
| `extraParametersJson` | `?string` | `null` | 附加协议参数的 JSON 对象字符串，合并至 `run-task` 的 `parameters`（同名字段覆盖已有值）。使用 qwen-audio-4-tts 时，通过 `extraParametersJson` 传入 `speaker_timbre`、`speaker_prosody`、`speech_mode`、`duration`。取值和适用条件见[合成参数](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#qwen-tts4-controls)。 |
| `connectTimeout` | `float` | `10.0` | 建立 WebSocket 连接的超时时间，单位为秒。 |
| `startTimeout` | `float` | `10.0` | 等待 `task-started` 事件的超时时间，单位为秒。 |
| `stopTimeout` | `float` | `10.0` | 等待 `task-finished` 事件的超时时间，单位为秒。合成较长文本时建议调大。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `CosyVoiceSpeechSynthesizer`。每次合成任务创建一个客户端实例；调用失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `synthesize(array $segments, float $sendInterval = 0.2)` | `string` | 自动启动任务、按顺序发送 `$segments` 中的各段文本并收尾，返回拼接后的完整音频字节。`$sendInterval` 为分段发送间隔（秒），设为 `0` 时连续发送。 |
| `streamAudio(array $segments, callable $onChunk, float $sendInterval = 0.2)` | `void` | 自动启动任务、发送各段文本并收尾，每收到一个音频分片调用一次 `$onChunk(string $bytes)`。若同时注册了 `onAudio`，两处均会收到该分片，请只在一处落盘以免重复写入。 |
| `start()` | `void` | 建立连接并发送 `run-task`，阻塞等待服务端确认任务启动。 |
| `sendText(string $text)` | `void` | 发送一段待合成文本（单次最多 20000 字符，单任务累计最多 200000 字符）。该方法仅发送文本，音频分片在 `stop()` 等待期间返回。 |
| `stop()` | `void` | 发送 `finish-task` 结束文本输入，持续接收音频分片和句子事件，直至收到 `task-finished` 并更新 `$client->usage`。 |
| `cancelKeepConnection()` | `void` | 发送带取消指令的 `finish-task` 并等待任务结束。每个客户端实例仅用于单次合成任务，发起下一轮合成仍需新建实例。 |
| `cancel()` | `void` | 立即关闭连接并放弃未接收的音频数据。 |
| `taskId()` | `string` | 获取当前任务 ID，可用于服务端排障。 |
| `usageText()` | `?string` | 任务完成后返回可读的用量摘要字符串；任务未完成时返回 `null`。 |
| `dispose()` | `void` | 释放底层连接资源。 |

<a id="回调"></a>

## 回调

在启动任务前为客户端属性赋值回调函数。SDK 采用同步阻塞模型，音频与句子回调在 `stop()`（或 `synthesize()` / `streamAudio()` 收尾阶段）读取服务端事件期间依次执行。

| 回调属性 | 触发时机 |
| --- | --- |
| `onStarted()` | 服务端返回 `task-started` 确认任务已启动。 |
| `onAudio(string $bytes)` | 收到一个二进制音频分片（一段文本可能对应多个音频分片）。 |
| `onSentence($event)` | 收到句子合成进度事件，参数为 [SynthesisSentenceEventArgs](#sentence)。 |
| `onCompleted()` | 收到 `task-finished` 任务正常结束，此时可读取 `$client->usage`。 |
| `onFailed($error)` | 任务失败或连接异常中断，参数为 [ErrorEventArgs](#error)。 |

<a id="结果对象"></a>

## 结果对象

<a id="synthesissentenceeventargs"></a>

<a id="sentence"></a>

### SynthesisSentenceEventArgs

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `phase` | `string` | 句子阶段：`begin`（开始）、`synthesis`（合成中）或 `end`（结束）。 |
| `sentenceIndex` | `int` | 句子索引，从 0 开始。 |
| `originalText` | `?string` | 输入的原始句子文本。 |
| `normalizedText` | `?string` | 服务端规范化处理后的朗读文本。 |
| `words` | `mixed` | 开启 `wordTimestampEnabled` 后服务端返回的字级时间戳数组，元素结构见[服务端事件](qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md#h4r9t7v9x3)。 |
| `billedCharacters` | `?int` | 句末（`phase === 'end'`）时从事件 `usage.characters` 读取的累计字符数（事件未携带该字段时 SDK 返回 `0`），其他阶段为 `null`。qwen-audio-4-tts、qwen-audio-3.1-tts-plus、qwen-audio-3.0-tts-flash 和 qwen-audio-3.0-tts-plus 按输入字符数计费；qwen-audio-3.1-tts-flash 按输入和输出 Token 计费，计费用量请读取任务完成后的 `$client->usage`。 |

<a id="任务用量"></a>

### 任务用量

任务正常结束后，可通过 `$client->usage` 读取服务端 `task-finished` 返回的最终累计用量数组，或调用 `$client->usageText()` 获取格式化摘要：qwen-audio-3.1-tts-flash 按输入和输出 Token 计费（读取 `input_tokens` 和 `output_tokens`）；qwen-audio-4-tts、qwen-audio-3.1-tts-plus、qwen-audio-3.0-tts-flash 和 qwen-audio-3.0-tts-plus 按输入字符数计费（读取 `characters`，其中 qwen-audio-3.1-tts-plus 同时返回 Token 统计）。详细规则见 [Qwen-Audio-TTS 计费说明](../model-user-guide/test-1/model-pricing.md#qattcn002h3)。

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
