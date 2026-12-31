---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events
---

# Qwen-Audio-Live 服务端事件

读取会话状态、语音回复和任务执行结果。

通过控制 WebSocket 接收 JSON 事件。使用 WebRTC 或 AOQ 时，先从控制 WebSocket 等待 `session.updated`。媒体连接就绪后，也可通过 WebRTC DataChannel 或 AOQ 数据轨接收服务端事件。

`session.thinking.appended`、`session.instructions.appended` 和 `session.commentary.appended` 只表示已受理。显式传入的 `start_ms` 和 `end_ms` 原样返回，省略时 qwen-audio-4-live 按扣除待机时长后的活跃时间计算。

按 `type` 处理事件。回执的 `client_event_id` 对应请求的 `event_id`。服务端事件自己的 `event_id` 标识当前事件。

<a id="session-created"></a>

<a id="live-session-created"></a>

## session.created

连接建立后，服务返回会话的默认信息。发送 `session.update` 后，等待 `session.updated` 确认配置生效。

`type`string必填

事件类型，固定为 `session.created`。

`event_id`string必填

服务端事件 ID。

`session`object必填

默认会话信息。

<a id="accordion-查看子字段"></a>

查看子字段

`id`string必填

业务会话 ID。AOQ Relay 使用独立的 `sid`。

`object`string必填

兼容对象名，例如 `realtime.session`。

`model`string必填

