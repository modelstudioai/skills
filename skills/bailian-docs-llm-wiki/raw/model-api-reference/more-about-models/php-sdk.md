---
source_url: https://help.aliyun.com/zh/model-studio/php-sdk
---

# PHP SDK 安装说明

百炼 PHP 语音 SDK 支持实时语音识别、录音文件转写、语音合成、实时语音对话、全双工语音会话和实时音视频翻译。

<a id="环境要求"></a>

## 环境要求

PHP 8.1 及以上版本，已启用 `json` 和 `openssl` 扩展（无第三方依赖）。

<a id="安装-sdk"></a>

## 安装 SDK

[百炼 PHP 语音 SDK](https://github.com/dashscope/dashscope-sdk-audio-php) 可通过 Composer 安装，也可直接加载源码。

<a id="sec-tabs"></a>

<a id="使用-composer-推荐"></a>

<a id="使用-composer-推荐-h4"></a>

#### 使用 Composer（推荐）

在项目根目录的 `composer.json` 中添加 SDK 仓库。已有 `repositories` 数组时，将仓库配置追加到该数组。

<a id="code-block"></a>

```json
{
    "repositories": [
        {
            "type": "vcs",
            "url": "https://github.com/dashscope/dashscope-sdk-audio-php.git"
        }
    ]
}
```

在项目根目录执行安装命令。

<a id="code-block-2"></a>

```bash
composer require dashscope/dashscope-sdk-audio-php
```

在 PHP 脚本中引入 Composer 自动加载文件。

<a id="code-block-3"></a>

```php
require __DIR__ . '/vendor/autoload.php';
```

<a id="直接加载源码"></a>

<a id="直接加载源码-h4"></a>

#### 直接加载源码

在项目根目录克隆 SDK 仓库。

<a id="code-block-4"></a>

```bash
git clone --depth 1 https://github.com/dashscope/dashscope-sdk-audio-php.git
```

在 PHP 脚本中引入 SDK 自动加载文件。

<a id="code-block-5"></a>

```php
require __DIR__ . '/dashscope-sdk-audio-php/autoload.php';
```

使用源码加载时，运行各模型示例需将代码开头的 `require __DIR__ . '/vendor/autoload.php';` 替换为上述自动加载路径。

<a id="配置-api-key-和业务空间"></a>

## 配置 API Key 和业务空间

在百炼控制台切换至目标模型支持的地域，复制[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并获取该空间的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。调用模型时，将接口地址中的 `WorkspaceId` 替换为业务空间 ID，并确保接口地址与 API Key 所属地域一致。

将 API Key 设置为环境变量 `DASHSCOPE_API_KEY`。例如，在 Linux 或 macOS 终端中执行以下命令：

<a id="code-block-6"></a>

```bash
export DASHSCOPE_API_KEY="<API Key>"
```

SDK 默认从 PHP 进程的环境变量读取 `DASHSCOPE_API_KEY`。若在客户端配置项中显式设置了非空 `apiKey`，优先使用该值。

<a id="支持模型与客户端"></a>

<a id="model-references"></a>

## 支持模型与客户端

该 SDK 为纯 PHP 协议客户端，负责向百炼发送音频或文本并接收结果，不包含本地音频采集、编解码、唤醒、端侧 VAD 或回声消除能力。多个模型系列共用同一客户端类时，须显式设置 `model` 参数，否则 SDK 使用该客户端类的默认模型。

<table><thead><tr><th>能力类型</th><th>支持模型</th><th>PHP 客户端类</th></tr></thead><tbody><tr><td>实时语音识别</td><td><ul><li><strong><a href="../../_short/qwen-audio-asr-streaming-websocket-sdk-php-3005f02266ed2595.md">Qwen-Audio-ASR-Streaming</a></strong>：qwen-audio-4-asr-streaming、qwen-audio-3.1-asr-flash-streaming、qwen-audio-3.0-asr-flash-streaming</li><li><strong><a href="../../_short/qwen-asr-message-websocket-sdk-php-136f1cdce651f736.md">Qwen-Audio-ASR-Message</a></strong>：qwen-audio-3.1-asr-flash-message</li><li><strong><a href="../../_short/fun-asr-realtime-php-sdk-6150ade11c73a217.md">Fun-ASR-Realtime</a></strong>：fun-asr-realtime、fun-asr-flash-8k-realtime、fun-asr-realtime-2026-02-28、fun-asr-flash-8k-realtime-2026-01-28</li><li><strong><a href="../../_short/paraformer-realtime-php-sdk-b862c566486192a3.md">Paraformer</a></strong>：paraformer-realtime-v2、paraformer-realtime-8k-v2</li></ul></td><td><code>DashScope\Speech\FunAsrSpeechTranscriber</code></td></tr><tr><td>非实时语音识别（单次请求）</td><td><ul><li><strong><a href="../../_short/qwen-audio-asr-php-sdk-c33922be4dcbe8f8.md">Qwen-Audio-ASR</a></strong>：qwen-audio-3.1-asr-flash、qwen-audio-3.0-asr-flash</li><li><strong><a href="../../_short/fun-asr-flash-php-sdk-74784df2f6e6eadf.md">Fun-ASR-Flash</a></strong>：fun-asr-flash-2026-06-15</li></ul></td><td><code>DashScope\Transcription\FunAsrFlashFileTranscriber</code></td></tr><tr><td>非实时语音识别（异步任务）</td><td><ul><li><strong><a href="../../_short/qwen-audio-asr-filetrans-php-sdk-89618346d488d10f.md">Qwen-Audio-ASR-Filetrans</a></strong>：qwen-audio-3.1-asr-flash-filetrans、qwen-audio-3.0-asr-flash-filetrans</li><li><strong><a href="../../_short/fun-asr-recorded-speech-recognition-php-sdk-6b8ff892207163d2.md">Fun-ASR</a></strong>：fun-asr</li><li><strong><a href="../../_short/paraformer-recorded-speech-recognition-php-sdk-900f35fce9e1714e.md">Paraformer</a></strong>：paraformer-v2、paraformer-8k-v2</li></ul></td><td><code>DashScope\Transcription\FunAsrFileTranscriber</code></td></tr><tr><td>实时语音合成 / 音频生成</td><td><ul><li><strong><a href="../../_short/qwen-audio-tts-websocket-sdk-php-a7ad8c1417307e55.md">Qwen-Audio-TTS</a></strong>：qwen-audio-3.1-tts-flash、qwen-audio-3.1-tts-plus、qwen-audio-3.0-tts-flash、qwen-audio-3.0-tts-plus</li><li><strong><a href="../../_short/cosyvoice-websocket-sdk-php-1877f8d98d086d2b.md">CosyVoice</a></strong>：cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-plus、cosyvoice-v3-flash、cosyvoice-v2</li><li><strong><a href="../../model-user-guide/model-experience/speech-and-audio/audio-generation.md">Qwen-Audio-TTS-Next</a></strong>：qwen-audio-3.1-tts-next（须通过 <code>extraParametersJson</code> 传入 <code>text_prompt</code>，如 <code>'{&quot;text_prompt&quot;:&quot;...&quot;}'</code>，并按生成时长适当调大 <code>stopTimeout</code>）</li></ul></td><td><code>DashScope\Speech\CosyVoiceSpeechSynthesizer</code></td></tr><tr><td>实时语音合成（Sambert）</td><td><ul><li><strong><a href="../../_short/sambert-php-sdk-e34e0eccf54182b7.md">Sambert</a></strong>（仅华北2（北京））：sambert-zhichu-v1、sambert-zhinan-v1、sambert-zhijia-v1 等 sambert-*-v1 模型（通过 <code>model</code> 指定发音人）</li></ul></td><td><code>DashScope\Speech\SambertSpeechSynthesizer</code></td></tr><tr><td>实时语音对话 / 实时多模态</td><td><ul><li><strong><a href="../../_short/qwen-audio-realtime-php-sdk-0f9b67026768a306.md">Qwen-Audio-Realtime</a></strong>：qwen-audio-3.1-realtime-plus、qwen-audio-3.1-realtime-flash、qwen-audio-3.0-realtime-plus、qwen-audio-3.0-realtime-flash</li><li><strong><a href="../realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md">Qwen-Omni-Realtime</a></strong>：qwen3.8-omni-flash-realtime、qwen3.5-omni-plus-realtime、qwen3.5-omni-plus-realtime-2026-03-15、qwen3.5-omni-flash-realtime、qwen3.5-omni-flash-realtime-2026-03-15、qwen3-omni-flash-realtime-2025-09-15（须按对应型号配置接入域名、音色与轮次检测模式）</li></ul></td><td><code>DashScope\Qwen\QwenRealtimeConversation</code></td></tr><tr><td>全双工语音会话</td><td><ul><li><strong><a href="../../_short/qwen-audio-live-php-sdk-c8d228b31760bfee.md">Qwen-Audio-Live</a></strong>：qwen-audio-4-live、qwen-audio-3.1-live</li></ul></td><td><code>DashScope\Qwen\QwenLiveConversation</code></td></tr><tr><td>实时音视频翻译</td><td><ul><li><strong><a href="../../_short/qwen-livetranslate-php-sdk-a7094d961ce2bfc8.md">Qwen-LiveTranslate-Realtime</a></strong>：qwen3.8-livetranslate-flash-realtime、qwen3.5-livetranslate-flash-realtime、qwen3.5-livetranslate-flash-realtime-2026-05-19</li></ul></td><td><code>DashScope\Qwen\QwenLiveTranslator</code></td></tr></tbody></table>

<a id="错误码"></a>

<a id="errors"></a>

## 错误码

参数校验、HTTP 请求或 WebSocket 建连与任务失败时，SDK 抛出 `DashScope\Support\DashScopeException`；会话型 WebSocket 客户端（`QwenRealtimeConversation`、`QwenLiveConversation`、`QwenLiveTranslator`）在会话建立后收到的服务端 `error` 事件通过 `onError` 回调（携带 `ErrorEventArgs`）分发，`pump()` 本身不一定抛出异常。调用异常的 `getCode()` 和 `getMessage()` 可获取 SDK 错误码与错误描述；服务端错误详情保存在异常或 `ErrorEventArgs` 的 `serverErrorCode` 和 `serverErrorMessage` 中；排障时可记录两者的 `taskId`，捕获 `DashScopeException` 时还可记录其 `requestId`（若有）。

| 错误码 | `DashScope\Support\ErrorCode` 常量 | 说明 |
| --- | --- | --- |
| `240001` | `CONFIG_INVALID` | 配置无效，如接口地址格式不符合 SDK 要求。 |
| `240002` | `ILLEGAL_PARAM` | 参数非法或缺少必填参数，如未提供 API Key 或模型与客户端类不匹配。 |
| `240014` | `STATE_INVALID` | 当前状态不允许该调用。 |
| `240051` | `UPDATE_AUDIO_ERROR` | 音频发送速率过快。 |
| `240062` | `NETWORK_ERROR` | 网络或连接错误。 |
| `240069` | `SOCKET_CLOSED` | WebSocket 连接已关闭。 |
| `240070` | `AUTH_FAILED` | 鉴权失败。 |
| `240072` | `HTTP_SEND_FAILED` | HTTP 请求发送失败，如未开启 `allow_url_fopen` 或网络连接异常。 |
| `240073` | `HTTP_RECEIVE_FAILED` | HTTP 响应体为空。 |
| `240074` | `HTTP_RESPONSE_INVALID` | HTTP 响应不是合法 JSON 或缺少必需字段。 |
| `240075` | `HTTP_SERVER_ERROR` | HTTP 接口返回服务端错误，详情见 `serverErrorCode` 和 `serverErrorMessage`。 |
| `240080` | `SERVER_ERROR` | WebSocket 服务端返回 `task-failed` 或 `error` 事件，详情见 `serverErrorCode` 和 `serverErrorMessage`。 |
| `240091` | `CONNECTION_TIMEOUT` | 建立连接超时。 |
| `240092` | `START_TIMEOUT` | 等待任务启动或会话创建事件超时。 |
| `240093` | `STOP_TIMEOUT` | 等待任务或会话完成超时。 |
