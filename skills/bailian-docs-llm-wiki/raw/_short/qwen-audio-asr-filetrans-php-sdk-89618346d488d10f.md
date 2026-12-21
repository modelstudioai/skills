---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-asr-filetrans-php-sdk
---

# Qwen-Audio-ASR-Filetrans PHP SDK

通过 PHP SDK 调用 Qwen-Audio-ASR-Filetrans 异步转写长音视频文件，获取分声道文本、时间戳和说话人编号。

<a id="前提条件"></a>

## 前提条件

-   [安装 PHP 语音 SDK](../model-api-reference/more-about-models/php-sdk.md) 并配置 API Key。
-   在 `php.ini` 中开启 `allow_url_fopen`（PHP 默认开启，SDK 通过 PHP HTTPS 流提交任务、查询状态和下载结果）。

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

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/asr/transcription`

<a id="快速开始"></a>

## 快速开始

以下示例以华北2（北京）地域为例。`transcribe()` 自动完成提交任务、轮询状态和下载结果文件，调用期间当前 PHP 进程会阻塞等待任务完成；需要在提交后立即返回任务 ID 时，请采用[分步提交与查询下载](#async)。

<a id="code-block"></a>

```php
<?php
require __DIR__ . '/vendor/autoload.php';

use DashScope\Transcription\FileTranscriberOptions;
use DashScope\Transcription\FileTranscriptionRequest;
use DashScope\Transcription\FunAsrFileTranscriber;

$options = new FileTranscriberOptions();
$options->url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription';
$client = new FunAsrFileTranscriber($options);

$request = new FileTranscriptionRequest();
$request->model = 'qwen-audio-3.1-asr-flash-filetrans';
$request->fileUrls = [
    'https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/zh/audios/6a4b3c2d1e0f9093.wav',
];

