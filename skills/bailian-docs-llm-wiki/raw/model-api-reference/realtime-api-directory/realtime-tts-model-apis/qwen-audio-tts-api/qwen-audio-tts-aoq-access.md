---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access
---

# Qwen-Audio-TTS AOQ 接入

介绍通过 AOQ 接入 Qwen-Audio-TTS 的鉴权、媒体配置、建连和任务事件处理流程。

通过 AOQ 接入 Qwen-Audio-TTS 时，客户端通过 Data 轨提交文本和任务事件，通过 Audio 轨接收合成语音。

<a id="准备工作"></a>

## 准备工作

-   选择支持 AOQ 的型号。`qwen-audio-3.1-tts-plus`、`qwen-audio-3.1-tts-flash`、`qwen-audio-3.0-tts-plus` 和 `qwen-audio-3.0-tts-flash` 的协议支持情况见[模型与协议支持范围](../../realtime-api-overview.md#rtov-s02h2)。
-   如需了解完整的鉴权流程，请参见[建连鉴权详解](../../realtime-api-overview.md#tkauth-auth-detail-title)。
-   从[SDK 下载](../../../more-about-models/realtime-api-aoq-api/realtime-sdk-download.md)导入对应平台的 AOQ SDK。下文以 Android Java 和 Opus 传输为例，请同时导入 Opus 插件。纯文本合成无需申请麦克风或摄像头权限。

<a id="1-获取连接凭证"></a>

<a id="authentication"></a>

## 1\. 获取连接凭证

> **说明**
>
> 将 `{WorkspaceId}` 替换为[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。 各模型支持地域请参见[实时语音合成](../../../../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#4a43cc1bb7kxg)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/webrtc/inference`

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

POST`https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/webrtc/inference`

以下示例使用华北2（北京）地域的 `qwen-audio-3.0-tts-flash`。调用其他模型时，将 URL 查询参数 `model` 的值替换为所选模型 ID。

<a id="code-block"></a>

```bash
curl -X POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=qwen-audio-3.0-tts-flash" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "x-dashscope-rtc-transport: moq" \
  -d '{}'
```

若使用 Token Plan，接入域名中的 `WorkspaceId` 固定为 `token-plan`。请求体中的 `clientIp` 可选，填写客户端真实公网 IP，供网关选择 Relay 接入点。未填写时，网关使用请求来源 IP。

API Key 仅保存在 AppServer。AppServer 将下表中的连接参数返回客户端。仅当请求指定 `tokenExpiresInSecs` 时，响应才返回同值的 `sidExpiresInSecs`，表示建连 Token 的有效期（秒），不是会话时长。

| 网关响应字段 | `AoqConnectConfig` 字段 |
| --- | --- |
| `aoqTokenForClient` | `token` |
| `sid` | `sid` |
| `clientRelayCertFingerprint` | `certFingerprint` |
| `clientRelayEndpoints` | `relayEndpoints`，逐项转换 `endpoint`、`port` 和 `route_index` |
| `extraInfo.workspaceIdHash` | `workspaceIdHash` |

<a id="2-初始化-sdk-并建连"></a>

## 2\. 初始化 SDK 并建连

用 `AoqCreateConfig` 设置 SDK 工作目录，调用 `AoqClientEngine.createEngine` 创建引擎并注册回调。在 `onConnectionStatusChange` 中处理连接状态，在 `onDataMsg` 中解析模型事件，在 `onError` 中处理 SDK 错误。[Android SDK](../../../more-about-models/realtime-api-aoq-api/aoq-android-sdk-reference.md)提供引擎初始化和连接字段的完整接口说明。

将 AppServer 返回的凭证填入 `connectConfig` 后，发布 Data 轨，订阅 Audio 和 Data 轨。下例设置 24 kHz 单声道 Opus 解码并启动播放器。模型的输出格式由任务事件指定，SDK 解码配置用于媒体轨传输。

<a id="code-block-2"></a>

```java
AoqClientEngine.AoqAudioCodecConfig codec = new AoqClientEngine.AoqAudioCodecConfig();
codec.trackType = AoqClientEngine.AoqTrackType.AoqTrackTypeAudio;
codec.codecType = AoqClientEngine.AoqEncoderType.AoqEncoderTypeAudioOpus;
codec.sampleRate = 24000;
codec.channel = 1;
engine.setAudioDecoderConfig(codec);

AoqClientEngine.AoqTrackParam audio = new AoqClientEngine.AoqTrackParam();
audio.trackType = AoqClientEngine.AoqTrackType.AoqTrackTypeAudio;
connectConfig.subscribeTracks.add(audio);
AoqClientEngine.AoqTrackParam publishData = new AoqClientEngine.AoqTrackParam();
publishData.trackType = AoqClientEngine.AoqTrackType.AoqTrackTypeData;
connectConfig.publishTracks.add(publishData);
AoqClientEngine.AoqTrackParam subscribeData = new AoqClientEngine.AoqTrackParam();
subscribeData.trackType = AoqClientEngine.AoqTrackType.AoqTrackTypeData;
connectConfig.subscribeTracks.add(subscribeData);

AoqClientEngine.AoqAudioPlaybackConfig playback = new AoqClientEngine.AoqAudioPlaybackConfig();
playback.channel = 1;
playback.isDefaultSpeaker = true;
engine.startAudioPlayer(playback);
engine.connect(connectConfig);
```

等待 `onConnectionStatusChange` 返回 `AoqConnectionStatusConnected` 后再启动任务。连接异常时清理本地任务状态，重新建连需要获取新的连接凭证。

<a id="3-启动合成任务并处理事件"></a>

## 3\. 启动合成任务并处理事件

将以下 JSON 序列化为 UTF-8，写入 `AoqDataMsg.data`，再用 `sendDataMsg` 通过 Data 轨发送。每个任务生成新的 `task_id`，本轮的所有事件使用同一个值。使用与所选型号匹配的[音色](../../../../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)。

<a id="code-block-3"></a>

```json
{
  "header": {
    "action": "run-task",
    "task_id": "0706c14c-dc16-4e45-8cb6-9d00686e8e19",
    "streaming": "duplex"
  },
  "payload": {
    "task_group": "audio",
    "task": "tts",
    "function": "SpeechSynthesizer",
    "model": "qwen-audio-3.0-tts-flash",
    "parameters": {
      "text_type": "PlainText",
      "voice": "longanlingxi",
      "format": "pcm",
      "sample_rate": 24000
    },
    "input": {}
  }
}
```

在 `onDataMsg` 中读取 `header.event`。收到 `task-started` 后，发送一个或多个 `continue-task` 提交文本。

<a id="code-block-4"></a>

```json
{
  "header": {
    "action": "continue-task",
    "task_id": "0706c14c-dc16-4e45-8cb6-9d00686e8e19",
    "streaming": "duplex"
  },
  "payload": {
    "input": {
      "text": "欢迎使用阿里云百炼。"
    }
  }
}
```

SDK 从 Audio 轨接收并播放语音。`result-generated` 是 Data 轨上的任务事件，音频由 Audio 轨传输。收到 `task-failed` 时，读取 `header.error_code` 和 `header.error_message`，并结束本轮任务。

任务参数与事件字段参见[客户端事件](../../../../_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md)和[服务端事件](../../../../_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md)。

<a id="4-结束任务并释放资源"></a>

## 4\. 结束任务并释放资源

提交全部文本后发送 `finish-task`。保持连接，等待服务端合成剩余文本并返回 `task-finished`。

<a id="code-block-5"></a>

```json
{
  "header": {
    "action": "finish-task",
    "task_id": "0706c14c-dc16-4e45-8cb6-9d00686e8e19",
    "streaming": "duplex"
  },
  "payload": {
    "input": {}
  }
}
```

不再使用连接时，等待已接收的音频播放结束，依次调用 `stopAudioPlayer`、`disconnect` 和 `AoqClientEngine.destroy` 释放资源。

<a id="相关文档"></a>

## 相关文档

-   [AOQ SDK](../../../more-about-models/realtime-api-aoq-api.md) · [功能参考](../../../more-about-models/realtime-api-aoq-api/realtime-api-aoq-sdk-function.md)
-   [自定义音频播放](../../../../_short/aoq-custom-audio-playback-7832b33ccf014535.md)
-   [使用 AOQ 接入 Qwen-Audio-TTS](../../../../_short/speech-synthesis-using-aoq-access-qwen-audio-3-0-43022e91dedcb0c1.md)
