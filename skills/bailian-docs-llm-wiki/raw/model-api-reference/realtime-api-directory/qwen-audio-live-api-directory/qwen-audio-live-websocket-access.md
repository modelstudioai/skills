---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access
---

# Qwen-Audio-Live WebSocket 接入

使用 WebSocket 建立会话、传输音频并处理任务事件。

<a id="请求地址"></a>

## 请求地址

> **说明**
>
> Qwen-Audio-Live 仅支持业务空间专属域名。请将 `WorkspaceId` 替换为所选地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)。支持的地域和型号见[支持的模型](../../../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-supported-models)。

WebSocket`wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-4-live`

WebSocket`wss://WorkspaceId.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-4-live`

<a id="请求头"></a>

## 请求头

`Authorization`String必填

格式为 `Bearer <API Key>`。从所选地域的 [API Key 管理](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取对应业务空间的 API Key。

<a id="查询参数"></a>

## 查询参数

URL 查询参数 `model` 选择服务型号。调用 qwen-audio-4-live 时使用上方地址。调用 qwen-audio-3.1-live 时，将查询参数改为 `model=qwen-audio-3.1-live`。

建立连接后，通过 [session.update](qwen-audio-live-client-events.md#live-session-update) 配置会话。qwen-audio-4-live 的 `session.model` 可省略，默认 `beta`，`session.delegation.type` 必填。qwen-audio-3.1-live 的 `session.model` 必须设为 qwen-audio-4.0-realtime-preview。

<a id="建立会话并收发音频"></a>

## 建立会话并收发音频

1.  建立连接，发送 [`session.update`](qwen-audio-live-client-events.md#live-session-update)。如需通过这条连接收发音频，在会话配置中省略 `session.transport`。等待 [`session.updated`](qwen-audio-live-server-events.md#live-session-updated)。
2.  收到确认后，通过 `session.input_audio.append` 逐帧上传 Base64 编码的 16 kHz、16 位、单声道 PCM 音频。将 `session.output_audio.delta` 中的 Base64 数据解码为 24 kHz、16 位、单声道 PCM 音频。
3.  通过 `session.input_transcript.delta` 和 `session.output_transcript.delta` 分别读取输入转写和输出字幕。
4.  发送 `session.close`，收到 `session.closed` 后读取最终用量，再释放资源。

<a id="处理任务"></a>

## 处理任务

| 模式 | 任务交互 |
| --- | --- |
| 关闭委派（`none`） | qwen-audio-4-live 不产生委派事件，仍可调用前台函数。首次配置时，如果省略 `session.instructions`，前台不加载默认人设。参见[提示词示例](../../../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-prompts-none)。 |
| Client | qwen-audio-4-live 按 `session.delegation.created`、`session.delegation.update`、`session.delegation.get`、`session.delegation.cancel` 分别处理新建、修改、查询、取消。按本次操作的 `delegation_id` 去重和回传。qwen-audio-3.1-live 按 `session.delegation.created` 处理。通过 `session.commentary.append` 回传任务结果，前台模型可继续用语音回复。 |
| Responses | 自动委派由服务处理。从 `response.event` 读取后台事件。`response.completed` 只表示一轮推理完成。后台自定义函数由应用执行并通过 `response.item.create` 回传结果。通过 `session.output_audio.delta` 接收前台语音回复。 |

前台模型请求调用函数时，应用会收到 `session.event`。执行后发送 `session.item.create` 回传结果。前台函数和自动委派的后台函数回传后均无需再发 `response.create`。事件格式见 [客户端事件](qwen-audio-live-client-events.md) 和 [服务端事件](qwen-audio-live-server-events.md)。

运行录音示例见[快速开始](../../../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md)。业务接入见[任务委派与工具](../../../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-delegation)。使用独立媒体连接收发音频时，见 [WebRTC 接入](../../../_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)或 [AOQ 接入](../../../_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

<a id="处理错误"></a>

## 处理错误

收到 [error](qwen-audio-live-server-events.md#live-error) 时，按 `error.code` 检查请求和会话状态。如果返回 `error.event_id` 或 `error.param`，可据此定位请求或参数。收到 [session.closed](qwen-audio-live-server-events.md#live-session-closed) 后停止发送事件。如需继续对话，请重新建立连接并配置会话。

![](data:image/png;base64,)
