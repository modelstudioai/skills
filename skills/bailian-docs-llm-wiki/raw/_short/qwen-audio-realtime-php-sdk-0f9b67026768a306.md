---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-php-sdk
---

# Qwen-Audio-Realtime PHP SDK

通过 PHP SDK 调用 Qwen-Audio-Realtime 建立实时语音对话会话，流式上传 PCM 音频并接收文本与语音应答。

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
> 将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。SDK 会将 `model` 参数自动拼接到连接 URL 的查询字符串，设置 `url` 时无需附带 `?model=...`。各模型支持地域请参见 [Qwen-Audio-Realtime](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md#4a43cc1bb7kxg)。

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

以下示例以华北2（北京）地域为例，采用服务端 VAD（`server_vad`）模式：建立会话并等待 `session.updated` 确认后，按 20 毫秒一帧（640 字节）持续发送 `input.pcm`，并在末尾追加约 1 秒静音供服务端判定语音结束，接收完整应答文本并将 24 kHz、16 位小端、单声道应答音频写入 `output.pcm`。

<a id="code-block-2"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Qwen\QwenRealtimeConversationOptions;
use DashScope\Qwen\QwenRealtimeConversation;

$options = new QwenRealtimeConversationOptions();
$options->url = 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime';
$options->model = 'qwen-audio-3.1-realtime-plus';
$options->voice = 'longanfengyue_v3.1';
$options->instructions = '请用一句话简短回复。';

$client = new QwenRealtimeConversation($options);
$output = fopen(__DIR__ . '/output.pcm', 'wb');
if ($output === false) {
    throw new RuntimeException('无法创建输出音频文件');
}

$ready = false;
$summary = null;
$client->onRawEvent = function (?string $type) use (&$ready) {
    if ($type === 'session.updated') {
        $ready = true;
    }
};
$client->onAssistantTextCompleted = function (string $text) {
    echo $text, PHP_EOL;
};
$client->onAssistantAudioChunk = function (string $pcmBytes) use ($output) {
    fwrite($output, $pcmBytes);
};
$client->onResponseCompleted = function ($resp) use (&$summary) {
    $summary = $resp;
};
$client->onError = function ($error) {
    fwrite(STDERR, ($error->serverErrorMessage ?? '会话错误') . PHP_EOL);
};

$input = fopen(__DIR__ . '/input.pcm', 'rb');
if ($input === false) {
    fclose($output);
    throw new RuntimeException('无法打开 input.pcm');
}

try {
    $client->connect();
    $client->pumpUntil(function () use (&$ready) {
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
        $client->appendAudio($frame);
        while (($remaining = $deadline - microtime(true)) > 0) {
            $client->pump($remaining);
        }
    }

    $silence = str_repeat("\0", 640);
    for ($i = 0; $i < 50; $i++) {
        $deadline = microtime(true) + 0.02;
        $client->appendAudio($silence);
        while (($remaining = $deadline - microtime(true)) > 0) {
            $client->pump($remaining);
        }
    }

    $client->pumpUntil(function () use (&$summary) {
        return $summary !== null;
    }, 45.0);
    if ($summary === null) {
        throw new RuntimeException('等待模型应答超时');
    }
    if ($summary->status !== 'completed') {
        throw new RuntimeException('应答未正常完成：' . ($summary->failureReason ?? $summary->status ?? '未知原因'));
    }
    $client->finish();
} finally {
    fclose($input);
    fclose($output);
}
```

<a id="手动提交轮次-push-to-talk"></a>

### 手动提交轮次（Push-to-Talk）

若由客户端按键或业务逻辑明确控制发言结束边界，将 `$options->turnDetectionMode` 设为 `'push_to_talk'`。发送完本轮音频帧后无需补发静音，依次调用 `commitAudio()` 和 `createResponse()` 触发应答，并校验完成状态：

<a id="code-block-3"></a>

```php
$options->turnDetectionMode = 'push_to_talk';
// 建连并发送完本轮全部音频帧后，提交缓冲并请求应答：
$summary = null;
$client->commitAudio();
$client->createResponse();
$client->pumpUntil(function () use (&$summary) {
    return $summary !== null;
}, 45.0);
if ($summary === null) {
    throw new RuntimeException('等待模型应答超时');
}
if ($summary->status !== 'completed') {
    throw new RuntimeException('应答未正常完成：' . ($summary->failureReason ?? $summary->status ?? '未知原因'));
}
```

<a id="请求参数"></a>

## 请求参数

创建 `DashScope\Qwen\QwenRealtimeConversation` 时传入 `QwenRealtimeConversationOptions`。本页示例与参数说明适用于 Qwen-Audio-Realtime 系列（会话协议与音色约束见 [WebSocket 接入](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)和[客户端事件](../model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)）；该客户端类也可连接 Qwen-Omni-Realtime 系列模型，各型号的专属域名、音色与轮次检测约束见 [Qwen-Omni-Realtime WebSocket 接入](../model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'wss://dashscope.aliyuncs.com/api-ws/v1/realtime'` | 模型所在地域的 [WebSocket 接入地址](#endpoints)（不含 `model` 查询参数，SDK 自动拼接）。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `model` | `string` | qwen-audio-3.1-realtime-plus | 模型 ID，可选 qwen-audio-3.1-realtime-plus、qwen-audio-3.1-realtime-flash、qwen-audio-3.0-realtime-plus 或 qwen-audio-3.0-realtime-flash。 |
| `modalities` | `array` | `['text', 'audio']` | 输出模态。仅需文本应答时设为 `['text']`。 |
| `voice` | `?string` | `null` | 应答语音使用的音色，按模型版本从[可选音色](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md#fc60h311)中选择（如 3.1 模型可选 `longanfengyue_v3.1`）。音色仅支持在建连后的首次 `session.update` 中设置，会话期间不可修改；`null` 时使用服务端默认音色。 |
| `enableSpeechEmotion` | `?bool` | `null` | 是否开启高表现力情感语音输出，适用范围以客户端事件参考为准。 |
| `instructions` | `?string` | `null` | 系统提示词，用于设定角色、语气或回复规则。 |
| `maxHistoryTurns` | `?int` | `null` | 模型推理参考的历史问答轮数，取值范围 1～50（服务端默认 20）。 |
| `toolsJson` | `?string` | `null` | Function Calling 工具定义的 JSON 数组字符串，解析后写入 `session.tools`。 |
| `turnDetectionMode` | `string` | `'server_vad'` | 轮次检测模式：`'server_vad'`（服务端声学 VAD）、`'smart_turn'`（智能语义轮次）或 `'push_to_talk'`（手动提交）。请勿直接将本属性设为 `'smart_turn_v2'`（SDK 未识别的值会回退为 `'server_vad'`）；如需启用 `smart_turn_v2`，请在 `connect()` 后、首次调用 `appendAudio()` 前（会话处于 `IDLE` 状态）通过 `sendRawEvent()` 下发对应的 `session.update`，并确认 `session.updated` 返回的 `session.turn_detection.type` 为 `'smart_turn_v2'`。 |
| `vadThreshold` | `?float` | `null` | 仅当 `turnDetectionMode` 为 `'server_vad'` 时下发的语音检测阈值，取值范围 -1.0～1.0。 |
| `vadSilenceMs` | `?int` | `null` | 仅当 `turnDetectionMode` 为 `'server_vad'` 时下发的句尾静音时长，单位为毫秒，取值范围 200～6000（`null` 时 SDK 下发 `800`）。 |
| `finishMode` | `?string` | `null` | 会话收尾策略。`null` 时 SDK 根据模型系列自动选择（Qwen-Audio-Realtime 为 `'finish_without_wait'`，Qwen-Omni-Realtime 为 `'close_only'`）；也可显式设为 `'finish_and_wait'`、`'finish_without_wait'` 或 `'close_only'`。 |
| `connectTimeout` | `float` | `10.0` | 建立 WebSocket 连接的超时时间，单位为秒。 |
| `startTimeout` | `float` | `10.0` | 等待 `session.created` 事件的超时时间，单位为秒。 |
| `stopTimeout` | `float` | `10.0` | `'finish_and_wait'` 模式下等待 `session.finished` 的超时时间，单位为秒。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `QwenRealtimeConversation`。PHP 无内置后台事件线程，连接建立后须在发送间隙或等待应答期间调用 `pump()` 或 `pumpUntil()` 读取并分发服务端事件。参数校验、建连或底层通信失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）；会话建立后服务端返回的 `error` 事件通过 `onError` 回调分发（`pump()` 本身不因该事件抛出异常），调用 `pumpUntil()` 返回后请同时检查等待条件是否满足。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `connect()` | `void` | 建立连接、阻塞等待 `session.created` 并自动发送 `session.update`。 |
| `appendAudio(string $pcm)` | `void` | 发送一帧 16 kHz、单声道、16 位小端裸 PCM 音频字节（SDK 自动 Base64 编码并通过 `input_audio_buffer.append` 发送）。 |
| `commitAudio()` | `void` | `'push_to_talk'` 模式下发送 `input_audio_buffer.commit` 提交当前输入音频缓冲。 |
| `createResponse(?array $responseOptions = null)` | `void` | 发送 `response.create` 触发模型生成应答，`$responseOptions` 可覆盖单轮响应配置。 |
| `sendItem(array $item)` | `void` | 发送 `conversation.item.create` 向会话上下文写入自定义对话项。 |
| `sendFunctionCallOutput(string $callId, string $outputJson)` | `void` | 回传函数调用结果（写入 `function_call_output` 对话项）。回传后如需模型继续生成应答，再调用 `createResponse()`。 |
| `sendRawEvent(string $frameJson)` | `void` | 原样发送一条完整的客户端事件 JSON 字符串，用于配置 SDK 未单独封装的协议字段（例如在 `connect()` 后、首次 `appendAudio()` 前下发 `smart_turn_v2`，或配置联网搜索）。 |
| `pump(float $timeout = 0.05)` | `void` | 读取并分发至多一帧服务端事件，最多阻塞 `$timeout` 秒。 |
| `pumpUntil(callable $pred, float $timeout)` | `void` | 循环调用 `pump()` 直至 `$pred()` 返回 `true` 或超过 `$timeout` 秒（注意第一个参数为判定闭包，第二个参数为超时秒数；闭包修改外部状态时请使用 `use (&$var)` 引用捕获或对象属性）。 |
| `finish()` | `void` | 按 `finishMode()` 正常结束会话并关闭连接（请在收到本轮 `onResponseCompleted` 后再调用）。 |
| `abort()` | `void` | 立即断开连接并放弃在途数据。 |
| `sessionId()` | `?string` | 获取当前会话 ID（`connect()` 成功后可用）。 |
| `finishMode()` | `string` | 返回当前实例实际生效的收尾策略字符串。 |

<a id="回调"></a>

## 回调

在调用 `connect()` 前为客户端属性赋值回调函数。SDK 在读取服务端事件时同步分发回调（包括显式调用 `pump()` / `pumpUntil()`，以及 `connect()` 或等待型 `finish()` 内部读取事件期间）。

| 回调属性 | 触发时机 |
| --- | --- |
| `onSessionReady(?string $sessionId)` | 收到 `session.created` 并下发 `session.update` 后触发。 |
| `onUserSpeechStarted(int $audioMs, ?string $itemId)` | 服务端检测到用户开始说话，`$audioMs` 为音频流毫秒偏移。 |
| `onUserSpeechStopped(int $audioMs, ?string $itemId)` | 服务端检测到用户停止说话。 |
| `onUserTranscriptUpdated(string $text, ?string $itemId)` | 收到用户语音转写更新事件，优先返回已确定前缀 `text`（为空时返回未确定片段 `stash`）；获取完整定稿原文请使用 `onUserTranscriptCompleted`。 |
| `onUserTranscriptCompleted(string $text, ?string $itemId)` | 收到一句用户语音的最终转写文本。 |
| `onAssistantTextDelta(string $delta, ?string $itemId)` | 收到模型应答文本增量，按顺序拼接即可展示流式字幕。 |
| `onAssistantTextCompleted(string $text, ?string $itemId)` | 收到本轮完整的模型应答文本。 |
| `onAssistantAudioChunk(string $pcmBytes)` | 收到解码后的模型应答音频分片（24 kHz、单声道、16 位小端裸 PCM）。 |
| `onAssistantAudioCompleted()` | 本轮模型应答音频分片全部下发完毕。 |
| `onFunctionCall(string $callId, ?string $name, ?string $argumentsJson)` | 本轮 `response.done` 中包含工具调用请求，提供调用 ID、函数名和参数 JSON 字符串。 |
| `onResponseCompleted($summary)` | 收到 `response.done` 本轮应答结束，参数为 [QwenResponseSummary](#summary)。 |
| `onRawEvent(?string $type, array $root)` | 收到未单独映射为专用回调的服务端事件（如 `session.updated`），参数为事件类型和原始 JSON 数组。 |
| `onError($error)` | 服务端返回 `error` 事件或连接故障，参数为 [ErrorEventArgs](#error)。 |

<a id="结果对象"></a>

## 结果对象

<a id="qwenresponsesummary"></a>

<a id="summary"></a>

### QwenResponseSummary

Token 用量字段仅在 `status === 'completed'` 时返回（其中 `audioInputTokens` 和 `audioOutputTokens` 仅在对应方向包含音频模态时存在）。

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `status` | `?string` | 本轮响应状态，如 `completed`、`failed`、`cancelled` 或 `incomplete`。 |
| `failureReason` | `?string` | 响应未正常完成时的错误码或原因。 |
| `totalTokens` | `?int` | 本轮总 Token 数。 |
| `inputTokens` | `?int` | 本轮输入总 Token 数。 |
| `outputTokens` | `?int` | 本轮输出总 Token 数。 |
| `audioInputTokens` | `?int` | 本轮输入中的音频 Token 数。 |
| `audioOutputTokens` | `?int` | 本轮输出中的音频 Token 数。 |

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
