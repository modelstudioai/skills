---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter
---

# Qwen-Audio-TTS Flutter SDK

使用 CosyVoice 时，请参见 [CosyVoice Flutter SDK](cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md)。

Qwen-Audio-TTS 和 CosyVoice 共用双向流式接口。Flutter 应用可以分次发送文本，并在合成期间接收音频。

<a id="前提条件"></a>

## 前提条件

-   为目标平台配置 Flutter 开发环境。示例工程要求 Dart 3.4 及以上、低于 4.0。
-   [获取 API Key](../model-api-reference/preparations/get-api-key.md)。请选择与 API Key 同地域的服务地址。使用工作空间专属域名时，还需获取[业务空间 ID](../model-user-guide/get-started-with-models/regions.md)。

移动端应用请勿硬编码长期 API Key。调用支持临时 API Key 的模型时，由应用服务端[生成临时 API Key](../model-api-reference/more-about-models/generate-temporary-api-key.md)并下发给客户端。

<a id="安装-sdk"></a>

### 安装 SDK

打开[移动端语音 SDK 选型与下载](../model-api-reference/more-about-models/sdk-selection-and-download.md)，在 **Flutter** 标签下下载安装包并解压。

将解压后的 SDK 目录复制到 Flutter 项目的 `packages/aliyun_neonui`，在 `pubspec.yaml` 中添加本地依赖。

<a id="code-block"></a>

```yaml
dependencies:
  aliyun_neonui:
    path: packages/aliyun_neonui
```

运行 `flutter pub get`，然后在 Dart 文件中导入 SDK。

<a id="code-block-2"></a>

```dart
import 'package:aliyun_neonui/neonui.dart';
```

<a id="快速开始"></a>

## 快速开始

<a id="运行示例"></a>

### 运行示例

1.  连接目标设备，在解压后的 SDK 目录中运行以下命令。
    
    <a id="code-block-3"></a>
    
    ```bash
    cd example
    flutter pub get
    flutter run
    ```
    
2.  打开示例应用首页的 **百炼(DashScope)**，选择服务地址并填写 **API Key**。使用工作空间专属域名时，同时填写 **WorkspaceId**。
    
3.  打开 **Qwen-Audio-TTS/CosyVoice 双向流式语音合成** 并运行示例。
    

完整示例见整合包中的 `example/lib/pages/dashscope/dash_cosy_voice_stream_tts_page.dart`。

在示例代码中，将 `model` 设为 `qwen-audio-4-tts`，将 `voice` 设为 `longanhuan_v4`。

<a id="包内示例提供的模型"></a>

### 包内示例提供的模型

-   `qwen-audio-3.1-tts-flash`
-   `qwen-audio-3.1-tts-plus`
-   `qwen-audio-3.0-tts-flash`
-   `qwen-audio-3.0-tts-plus`
-   `cosyvoice-v3-flash`
-   `cosyvoice-v3-plus`

<a id="调用步骤"></a>

### 调用步骤

下面的方法通过 `NativeNui()` 获取的实例调用。

1.  先订阅 `streamTtsEventStream` 和 `streamTtsAudioStream`，再调用以下方法。
    
2.  下面用请求参数中的连接 JSON 和任务 JSON 分别作为 `ticketJson` 和 `paramsJson`。
    
    <a id="code-block-4"></a>
    
    ```dart
    await nui.streamTtsStart(ticket: ticketJson, params: paramsJson);
    await nui.streamTtsSend('你好，');
    await nui.streamTtsSend('欢迎使用语音合成。');
    ```
    
    开始合成后分次发送文本，通过音频流接收并播放返回音频。
    
3.  用 `streamTtsStop` 结束文本输入。收到合成完成事件后调用 `streamTtsRelease`。
    

<a id="请求参数"></a>

<a id="request-parameters"></a>

## 请求参数

需要调整其他字段时，可参考同一整合包的 `example/lib/dashscope_params.dart`。更多参数说明见[Android SDK](qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md)、[iOS SDK](qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md)、[HarmonyOS SDK](qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md)。

示例使用北京地域。请将 `{WorkspaceId}` 替换为业务空间 ID，并使用该地域的 API Key。将 `YOUR_DEVICE_ID` 替换为设备标识。

<a id="连接参数"></a>

### 连接参数

将连接参数作为 `ticket` 传入。

<a id="code-block-5"></a>

```json
{
  "apikey": "YOUR_API_KEY",
  "device_id": "YOUR_DEVICE_ID",
  "url": "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference"
}
```

<a id="任务参数"></a>

### 任务参数

示例中的 JSON 作为字符串传入 Dart 方法。

<a id="code-block-6"></a>

```json
{
  "model": "qwen-audio-4-tts",
  "voice": "longanhuan_v4",
  "format": "pcm",
  "enable_audio_decoder": false,
  "sample_rate": 24000,
  "volume": 50,
  "rate": 1.0,
  "pitch": 1.0
}
```

`model` 和 `voice` 必须匹配。`format`、`sample_rate` 定义音频输出格式和采样率。示例选择 MP3 或 Opus 时会启用 `enable_audio_decoder`。

<a id="接口参考"></a>

<a id="sdk-reference"></a>

## 接口参考

<a id="方法"></a>

### 方法

返回 `Future<int>` 的方法中，结果码 `0` 表示成功。

| 方法签名 | 用途 |
| --- | --- |
| `Future<int> streamTtsStart({required String ticket, required String params, String sessionId = "", int logLevel = 0, bool saveLog = false})` | 创建流式合成会话，传入票据 `ticket` 和参数 `params` 两段 JSON 字符串。 |
| `Future<int> streamTtsSend(String text)` | 继续发送一段文本。 |
| `Future<int> streamTtsStop({bool flagAsync = true})` | 结束文本输入。`flagAsync` 默认为 `true`，使用异步停止。 |
| `Future<int> streamTtsAsyncPlay({required String ticket, required String params, required String text, String sessionId = "", int logLevel = 0, bool saveLog = false})` | 一次提交完整文本，异步接收合成结果。 |
| `Future<int> streamTtsCancel()` | 取消当前会话或合成。 |
| `Future<int> streamTtsRelease()` | 释放 SDK 资源。 |

<a id="事件与音频流"></a>

### 事件与音频流

事件从 `streamTtsEventStream` 读取。收到 Dart Map 时，以 `event` 识别事件名，任务类事件的 `resultCode` 可用于判断错误。

音频流 `streamTtsAudioStream` 返回音频分片。应用负责播放音频。

| 事件 | 用途 |
| --- | --- |
| `STREAM_INPUT_TTS_EVENT_SYNTHESIS_STARTED` | 合成或回复音频开始 |
| `STREAM_INPUT_TTS_EVENT_SENTENCE_SYNTHESIS` | 句级合成事件 |
| `STREAM_INPUT_TTS_EVENT_SYNTHESIS_COMPLETE` | 任务或当前音频输出完成 |
| `STREAM_INPUT_TTS_EVENT_TASK_FAILED` | 任务失败 |