建连时返回的模型标识。对于 qwen-audio-3.1-live，该字段表示默认前台语音模型。会话配置生效后，请查看 [session.updated](#live-session-updated)。

`modalities`array按模型返回

输出模态。

`voice`string按模型返回

建连时的音色。实际使用的音色以 `session.updated` 为准。

`turn_detection`object按模型返回

默认轮次检测配置。 以下检测参数在 `type` 为 `server_vad` 时返回。

<a id="accordion-查看子字段-2"></a>

查看子字段

`type`string

轮次检测类型。

`threshold`number

语音活动检测阈值。

`prefix_padding_ms`integer

检测到语音开始时保留的前置音频时长，单位为毫秒。

`silence_duration_ms`integer

判定语音结束所需的静音时长，单位为毫秒。

`create_response`boolean

是否在检测到语音结束后自动生成回复。

`interrupt_response`boolean

检测到用户开始讲话时，是否打断正在生成的回复。

`input_audio_transcription`object按模型返回

输入音频转写能力及默认配置。

<a id="accordion-查看子字段-3"></a>

查看子字段

`model`string

用于输入音频转写的模型。

`model_inference`booleanqwen-audio-3.1-live 必填

服务具有接入模型的能力。会话配置生效后再开始推理交互。

**qwen-audio-3.1-live 示例**

<a id="code-block"></a>

```json
{
  "type": "session.created",
  "event_id": "evt_created",
  "session": {
    "id": "sess_demo",
    "object": "realtime.session",
    "model": "<默认前台模型 ID>",
    "modalities": [
      "text",
      "audio"
    ],
    "turn_detection": {
      "type": "server_vad"
    },
    "input_audio_transcription": {
      "model": "<转写模型 ID>"
    },
    "model_inference": true
  }
}
```

<a id="session-updated"></a>

<a id="live-session-updated"></a>

## session.updated

会话配置已生效。收到此事件后再开始发送音频。qwen-audio-4-live 不回显历史消息。若同时返回 `wake_policy` 和 `idle_timeout_s`，表示已启用待机。

`type`string必填

事件类型，固定为 `session.updated`。

`event_id`string必填

服务端事件 ID。

`session`object必填

生效的会话配置。含会话元数据和任务模式。

<a id="accordion-查看子字段-4"></a>

查看子字段

`id`string必填

业务会话 ID。

`model`string必填

生效的 `session.model`。qwen-audio-4-live 默认返回 `beta`。

`object`string按配置返回

会话对象类型。

`modalities`array按配置返回

生效的输出模态。

`voice`string可选

生效的[音色 ID](qwen-audio-live-client-events.md#live-session-voice)。

`wake_policy`object启用待机时返回

语音唤醒策略。`type` 为 `speech`，`vad_threshold` 为检测阈值。

`idle_timeout_s`integer启用待机时返回

进入待机前的空闲时长，单位为秒。

`delegation`object必填

任务模式。

<a id="accordion-查看子字段-5"></a>

查看子字段

`type`string必填

`client`、`responses` 或 `none`。

`transport`object按配置返回

返回所选传输方式的连接信息。

<a id="accordion-查看子字段-6"></a>

查看子字段

`type`string按配置返回

使用 WebRTC 时，值为 `rtc`。

`sdp`string按配置返回

使用 WebRTC 时返回 Answer SDP。客户端将它设为远端描述。详见 [WebRTC 接入](../../../_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

`aoq`object按配置返回

使用 AOQ 时返回临时连接信息。请在收到 `session.updated` 后的 5 分钟内使用返回的 `sid` 和临时凭证发起连接。接入步骤见 [AOQ 接入](../../../_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

<a id="accordion-查看子字段-7"></a>

查看子字段

`sid`string

AOQ 会话 ID。

`aoqTokenForClient`string

客户端连接 Relay 时使用的临时令牌。

`clientRelayCertFingerprint`string

Relay 的 TLS 证书指纹。

`clientRelayEndpoints`array

可连接的 Relay 地址列表。

<a id="accordion-查看子字段-8"></a>

查看子字段

`endpoint`string

Relay 地址。

`port`integer

Relay 端口。

`route_index`integer

Relay 路由索引。

`extraInfo`object

附加连接信息。

<a id="accordion-查看子字段-9"></a>

查看子字段

`workspaceIdHash`string

业务空间 ID 的哈希值。

<a id="sec-tabs"></a>

<a id="websocket"></a>

<a id="websocket-h4"></a>

#### WebSocket

<a id="code-block-2"></a>

```json
{
  "type": "session.updated",
  "event_id": "evt_updated",
  "session": {
    "id": "sess_demo",
    "object": "realtime.session",
    "model": "beta",
    "voice": "zhixia",
    "wake_policy": {"type": "speech", "vad_threshold": 0.5},
    "idle_timeout_s": 10,
    "modalities": [
      "text",
      "audio"
    ],
    "delegation": {
      "type": "client"
    }
  }
}
```

<a id="webrtc-节选"></a>

<a id="webrtc-节选-h4"></a>

#### WebRTC（节选）

<a id="code-block-3"></a>

```json
{
  "type": "session.updated",
  "event_id": "evt_updated",
  "session": {
    "id": "sess_demo",
    "transport": {
      "type": "rtc",
      "sdp": "<Answer SDP>"
    }
  }
}
```

<a id="aoq-节选"></a>

<a id="aoq-节选-h4"></a>

#### AOQ（节选）

<a id="code-block-4"></a>

```json
{
  "type": "session.updated",
  "event_id": "evt_updated",
  "session": {
    "id": "sess_demo",
    "transport": {
      "aoq": {
        "sid": "<AOQ session ID>",
        "aoqTokenForClient": "<temporary token>",
        "clientRelayCertFingerprint": "<Relay TLS certificate fingerprint>",
        "clientRelayEndpoints": [
          {
            "endpoint": "192.0.2.10",
            "port": 8443,
            "route_index": 0
          }
        ],
        "extraInfo": {
          "workspaceIdHash": "<workspace ID hash>"
        }
      }
    }
  }
}
```

<a id="session-paused"></a>

<a id="live-session-paused"></a>

## session.paused

qwen-audio-4-live 空闲超时且暂停完成后发送。保持连接和会话 ID 不变，继续上行麦克风音频。只有语音能唤醒会话。待机期间也可以发送 [session.close](qwen-audio-live-client-events.md#live-session-close)。

-   通过 `session.item.create` 输入的用户文字暂存，恢复后再处理，无单独回执。
-   通过 `session.commentary.append` 输入的文字，以及 Client 模式回传的进度、追问和结果，受理后暂缓发送回执。
-   Responses 后台任务继续执行，`response.event` 正常下发。任务完成不会唤醒前台。

`type`string必填

事件类型，固定为 `session.paused`。

`event_id`string必填

服务端事件 ID。

<a id="code-block-5"></a>

```json
{
  "type": "session.paused",
  "event_id": "evt_paused"
}
```

<a id="session-resumed"></a>

<a id="live-session-resumed"></a>

## session.resumed

检测到用户语音并成功恢复后发送。服务随后按受理顺序补发待机期间暂缓的追加回执。若待机期间关闭会话或恢复失败，服务会清理待发回执。首次启动仅返回 [session.updated](#live-session-updated)，不发送本事件。

`type`string必填

事件类型，固定为 `session.resumed`。

`event_id`string必填

服务端事件 ID。

<a id="code-block-6"></a>

```json
{
  "type": "session.resumed",
  "event_id": "evt_resumed"
}
```

<a id="session-input-audio-muted"></a>

<a id="live-input-audio-muted"></a>

## session.input\_audio.muted

输入已静音。

`type`string必填

事件类型，固定为 `session.input_audio.muted`。

`event_id`string必填

服务端事件 ID。

`client_event_id`string可选

对应客户端请求的 `event_id`。

<a id="code-block-7"></a>

```json
{
  "type": "session.input_audio.muted",
  "event_id": "evt_muted",
  "client_event_id": "evt_mute"
}
```

<a id="session-input-audio-unmuted"></a>

<a id="live-input-audio-unmuted"></a>

## session.input\_audio.unmuted

输入已恢复。

`type`string必填

事件类型，固定为 `session.input_audio.unmuted`。

`event_id`string必填

服务端事件 ID。

`client_event_id`string可选

对应客户端请求的 `event_id`。

<a id="code-block-8"></a>

```json
{
  "type": "session.input_audio.unmuted",
  "event_id": "evt_unmuted",
  "client_event_id": "evt_unmute"
}
```

<a id="session-input-transcript-delta"></a>

<a id="live-input-transcript-delta"></a>

## session.input\_transcript.delta

收到用户语音转写。字幕可能迟到。按从握手成功起算的 `start_ms` 排列用户和模型的字幕。

`type`string必填

事件类型，固定为 `session.input_transcript.delta`。

`event_id`string必填

服务端事件 ID。

`delta`string必填

本次返回的转写文本。

`start_ms`number必填

会话时间线上的开始时间，单位为毫秒。

`end_ms`number必填

会话时间线上的结束时间，单位为毫秒。

<a id="code-block-9"></a>

```json
{
  "type": "session.input_transcript.delta",
  "event_id": "evt_input_transcript",
  "delta": "帮我查库存。",
  "start_ms": 1600,
  "end_ms": 1600
}
```

<a id="session-output-transcript-delta"></a>

<a id="live-output-transcript-delta"></a>

## session.output\_transcript.delta

回复字幕可能迟到。按从握手成功起算的 `start_ms` 排列各段字幕，同一段的增量按到达顺序拼接。

`type`string必填

事件类型，固定为 `session.output_transcript.delta`。

`event_id`string必填

服务端事件 ID。

`delta`string必填

本次返回的回复文本。

`start_ms`number必填

会话时间线上的开始时间，单位为毫秒。

`end_ms`number必填

会话时间线上的结束时间，单位为毫秒。

<a id="code-block-10"></a>

```json
{
  "type": "session.output_transcript.delta",
  "event_id": "evt_output_transcript",
  "delta": "库存还有七把雨伞。",
  "start_ms": 5400,
  "end_ms": 5400
}
```

<a id="session-output-audio-delta"></a>

<a id="live-output-audio-delta"></a>

## session.output\_audio.delta

收到回复音频分片。音频时间戳按 PCM 采样位置计算。

`type`string必填

事件类型，固定为 `session.output_audio.delta`。

`event_id`string可选

服务端事件 ID。

`delta`string必填

Base64 编码的 24 kHz 单声道 PCM16LE 原始音频。解码后字节数为偶数。音频没有 WAV 文件头。

`start_ms`number必填

会话时间线上的开始时间，单位为毫秒。

`end_ms`number必填

会话时间线上的结束时间，单位为毫秒。

<a id="code-block-11"></a>

```json
{
  "type": "session.output_audio.delta",
  "delta": "AAAAAA==",
  "start_ms": 5400,
  "end_ms": 5420
}
```

<a id="session-delegation-created"></a>

<a id="live-delegation-created"></a>

## session.delegation.created

qwen-audio-4-live 仅在新建委派时发送本事件。补充或修改任务时发送 [session.delegation.update](#live-delegation-update)。Client 和 Responses 均可收到新建、修改、查询和取消事件。Client 按同一会话中每次操作的 `delegation_id` 去重并回传，Responses 由服务处理委派操作。关闭委派后不发送这四种事件。

`type`string必填

事件类型，固定为 `session.delegation.created`。

`event_id`string必填

服务端事件 ID。

`offset_ms`number必填

本次派发在会话时间线上的偏移，单位为毫秒。

`delegation_id`string必填

新建操作的 ID，最长 128 字符。

`task_id`string可选

qwen-audio-3.1-live 的兼容字段。qwen-audio-4-live 不下发此字段。回传时使用 `delegation_id`。

`summary`string必填

本次委派的完整目标。

`context`object必填

任务受理时的上下文快照。

<a id="accordion-查看子字段-10"></a>

查看子字段

`summary`string必填

上下文摘要。

`messages`array\[object\]必填

上下文消息。

<a id="accordion-查看子字段-11"></a>

查看子字段

`seq`integer

消息在上下文中的序号。

`item_id`string

消息项 ID。

`role`string

消息发送方的角色。

`source`string

消息来源。

`audio_start_ms`integer

音频开始时间在会话时间线上的偏移，单位为毫秒。

`audio_end_ms`integer

音频结束时间在会话时间线上的偏移，单位为毫秒。

`playback`string

音频播放状态。

`content`string

消息文本。

`incomplete`boolean

上下文快照是否不完整。

`truncated`boolean

上下文快照是否已截断。

`supplements`array按任务返回

本批受理的补充内容及各自的上下文。

<a id="accordion-查看子字段-12"></a>

查看子字段

`summary`string必填

补充内容摘要。

`context`object任务派发时返回

任务受理时的上下文快照。

<a id="accordion-查看子字段-13"></a>

查看子字段

`summary`string必填

上下文摘要。

`messages`array任务派发时返回

上下文消息。

`arguments`string可选

原始工具参数的 JSON 字符串。qwen-audio-4-live 使用 `request` 表达目标。

<a id="code-block-12"></a>

```json
{
  "type": "session.delegation.created",
  "event_id": "evt_delegation",
  "offset_ms": 3600,
  "delegation_id": "task_stock",
  "summary": "查询雨伞库存。",
  "context": {
    "summary": "",
    "messages": [
      {
        "seq": 1,
        "item_id": "item_stock_001",
        "role": "user",
        "audio_start_ms": 900,
        "audio_end_ms": 3600,
        "content": "查询雨伞库存。"
      }
    ],
    "incomplete": false,
    "truncated": false
  },
  "supplements": [
    {
      "summary": "查询雨伞库存。",
      "context": {
        "summary": "",
        "messages": []
      }
    }
  ],
  "arguments": "{\"request\":\"查询雨伞库存。\"}"
}
```

<a id="session-delegation-update"></a>

<a id="live-delegation-update"></a>

## session.delegation.update

用户补充信息、回答追问或修改已有任务时发送。示例中，Client 更新 `task_stock` 的查询条件，并使用 `update_002` 回传进度和结果。

`type`string必填

事件类型，固定为 `session.delegation.update`。

`event_id`string必填

服务端事件 ID。

`offset_ms`number必填

本次操作在会话时间线上的偏移，单位为毫秒。

`delegation_id`string必填

本次操作的 ID。Client 模式下，使用此 ID 回传进度、追问或结果。

`target_delegation_id`string必填

要更新的操作 ID。

`summary`string必填

仅描述本次变化。

`supplements`array可选

本次更新随附的补充信息及上下文。

<a id="code-block-13"></a>

```json
{
  "type": "session.delegation.update",
  "event_id": "evt_update",
  "offset_ms": 8200,
  "delegation_id": "update_002",
  "target_delegation_id": "task_stock",
  "summary": "只查黑色折叠伞。"
}
```

<a id="session-delegation-get"></a>

<a id="live-delegation-get"></a>

## session.delegation.get

用户查询进度时发送。Client 使用 [session.commentary.append](qwen-audio-live-client-events.md#live-commentary-append) 回传状态，示例中填写 `delegation_id=get_003`。

`type`string必填

事件类型，固定为 `session.delegation.get`。

`event_id`string必填

服务端事件 ID。

`offset_ms`number必填

本次操作在会话时间线上的偏移，单位为毫秒。

`delegation_id`string必填

本次操作的 ID。Client 模式下，使用此 ID 回传进度、追问或结果。

`target_delegation_ids`array必填

待查询的操作 ID 数组。只查一项也使用数组，空数组表示查询全部。

<a id="code-block-14"></a>

```json
{
  "type": "session.delegation.get",
  "event_id": "evt_get",
  "offset_ms": 10100,
  "delegation_id": "get_003",
  "target_delegation_ids": [
    "update_002"
  ]
}
```

<a id="session-delegation-cancel"></a>

<a id="live-delegation-cancel"></a>

## session.delegation.cancel

用户请求取消时发送。两个目标字段必须且只能出现一个。撤回尚未生效的取消请求时，目标指向上一次取消操作的 ID。已执行的外部操作无法据此回滚。

Client 仅向本次取消操作回传 [session.commentary.append](qwen-audio-live-client-events.md#live-commentary-append)，示例中填写 `delegation_id=cancel_004`。只有确认全部停止才省略 `error`。拒绝、部分成功或结果未知时必须带上 `error` 并用 `content` 说明。

`type`string必填

事件类型，固定为 `session.delegation.cancel`。

`event_id`string必填

服务端事件 ID。

`offset_ms`number必填

本次操作在会话时间线上的偏移，单位为毫秒。

`delegation_id`string必填

本次操作的 ID。Client 模式下，使用此 ID 回传进度、追问或结果。

`target_delegation_id`string单项时必填

要取消的单个操作 ID。

`target_delegation_ids`array多项时必填

至少两个不同的目标操作 ID。

<a id="code-block-15"></a>

```json
{
  "type": "session.delegation.cancel",
  "event_id": "evt_cancel",
  "offset_ms": 13700,
  "delegation_id": "cancel_004",
  "target_delegation_id": "update_002"
}
```

<a id="session-event"></a>

<a id="live-session-event"></a>

## session.event

收到 `event.type=response.output_item.done` 且 `event.item.type=function_call` 时，按 `call_id` 去重并执行函数。用 [session.item.create](qwen-audio-live-client-events.md#live-item-create) 回传结果，无需发送 `response.create`。

`type`string必填

事件类型，固定为 `session.event`。

`event_id`string必填

服务端事件 ID。

`client_event_id`string可选

对应客户端请求的 `event_id`。

`event`object必填

前台模型的函数调用事件。

<a id="accordion-查看子字段-14"></a>

查看子字段

`type`string必填

内层事件名。

`item`object按事件返回

函数调用项。

<a id="accordion-查看子字段-15"></a>

查看子字段

`type`string必填

函数调用项为 `function_call`。

`name`string必填

函数名。

`call_id`string必填

调用 ID。

`arguments`string必填

JSON 字符串形式的函数参数。

`id`string按事件返回

调用项 ID。

`status`string按事件返回

调用项状态。

`output_index`number按事件返回

调用项的输出位置。

`response_id`string按事件返回

前台响应 ID。

<a id="code-block-16"></a>

```json
{
  "type": "session.event",
  "event_id": "evt_frontend_tool",
  "event": {
    "type": "response.output_item.done",
    "item": {
      "type": "function_call",
      "name": "lookup_stock",
      "call_id": "call_stock",
      "arguments": "{\"item\":\"雨伞\"}",
      "id": "item_stock",
      "status": "completed"
    },
    "output_index": 0,
    "response_id": "resp_frontend"
  }
}
```

<a id="response-event"></a>

<a id="live-response-event"></a>

## response.event

后台模型事件。`event.type=response.completed` 只表示一轮推理结束，一项任务可能需要多轮推理。qwen-audio-4-live 的 `event.type=task.updated` 且 `event.task_status=completed` 表示任务完成。自动委派时，使用外层 `delegation_id` 关联本次委派操作。语音是否播完需根据音频接收和本地播放状态另行判断。

后台调用自定义函数时，由应用执行并通过 [response.item.create](qwen-audio-live-client-events.md#live-response-item-create) 回传结果。自动委派的函数结果收齐后无需另发 `response.create`。

`type`string必填

事件类型，固定为 `response.event`。

`event_id`string必填

服务端事件 ID。

`delegation_id`string按事件返回

关联的任务 ID。

`client_event_id`string可选

对应客户端请求的 `event_id`。

`event`object必填

内层事件对象。客户端根据 `event.type` 读取对应字段。下方仅列出部分子字段。Responses 流式事件的结构见 [Responses 流式输出](../../qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#94ea60632am5g)。

<a id="accordion-查看子字段-16"></a>

查看子字段

`type`string必填

内层事件名。

`task_status`string按事件返回

`task.updated` 事件中的任务状态。`completed` 表示任务已完成。

`response`object按事件返回

后台响应对象。返回字段随事件类型变化。字段定义见 [Responses 响应对象](../../qwen-api-reference/openai-compatible-responses/retrieve-a-response.md#retrieve-resp-h2)。

<a id="accordion-查看子字段-17"></a>

查看子字段

`id`string按事件返回

后台响应 ID。

`usage`object可选

后台模型的 Token 用量。

<a id="accordion-查看子字段-18"></a>

查看子字段

`input_tokens`integer按事件返回

后台模型消耗的输入 Token 数。

`output_tokens`integer按事件返回

后台模型生成的输出 Token 数。

`total_tokens`integer按事件返回

输入和输出的 Token 总数。

<a id="sec-tabs-2"></a>

<a id="单轮推理完成"></a>

<a id="单轮推理完成-h4"></a>

#### 单轮推理完成

<a id="code-block-17"></a>

```json
{
  "type": "response.event",
  "event_id": "evt_backend_completed",
  "delegation_id": "task_calc",
  "event": {
    "type": "response.completed",
    "response": {
      "id": "resp_calc",
      "usage": {
        "input_tokens": 28,
        "output_tokens": 12,
        "total_tokens": 40
      }
    }
  }
}
```

<a id="任务完成"></a>

<a id="任务完成-h4"></a>

#### 任务完成

<a id="code-block-18"></a>

```json
{
  "type": "response.event",
  "event_id": "evt_task",
  "delegation_id": "task_calc",
  "event": {
    "type": "task.updated",
    "task_status": "completed"
  }
}
```

<a id="session-thinking-appended"></a>

<a id="live-thinking-appended"></a>

## session.thinking.appended

服务已受理任务进度。对于请求 `session.thinking.append`，可用关联字段匹配回执。

`type`string必填

事件类型，固定为 `session.thinking.appended`。

`event_id`string必填

服务端事件 ID。

`start_ms`number必填

会话时间线上的开始时间，单位为毫秒。

`end_ms`number必填

会话时间线上的结束时间，单位为毫秒。

`client_event_id`string可选

对应客户端请求的 `event_id`。

<a id="code-block-19"></a>

```json
{
  "type": "session.thinking.appended",
  "event_id": "evt_ack",
  "start_ms": 2000,
  "end_ms": 2000,
  "client_event_id": "evt_client_request"
}
```

<a id="session-instructions-appended"></a>

<a id="live-instructions-appended"></a>

## session.instructions.appended

服务已受理客户端通过 `session.instruction.append` 提交的追问。请求名用 `instruction`，回执名用 `instructions`。回执包含 `client_event_id` 时，可用它匹配请求的 `event_id`。

`type`string必填

事件类型，固定为 `session.instructions.appended`。

`event_id`string必填

服务端事件 ID。

`start_ms`number必填

会话时间线上的开始时间，单位为毫秒。

`end_ms`number必填

会话时间线上的结束时间，单位为毫秒。

`client_event_id`string可选

对应客户端请求的 `event_id`。

<a id="code-block-20"></a>

```json
{
  "type": "session.instructions.appended",
  "event_id": "evt_ack",
  "start_ms": 2000,
  "end_ms": 2000,
  "client_event_id": "evt_client_request"
}
```

<a id="session-commentary-appended"></a>

<a id="live-commentary-appended"></a>

## session.commentary.appended

服务已受理结果或文本。对于请求 `session.commentary.append`，可用关联字段匹配回执。

`type`string必填

事件类型，固定为 `session.commentary.appended`。

`event_id`string必填

服务端事件 ID。

`start_ms`number必填

会话时间线上的开始时间，单位为毫秒。

`end_ms`number必填

会话时间线上的结束时间，单位为毫秒。

`client_event_id`string可选

对应客户端请求的 `event_id`。

<a id="code-block-21"></a>

```json
{
  "type": "session.commentary.appended",
  "event_id": "evt_ack",
  "start_ms": 2000,
  "end_ms": 2000,
  "client_event_id": "evt_client_request"
}
```

<a id="session-usage-updated"></a>

<a id="live-usage-updated"></a>

## session.usage.updated

服务约每 5 秒上报累计用量，待机期间继续上报。`session.update` 不会重置计数。各次快照无需累加，不能用于判断回复或播放是否结束。最终用量从 [session.closed](#live-session-closed) 读取。后台模型的 Token 用量见 [response.event](#live-response-event)。

`type`string必填

事件类型，固定为 `session.usage.updated`。

`event_id`string必填

服务端事件 ID。

`usage`object必填

会话用量。

<a id="accordion-查看子字段-19"></a>

查看子字段

`seconds`number必填

会话累计时长（秒）。qwen-audio-4-live 的 `seconds = active_seconds + paused_seconds`。计费规则见[模型调用计费](../../../model-user-guide/test-1/model-pricing.md#qwen-audio-live-pricing)。

qwen-audio-3.1-live 的计费时长至少为 3 秒，超过 3 秒时按实际会话时长计费。

`active_seconds`number4-Live 必填

累计正常时长（秒）。未进入待机时等于 `seconds`。

`paused_seconds`number4-Live 必填

累计待机时长（秒）。从 `session.paused` 计至 `session.resumed` 或会话关闭，未进入待机时为 0。

`context_window`object可选

上下文使用情况。

<a id="accordion-查看子字段-20"></a>

查看子字段

`usage_ratio`number可选

Token 用量除以上下文上限。该比例可能滞后，不能用于计算费用。

<a id="code-block-22"></a>

```json
{
  "type": "session.usage.updated",
  "event_id": "evt_usage",
  "usage": {
    "seconds": 32.5,
    "active_seconds": 28.5,
    "paused_seconds": 4
  },
  "context_window": {
    "usage_ratio": 0.12
  }
}
```

<a id="session-closed"></a>

<a id="live-session-closed"></a>

## session.closed

会话已结束。停止发送事件并释放资源。需要继续对话时，建立新连接并初始化会话。

`type`string必填

事件类型，固定为 `session.closed`。

`event_id`string必填

服务端事件 ID。

`reason`string必填

关闭原因。可能为 `close_requested`、`expired`、`content`、`remote_hangup`、`error` 或 `connection_lost`。

`session`object必填

会话关闭时返回的配置快照。

<a id="accordion-查看子字段-21"></a>

查看子字段

`id`string随快照返回

业务会话 ID。

`object`string随快照返回

会话对象类型。

`status`string随快照返回

快照中的状态可能仍为 `active`。以 `session.closed` 事件判断会话已关闭。

`model`string随快照返回

会话结束时的模型配置。

`usage`object必填

会话结束时的最终用量。

<a id="accordion-查看子字段-22"></a>

查看子字段

`seconds`number必填

会话累计时长（秒）。qwen-audio-4-live 的 `seconds = active_seconds + paused_seconds`。计费规则见[模型调用计费](../../../model-user-guide/test-1/model-pricing.md#qwen-audio-live-pricing)。

qwen-audio-3.1-live 的计费时长至少为 3 秒，超过 3 秒时按实际会话时长计费。

`active_seconds`number4-Live 必填

累计正常时长（秒）。未进入待机时等于 `seconds`。

`paused_seconds`number4-Live 必填

累计待机时长（秒）。从 `session.paused` 计至 `session.resumed` 或会话关闭，未进入待机时为 0。

<a id="code-block-23"></a>

```json
{
  "type": "session.closed",
  "event_id": "evt_closed",
  "reason": "close_requested",
  "session": {
    "id": "sess_demo",
    "object": "realtime.session",
    "status": "active",
    "model": "beta"
  },
  "usage": {
    "seconds": 45.8,
    "active_seconds": 41.8,
    "paused_seconds": 4
  }
}
```

<a id="error"></a>

<a id="live-error"></a>

## error

按 `error.code` 和 `error.param` 定位问题。可恢复错误可在当前连接修正。发生致命错误时，服务发送 `error` 并通过 `session.closed` 返回 `reason=error`。传输中断时可能收不到关闭回执，需重新连接并初始化会话。

`type`string必填

事件类型，固定为 `error`。

`event_id`string必填

服务端事件 ID。

`error`object必填

错误详情。

<a id="accordion-查看子字段-23"></a>

查看子字段

`type`string必填

`invalid_request_error` 或 `server_error`。

`code`string必填

错误码。例如 `invalid_session_configuration` 或 `invalid_event_state`。

`message`string必填

错误说明。

`param`string可选

与错误关联的参数路径，例如 `session.voice`。

`event_id`string可选

对应客户端请求的 `event_id`。

<a id="code-block-24"></a>

```json
{
  "type": "error",
  "event_id": "evt_server_error",
  "error": {
    "type": "invalid_request_error",
    "code": "invalid_session_configuration",
    "message": "Invalid session configuration",
    "param": "session.voice",
    "event_id": "evt_update_client"
  }
}
```
