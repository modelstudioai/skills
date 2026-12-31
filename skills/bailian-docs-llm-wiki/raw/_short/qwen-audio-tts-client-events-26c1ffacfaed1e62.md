---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events
---

# Qwen-Audio-TTS客户端事件

Qwen-Audio-TTS 客户端事件参考，介绍 run-task、continue-task、finish-task 的字段、发送顺序及对应服务端事件。

<a id="事件交互流程"></a>

## 事件交互流程

1.  发送 [run-task](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#run-task) 启动并配置任务，等待 [task-started](qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md#task-started)。
2.  收到 `task-started` 后，通过 [continue-task](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#continue-task) 发送文本，同时接收 [result-generated](qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md#result-generated) 和合成音频。
3.  文本全部发送完毕后，发送 [finish-task](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#finish-task)，继续接收剩余结果和音频，直到收到 [task-finished](qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md#task-finished)；任务失败时返回 [task-failed](qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md#task-failed)。

`result-generated` 返回句子元信息，音频数据通过独立通道传输：WebSocket 使用二进制帧，AOQ 使用 Audio Track。连接、鉴权和音频传输方式请参见 [WebSocket API](qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) 或 [AOQ 接入](../model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)。

<a id="run-task"></a>

<a id="h3runtask"></a>

## run-task

建立连接后，客户端立即发送 `run-task` 事件，启动语音合成任务并设置模型、音色、采样率等参数。

> **重要**
>
> **收到 `task-started` 后才能发送 `continue-task`。** `run-task` 只用于启动和配置任务，待合成文本通过 `continue-task` 发送。

`header`object必填

`action`string必填

指令类型，固定为 `run-task`。

`task_id`string必填

客户端生成的任务 ID（UUID 格式），用于关联后续事件。和后续 `continue-task`、`finish-task` 中的 `task_id` 保持一致。

`streaming`string必填

固定为 `duplex`

`payload`object必填

`task_group`string必填

任务组，固定为 `audio`。

`task`string必填

任务类型，固定为 `tts`。

`function`string必填

功能类型，固定为 `SpeechSynthesizer`。

`model`string必填

模型名称。

`parameters`object必填

语音合成参数。

`text_type`string必填

固定为 `PlainText`。

`voice`string必填

语音合成所使用的音色。

qwen-audio-4-tts 支持系统音色和[复刻音色](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#vc01_scope_h2)。复刻音色支持音色与韵律解耦，可通过 `speaker_timbre` 指定音色，通过 `speaker_prosody` 指定韵律。使用该功能时，仍需传入 `voice`，建议与 `speaker_timbre` 保持一致。

-   **系统音色**：参见[Qwen-Audio-TTS音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)
-   **复刻音色**：通过音色复刻功能定制
-   **音色设计音色**：通过音色设计功能定制

<a id="qwen-tts4-controls"></a>

`speaker_timbre`string可选

指定用于控制声音特征的复刻音色 ID，仅适用于 qwen-audio-4-tts。省略时沿用 `voice` 的音色特征。仅限复刻音色之间组合，不能与系统音色混用。

`speaker_prosody`string可选

指定用于控制说话风格、语调和节奏的复刻音色 ID，仅适用于 qwen-audio-4-tts。省略时沿用 `voice` 的韵律。仅限复刻音色之间组合，不能与系统音色混用。

`speech_mode`string可选

韵律模式，仅适用于 qwen-audio-4-tts。

-   `prosody`（默认）：韵律美化模式，提升合成语音的自然度和流畅度。系统音色仅支持此模式。
-   `similarity`：相似度优先模式，尽量保留参考音频的说话风格、语调和节奏。仅适用于复刻音色。

以下 `parameters` 片段使用 A 的音色和 B 的韵律。请将 `voice_A` 和 `voice_B` 替换为 qwen-audio-4-tts 的两个复刻音色 ID。

<a id="code-block"></a>

```json
{
  "voice": "voice_A",
  "speaker_timbre": "voice_A",
  "speaker_prosody": "voice_B",
  "speech_mode": "similarity"
}
```

`duration`number可选

整个任务的目标音频时长，仅适用于 qwen-audio-4-tts。单位为秒，支持小数。取值大于 0 且不超过 60。传入 `0` 等同于不指定时长。建议设为自然朗读时长的 0.5 到 2 倍，超出该范围可能导致内容失真或时长偏离目标。设置 `rate` 后，模型先按目标时长合成，再调整语速。

`format`string可选

音频编码格式。

取值范围：

-   `pcm`
-   `wav`
-   `mp3`
-   `opus`

`sample_rate`integer可选

音频采样率（Hz）。

取值范围：8000, 16000, 22050, 24000, 44100, 48000。

`volume`integer可选

音量。

默认值：50。

取值范围：\[0, 100\]。

`rate`float可选

语速。

默认值：1.0。

取值范围：\[0.5, 2.0\]。

`pitch`float可选

音调。

默认值：1.0。

取值范围：\[0.5, 2.0\]。

`bit_rate`integer可选

音频码率（kbps）。音频格式为`mp3`或`opus`时，支持通过`bit_rate`参数调整码率。

默认值：32。

取值范围：\[6, 510\]。

`enable_ssml`boolean可选

是否开启 SSML 功能。

默认值：`false`。

> **说明**
>
> 设为 `true` 后，仅允许发送一次 `continue-task` 指令。

SSML 的使用限制（支持的模型、音色和接口），请参见[使用限制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#sl01_constraint_h3)。

`word_timestamp_enabled`boolean可选

是否开启字级别时间戳。

默认值：`false`。

> **说明**
>
> 仅在流式输出模式下可用。支持复刻音色；支持的系统音色请参见[Qwen-Audio-TTS音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)。

`seed`integer可选

生成时使用的随机数种子，用于控制合成结果的随机性。在模型版本、文本、音色及其他参数均相同的前提下，使用相同的 `seed` 有助于获得相近的合成结果，但不保证结果完全一致。由于模型推理具有非确定性，合成音频的时长可能存在差异。

默认值0。

取值范围：\[0, 65535\]。

`language_hints`array\[string\]可选

指定语音合成的目标语言或方言。

每次传入一个语种或方言代号，数组中只有第一个元素生效。

当数字、缩写、符号等朗读方式或者小语种合成效果不符合预期时使用，例如：

-   数字朗读方式不符合预期，“hello, this is 110”读成“hello, this is one one zero”而非“hello, this is 幺幺零”
-   符号朗读不准确，“@”读成“艾特”而非“at”
-   小语种合成效果差，合成不自然

设置方式：

-   qwen-audio-4-tts：从[语言、方言和口音](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts4-languages)中选择代码，例如 `["zh-sh"]` 表示上海话。
    
-   qwen-audio-3.1-tts-flash、qwen-audio-3.1-tts-plus、qwen-audio-3.0-tts-flash、qwen-audio-3.0-tts-plus：
    
    <a id="accordion-语种取值范围"></a>
    
    语种取值范围
    
    -   `zh`：中文
        
    -   `en`：英语
        
    -   `fr`：法语
        
    -   `de`：德语
        
    -   `ja`：日语
        
    -   `ko`：韩语
        
    -   `ru`：俄语
        
    -   `pt`：葡萄牙语
        
    -   `th`：泰语
        
    -   `id`：印尼语
        
    -   `vi`：越南语
        
    -   `es`：西班牙语
        
    -   `it`：意大利语
        
    -   `ms`：马来西亚语
        
    -   `fil`：菲律宾语
        
    -   `ar`：阿拉伯语
        
    -   `other`：其他语种（适用于 qwen-audio-3.1-tts-flash）
        
        保加利亚语、荷兰语、匈牙利语、罗马尼亚语、丹麦语、克罗地亚语、希腊语、捷克语、挪威语、瑞典语、印地语、斯洛伐克语、芬兰语、乌尔都语、塞尔维亚语、墨西哥西班牙语、立陶宛语、拉脱维亚语、土耳其语、波斯语、希伯来语、蒙古语、斯洛文尼亚语、阿塞拜疆语、波兰语、加泰罗尼亚语、高棉语、巴西葡萄牙语、老挝语、格鲁吉亚语、南非荷兰语、尼泊尔语、白俄罗斯语、马拉雅拉姆语、卢森堡语、阿尔巴尼亚语、泰米尔语、僧伽罗语、泰卢固语、爱沙尼亚语、宿务语、波斯尼亚语、缅甸语、亚美尼亚语、拉丁语、冰岛语、马耳他语、斯瓦希里语、哈萨克语、塞舌尔克里奥尔语、乌克兰语。
        
    
    <a id="accordion-方言取值范围"></a>
    
    方言取值范围
    
    适用于 qwen-audio-3.1-tts-flash 的[多语种与方言音色](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts31-multilingual)。具体支持的方言以所选音色为准。
    
    -   广东话：`zh-yue`
    -   东北话：`zh-ne`
    -   甘肃话：`zh-gs`
    -   贵州话：`zh-gz`
    -   河南话：`zh-ha`
    -   河北话：`zh-he`
    -   湖北话：`zh-hb`
    -   湖南话：`zh-hn`
    -   宁夏话：`zh-nx`
    -   陕西话：`zh-sx`
    -   山西话：`zh-shan`
    -   山东话：`zh-sd`
    -   青岛话：`zh-qd`
    -   四川话：`zh-sc`
    -   重庆话：`zh-cq`
    -   云南话：`zh-yn`
    -   江西话：`zh-jx`
    -   浙江话：`zh-zj`
    -   宁波话：`zh-nb`
    -   上海话：`zh-sh`
    
    例如，合成上海话时，设置 `"language_hints": ["zh-sh"]`。
    
    同时使用 `instruction` 时，可用它控制语气或情感，不要再指定语种或方言。
    

> **说明**
>
> 此参数用于指定语音合成的目标语言，该设置与音色复刻时的样本音频的语种无关。如需设置复刻任务的源语言，请参见[音色复刻API参考](voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-create)。

`instruction`string可选

设置指令，用于控制情感、语气、角色和表达风格等。具体使用说明请参见[指令控制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#12884a10929p9)。

`enable_aigc_tag`boolean可选

是否在生成的音频中添加AIGC隐性标识。设置为`true`时，会将隐性标识嵌入到支持格式（`wav`/`mp3`/`opus`）的音频中。

默认值：`false`。

`aigc_propagator`string可选

设置AIGC隐性标识中的 `ContentPropagator` 字段，用于标识内容的传播者。仅在 `enable_aigc_tag` 为 `true` 时生效。

默认值：阿里云UID。

`aigc_propagate_id`string可选

设置AIGC隐性标识中的 `PropagateID` 字段，用于唯一标识一次具体的传播行为。仅在 `enable_aigc_tag` 为 `true` 时生效。

默认值：本次语音合成请求Request ID。

`hot_fix`object可选

文本热修复配置，用于自定义指定词语的发音或对待合成文本进行替换。

参数介绍：

-   `pronunciation`：自定义发音。指定词语的拼音标注，用于纠正默认发音不准确的情况。
-   `replace`：文本替换。在语音合成前将指定词语替换为目标文本，替换后的文本将作为实际合成内容。

以下示例用拼音标注中文词语的发音，并替换待合成文本。

<a id="code-block-2"></a>

```json
{
  "hot_fix": {
    "pronunciation": [
      {
        "天气": "tian1 qi4"
      }
    ],
    "replace": [
      {
        "今天": "金天"
      }
    ]
  }
}
```

`enable_llm_tn`boolean可选

是否启用智能文本规范化。默认值为 `true`。

-   `true`：使用大模型根据上下文判断数字、单位等的含义，选择合适的读法。开启后，首段音频（首包）的返回时间会延长。
-   `false`：不使用大模型进行文本规范化。

**示例**

-   输入：请把 305 份资料送到 305 号会议室。
-   读法：请把三百零五份资料送到三零五号会议室。

`enable_markdown_filter`boolean可选

是否启用 Markdown 过滤。启用后，服务会在合成前将 Markdown 转换成适合朗读的文本。

默认值：`false`。设为 `true` 启用。

`input`object必填

输入数据：固定为空对象 `{}`，待合成文本通过 `continue-task` 指令发送。

<a id="code-block-3"></a>

```json
{
  "header": {
    "action": "run-task",
    "task_id": "a39861ca-2fd0-4d6e-a75c-79aa66a5c2d6",
    "streaming": "duplex"
  },
  "payload": {
    "input": {},
    "task_group": "audio",
    "task": "tts",
    "function": "SpeechSynthesizer",
    "model": "qwen-audio-4-tts",
    "parameters": {
      "text_type": "PlainText",
      "voice": "longanhuan_v4",
      "format": "mp3",
      "sample_rate": 22050,
      "word_timestamp_enabled": true
    }
  }
}
```

<a id="code-block-4"></a>

```json
{
  "header": {
    "task_id": "a39861ca-2fd0-4d6e-a75c-79aa66a5c2d6",
    "task_uuid": "cc20c8fbbe9a4553be4e2efb2c37a913",
    "event": "task-started",
    "attributes": {}
  },
  "payload": {}
}
```

<a id="continue-task"></a>

<a id="h3continuetask"></a>

## continue-task

收到 `task-started` 后，客户端发送 `continue-task` 事件提交待合成文本。文本可一次性发送，也可分段按顺序发送。

`header`object必填

`action`string必填

指令类型，固定为 `continue-task`。

`task_id`string必填

任务 ID（UUID 格式），需要和 `run-task` 中的 `task_id` 保持一致。

`streaming`string必填

固定为 `duplex`。

`payload`object必填

`input`object必填

包含待合成文本。

`text`string必填

待合成文本。单次最多 20000 字符，累计最多 200000 字符。

使用 qwen-audio-4-tts 时，在文本中用 `<strong>` 和 `</strong>` 包裹需要重读的词语。例如，`我说的是<strong>明天</strong>下午三点。`

> **说明**
>
> 发送间隔不得超过 23 秒，否则连接超时。

<a id="code-block-5"></a>

```json
{
  "header": {
    "action": "continue-task",
    "task_id": "a39861ca-2fd0-4d6e-a75c-79aa66a5c2d6",
    "streaming": "duplex"
  },
  "payload": {
    "input": {
      "text": "你好，欢迎使用语音合成。"
    }
  }
}
```

<a id="code-block-6"></a>

```json
{
  "header": {
    "task_id": "a39861ca-2fd0-4d6e-a75c-79aa66a5c2d6",
    "event": "result-generated",
    "attributes": {
      "x-dashscope-inner-response-type": "ws"
    }
  },
  "payload": {
    "output": {
      "sentence": {
        "index": 0,
        "words": [
          {
            "text": "你",
            "begin_index": 0,
            "end_index": 1,
            "begin_time": 160,
            "end_time": 240
          },
          {
            "text": "好",
            "begin_index": 1,
            "end_index": 2,
            "begin_time": 240,
            "end_time": 560
          },
          {
            "text": "，欢",
            "begin_index": 2,
            "end_index": 3,
            "begin_time": 800,
            "end_time": 960
          },
          {
            "text": "迎",
            "begin_index": 3,
            "end_index": 4,
            "begin_time": 960,
            "end_time": 1120
          }
        ]
      },
      "type": "sentence-begin",
      "original_text": "你好，欢迎使用语音合成。",
      "normalized_text": "你好，欢迎使用语音合成"
    }
  }
}
```

<a id="finish-task"></a>

<a id="h3finishtask"></a>

## finish-task

所有文本发送完毕后，客户端立即发送 `finish-task` 事件，通知服务端文本发送完毕并请求结束任务。如需取消当前轮次的合成，可在 `input` 中将 `directive` 设为 `cancel`。

> **重要**
>
> **发送 `finish-task` 后，仍需接收剩余合成结果和音频，直到收到 `task-finished`。** 取消任务时，服务端停止输出后续音频并返回 `task-finished`。

`header`object必填

`action`string必填

指令类型，固定为 `finish-task`。

`task_id`string必填

任务 ID（UUID 格式），需要和 `run-task` 中的 `task_id` 保持一致。

`streaming`string必填

固定为 `duplex`

`payload`object必填

`input`object必填

任务输入。为空对象 `{}` 时表示正常结束任务；包含 `directive` 时可用于取消当前轮次的语音合成任务。

`directive`string可选

控制任务结束行为。当前仅支持取值为 `cancel`，表示取消当前轮次的语音合成任务，服务端会立即返回 `task-finished` 事件，且不会输出后续音频。

取消后，可在当前 WebSocket 连接上重新发起语音合成任务（发送新的 `run-task` 事件），无需重新建立连接。

<a id="sec-tabs"></a>

<a id="正常结束"></a>

<a id="正常结束-h4"></a>

#### 正常结束

<a id="code-block-7"></a>

```json
{
  "header": {
    "action": "finish-task",
    "task_id": "a39861ca-2fd0-4d6e-a75c-79aa66a5c2d6",
    "streaming": "duplex"
  },
  "payload": {
    "input": {}
  }
}
```

<a id="code-block-8"></a>

```json
{
  "header": {
    "task_id": "a39861ca-2fd0-4d6e-a75c-79aa66a5c2d6",
    "event": "task-finished",
    "attributes": {
      "x-dashscope-inner-response-type": "ws"
    }
  },
  "payload": {
    "output": {},
    "usage": {
      "input_tokens": 11,
      "output_tokens": 30,
      "total_tokens": 41,
      "characters": 22
    }
  }
}
```

<a id="取消任务"></a>

<a id="取消任务-h4"></a>

#### 取消任务

<a id="code-block-9"></a>

```json
{
  "header": {
    "action": "finish-task",
    "task_id": "8dc46e0b-080a-4a40-bd6a-91d329221de1",
    "streaming": "duplex"
  },
  "payload": {
    "input": {
      "directive": "cancel"
    }
  }
}
```

<a id="code-block-10"></a>

```json
{
  "header": {
    "task_id": "8dc46e0b-080a-4a40-bd6a-91d329221de1",
    "event": "task-finished",
    "attributes": {
      "x-dashscope-inner-response-type": "ws"
    }
  },
  "payload": {
    "output": {}
  }
}
```
