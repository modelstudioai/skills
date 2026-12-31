---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events
---

# Qwen-Audio-Live 客户端事件

配置会话、发送音频并回传任务结果。

通过控制 WebSocket 发送 JSON 事件。连接和鉴权见 [WebSocket 接入](qwen-audio-live-websocket-access.md)。

<a id="session-update"></a>

<a id="live-session-update"></a>

## session.update

发送此事件可配置会话，包括对话指令、音频传输方式和任务委派模式。省略 `session.transport` 时，音频通过控制 WebSocket 收发。服务通过 [`session.updated`](qwen-audio-live-server-events.md#live-session-updated) 确认配置已生效。仅用 WebSocket 时，收到确认后即可发送音频。使用 WebRTC 或 AOQ 时，还需等待媒体连接就绪。

`type`string必填

事件类型，固定为 `session.update`。

`event_id`string必填

客户端事件 ID。非空，最长 128 字符。

`session`object必填

会话配置。

<a id="accordion-查看子字段"></a>

查看子字段

`model`string条件必填

根据连接地址中的服务型号设置会话参数。

-   qwen-audio-4-live：可选。默认 `beta`，也可选 `alpha`。使用 `beta` 时，模型根据对话上下文判断停顿和插话时机。
-   qwen-audio-3.1-live：必填，取值为 qwen-audio-4.0-realtime-preview。如需开启全双工对话，将 `turn_detection.type` 设为 `duplex`。

`instructions`string可选

前台对话提示词。首次配置 qwen-audio-4-live 时，`client` 和 `responses` 模式默认使用内置人设和委派判断规则，自定义提示词会同时替换这两项。`none` 模式不注入委派规则，首次配置时省略该字段，前台不加载默认人设。

对于 qwen-audio-4-live，传入 `""` 会清空前台基础提示词。后续更新时省略该字段会保留当前配置。各模式的提示词示例见[编写提示词](../../../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-write-prompts)。

qwen-audio-3.1-live 首次配置时省略该字段会使用内置提示词。自定义提示词会替换内置提示词。

`modalities`array可选

输出模态。默认包含 `audio` 和 `text`。

<a id="live-session-voice"></a>

`voice`string可选

音色 ID。qwen-audio-4-live 默认使用知夏（`zhixia`）。qwen-audio-3.1-live 默认使用云舒（`yunshu`），推荐使用知夏。

qwen-audio-4-live 还可使用[复刻音色](../../../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#qal_vc_h3)。音色状态为 `OK` 后，在 `session.update` 中将 `voice` 设为创建音色时返回的 `voice_id`。

qwen-audio-4-live 仅在 `session.model` 为 `beta` 时支持下表中的全部 12 种系统音色。听澜、溪语和南川是 qwen-audio-4-live 新增的音色。

| 音色名称 | 音色 ID | 风格 |
| --- | --- | --- |
| 知夏 | `zhixia` | 亲切坦率、自然幽默 |
| 云舒 | `yunshu` | 从容知性、理性清晰 |
| 小满 | `xiaoman` | 明亮热情、开朗真诚 |
| 晚风 | `wanfeng` | 温柔体贴、耐心周到 |
| 青柚 | `qingyou` | 清爽坦率、条理清晰 |
| 破晓 | `poxiao` | 积极果敢、干脆利落 |
| 麦芽 | `maiya` | 好奇俏皮、幽默风趣 |
| 乌龙 | `wulong` | 老练诙谐、幽默从容 |
| 雪松 | `xuesong` | 沉稳笃定、温和包容 |
| 听澜 | `tinglan` | 善于倾听、细腻共情 |
| 溪语 | `xiyu` | 深入浅出、接话自然 |
| 南川 | `nanchuan` | 贴近生活、表达清晰 |

`input`array可选

qwen-audio-4-live 仅在首次 `session.update` 接受历史消息。按时间顺序提供，默认最多 128 条，合计不超过 1 MiB。省略或传 `[]` 表示无历史。历史消息不触发回复或工具调用，也不在回执中返回。初始化成功后再次提交会导致整次更新被拒绝。

<a id="accordion-查看子字段-2"></a>

查看子字段

`type`string必填

固定为 `message`。

`role`string必填

`user` 或 `assistant`。

`content`array必填

非空数组。用户消息中每一项的 `type` 为 `input_text`，助手消息为 `output_text`。每项的 `text` 至少包含一个非空白字符。

`wake_policy`object条件必填

qwen-audio-4-live 的语音唤醒策略，仅首次配置时可设置。传入 `idle_timeout_s` 时必须同时传入此对象。单独设置策略不保证启用待机。

<a id="accordion-查看子字段-3"></a>

查看子字段

`type`string可选

仅支持 `speech`（默认），由用户语音唤醒。

`vad_threshold`number可选

待机期间的语音检测阈值，取值范围为 0～1，默认 0.5。值越小越灵敏，值越大越不易被环境噪声唤醒。

`idle_timeout_s`integer可选

空闲超时（秒），取 5～60 的整数。qwen-audio-4-live 仅首次配置时可设置。空闲达到设定时长且可以安全暂停时进入待机。若服务端开启了自动待机，可补齐默认唤醒策略和 10 秒超时。首次配置成功后两项均不可修改，是否启用以 [session.updated](qwen-audio-live-server-events.md#live-session-updated) 是否同时返回两项为准。

`turn_detection`object可选

轮次检测配置。

<a id="accordion-查看子字段-4"></a>

查看子字段

`type`string必填

调用 qwen-audio-3.1-live 时，`duplex` 需搭配 qwen-audio-4.0-realtime-preview。qwen-audio-4-live 可省略 `turn_detection`。

`input_audio_format`string可选

输入格式。纯 WebSocket 使用 `pcm`，默认 16 kHz、单声道 PCM16LE。

`output_audio_format`string可选

输出格式。纯 WebSocket 使用 `pcm`，默认 24 kHz、单声道 PCM16LE。

`tools`array\[object\]可选

声明由应用执行的前台函数。默认为空数组。使用 qwen-audio-4-live 的 `client` 或 `responses` 模式时，系统会提供[委派工具](../../../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-prompts-client)。在 `none` 模式下，即使函数与内置委派工具同名，也通过 [`session.event`](qwen-audio-live-server-events.md#live-session-event) 下发普通函数调用。

<a id="accordion-查看子字段-5"></a>

查看子字段

`type`string

工具类型。自定义函数填 `function`。

`name`string

函数名。

`description`string

函数用途。

`parameters`object

使用 JSON Schema 描述函数参数。

<a id="accordion-查看子字段-6"></a>

查看子字段

`type`string

参数结构类型。对象填 `object`。

`properties`object

按参数名定义参数的类型和约束。键名由应用定义。

`required`array\[string\]

必填参数的名称列表。

`additionalProperties`boolean | object

控制是否允许传入未声明的参数。设为 `false` 时拒绝未声明参数。

`delegation`object必填

任务委派配置。qwen-audio-4-live 必须显式指定 `delegation.type`，旧字段 `task_control` 不生效。

<a id="accordion-查看子字段-7"></a>

查看子字段

`type`string必填

-   `none`：qwen-audio-4-live 关闭委派，不产生委派事件。仍可通过 `session.tools` 调用前台函数。
-   `client`：由应用处理任务，使用本次操作的 `delegation_id` 回传结果。
-   `responses`：由服务调用后台 Responses 模型，应用负责执行自定义函数。

`responses`object条件必填

仅 `type=responses` 时允许填写且必填。百炼将此处列出的配置传给后台模型。工具定义的格式见 [Responses API](../../qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

<a id="accordion-查看子字段-8"></a>

查看子字段

`model`string必填

处理委派任务的后台 Responses 模型 ID，例如 `qwen4-max`。

`instructions`string可选

后台任务提示词。

-   首次配置 qwen-audio-4-live 时，如果省略该字段，后台模型使用默认提示词。自定义提示词会完整替换默认提示词。传入 `""` 会清空后台基础提示词。后续更新时省略该字段会保留当前配置。参见 [Responses 模式的提示词](../../../model-user-guide/model-experience/speech-and-audio/speech-to-speech/qwen-audio-live.md#live-prompts-responses)。
-   使用 qwen-audio-3.1-live 时，如果省略该字段，百炼不提供内置的后台提示词。

`tools`array\[object\]可选

声明供后台模型使用的工具。使用 qwen-audio-4-live 时，系统会提供追问工具 `request_user_input`，无需重复声明。工具元素的结构由 `type` 决定。以下字段适用于自定义函数（`type` 为 `function`）。

<a id="accordion-查看子字段-9"></a>

查看子字段

`type`string

工具类型。自定义函数填 `function`。

`name`string

函数名。

`description`string

函数用途。

`parameters`object

使用 JSON Schema 描述函数参数。

<a id="accordion-查看子字段-10"></a>

查看子字段

`type`string

参数结构类型。对象填 `object`。

`properties`object

按参数名定义参数的类型和约束。键名由应用定义。

`required`array\[string\]

必填参数的名称列表。

`additionalProperties`boolean | object

控制是否允许传入未声明的参数。设为 `false` 时拒绝未声明参数。

`transport`object可选

省略或传空对象时使用 WebSocket。

<a id="accordion-查看子字段-11"></a>

查看子字段

`type`string条件必填

显式选择传输方式时填写。`websocket` 使用 WebSocket，`rtc` 使用 WebRTC，`aoq` 使用 AOQ。

`sdp`string条件必填

当 `type` 为 `rtc` 时必填。传入客户端生成的 Offer SDP。见 [WebRTC 接入](../../../_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

`aoq`object可选

AOQ 配置。

<a id="accordion-查看子字段-12"></a>

查看子字段

`ws_audio`boolean可选

是否通过 WebSocket 附加一份下行音频。默认 `false`。

<a id="sec-tabs"></a>

<a id="client-模式"></a>

<a id="client-模式-h4"></a>

#### Client 模式

<a id="code-block"></a>

```json
{
  "type": "session.update",
  "event_id": "evt_update_client",
  "session": {
    "model": "beta",
    "modalities": [
      "text",
      "audio"
    ],
    "delegation": {
      "type": "client"
    },
    "voice": "zhixia"
  }
}
```

<a id="responses-模式"></a>

<a id="responses-模式-h4"></a>

#### Responses 模式

<a id="code-block-2"></a>

```json
{
  "type": "session.update",
  "event_id": "evt_update_responses",
  "session": {
    "model": "beta",
    "modalities": [
      "text",
      "audio"
    ],
    "delegation": {
      "type": "responses",
      "responses": {
        "model": "qwen4-max"
      }
    },
    "voice": "zhixia"
  }
}
```

<a id="关闭委派"></a>

<a id="关闭委派-h4"></a>

#### 关闭委派

<a id="code-block-3"></a>

```json
{
  "type": "session.update",
  "event_id": "evt_none",
  "session": {
    "model": "beta",
    "voice": "zhixia",
    "delegation": {
      "type": "none"
    },
    "instructions": "你是口算陪练。用简短的中文回答，数数时逐个读出数字。听不清时请用户重复，不猜测题目。"
  }
}
```

<a id="session-input-audio-append"></a>

<a id="live-input-audio-append"></a>

## session.input\_audio.append

仅用 WebSocket 接入时，通过此事件发送一帧音频。使用 WebRTC 时，通过 WebRTC 媒体轨道发送音频。使用 AOQ 时，通过 AOQ 媒体连接发送音频。

`type`string必填

事件类型，固定为 `session.input_audio.append`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

`audio`string必填

Base64 编码的 16 kHz、16 位、单声道 PCM16LE。

<a id="code-block-4"></a>

```json
{
  "type": "session.input_audio.append",
  "audio": "AAAAAA=="
}
```

<a id="session-input-audio-mute"></a>

<a id="live-input-audio-mute"></a>

## session.input\_audio.mute

将输入静音。服务返回 `session.input_audio.muted`。

`type`string必填

事件类型，固定为 `session.input_audio.mute`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

<a id="code-block-5"></a>

```json
{
  "type": "session.input_audio.mute",
  "event_id": "evt_mute"
}
```

<a id="session-input-audio-unmute"></a>

<a id="live-input-audio-unmute"></a>

## session.input\_audio.unmute

恢复音频输入。服务返回 `session.input_audio.unmuted`。

`type`string必填

事件类型，固定为 `session.input_audio.unmute`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

<a id="code-block-6"></a>

```json
{
  "type": "session.input_audio.unmute",
  "event_id": "evt_unmute"
}
```

<a id="session-item-create"></a>

<a id="live-item-create"></a>

## session.item.create

输入用户文本，或回传前台函数结果。从 [session.event](qwen-audio-live-server-events.md#live-session-event) 的 `response.output_item.done` 读取 `function_call`，按 `call_id` 去重。回传 `function_call_output` 后无需发送 `response.create`。

`type`string必填

事件类型，固定为 `session.item.create`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

`item`object按用途填写

提交用户文本和回传函数结果时均需填写。用户文本在待机期间暂存，恢复后交给模型，无单独回执。

<a id="accordion-查看子字段-13"></a>

查看子字段

`type`string必填

填 `message` 或 `function_call_output`。

`role`string按类型填写

消息发送者的角色。下方的用户文本示例使用 `user`。

`content`array按类型填写

`message` 的内容。

<a id="accordion-查看子字段-14"></a>

查看子字段

`type`string必填

文本输入填 `input_text`。

`text`string必填

用户文本。

`call_id`string按类型填写

`function_call_output` 对应的前台函数调用 ID。

`output`string按类型填写

`function_call_output` 的字符串结果。

<a id="sec-tabs-2"></a>

<a id="回传函数结果"></a>

<a id="回传函数结果-h4"></a>

#### 回传函数结果

<a id="code-block-7"></a>

```json
{
  "type": "session.item.create",
  "event_id": "evt_function_result",
  "item": {
    "type": "function_call_output",
    "call_id": "call_stock",
    "output": "{\"stock\":7}"
  }
}
```

<a id="输入文本"></a>

<a id="输入文本-h4"></a>

#### 输入文本

<a id="code-block-8"></a>

```json
{
  "type": "session.item.create",
  "event_id": "evt_user_message",
  "item": {
    "role": "user",
    "type": "message",
    "content": [
      {
        "type": "input_text",
        "text": "请查询雨伞库存。"
      }
    ]
  }
}
```

<a id="session-thinking-append"></a>

<a id="live-thinking-append"></a>

## session.thinking.append

更新任务进度。服务返回 `session.thinking.appended`。

`type`string必填

事件类型，固定为 `session.thinking.append`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

`delegation_id`string必填

填写本连接上本次委派操作的 `delegation_id`。qwen-audio-4-live 的更新、查询和取消各有独立 ID，不填目标 ID。qwen-audio-3.1-live 使用 `session.delegation.created` 返回的 ID。

`content`string必填

任务进度。

`start_ms`number可选

开始时间，单位为毫秒。显式传入时间对时，回执原样返回。省略时，qwen-audio-4-live 按扣除待机时长后的活跃时间计算。

`end_ms`number可选

结束时间，单位为毫秒。与 `start_ms` 成对提供。两者须为有限非负数，结束时间不得早于开始时间。

<a id="code-block-9"></a>

```json
{
  "type": "session.thinking.append",
  "event_id": "evt_thinking",
  "delegation_id": "task_stock",
  "content": "正在查询库存。"
}
```

<a id="session-instruction-append"></a>

<a id="live-instruction-append"></a>

## session.instruction.append

提供需要用户补充的问题。服务返回 `session.instructions.appended`。

`type`string必填

事件类型，固定为 `session.instruction.append`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

`delegation_id`string必填

填写本连接上本次委派操作的 `delegation_id`。qwen-audio-4-live 的更新、查询和取消各有独立 ID，不填目标 ID。qwen-audio-3.1-live 使用 `session.delegation.created` 返回的 ID。

`task_id`string可选

qwen-audio-3.1-live 的兼容字段，通常省略。qwen-audio-4-live 无需填写。

`content`string必填

需要用户补充的信息。

`start_ms`number可选

开始时间，单位为毫秒。显式传入时间对时，回执原样返回。省略时，qwen-audio-4-live 按扣除待机时长后的活跃时间计算。

`end_ms`number可选

结束时间，单位为毫秒。与 `start_ms` 成对提供。两者须为有限非负数，结束时间不得早于开始时间。

<a id="code-block-10"></a>

```json
{
  "type": "session.instruction.append",
  "event_id": "evt_instruction",
  "delegation_id": "task_stock",
  "content": "请问要查哪种商品的库存？"
}
```

<a id="session-commentary-append"></a>

<a id="live-commentary-append"></a>

## session.commentary.append

回传本连接受理的任务结果，也可提交用户文本。服务返回 `session.commentary.appended`。

`type`string必填

事件类型，固定为 `session.commentary.append`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

`delegation_id`string任务回传时必填

填写本连接上本次委派操作的 `delegation_id`。qwen-audio-4-live 的更新、查询和取消各有独立 ID，不填目标 ID。qwen-audio-3.1-live 使用 `session.delegation.created` 返回的 ID。

`content`string可选

任务结果或用户文本。

`start_ms`number可选

开始时间，单位为毫秒。显式传入时间对时，回执原样返回。省略时，qwen-audio-4-live 按扣除待机时长后的活跃时间计算。

`end_ms`number可选

结束时间，单位为毫秒。与 `start_ms` 成对提供。两者须为有限非负数，结束时间不得早于开始时间。

`error`object条件必填

任务错误信息。响应[取消操作](qwen-audio-live-server-events.md#live-delegation-cancel)时，仅当所有目标都已停止才可省略。取消被拒绝、结果未知或仅部分成功时，必须同时传入 `error` 并用 `content` 说明情况。仅用文字说明失败会被视为全部取消成功。

<a id="sec-tabs-3"></a>

<a id="回传任务结果"></a>

<a id="回传任务结果-h4"></a>

#### 回传任务结果

<a id="code-block-11"></a>

```json
{
  "type": "session.commentary.append",
  "event_id": "evt_stock_result",
  "delegation_id": "task_stock",
  "content": "库存还有七把雨伞。"
}
```

<a id="取消被拒绝"></a>

<a id="取消被拒绝-h4"></a>

#### 取消被拒绝

<a id="code-block-12"></a>

```json
{
  "type": "session.commentary.append",
  "event_id": "evt_rejected",
  "delegation_id": "cancel_004",
  "content": "库存查询已完成，无法取消。",
  "error": {
    "outcome": "rejected"
  }
}
```

<a id="输入文本-2"></a>

<a id="输入文本-2-h4"></a>

#### 输入文本

<a id="code-block-13"></a>

```json
{
  "type": "session.commentary.append",
  "event_id": "evt_user_text",
  "content": "请查询雨伞库存。"
}
```

<a id="response-item-create"></a>

<a id="live-response-item-create"></a>

## response.item.create

主动发起后台任务时，先用此事件添加输入，再发送 `response.create`。自动委派的后台模型调用自定义函数时，通过此事件回传 `function_call_output`。结果收齐后后台继续推理，无需再发送 `response.create`。

`type`string必填

事件类型，固定为 `response.item.create`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

`item`object必填

后台输入。支持 `message` 和 `function_call_output`。

<a id="accordion-查看子字段-15"></a>

查看子字段

`type`string必填

输入项类型。

`role`string按类型填写

消息发送者的角色。下方的用户文本示例使用 `user`。

`content`array按类型填写

用户消息内容。

<a id="accordion-查看子字段-16"></a>

查看子字段

`type`string必填

文本输入填 `input_text`。

`text`string必填

用户文本。

`call_id`string

`function_call_output` 的函数调用 ID。使用后台事件返回的 `call_id`。

`output`string

`function_call_output` 的函数结果，格式为字符串。

<a id="sec-tabs-4"></a>

<a id="输入文本-3"></a>

<a id="输入文本-3-h4"></a>

#### 输入文本

<a id="code-block-14"></a>

```json
{
  "type": "response.item.create",
  "event_id": "evt_backend_item",
  "item": {
    "role": "user",
    "type": "message",
    "content": [
      {
        "type": "input_text",
        "text": "请查询雨伞库存。"
      }
    ]
  }
}
```

<a id="回传后台函数结果"></a>

<a id="回传后台函数结果-h4"></a>

#### 回传后台函数结果

<a id="code-block-15"></a>

```json
{
  "type": "response.item.create",
  "event_id": "evt_backend_output",
  "item": {
    "type": "function_call_output",
    "call_id": "call_stock_001",
    "output": "{\"stock\":7}"
  }
}
```

<a id="response-create"></a>

<a id="live-response-create"></a>

## response.create

应用通过此事件发起后台任务后，直接从 `response.event` 读取后台事件。只有前台模型自动委派任务时，服务才会发送 `session.delegation.created`。

`type`string必填

事件类型，固定为 `response.create`。

`event_id`string可选

客户端事件 ID。非空，最长 128 字符。

`response`object可选

传入后台生成配置。配置格式参见 [Responses API](../../qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)。

<a id="code-block-16"></a>

```json
{
  "type": "response.create",
  "event_id": "evt_backend_create"
}
```

<a id="session-close"></a>

<a id="live-session-close"></a>

## session.close

结束会话。服务返回 `session.closed`。

`type`string必填

事件类型，固定为 `session.close`。

`event_id`string必填

客户端事件 ID。非空，最长 128 字符。

<a id="code-block-17"></a>

```json
{
  "type": "session.close",
  "event_id": "evt_close"
}
```
