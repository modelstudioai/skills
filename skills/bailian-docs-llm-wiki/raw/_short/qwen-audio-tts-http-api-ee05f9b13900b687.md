---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api
---

# Qwen-Audio-TTS HTTP API

将文本合成为音频，获取完整音频文件链接或通过 SSE 接收音频块。

<a id="fe508c8badxjg"></a>

> **说明**
>
> 将 `{WorkspaceId}` 替换为[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)，并将环境变量 `DASHSCOPE_API_KEY` 设为该地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。 各模型支持地域请参见[非实时语音合成](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md#4a43cc1bb7kxg)。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

POST`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

POST`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

POST`https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`

<a id="请求头"></a>

<a id="f5b7af17168sz"></a>

## 请求头

`Authorization`string必填

使用与请求地址对应的 API Key，格式为 `Bearer <API Key>`。

`Content-Type`string必填

请求参数的媒体类型，固定为`application/json`。

`X-DashScope-SSE`string可选

选择接收音频的方式。

-   省略此请求头：合成结束后一次返回 JSON。
-   `enable`：通过 SSE 流式返回合成结果。

<a id="请求参数"></a>

<a id="2a1c410015otp"></a>

## 请求参数

`model`string必填

语音合成模型 ID。

`input`object必填

输入参数对象。

使用 qwen-audio-4-tts 时，将 `speaker_timbre`、`speaker_prosody`、`speech_mode` 和 `duration` 放在 `input` 中。

`text`string必填

待合成文本。可直接传入纯文本。传入 SSML 文本时，将 `enable_ssml` 设为 `true`。

使用 qwen-audio-4-tts 时，在文本中用 `<strong>` 和 `</strong>` 包裹需要重读的词语。例如，`我说的是<strong>明天</strong>下午三点。`

朗读中文数学公式时，可用一对 `$` 将 LaTeX 公式嵌入文本，无需额外设置参数。例如，`$\frac{2}{7}$` 读作“七分之二”。在 JSON 字符串中，反斜杠需写成 `\\`。分数和根式的写法见[LaTeX 标签与符号](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#sl02_symbols_h3)。

`voice`string必填

指定 `model` 合成时使用的音色 ID。

qwen-audio-4-tts 支持系统音色和[复刻音色](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-cloning-user-guide.md#vc01_scope_h2)。复刻音色支持音色与韵律解耦，可通过 `speaker_timbre` 指定音色，通过 `speaker_prosody` 指定韵律。使用该功能时，仍需传入 `voice`，建议与 `speaker_timbre` 保持一致。

-   系统音色：从[音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)中选择与 `model` 匹配的音色。
-   自定义音色：填入[音色复刻](voice-clone-design-http-api-b6a5abbe2d5d2730.md)或[音色设计](../model-api-reference/voice-customization-api-directory/voice-design-api-references.md)返回的音色 ID。`model` 必须与创建音色时指定的目标模型一致。

<a id="qwen-tts4-controls"></a>

`speaker_timbre`string可选

指定用于控制声音特征的复刻音色 ID，仅适用于 qwen-audio-4-tts。省略时沿用 `voice` 的音色特征。仅限复刻音色之间组合，不能与系统音色混用。

`speaker_prosody`string可选

指定用于控制说话风格、语调和节奏的复刻音色 ID，仅适用于 qwen-audio-4-tts。省略时沿用 `voice` 的韵律。仅限复刻音色之间组合，不能与系统音色混用。

`speech_mode`string可选

韵律模式，仅适用于 qwen-audio-4-tts。

-   `prosody`（默认）：韵律美化模式，提升合成语音的自然度和流畅度。系统音色仅支持此模式。
-   `similarity`：相似度优先模式，尽量保留参考音频的说话风格、语调和节奏。仅适用于复刻音色。

以下 `input` 片段使用 A 的音色和 B 的韵律。请将 `voice_A` 和 `voice_B` 替换为 qwen-audio-4-tts 的两个复刻音色 ID。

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

音频编码格式。可选 `mp3`、`pcm`、`wav`、`opus`。

`sample_rate`integer可选

音频采样率（Hz）。可选 8000、12000、16000、22050、24000、44100、48000。

> **说明**
>
> 当 `format` 为 `opus` 时，采样率仅支持 8000、12000、16000、24000 和 48000 Hz。

`bit_rate`integer可选

> **说明**
>
> 仅在 `format` 为 `opus` 时生效。

音频码率（kbps），取值范围 \[6, 510\]。

默认值：`32`

`volume`integer可选

音量，取值范围 \[0, 100\]。

默认值：`50`

`rate`float可选

语速，取值范围 \[0.5, 2.0\]。

默认值：`1.0`

`pitch`float可选

音调，取值范围 \[0.5, 2.0\]。

默认值：`1.0`

`enable_ssml`boolean可选

使用 SSML 时，将 `enable_ssml` 设为 `true`。支持的模型、音色与标签见[SSML](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#sl01_constraint_h3)。

`word_timestamp_enabled`boolean可选

> **说明**
>
> 仅适用于流式输出。

是否返回字级时间戳。设为 `true` 时，可从 `output.sentence.words` 读取每个字的起止时间。复刻音色支持此功能。使用系统音色时，请在[音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md)中查看所选音色是否支持时间戳。

默认值：`false`

`seed`integer可选

生成时使用的随机数种子，用于控制合成结果的随机性。在模型版本、文本、音色及其他参数均相同的前提下，使用相同的 `seed` 有助于获得相近的合成结果，但不保证结果完全一致。由于模型推理具有非确定性，合成音频的时长可能存在差异。 取值范围：\[0, 65535\]。

默认值：`0`

`language_hints`array\[string\]可选

指定语音合成的目标语言或方言。

每次传入一个语种或方言代号，数组中只有第一个元素生效。

当数字、缩写、符号的读法不符合预期，或小语种文本读得不自然时，可用此参数提示模型按哪种语言朗读。

例如，英文文本中的 `@` 需要读作“at”时，可传 `["en"]`。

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
    

使用复刻音色时，仍应按待合成文本选择目标语言。若需设置复刻样本音频的语言，请在[创建复刻音色](voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-create)时指定。

`instruction`string可选

设置指令，用于控制情感、语气、角色和表达风格等。适用模型、音色与写法参见[指令控制](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md#nrt_instruct_h3)。

`enable_aigc_tag`boolean可选

是否在 WAV、MP3、Opus 音频中嵌入 AIGC 隐性标识。

默认值：`false`

`aigc_propagator`string可选

> **说明**
>
> 仅在 `enable_aigc_tag` 为 `true` 时生效。

隐性标识的 `ContentPropagator` 字段，用于标识传播者。

默认值：阿里云 UID

`aigc_propagate_id`string可选

> **说明**
>
> 仅在 `enable_aigc_tag` 为 `true` 时生效。

隐性标识的 `PropagateID` 字段，用于标识本次传播行为。

默认值：本次请求的 Request ID

`hot_fix`object可选

为特定词语调整读法。需要纠正发音时，可为原词指定拼音；需要改读其他文本时，可在合成前替换原词。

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

`pronunciation`array\[object\]可选

为词语指定拼音读法，以键值对表示原词和拼音。

`replace`array\[object\]可选

在合成前替换文本，以键值对表示原词和替换文本。

`enable_llm_tn`boolean可选

是否启用智能文本规范化。默认值为 `true`。

-   `true`：使用大模型根据上下文判断数字、单位等的含义，选择合适的读法。开启后，首段音频（首包）的返回时间会延长。
-   `false`：不使用大模型进行文本规范化。

**示例**

-   输入：请把 305 份资料送到 305 号会议室。
-   读法：请把三百零五份资料送到三零五号会议室。

`enable_markdown_filter`boolean可选

是否启用 Markdown 过滤。启用后，服务会在合成前将 Markdown 转换成适合朗读的文本。

默认值：`false`

<a id="响应参数"></a>

<a id="0e1c44902ea1e"></a>

## 响应参数

`request_id`string

本次请求的唯一标识。

`output`object

合成结果。流式调用时，将每个 SSE 事件 `data:` 行中的内容解析为 JSON，再读取其中的 `output` 对象。

`finish_reason`string

合成任务的停止原因。

-   `"null"`：合成进行中。
-   `"stop"`：合成任务正常结束。流式调用收到此值后即可停止读取事件。

`type`string

> **说明**
>
> 仅在流式响应的句子事件中返回。

句子级合成事件的类型。根据取值处理当前句子的文本或音频。

-   `sentence-begin`：开始合成当前句子，可从 `output.original_text` 读取待合成的句子文本。
-   `sentence-synthesis`：返回当前句子的一个音频块，数据位于本事件的 `output.audio.data` 中。同一句的音频可能分多次返回。
-   `sentence-end`：当前句子合成结束，返回句子文本和截至此时的累计用量 `usage`。此时应继续接收事件，直到 `output.finish_reason` 为 `"stop"`。

`original_text`string

用户输入文本切分后的句子内容；最后一句可能没有此字段。

`sentence`object

句子信息。

`index`integer

句子编号，从 0 开始。

`words`array\[object\]

句子中的字及其时间戳信息。

`text`string

字。

`begin_index`integer

字在句子中的开始位置，从 0 开始。

`end_index`integer

字在句子中的结束位置，从 1 开始。

`begin_time`integer

字对应音频的开始时间戳（毫秒）。

`end_time`integer

字对应音频的结束时间戳（毫秒）。

`audio`object

合成音频对象。

`data`string

流式合成时，每个 `sentence-synthesis` 事件在此字段中返回一个 Base64 编码的音频块。逐块解码后，将得到的字节按接收顺序追加到同一个音频文件。

非流式响应中此字段为空，可通过 `output.audio.url` 下载完整音频。

`url`string

完整音频文件的 URL，有效期 24 小时。

`id`string

合成音频的标识。

`expires_at`integer

`url` 的过期时间戳。

`usage`object

<a id="usage-fields"></a>

用量随合成进度累计。流式调用以最后一个事件的用量为准，不要将各事件的用量相加。

> **说明**
>
> -   qwen-audio-3.1-tts-flash：按输入和输出 Token 计费，用量分别对应 `input_tokens` 和 `output_tokens`，合计见 `total_tokens`。
> -   qwen-audio-3.1-tts-plus：按字符计费（`characters`），同时返回上述 Token 统计字段。
> -   qwen-audio-4-tts、qwen-audio-3.0-tts-plus、qwen-audio-3.0-tts-flash：按字符计费（`characters`）。

`input_tokens`integer

本次调用消耗的输入 Token 数。

`output_tokens`integer

本次调用消耗的输出 Token 数。

`total_tokens`integer

本次调用消耗的总 Token 数，等于 `input_tokens` 与 `output_tokens` 之和。

`characters`integer

累计字符数。

<a id="sec-tabs-2"></a>

<a id="非流式"></a>

<a id="非流式-h4"></a>

#### 非流式

<a id="code-block-3"></a>

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data '{
  "model": "qwen-audio-4-tts",
  "input": {
    "text": "欢迎使用百炼语音合成。",
    "voice": "longanhuan_v4",
    "format": "wav",
    "sample_rate": 24000
  }
}'
```

<a id="code-block-4"></a>

```json
{
  "output": {
    "audio": {
      "data": "",
      "id": "audio_12d7e9ec-c0c5-9664-b38b-29dabe1f7bb0",
      "expires_at": 1795794025,
      "url": "https://example.com/output.wav"
    },
    "finish_reason": "stop"
  },
  "usage": {
    "input_tokens": 11,
    "output_tokens": 28,
    "total_tokens": 39,
    "characters": 21
  },
  "request_id": "12d7e9ec-c0c5-9664-b38b-29dabe1f7bb0"
}
```

<a id="流式-sse"></a>

<a id="流式-sse-h4"></a>

#### 流式（SSE）

<a id="code-block-5"></a>

```bash
curl --no-buffer "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: enable" \
  --data '{
  "model": "qwen-audio-4-tts",
  "input": {
    "text": "欢迎使用百炼语音合成。",
    "voice": "longanhuan_v4",
    "format": "wav",
    "sample_rate": 24000
  }
}'
```

<a id="code-block-6"></a>

```text
event:result
data:{"output":{"type":"sentence-begin","original_text":"欢迎使用百炼语音合成。","normalized_text":"欢迎使用百炼语音合成。","audio":{"data":"","id":"audio_e0fa6dd4-0efc-98e1-9479-55bb28619f14","expires_at":1795794066},"finish_reason":"null","sentence":{"index":0,"words":[]}},"request_id":"e0fa6dd4-0efc-98e1-9479-55bb28619f14"}

event:result
data:{"output":{"type":"sentence-synthesis","audio":{"data":"<base64 audio chunk>","id":"audio_e0fa6dd4-0efc-98e1-9479-55bb28619f14","expires_at":1795794066},"finish_reason":"null","sentence":{"index":0,"words":[]}},"request_id":"e0fa6dd4-0efc-98e1-9479-55bb28619f14"}

event:result
data:{"output":{"type":"sentence-end","original_text":"欢迎使用百炼语音合成。","normalized_text":"欢迎使用百炼语音合成。","audio":{"data":"","id":"audio_e0fa6dd4-0efc-98e1-9479-55bb28619f14","expires_at":1795794066},"finish_reason":"null","sentence":{"index":0,"words":[]}},"usage":{"input_tokens":11,"output_tokens":28,"total_tokens":39,"characters":21},"request_id":"e0fa6dd4-0efc-98e1-9479-55bb28619f14"}

event:result
data:{"output":{"audio":{"data":"","id":"audio_e0fa6dd4-0efc-98e1-9479-55bb28619f14","expires_at":1795794066,"url":"https://example.com/output.wav"},"finish_reason":"stop"},"usage":{"input_tokens":11,"output_tokens":28,"total_tokens":39,"characters":21},"request_id":"e0fa6dd4-0efc-98e1-9479-55bb28619f14"}
```
