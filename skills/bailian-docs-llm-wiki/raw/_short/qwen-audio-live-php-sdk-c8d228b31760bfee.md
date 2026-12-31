---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-live-php-sdk
---

# Qwen-Audio-Live PHP SDK

通过 PHP SDK 调用 Qwen-Audio-Live 建立全双工语音会话，流式上传音频、处理任务委派并接收回复字幕与语音。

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
> Qwen-Audio-Live 仅支持业务空间专属域名。将 `{WorkspaceId}` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。支持的地域和型号见[支持的模型](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-supported-models)，鉴权方式见 [WebSocket 接入](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。
>
> SDK 根据连接参数中的服务型号添加 `model` 查询参数，传入的地址无需附带 `?model=...`。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

WebSocket`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

WebSocket`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/live`

<a id="快速开始"></a>

## 快速开始

以下示例以华北2（北京）地域为例，使用 qwen-audio-4-live 进行全双工语音对话，设置 `frontModel` 为 `beta`，音色为知夏（`zhixia`）。等待 `session.updated` 确认后，按 40 毫秒一帧（1280 字节）发送 `input.pcm` 并补发 1 秒静音帧，在持续调用 `pump()` 期间接收回复字幕与 24 kHz、16 位小端、单声道回复音频（保存为 `reply.pcm`），最后调用 `finish()` 正常关闭会话并输出会话时长。

<a id="code-block-2"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Qwen\QwenLiveConversationOptions;
use DashScope\Qwen\QwenLiveConversation;

$options = new QwenLiveConversationOptions();
$options->url = 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live';
$options->model = 'qwen-audio-4-live';
$options->frontModel = 'beta';
$options->turnDetectionMode = 'duplex';
$options->voice = 'zhixia';
$options->delegation = 'client';

$live = new QwenLiveConversation($options);
$output = fopen(__DIR__ . '/reply.pcm', 'wb');
if ($output === false) {
    throw new RuntimeException('无法创建 reply.pcm');
}

$ready = false;
$live->onRawEvent = function (?string $type) use (&$ready) {
    if ($type === 'session.updated') {
        $ready = true;
    }
};
$live->onAssistantTextDelta = function (string $delta) {
    echo $delta;
};
$live->onAssistantAudioChunk = function (string $pcmBytes) use ($output) {
    fwrite($output, $pcmBytes);
};
$live->onError = function ($error) {
    fwrite(STDERR, ($error->serverErrorMessage ?? '会话错误') . PHP_EOL);
};

$input = fopen(__DIR__ . '/input.pcm', 'rb');
if ($input === false) {
    fclose($output);
    throw new RuntimeException('无法打开 input.pcm');
}

try {
    $live->connect();
    $live->pumpUntil(function () use (&$ready) {
        return $ready;
    }, 10.0);
    if (!$ready) {
        throw new RuntimeException('等待 session.updated 超时');
    }

    while (!feof($input)) {
        $frame = fread($input, 1280);
        if ($frame === false || $frame === '') {
            break;
        }
        $deadline = microtime(true) + 0.04;
        $live->appendAudio($frame);
        while (($remaining = $deadline - microtime(true)) > 0) {
            $live->pump($remaining);
        }
    }

    $silence = str_repeat("\0", 1280);
    for ($i = 0; $i < 25; $i++) {
        $deadline = microtime(true) + 0.04;
        $live->appendAudio($silence);
        while (($remaining = $deadline - microtime(true)) > 0) {
            $live->pump($remaining);
        }
    }

    $waitUntil = microtime(true) + 12.0;
    while (microtime(true) < $waitUntil) {
        $live->pump(0.1);
    }
    $live->finish();
} finally {
    fclose($input);
    fclose($output);
}

printf("\n会话时长：%s 秒\n", $live->usage?->seconds ?? '未知');
```

示例末尾等待 12 秒以接收单轮回复。实际接入时，请在对话结束后及时调用 `finish()` 关闭会话。

<a id="处理任务委派-client-模式"></a>

### 处理任务委派（Client 模式）

`delegation` 设为 `'client'` 时，前台模型在识别到复杂任务后会下发 `session.delegation.created` 事件。在调用 `connect()` 前注册 `onDelegationCreated` 回调，根据委派摘要执行本地业务逻辑并通过 `sendCommentary()`（传入当前委派的 `$summary->delegationId`）回传结果，供前台模型播报：

<a id="code-block-3"></a>

```php
$handled = [];
$live->onDelegationCreated = function ($summary) use ($live, &$handled) {
    $id = $summary->delegationId;
    if ($id === null || isset($handled[$id])) {
        return;
    }
    $handled[$id] = true;
    // 根据 $summary->summary 和 $summary->context 执行业务逻辑后回传结果：
    $taskResult = '已查询到订单状态：包裹正在派送中，预计今日 18:00 前送达。';
    $live->sendCommentary(
        delegationId: $summary->delegationId,
        content: $taskResult,
    );
};
```

<a id="请求参数"></a>

## 请求参数

创建 `DashScope\Qwen\QwenLiveConversation` 时传入 `QwenLiveConversationOptions`。注意 `url` 须显式设为业务空间专属域名的 `/api-ws/v1/live` 地址。前台模型、音色与委派模式的组合规则见 [Qwen-Audio-Live](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md) 和[客户端事件](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'wss://dashscope.aliyuncs.com/api-ws/v1/realtime'` | 必填覆盖项。请显式设为 [接口地址](#endpoints) 中的 `/api-ws/v1/live` 业务空间专属域名（不含 `model` 查询参数，SDK 自动拼接）。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `model` | `string` | qwen-audio-3.1-live | 连接使用的服务型号。调用新版时显式指定 qwen-audio-4-live。 |
| `frontModel` | `string` | qwen-audio-4.0-realtime-preview | 对应 `session.model`。qwen-audio-4-live 传 `beta`，qwen-audio-3.1-live 传 qwen-audio-4.0-realtime-preview。 |
| `turnDetectionMode` | `?string` | `'duplex'` | 示例沿用 SDK 的 `duplex` 设置。调用 qwen-audio-3.1-live 时，qwen-audio-4.0-realtime-preview 搭配 `'duplex'` 可开启全双工对话。设为 `null` 时省略该字段，采用服务端默认值。 |
| `delegation` | `string` | `'client'` | `'client'` 由应用执行任务，`'responses'` 由百炼调用后台模型。qwen-audio-4-live 还可传 `'none'` 关闭委派。如需指定人设，可通过 `instructions` 设置[前台提示词](../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-prompts-none)。 |
| `responsesModel` | `?string` | `null` | `delegation` 设为 `'responses'` 时必填的后台模型 ID（如 qwen4-max）。 |
| `modalities` | `array` | `['text', 'audio']` | 前台输出模态。 |
| `voice` | `?string` | `null` | [音色 ID](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md#live-session-voice)。示例指定知夏（`zhixia`）。 |
| `instructions` | `?string` | `null` | 前台系统提示词。 |
| `toolsJson` | `?string` | `null` | 前台函数工具定义的 JSON 数组字符串，解析后写入 `session.tools`。 |
| `vadThreshold` | `?float` | `null` | `'server_vad'` 模式下的语音检测阈值。 |
| `vadSilenceMs` | `?int` | `null` | `'server_vad'` 模式下判定句尾的静音时长，单位为毫秒（`null` 时 SDK 下发 `800`）。 |
| `finishMode` | `?string` | `null` | 收尾策略。`null` 时默认发送 `session.close` 并等待 `session.closed`（`'finish_and_wait'`）。 |
| `connectTimeout` | `float` | `10.0` | 建立 WebSocket 连接的超时时间，单位为秒。 |
| `startTimeout` | `float` | `10.0` | 等待 `session.created` 事件的超时时间，单位为秒。 |
| `stopTimeout` | `float` | `10.0` | `finish()` 等待 `session.closed` 事件的超时时间，单位为秒。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `QwenLiveConversation`。连接建立后须在发送间隙或等待回复期间调用 `pump()` 或 `pumpUntil()` 驱动事件读取与回调分发。参数校验、建连或底层通信失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）；会话建立后服务端返回的 `error` 事件通过 `onError` 回调分发（`pump()` 本身不因该事件抛出异常），调用 `pumpUntil()` 返回后请同时检查等待条件是否满足。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `connect()` | `void` | 建立连接、等待 `session.created` 并下发携带 `frontModel` 与 `delegation` 的 `session.update`。 |
| `appendAudio(string $pcm)` | `void` | 通过 `session.input_audio.append` 发送一帧 16 kHz、单声道、16 位小端裸 PCM 音频。收到 `session.updated` 后再开始发送。 |
| `muteInput()` | `void` | 发送 `session.input_audio.mute` 暂停上行音频输入。 |
| `unmuteInput()` | `void` | 发送 `session.input_audio.unmute` 恢复上行音频输入。 |
| `sendUserText(string $text)` | `void` | 通过 `session.item.create` 向会话写入用户文本消息项。 |
| `sendItem(array $item)` | `void` | 通过 `session.item.create` 向会话写入自定义消息项。 |
| `sendFunctionCallOutput(string $callId, string $outputJson)` | `void` | 将前台函数调用（`onFunctionCall`）的执行结果回传至会话。 |
| `sendThinking(string $delegationId, string $content, ?int $startMs = null, ?int $endMs = null)` | `void` | `'client'` 委派模式下，通过 `session.thinking.append` 更新任务处理进展（暂不向用户播报）；若传入 `$startMs` 或 `$endMs`，两个时间参数须成对提供且满足 `0 <= $startMs <= $endMs`。 |
| `sendInstruction(string $delegationId, string $content, ?int $startMs = null, ?int $endMs = null)` | `void` | `'client'` 委派模式下，通过 `session.instruction.append` 向前台模型回传需向用户追问补充信息的问题；若传入 `$startMs` 或 `$endMs`，两个时间参数须成对提供且满足 `0 <= $startMs <= $endMs`。 |
| `sendCommentary(?string $delegationId = null, ?string $content = null, ?string $errorMessage = null, ?int $startMs = null, ?int $endMs = null)` | `void` | `'client'` 委派模式下，通过 `session.commentary.append` 回传供前台模型播报的任务结果（`$content`）或任务失败说明（`$errorMessage`），回传委派任务时传入对应的 `$delegationId`；若传入 `$startMs` 或 `$endMs`，两个时间参数须成对提供且满足 `0 <= $startMs <= $endMs`。 |
| `appendBackendItem(array $item)` | `void` | `'responses'` 委派模式下，通过 `response.item.create` 向后台追加输入项。 |
| `createBackendResponse(?array $responseOptions = null)` | `void` | `'responses'` 委派模式下，通过 `response.create` 触发后台模型生成响应。 |
| `sendRawEvent(string $frameJson)` | `void` | 原样发送一条完整的 Live 客户端事件 JSON 字符串。 |
| `pump(float $timeout = 0.05)` | `void` | 读取并分发至多一帧服务端事件，最多阻塞 `$timeout` 秒。 |
| `pumpUntil(callable $pred, float $timeout)` | `void` | 循环调用 `pump()` 直至 `$pred()` 返回 `true` 或超过 `$timeout` 秒。 |
| `finish()` | `void` | 按 `finishMode()` 结束会话：默认 `'finish_and_wait'` 模式下发送 `session.close` 并等待 `session.closed`，收到 `session.closed` 时更新 `$live->usage` 的最终结算时长后关闭连接。 |
| `abort()` | `void` | 立即断开连接（最终用量回执可能尚未返回）。 |
| `sessionId()` | `?string` | 获取当前会话 ID（`connect()` 成功后可用）。 |
| `finishMode()` | `string` | 返回当前实例实际生效的收尾策略字符串。 |

<a id="回调"></a>

## 回调

在调用 `connect()` 前为客户端属性赋值回调函数，服务端事件的完整字段见[服务端事件](../model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

| 回调属性 | 触发时机 |
| --- | --- |
| `onSessionReady(?string $sessionId)` | 收到 `session.created` 并下发 `session.update` 后触发。发送音频前请先通过 `onRawEvent` 等待 `session.updated`。 |
| `onUserTranscriptDelta(string $delta, ?int $startMs, ?int $endMs)` | 收到用户语音输入转写增量。 |
| `onAssistantTextDelta(string $delta, ?int $startMs, ?int $endMs)` | 收到前台模型回复字幕增量。 |
| `onAssistantAudioChunk(string $pcmBytes, ?int $startMs, ?int $endMs)` | 收到前台模型回复音频分片（24 kHz、单声道、16 位小端裸 PCM）。 |
| `onDelegationCreated($summary, array $root)` | 收到新建委派事件 `session.delegation.created` 时触发，仅在 Client 模式下由应用执行任务，第一个参数为 [QwenLiveDelegationSummary](#delegation)。 |
| `onBackendEvent(string $innerType, array $root)` | `'responses'` 委派模式下收到 `response.event` 后台事件转发，`$innerType` 为内层事件类型。`response.completed` 表示一轮推理完成。qwen-audio-4-live 返回 `task.updated` 时，读取 `$root['event']['task_status']` 判断任务状态。 |
| `onFunctionCall(string $callId, ?string $name, ?string $argumentsJson)` | 前台模型请求调用工具函数。请在同一会话内按 `$callId` 去重。 |
| `onUsageUpdated($usage)` | 会话期间定期收到 `session.usage.updated` 累计用量更新，参数为 [QwenLiveUsageSummary](#usage)（同时更新 `$live->usage`）。 |
| `onClosed(string $reason, $usage)` | 收到 `session.closed` 会话结束回执，携带关闭原因和最终 [QwenLiveUsageSummary](#usage)。 |
| `onRawEvent(?string $type, array $root)` | 收到其他服务端事件（如 `session.updated`、`session.input_audio.muted`）。 |
| `onError($error)` | 服务端返回 `error` 事件或连接异常，参数为 [ErrorEventArgs](#error)。 |

<a id="结果对象"></a>

## 结果对象

<a id="qwenlivedelegationsummary"></a>

<a id="delegation"></a>

### QwenLiveDelegationSummary

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `delegationId` | `?string` | 任务委派 ID，回传进展、指令或结果时传入该 ID。 |
| `taskId` | `?string` | qwen-audio-3.1-live 的任务 ID。qwen-audio-4-live 使用本次操作的 `delegationId`。 |
| `summary` | `?string` | 前台模型提炼的任务摘要文本。 |
| `offsetMs` | `?int` | 触发委派时的会话音频毫秒偏移。 |
| `context` | `?array` | 委派附带的对话上下文数组。 |

<a id="qwenliveusagesummary"></a>

<a id="usage"></a>

### QwenLiveUsageSummary

`$live->usage` 保存最近一次用量摘要。收到 `session.closed` 后，可从 `onClosed` 回调或 `$live->usage` 读取最终用量。如果未等待关闭回执或连接提前断开，该属性可能为 `null` 或仅包含最近一次 `session.usage.updated` 上报的快照。

在 `'responses'` 模式下，`onBackendEvent` 收到 `response.completed` 时，可从 `$root['event']['response']['usage']` 读取后台模型的 Token 用量。

qwen-audio-3.1-live 单次会话至少按 3 秒计费，后台模型按其实际 Token 用量另行计费。各型号的计费规则见[模型调用计费](../model-user-guide/test-1/model-pricing.md#qwen-audio-live-pricing)。

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `seconds` | `?float` | 累计会话时长（秒），收到 `session.closed` 后为最终值。 |
| `contextUsageRatio` | `?float` | 最近一次 `session.usage.updated` 上报的会话上下文窗口占用比例。 |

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