$outputs = $client->transcribe($request);
foreach ($outputs as $output) {
    echo $output->file->text(), PHP_EOL;
}
```

<a id="分步提交与查询下载"></a>

<a id="async"></a>

### 分步提交与查询下载

需要提交后立即响应时，将快速开始中的 `$outputs = $client->transcribe($request);` 及后续输出循环拆分为以下两步（不要在同一请求中既调用 `transcribe()` 又调用 `submit()`）：

1.  **Web 接口提交任务**：调用 `submit()` 提交任务并持久化返回的 `taskId`。
    
    <a id="code-block-2"></a>
    
    ```php
    $submission = $client->submit($request);
    $taskId = $submission->taskId;
    echo '任务 ID：', $taskId, PHP_EOL;
    ```
    
2.  **后台 Worker 查询与下载**：在后台任务中使用同一业务空间的 `$options` 初始化 `$client`，传入已保存的 `$taskId` 查询或等待任务完成，校验子任务状态后调用 `download()` 下载结果文件。
    
    <a id="code-block-3"></a>
    
    ```php
    $result = $client->waitCompletion($taskId);
    if ($result->taskStatus !== 'SUCCEEDED') {
        throw new RuntimeException("任务 {$taskId}：{$result->taskStatus} {$result->code} {$result->message}");
    }
    
    foreach ($result->results as $subtask) {
        if (!$subtask->isSucceeded() || !$subtask->transcriptionUrl) {
            throw new RuntimeException("文件转写失败：{$subtask->code} {$subtask->message}");
        }
        $file = $client->download($subtask->transcriptionUrl);
        foreach ($file->transcripts as $transcript) {
            echo '声道 ', $transcript['channel_id'], '：', $transcript['text'], PHP_EOL;
        }
    }
    ```
    

-   仅需单次查询状态时调用 `$client->query($taskId)`，返回 `PENDING` 或 `RUNNING` 时稍后再查。
-   本地等待超时不会取消服务端任务，可凭原 `taskId` 继续查询；结果文件 `transcriptionUrl` 有效期为 24 小时，请在任务完成后及时下载。

<a id="请求参数"></a>

## 请求参数

<a id="filetranscriberoptions"></a>

### FileTranscriberOptions

创建 `DashScope\Transcription\FunAsrFileTranscriber` 时传入以下连接与轮询选项。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | `'https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription'` | [提交任务的 HTTPS 地址](#endpoints)。SDK 自动使用同一主机名查询和取消任务。 |
| `apiKey` | `?string` | `null` | API Key。省略时读取环境变量 `DASHSCOPE_API_KEY`。 |
| `workspaceId` | `?string` | `null` | 请求头 `X-DashScope-WorkSpace` 中的业务空间 ID。使用业务空间专属域名时，仍需在 `url` 中替换 `{WorkspaceId}`。 |
| `httpTimeout` | `float` | `30.0` | 单次 HTTP 请求的超时时间，单位为秒。 |
| `pollInterval` | `float` | `0.5` | 轮询查询间隔，单位为秒。长音频或高并发任务建议调大至 2～5 秒，避免触发[查询接口限流](qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md#480630e0582sb)。 |
| `completionTimeout` | `float` | `600.0` | 等待任务进入终态的总超时时间，单位为秒，长音视频可按需调大。 |

<a id="filetranscriptionrequest"></a>

### FileTranscriptionRequest

单个音视频文件时长不超过 12 小时、大小不超过 2 GB。除 `channelId` 未设置时默认下发 `[0]` 外，其余可选属性为 `null` 时不下发给服务端。

| 属性 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `model` | `string` | qwen-audio-3.1-asr-flash-filetrans | 模型 ID，可选 qwen-audio-3.1-asr-flash-filetrans 或 qwen-audio-3.0-asr-flash-filetrans。 |
| `fileUrls` | `array` | `[]` | 必填。服务端可访问的 HTTP(S) 音视频 URL 数组（每次请求传入 1 个 URL；使用 OSS 预签名 URL 时需确保转写期间签名有效）。 |
| `channelId` | `?array` | `null` | 要转写的音轨索引列表，从 0 开始，SDK 未指定时默认下发 `[0]`。例如 `[0, 1]` 转写前两个音轨，各选中音轨独立计费。 |
| `diarizationEnabled` | `?bool` | `null` | 是否启用说话人分离（仅支持单声道音频，建议时长不超过 2 小时）。开启后从结果句子的 `speaker_id` 读取说话人编号。 |
| `speakerCount` | `?int` | `null` | 说话人数量参考值，取值范围 2～100，仅开启 `diarizationEnabled` 时生效；省略时自动判断。 |
| `languageHints` | `?array` | `null` | 识别语种代码列表，如 `['zh', 'en']`。最多 4 个生效，省略时自动识别。 |
| `keepDialect` | `?bool` | `null` | 是否保留方言表达，仅适用于 qwen-audio-3.1-asr-flash-filetrans。设为 `true` 时保留方言，默认转写为普通话。 |
| `vocabularyId` | `?string` | `null` | 预编译热词表 ID，可跨请求复用。新加坡地域的子业务空间暂不支持热词功能。 |
| `vocabulary` | `?array` | `null` | 即时热词及权重，如 `['启源' => 5]`。普通热词权重为 1～5；权重为 50 的超级热词最多 50 个，与预编译热词合并超过 2000 个时随机保留 2000 个。新加坡地域的子业务空间暂不支持热词功能。 |
| `context` | `?array` | `null` | 上下文消息数组，每项包含 `role` 和对象数组 `content`（`'user'` 消息如 `['role' => 'user', 'content' => [['type' => 'input_text', 'text' => '...']]]`，`'assistant'` 消息如 `['role' => 'assistant', 'content' => [['type' => 'text', 'text' => '...']]]`）；每轮按 `user`、`assistant` 顺序传入，两类消息各最多保留最近 5 条，每轮文本合计不超过 400 字符，详见[请求参数](qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md#493b0f8f2ap0y)。 |
| `specialWordFilter` | `?string` | `null` | 敏感词过滤规则的 JSON 字符串，用于替换或移除指定词语；省略时仍默认启用系统内置敏感词表，如需关闭内置词表可在 JSON 中将 `system_reserved_filter` 设为 `false`。 |
| `extraParametersJson` | `?string` | `null` | 附加协议参数的 JSON 对象字符串，合并至请求体的 `parameters`（同名字段覆盖已有值）。 |

<a id="关键接口"></a>

## 关键接口

以下方法属于 `FunAsrFileTranscriber`。网络请求失败、轮询超时或调用 `transcribe()` 遇到任务失败时抛出 `DashScope\Support\DashScopeException`（错误码见 [SDK 错误码](../model-api-reference/more-about-models/php-sdk.md#errors)）；分步调用 `query()` 或 `waitCompletion()` 时，失败任务不会抛出异常，而是返回 `taskStatus` 为 `FAILED` 的结果对象。

| 方法 | 返回类型 | 说明 |
| --- | --- | --- |
| `transcribe(FileTranscriptionRequest $request, ?callable $onStatus = null)` | `array` | 一站式提交任务、轮询至终态并下载成功子任务结果，返回 [FileTranscriptionOutput](#output) 数组。 |
| `submit(FileTranscriptionRequest $request)` | [FileTranscriptionSubmission](#submission) | 提交异步转写任务并立即返回任务 ID。 |
| `query(string $taskId)` | [FileTranscriptionResult](#result) | 查询一次任务当前状态。 |
| `waitCompletion(string $taskId, ?callable $onStatus = null, ?float $timeout = null, ?float $pollInterval = null)` | [FileTranscriptionResult](#result) | 轮询任务直至进入终态；`$timeout` 和 `$pollInterval` 可覆盖本次等待时限与轮询间隔（秒）。 |
| `download(string $transcriptionUrl)` | [TranscriptionFile](#file) | 下载并解析成功子任务的 `transcriptionUrl` 结果 JSON（预签名 URL，SDK 自动不附带 `Authorization` 头）。 |
| `cancelTask(string $taskId)` | `void` | 取消仍处于 `PENDING` 排队状态的任务。 |

<a id="状态回调"></a>

### 状态回调

`transcribe()` 和 `waitCompletion()` 的 `$onStatus` 回调在每次查询返回后执行一次，接收当前 [FileTranscriptionResult](#result) 对象。

<a id="结果对象"></a>

## 结果对象

<a id="filetranscriptionsubmission"></a>

<a id="submission"></a>

### FileTranscriptionSubmission

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `taskId` | `string` | 任务 ID，用于后续查询状态或取消任务。 |
| `taskStatus` | `?string` | 提交时的初始任务状态。 |
| `requestId` | `string` | 本次提交请求的 ID。 |
| `raw` | `?array` | 提交接口的原始 JSON 响应数组。 |

<a id="filetranscriptionresult"></a>

<a id="result"></a>

### FileTranscriptionResult

可调用 `$result->isTerminal()`（返回 `bool`）判断任务是否已进入 `SUCCEEDED`、`FAILED`、`CANCELED` 或 `UNKNOWN` 终态。

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `taskId` | `string` | 任务 ID。 |
| `taskStatus` | `?string` | 当前任务状态。 |
| `requestId` | `?string` | 本次查询请求的 ID。 |
| `results` | `array` | [FileTranscriptionSubtask](#subtask) 子任务结果数组。 |
| `code` | `?string` | 任务失败时的服务端错误码。 |
| `message` | `?string` | 任务失败时的服务端错误信息。 |
| `submitTime` | `?string` | 任务提交时间。 |
| `scheduledTime` | `?string` | 任务开始调度处理时间。 |
| `endTime` | `?string` | 任务结束时间。 |
| `usageDurationSeconds` | `?int` | 服务端返回的累计音频处理时长，单位为秒。qwen-audio-3.1-asr-flash-filetrans 按输入和输出 Token 计费，Token 用量从 `$result->raw['usage']` 读取；qwen-audio-3.0-asr-flash-filetrans 按音频时长计费。 |
| `raw` | `?array` | 查询接口的原始 JSON 响应数组。 |

<a id="filetranscriptionsubtask"></a>

<a id="subtask"></a>

### FileTranscriptionSubtask

可调用 `$subtask->isSucceeded()`（返回 `bool`）判断该子任务是否转写成功。

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `fileUrl` | `string` | 输入音视频文件 URL。 |
| `subtaskStatus` | `?string` | 子任务状态。 |
| `transcriptionUrl` | `?string` | 成功子任务的结果 JSON 预签名下载地址。 |
| `code` | `?string` | 子任务失败时的错误码。 |
| `message` | `?string` | 子任务失败时的错误信息。 |

<a id="filetranscriptionoutput"></a>

<a id="output"></a>

### FileTranscriptionOutput

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `subtask` | [FileTranscriptionSubtask](#subtask) | 对应的成功子任务信息。 |
| `file` | [TranscriptionFile](#file) | 已下载并解析的转写结果文件内容。 |

<a id="transcriptionfile"></a>

<a id="file"></a>

### TranscriptionFile

调用 `text(int $channel = 0)`（如 `$file->text(0)`）可返回 `transcripts` 数组中指定下标（默认第 0 项）的完整文本；按音轨编号查找时请遍历 `transcripts` 匹配 `channel_id`。

| 属性 | 类型 | 说明 |
| --- | --- | --- |
| `fileUrl` | `string` | 输入音视频文件 URL。 |
| `properties` | `?array` | 音频编码、采样率、声道与时长属性。 |
| `transcripts` | `array` | 各声道转写结果数组，每项包含 `channel_id`、`text` 和 `sentences`（句词时间戳字段见[结果文件结构](qwen-audio-asr-filetrans-http-api-e0184f38f9d98459.md#5882b67243tcg)）。 |
| `raw` | `?array` | 结果文件原始 JSON 解析后的数组。 |
