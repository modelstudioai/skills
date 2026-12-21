---
source_url: https://help.aliyun.com/zh/model-studio/sambert-php-sdk
---

# Sambert PHP SDK

通过 PHP SDK 调用 Sambert 单次提交文本合成语音，支持直接获取完整音频、按分片流式写入及获取字词与音素时间戳。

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

<a id="快速开始"></a>

## 快速开始

Sambert 通过 `model` 参数直接选择发音人，无独立 `voice` 参数，且在启动任务时一次性提交整段待合成文本（不支持分段流式送入文本）。以下示例以华北2（北京）地域为例，使用 sambert-zhichu-v1 合成语音并保存为 `output.wav`。

<a id="code-block"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Speech\SambertSynthesizerOptions;
use DashScope\Speech\SambertSpeechSynthesizer;

$options = new SambertSynthesizerOptions();
$options->url = 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference';
$options->model = 'sambert-zhichu-v1';
$options->format = 'wav';
$options->sampleRate = 16000;

$client = new SambertSpeechSynthesizer($options);
$audio = $client->synthesize('你好，欢迎使用百炼。');
file_put_contents(__DIR__ . '/output.wav', $audio);
```

<a id="按分片写入音频"></a>

### 按分片写入音频

将快速开始中的 `$audio = $client->synthesize(...);` 和 `file_put_contents(...)` 两行替换为 `stream()`，可在接收每个音频分片时直接写入文件，避免在 PHP 内存中拼接整段音频：

<a id="code-block-2"></a>

```php
$file = fopen(__DIR__ . '/output.wav', 'wb');
if ($file === false) {
    throw new RuntimeException('无法创建输出音频文件');
}
try {
    $client->stream('你好，欢迎使用百炼。', function ($chunk) use ($file) {
        fwrite($file, $chunk);
    });
} finally {
    fclose($file);
}
```

<a id="获取字词与音素时间戳"></a>

### 获取字词与音素时间戳

在创建客户端前将 `wordTimestampEnabled` 设为 `true`（如需音素时间戳，同时将 `phonemeTimestampEnabled` 设为 `true`），并通过 `onTimestamps` 回调接收时间戳：

<a id="code-block-3"></a>

```php
$options->wordTimestampEnabled = true;
$options->phonemeTimestampEnabled = true;
$client = new SambertSpeechSynthesizer($options);
$client->onTimestamps = function ($event) {
    echo json_encode($event->words, JSON_UNESCAPED_UNICODE), PHP_EOL;
};
```

<a id="请求参数"></a>

## 请求参数

创建 `DashScope\Speech\SambertSpeechSynthesizer` 时传入 `SambertSynthesizerOptions`。`wordTimestampEnabled` 和 `phonemeTimestampEnabled` 为 `null` 时，SDK 会按 `false` 下发；其余可选属性为 `null` 时不下发。发音人模型列表与协议约束见 [Sambert 音色列表](sambert-2b5b127e643ef6a2.md#h-613c628275)和[客户端事件](sambert-client-events-5cb2642604d71e01.md)。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'wss://dashscope.aliyuncs.com/api-ws/v1/inference'` | 模型所在地域的 [WebSocket 接入地址](#endpoints)。使用业务空间专属域名时传入完整地址。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `model` | `string` | sambert-zhichu-v1 | 发音人模型 ID（如 sambert-zhichu-v1、sambert-zhijia-v1），用于同时指定模型与[音色](sambert-2b5b127e643ef6a2.md#h-613c628275)。 |
| `format` | `string` | `'wav'` | 输出音频格式，支持 `pcm`、`wav`、`mp3`。 |
| `sampleRate` | `int` | `16000` | 输出采样率，单位为 Hz，SDK 默认下发 `16000`。支持 `8000`、`16000`、`22050`、`24000`；48 kHz 原生采样率发音人（如 sambert-zhichu-v1、sambert-zhinan-v1、sambert-zhijia-v1，见[音色列表](sambert-2b5b127e643ef6a2.md#h-613c628275)）还可设为 `48000`。 |
| `volume` | `?int` | `null` | 音量，取值范围 0～100（服务端默认 50）。 |
| `rate` | `?float` | `null` | 语速倍率，取值范围 0.5～2.0（服务端默认 1.0）。 |
| `pitch` | `?float` | `null` | 音调倍率，取值范围 0.5～2.0（服务端默认 1.0）。 |
| `wordTimestampEnabled` | `?bool` | `null` | 是否在 `onTimestamps` 回调中返回字词级时间戳。`null` 时按 `false` 下发。 |
| `phonemeTimestampEnabled` | `?bool` | `null` | 是否返回音素级时间戳，须与 `wordTimestampEnabled = true` 同时开启。`null` 时按 `false` 下发。 |
| `extraParametersJson` | `?string` | `null` | 附加协议参数的 JSON 对象字符串，合并至 `run-task` 的 `parameters`（同名字段覆盖已有值）。 |
| `connectTimeout` | `float` | `10.0` | 建立 WebSocket 连接的超时时间，单位为秒。 |
| `startTimeout` | `float` | `10.0` | 等待 `task-started` 事件的超时时间，单位为秒。 |
| `stopTimeout` | `float` | `120.0` | 等待服务端下发完音频并返回 `task-finished` 的超时时间，单位为秒。合成超长文本时可按需调大。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `SambertSpeechSynthesizer`。每次合成任务创建一个客户端实例；调用失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `synthesize(string $text)` | `string` | 建立连接、在 `run-task` 中一次性提交 `$text` 并等待服务端返回全部音频，返回拼接后的完整音频字节。 |
| `stream(string $text, callable $onChunk)` | `void` | 一次性提交 `$text` 并等待服务端完成，每收到一个音频分片调用一次 `$onChunk(string $bytes)`。若同时注册了 `onAudio`，两处均会收到该分片，请只在一处落盘以免重复写入。 |
| `start(string $text)` | `void` | 建立连接并发送携带完整文本 `$text` 的 `run-task`，阻塞等待 `task-started`；随后需调用 `waitFinished()` 接收音频与事件。 |
| `waitFinished()` | `void` | 配合 `start()` 使用，持续接收音频分片与时间戳事件直至收到 `task-finished`，并更新 `$client->usage`。通过 `synthesize()` 或 `stream()` 调用时无需手动调用。 |
| `cancel()` | `void` | 立即关闭连接并放弃未接收的音频数据。 |
| `taskId()` | `?string` | 获取当前任务 ID（建连前为 `null`），可用于服务端排障。 |
| `usageText()` | `?string` | 任务完成后返回可读的计费字符数摘要；任务未完成时返回 `null`。 |
| `dispose()` | `void` | 释放底层连接资源。 |

<a id="回调"></a>

## 回调

在启动任务前为客户端属性赋值回调函数。SDK 采用同步阻塞模型，音频与时间戳回调在 `waitFinished()`（或 `synthesize()` / `stream()`）等待期间依次执行。

| 回调属性 | 触发时机 |
| --- | --- |
| `onStarted()` | 服务端返回 `task-started` 确认任务已启动。 |
| `onAudio(string $bytes)` | 收到一个二进制音频分片。 |
| `onTimestamps($event)` | 收到 `result-generated` 事件，参数为 [SambertSentenceEventArgs](#sentence)。 |
| `onCompleted()` | 收到 `task-finished` 任务正常结束，此时可读取 `$client->usage`。 |
| `onFailed($error)` | 任务失败或连接异常中断，参数为 [ErrorEventArgs](#error)。 |

<a id="结果对象"></a>

## 结果对象

<a id="sambertsentenceeventargs"></a>

<a id="sentence"></a>

### SambertSentenceEventArgs

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `beginTimeMs` | `?int` | 当前句起始时间，单位为毫秒。 |
| `endTimeMs` | `?int` | 当前句结束时间，单位为毫秒。 |
| `words` | `mixed` | 开启 `wordTimestampEnabled` 后服务端返回的字词时间戳数组（同时开启 `phonemeTimestampEnabled` 时，元素内包含 `phonemes` 数组），字段结构见[服务端事件](sambert-server-events-f5ea1a6346a23743.md)。 |
| `billedCharacters` | `?int` | 当前事件携带的计费字符数。 |

<a id="任务用量"></a>

### 任务用量

任务正常结束后，可通过 `$client->usage` 读取服务端 `task-finished` 返回的用量数组（包含 `characters` 计费字符数），或调用 `$client->usageText()` 获取格式化摘要。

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
