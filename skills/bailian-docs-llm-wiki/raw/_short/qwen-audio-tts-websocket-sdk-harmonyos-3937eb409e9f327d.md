---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos
---

# Qwen-Audio-TTS HarmonyOS SDK

使用 CosyVoice 时，请参见 [CosyVoice HarmonyOS SDK](cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md)。

<a id="前提条件"></a>

## 前提条件

1.  [获取与配置 API Key](../model-api-reference/preparations/get-api-key.md)。移动端应用请勿硬编码长期 API Key。建议由应用服务端[生成临时 API Key](../model-api-reference/more-about-models/generate-temporary-api-key.md)，再下发给客户端。
    
2.  [下载最新SDK整合包](../model-api-reference/more-about-models/sdk-selection-and-download.md)，解压后将 `entry/libs/neonui.har` 复制到应用工程的 `entry/libs` 目录，并在 `entry/oh-package.json5` 中添加依赖：
    

<a id="code-block"></a>

```json5
{
  "dependencies": {
    "neonui": "file:libs/neonui.har"
  }
}
```

<a id="快速开始"></a>

## 快速开始

使用DevEco Studio打开整合包中的示例工程。示例页面位于 `entry/src/main/ets/pages/dashscope/DashCosyVoiceStreamTtsPage.ets`。配置API Key后即可运行。

在示例代码中，将 `model` 设为 `qwen-audio-4-tts`，将 `voice` 设为 `longanhuan_v4`。示例使用北京地域。请将 `{WorkspaceId}` 替换为业务空间 ID，并使用该地域的 API Key。

<a id="qwen-audio-tts"></a>

<a id="示例代码"></a>

<a id="示例代码-2"></a>

### Qwen-Audio-TTS

<a id="code-block-2"></a>

```typescript
import { Constants, INativeStreamInputTtsCallback, NativeNui, StreamInputTtsEvent } from 'neonui';

const callback: INativeStreamInputTtsCallback = {
  onStreamInputTtsEventCallback: (event: StreamInputTtsEvent, taskId: string,
    sessionId: string, retCode: number, errorMsg: string,
    timestamp: string, allResponse: string): void => {
    if (event == StreamInputTtsEvent.STREAM_INPUT_TTS_EVENT_SYNTHESIS_COMPLETE) {
      // 合成完成。
    } else if (event == StreamInputTtsEvent.STREAM_INPUT_TTS_EVENT_TASK_FAILED) {
      // 根据retCode、errorMsg或allResponse处理错误。
    }
  },
  onStreamInputTtsDataCallback: (data: ArrayBuffer | null): void => {
    if (data != null) {
      // 将PCM数据写入AudioRenderer，或按顺序保存编码音频数据。
    }
  }
};

const nuiInstance = new NativeNui(Constants.ModeType.MODE_STREAM_INPUT_TTS);
const ticket: Record<string, Object> = {
  'url': 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference',
  'apikey': 'st-****',
  'device_id': 'my_device_id'
};
const parameters: Record<string, Object> = {
  'model': 'qwen-audio-4-tts',
  'voice': 'longanhuan_v4',
  'format': 'mp3',
  'sample_rate': 24000,
  'enable_audio_decoder': true
};

const result = nuiInstance.startStreamInputTts(
  callback,
  JSON.stringify(ticket),
  JSON.stringify(parameters),
  '',
  Constants.LogLevel.LOG_LEVEL_INFO,
  false
);

if (result == Constants.NuiResultCode.SUCCESS) {
  nuiInstance.sendStreamInputTts('你好，');
  nuiInstance.sendStreamInputTts('欢迎使用实时语音合成。');
  nuiInstance.stopStreamInputTts(true);
}

// 在SYNTHESIS_COMPLETE的处理逻辑中调用nuiInstance.releaseStreamInputTts()。
```

一次性输入时，直接调用 `playStreamInputTts` 或 `asyncPlayStreamInputTts`：

<a id="code-block-3"></a>

```typescript
const oneShotInstance = new NativeNui(Constants.ModeType.MODE_STREAM_INPUT_TTS);
oneShotInstance.asyncPlayStreamInputTts(
  callback,
  JSON.stringify(ticket),
  JSON.stringify(parameters),
  '你好，欢迎使用实时语音合成。',
  '',
  Constants.LogLevel.LOG_LEVEL_INFO,
  false
);
// 在SYNTHESIS_COMPLETE的处理逻辑中调用oneShotInstance.releaseStreamInputTts()。
```

<a id="请求参数"></a>

<a id="request-parameters"></a>

## 请求参数

<a id="ticket参数"></a>

<a id="shared-5"></a>

### ticket参数

<a id="code-block-4"></a>

```json
{
  "url": "wss://dashscope.aliyuncs.com/api-ws/v1/inference",
  "apikey": "st-****",
  "device_id": "my_device_id"
}
```

| 参数 | 类型 | 是否必须 | 说明 |
| --- | --- | --- | --- |
| `url` | `string` | 是 | 服务地址。可使用公共地址<br>`wss://dashscope.aliyuncs.com/api-ws/v1/inference`<br>，或业务空间专属地址<br>`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`<br>（北京）和<br>`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`<br>（新加坡）。将 `{WorkspaceId}` 替换为真实的[业务空间ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。 |
| `apikey` | `string` | 是 | API Key。建议使用[临时API Key](../model-api-reference/more-about-models/generate-temporary-api-key.md)，以降低长期有效Key泄露的风险。 |
| `device_id` | `string` | 是 | 终端用户的唯一标识，可使用应用内用户ID或客户端生成的设备标识，主要用于日志追踪和问题排查。 |
| `complete_waiting_ms` | `number` | 否 | 调用 `stopStreamInputTts(false)` 后等待合成完成事件的超时时间（毫秒），默认值为 `10000`。 |
| `debug_path` | `string` | 否 | 日志文件目录。仅当 `save_log` 为 `true` 时生效，此时必须设置。SDK最多保留两个日志文件。 |
| `max_log_file_size` | `number` | 否 | 单个日志文件的最大字节数。默认值为 `104857600`（100 MiB），仅当 `save_log` 为 `true` 时生效。 |
| `log_track_level` | `number` | 否 | SDK内部追踪日志过滤级别，默认值为 `2`。取值与 `log_level` 相同。HarmonyOS回调接口当前未开放流式TTS日志回调，过滤后的日志仅在SDK内部输出。 |

<a id="qwen-audio-tts-2"></a>

### Qwen-Audio-TTS

<a id="code-block-5"></a>

```json
{
  "model": "qwen-audio-4-tts",
  "voice": "longanhuan_v4",
  "format": "mp3",
  "sample_rate": 24000,
  "volume": 50,
  "rate": 1.0,
  "pitch": 1.0,
  "enable_audio_decoder": true
}
```

<table><thead><tr><th><strong>参数</strong></th><th><strong>类型</strong></th><th><strong>是否必须</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><code>model</code></td><td><code>string</code></td><td>是</td><td>模型名称。参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-model.md">语音合成模型</a>。</td></tr><tr><td><code>voice</code></td><td><code>string</code></td><td>是</td><td>音色。系统音色参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md">Qwen-Audio-TTS音色列表</a>；也可使用声音复刻或<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/voice-customization/voice-design-user-guide.md">声音设计</a>生成的音色。</td></tr><tr><td><code>format</code></td><td><code>string</code></td><td>否</td><td>音频编码格式，取值为 <code>pcm</code>、<code>wav</code>、<code>mp3</code>（默认）或 <code>opus</code>。</td></tr><tr><td><code>enable_audio_decoder</code></td><td><code>boolean</code></td><td>否</td><td>是否启用SDK内部解码器，默认值为 <code>false</code>。当格式为MP3或Opus时，设为 <code>true</code> 可将音频解码为PCM后再通过数据回调返回。</td></tr><tr><td><code>volume</code></td><td><code>number</code></td><td>否</td><td>音量，默认值为 <code>50</code>，取值范围为 <code>[0, 100]</code>。</td></tr><tr><td><code>sample_rate</code></td><td><code>number</code></td><td>否</td><td>采样率（Hz），支持 <code>8000</code>、<code>16000</code>、<code>22050</code>（默认）、<code>24000</code>、<code>44100</code>、<code>48000</code>。</td></tr><tr><td><code>rate</code></td><td><code>number</code></td><td>否</td><td>语速，默认值为 <code>1.0</code>，取值范围为 <code>[0.5, 2.0]</code>。</td></tr><tr><td><code>pitch</code></td><td><code>number</code></td><td>否</td><td>音调，默认值为 <code>1.0</code>，取值范围为 <code>[0.5, 2.0]</code>。</td></tr><tr><td><code>bit_rate</code></td><td><code>number</code></td><td>否</td><td>MP3或Opus码率（kbps），默认值为 <code>32</code>，取值范围为 <code>[6, 510]</code>。</td></tr><tr><td><code>enable_ssml</code></td><td><code>boolean</code></td><td>否</td><td>是否启用SSML，默认值为 <code>false</code>。支持范围参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#sl01_constraint_h3">SSML使用限制</a>。</td></tr><tr><td><code>word_timestamp_enabled</code></td><td><code>boolean</code></td><td>否</td><td>是否返回字级时间戳，默认值为 <code>false</code>，仅在流式输出模式下可用。支持复刻音色；支持的系统音色请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md">Qwen-Audio-TTS音色列表</a>。时间戳结果位于 <code>INativeStreamInputTtsCallback</code> 的 <code>all_response</code> 中。</td></tr><tr><td><code>seed</code></td><td><code>number</code></td><td>否</td><td>生成时使用的随机数种子，用于控制合成结果的随机性。在模型版本、文本、音色及其他参数均相同的前提下，使用相同的 <code>seed</code> 有助于获得相近的合成结果，但不保证结果完全一致。由于模型推理具有非确定性，合成音频的时长可能存在差异。默认值为 <code>0</code>，取值范围为 <code>[0, 65535]</code>。</td></tr><tr><td><code>language_hints</code></td><td><code>string[]</code></td><td>否</td><td><p>指定语音合成的目标语言或方言。</p><p>每次传入一个语种或方言代号，数组中只有第一个元素生效。</p><p>当数字、缩写、符号的朗读方式或小语种合成效果不符合预期时，可设置该参数。例如，将 <code>&quot;hello, this is 110&quot;</code> 按英语读作“one one zero”而不是中文“幺幺零”，或将 <code>@</code> 读作“at”而不是“艾特”。</p><p>该设置与声音复刻时样本音频的语种无关；如需设置复刻任务的源语言，请参见<a href="voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-create">声音复刻API参考</a>。</p><a id="accordion-语种取值范围"></a><section><p>语种取值范围</p><div><ul><li><p>zh：中文</p></li><li><p>en：英语</p></li><li><p>fr：法语</p></li><li><p>de：德语</p></li><li><p>ja：日语</p></li><li><p>ko：韩语</p></li><li><p>ru：俄语</p></li><li><p>pt：葡萄牙语</p></li><li><p>th：泰语</p></li><li><p>id：印尼语</p></li><li><p>vi：越南语</p></li><li><p>es：西班牙语</p></li><li><p>it：意大利语</p></li><li><p>ms：马来西亚语</p></li><li><p>fil：菲律宾语</p></li><li><p>ar：阿拉伯语</p></li><li><p>other：其他语种（适用于 <code>qwen-audio-3.1-tts-flash</code>）</p><p>保加利亚语、荷兰语、匈牙利语、罗马尼亚语、丹麦语、克罗地亚语、希腊语、捷克语、挪威语、瑞典语、印地语、斯洛伐克语、芬兰语、乌尔都语、塞尔维亚语、墨西哥西班牙语、立陶宛语、拉脱维亚语、土耳其语、波斯语、希伯来语、蒙古语、斯洛文尼亚语、阿塞拜疆语、波兰语、加泰罗尼亚语、高棉语、巴西葡萄牙语、老挝语、格鲁吉亚语、南非荷兰语、尼泊尔语、白俄罗斯语、马拉雅拉姆语、卢森堡语、阿尔巴尼亚语、泰米尔语、僧伽罗语、泰卢固语、爱沙尼亚语、宿务语、波斯尼亚语、缅甸语、亚美尼亚语、拉丁语、冰岛语、马耳他语、斯瓦希里语、哈萨克语、塞舌尔克里奥尔语、乌克兰语。</p></li></ul></div></section><a id="accordion-方言取值范围"></a><section><p>方言取值范围</p><div><p>适用于 qwen-audio-3.1-tts-flash 的<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts31-multilingual">多语种与方言音色</a>。具体支持的方言以所选音色为准。</p><ul><li>广东话：<code>zh-yue</code></li><li>东北话：<code>zh-ne</code></li><li>甘肃话：<code>zh-gs</code></li><li>贵州话：<code>zh-gz</code></li><li>河南话：<code>zh-ha</code></li><li>河北话：<code>zh-he</code></li><li>湖北话：<code>zh-hb</code></li><li>湖南话：<code>zh-hn</code></li><li>宁夏话：<code>zh-nx</code></li><li>陕西话：<code>zh-sx</code></li><li>山西话：<code>zh-shan</code></li><li>山东话：<code>zh-sd</code></li><li>青岛话：<code>zh-qd</code></li><li>四川话：<code>zh-sc</code></li><li>重庆话：<code>zh-cq</code></li><li>云南话：<code>zh-yn</code></li><li>江西话：<code>zh-jx</code></li><li>浙江话：<code>zh-zj</code></li><li>宁波话：<code>zh-nb</code></li><li>上海话：<code>zh-sh</code></li></ul><p>例如，合成上海话时，传入 <code>[&quot;zh-sh&quot;]</code>。</p><p>同时使用 <code>instruction</code> 时，可用它控制语气或情感，不要再指定语种或方言。</p></div></section></td></tr><tr><td><code>instruction</code></td><td><code>string</code></td><td>否</td><td>设置指令，用于控制情感、语气、角色和表达风格等。参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#12884a10929p9">指令控制</a>。</td></tr><tr><td><code>enable_aigc_tag</code></td><td><code>boolean</code></td><td>否</td><td>是否嵌入AIGC隐性标识，默认值为 <code>false</code>。</td></tr><tr><td><code>aigc_propagator</code></td><td><code>string</code></td><td>否</td><td>AIGC标识的 <code>ContentPropagator</code> 字段，仅在 <code>enable_aigc_tag</code> 为 <code>true</code> 时生效。默认值为阿里云UID。支持范围与 <code>enable_aigc_tag</code> 相同。</td></tr><tr><td><code>aigc_propagate_id</code></td><td><code>string</code></td><td>否</td><td>AIGC标识的 <code>PropagateID</code> 字段，仅在 <code>enable_aigc_tag</code> 为 <code>true</code> 时生效。默认值为当前请求ID。支持范围与 <code>enable_aigc_tag</code> 相同。</td></tr><tr><td><code>hot_fix</code></td><td><code>object</code></td><td>否</td><td>文本热修复配置，用于自定义发音或替换文本。格式参见<a href="qwen-audio-tts-client-events-26c1ffacfaed1e62.md">客户端事件</a>。</td></tr><tr><td><p><code>enable_llm_tn</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否启用智能文本规范化。默认值为 <code>true</code>。</p><ul><li><code>true</code>：使用大模型根据上下文判断数字、单位等的含义，选择合适的读法。开启后，首段音频（首包）的返回时间会延长。</li><li><code>false</code>：不使用大模型进行文本规范化。</li></ul><p><strong>示例</strong></p><ul><li>输入：请把 305 份资料送到 305 号会议室。</li><li>读法：请把三百零五份资料送到三零五号会议室。</li></ul></td></tr><tr><td><p><code>enable_markdown_filter</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否启用 Markdown 过滤。启用后，服务会在合成前将 Markdown 转换成适合朗读的文本。</p><p>默认值：<code>false</code>。设为 <code>true</code> 启用。</p></td></tr></tbody></table>

<a id="接口参考"></a>

<a id="通用参考"></a>

<a id="sdk-reference"></a>

<a id="model-qwen-audio-tts"></a>

## 接口参考

<a id="调用流程"></a>

### 调用流程

Qwen-Audio-TTS支持一次性输入和流式输入两种调用方式。

**一次性输入**：适用于短文本合成或需要使用[SSML](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)的场景。

1.  调用 `playStreamInputTts` 或 `asyncPlayStreamInputTts`，直接传入完整文本并开始合成。前者同步阻塞，后者立即返回并在后台合成。无需先调用 `startStreamInputTts`，也无需再调用停止接口。
2.  在 `onStreamInputTtsDataCallback` 中接收音频数据。
3.  收到 `STREAM_INPUT_TTS_EVENT_SYNTHESIS_COMPLETE` 后，合成结束。

**流式输入**：适用于实时对话或长文本边输入边合成的场景。该方式不支持SSML。

1.  调用 `startStreamInputTts` 建立连接并设置回调和参数。
2.  调用 `sendStreamInputTts` 持续发送文本片段。
3.  在 `onStreamInputTtsDataCallback` 中接收音频数据。
4.  文本发送完毕后，调用 `stopStreamInputTts` 结束发送。
5.  收到 `STREAM_INPUT_TTS_EVENT_SYNTHESIS_COMPLETE` 后，合成结束。

不再使用语音合成功能时，调用 `releaseStreamInputTts` 释放资源。

单次文本长度和多次累计文本长度均有限制，参见[Qwen-Audio-TTS WebSocket API](qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)。

<a id="nativenui"></a>

<a id="shared-1"></a>

### NativeNui

HarmonyOS SDK通过 `NativeNui` 提供流式文本语音合成能力。

-   通过 `new NativeNui(Constants.ModeType.MODE_STREAM_INPUT_TTS)` 创建流式文本语音合成实例。`NativeNui.GetInstance()` 返回的是 `MODE_DIALOG` 对话模式单例，不能用于流式文本语音合成。
-   流式文本语音合成模式无需调用 `initialize()`。凭证和合成参数由 `startStreamInputTts()`、`playStreamInputTts()` 或 `asyncPlayStreamInputTts()` 直接传入。
-   通过 `INativeStreamInputTtsCallback` 接收合成事件和音频数据。
-   合成任务开始时返回 `STREAM_INPUT_TTS_EVENT_SYNTHESIS_STARTED`，音频数据通过 `onStreamInputTtsDataCallback` 返回，任务结束时返回 `STREAM_INPUT_TTS_EVENT_SYNTHESIS_COMPLETE`，合成出错时返回 `STREAM_INPUT_TTS_EVENT_TASK_FAILED`。

<a id="code-block-6"></a>

```typescript
import { Constants, INativeStreamInputTtsCallback, NativeNui, StreamInputTtsEvent } from 'neonui';

const nuiInstance = new NativeNui(Constants.ModeType.MODE_STREAM_INPUT_TTS);
```

<a id="startstreaminputtts"></a>

<a id="model-qwen-audio-tts-startstreaminputtts"></a>

<a id="shared-3"></a>

#### startStreamInputTts

<a id="model-cosyvoice-startstreaminputtts"></a>

启动双向流式语音合成，建立连接并注册回调。该接口可能阻塞，请勿在UI线程调用。

<a id="code-block-7"></a>

```typescript
startStreamInputTts(
  callback: INativeStreamInputTtsCallback,
  ticket: string,
  parameters: string,
  session_id: string,
  log_level: number,
  save_log: boolean
): number
```

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `callback` | `INativeStreamInputTtsCallback` | 事件和音频数据回调。 |
| `ticket` | `string` | 鉴权、连接和调试参数的JSON字符串。 |
| `parameters` | `string` | 语音合成参数的JSON字符串。 |
| `session_id` | `string` | 客户端指定的会话ID。传入空字符串时由服务端生成。 |
| `log_level` | `number` | SDK日志级别，可使用 `Constants.LogLevel` 枚举值。取值：0（VERBOSE）、1（DEBUG）、2（INFO）、3（WARNING）、4（ERROR）、5（NONE）。 |
| `save_log` | `boolean` | 是否保存本地日志。设为 `true` 时必须在 `ticket` 中设置 `debug_path`。 |

`Constants.NuiResultCode.SUCCESS`（0）表示成功。

<a id="sendstreaminputtts"></a>

<a id="shared-7"></a>

#### sendStreamInputTts

<a id="code-block-8"></a>

```typescript
sendStreamInputTts(text: string): number
```

在 `startStreamInputTts` 成功后发送待合成的文本片段。该接口不解析SSML标签。全部文本发送完成后，调用 `stopStreamInputTts()`。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `text` | `string` | 待合成文本。不支持[SSML](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)；SSML标签会被当作普通文本朗读。 |

<a id="stopstreaminputtts"></a>

<a id="shared-9"></a>

#### stopStreamInputTts

<a id="code-block-9"></a>

```typescript
stopStreamInputTts(flag_async: boolean = true): number
```

结束本轮流式输入。

-   `true`（默认）：异步结束，调用后立即返回，通过 `STREAM_INPUT_TTS_EVENT_SYNTHESIS_COMPLETE` 判断合成完成。
-   `false`：同步阻塞，等待全部音频和合成完成事件。等待时间由 `complete_waiting_ms` 控制。

使用同步停止后再调用取消接口可能造成阻塞，建议使用默认的异步方式。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `flag_async` | `boolean` | 是否异步结束，默认值为 `true`。设为 `true` 时不阻塞等待服务端响应；设为 `false` 时同步阻塞，等待合成完成。 |

<a id="cancelstreaminputtts"></a>

<a id="shared-11"></a>

#### cancelStreamInputTts

<a id="code-block-10"></a>

```typescript
cancelStreamInputTts(): number
```

立即中断连接并终止当前合成任务。调用后不会再收到任何音频数据回调。

<a id="cancelstreaminputttskeepconnection"></a>

<a id="shared-13"></a>

#### cancelStreamInputTtsKeepConnection

<a id="code-block-11"></a>

```typescript
cancelStreamInputTtsKeepConnection(): number
```

发送协议层取消指令，取消当前合成任务但保持WebSocket连接，适用于需要立即开始下一轮合成的场景，可省去重新建立连接的开销。

<a id="playstreaminputtts"></a>

<a id="shared-15"></a>

#### playStreamInputTts

<a id="code-block-12"></a>

```typescript
playStreamInputTts(
  callback: INativeStreamInputTtsCallback,
  ticket: string,
  parameters: string,
  text: string,
  session_id: string,
  log_level: number,
  save_log: boolean
): number
```

同步的一次性合成接口。该接口独立完成初始化、发送文本和接收音频，合成完成后才返回，无需先调用 `startStreamInputTts`，也无需调用停止接口。该接口默认启用SSML；如果显式设置 `enable_ssml`，则以设置值为准。请勿在UI线程调用。

`callback`、`ticket`、`parameters`、`session_id`、`log_level` 和 `save_log` 与 [startStreamInputTts](#model-qwen-audio-tts-startstreaminputtts) 中的定义相同。`text` 为待合成文本，支持[SSML](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)。

<a id="asyncplaystreaminputtts"></a>

<a id="shared-17"></a>

#### asyncPlayStreamInputTts

<a id="code-block-13"></a>

```typescript
asyncPlayStreamInputTts(
  callback: INativeStreamInputTtsCallback,
  ticket: string,
  parameters: string,
  text: string,
  session_id: string,
  log_level: number,
  save_log: boolean
): number
```

异步的一次性合成接口。调用后立即返回，结果通过回调返回。无需先调用 `startStreamInputTts`，也无需调用停止接口。该接口默认启用SSML；如果显式设置 `enable_ssml`，则以设置值为准。

`callback`、`ticket`、`parameters`、`session_id`、`log_level` 和 `save_log` 与 [startStreamInputTts](#model-qwen-audio-tts-startstreaminputtts) 中的定义相同。`text` 为待合成文本，支持[SSML](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)。

<a id="releasestreaminputtts"></a>

<a id="shared-19"></a>

#### releaseStreamInputTts

<a id="code-block-14"></a>

```typescript
releaseStreamInputTts(): number
```

释放流式TTS实例及其占用的资源。建议在页面销毁或不再使用语音合成功能时调用。

<a id="inativestreaminputttscallback"></a>

<a id="shared-21"></a>

### INativeStreamInputTtsCallback

<a id="code-block-15"></a>

```typescript
export interface INativeStreamInputTtsCallback {
  onStreamInputTtsEventCallback(
    event: StreamInputTtsEvent,
    task_id: string,
    session_id: string,
    ret_code: number,
    error_msg: string,
    timestamp: string,
    all_response: string
  ): void;

  onStreamInputTtsDataCallback(data: ArrayBuffer | null): void;
}
```

<a id="onstreaminputttseventcallback"></a>

<a id="shared-23"></a>

#### onStreamInputTtsEventCallback

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `event` | `StreamInputTtsEvent` | 合成事件。 |
| `task_id` | `string` | 合成任务ID。 |
| `session_id` | `string` | 会话ID。客户端传入时原样返回，否则由服务端生成。 |
| `ret_code` | `number` | 错误码，仅任务失败事件有效。 |
| `error_msg` | `string` | 错误信息，仅任务失败事件有效。 |
| `timestamp` | `string` | 时间戳结果。 |
| `all_response` | `string` | 服务端完整JSON响应，可用于获取用量、时间戳和错误详情。 |

<a id="onstreaminputttsdatacallback"></a>

<a id="shared-25"></a>

#### onStreamInputTtsDataCallback

<a id="code-block-16"></a>

```typescript
onStreamInputTtsDataCallback(data: ArrayBuffer | null): void;
```

连续返回音频片段。处理时需注意：

-   MP3和Opus压缩数据应使用支持流式解码的播放器，或将 `enable_audio_decoder` 设为 `true`，由SDK解码为PCM。
-   组装完整文件时，应按回调顺序追加数据。
-   WAV和MP3仅首个回调包含文件头；Opus的每一帧为独立Ogg page，可按顺序拼接。

<a id="streaminputttsevent"></a>

<a id="shared-27"></a>

### StreamInputTtsEvent

| 事件 | 说明 |
| --- | --- |
| `STREAM_INPUT_TTS_EVENT_SYNTHESIS_STARTED` | 服务端已成功接收请求并开始处理。通常在该事件后，`onStreamInputTtsDataCallback` 很快会返回第一批音频数据。 |
| `STREAM_INPUT_TTS_EVENT_SENTENCE_BEGIN` | 服务端开始合成一句文本。 |
| `STREAM_INPUT_TTS_EVENT_SENTENCE_SYNTHESIS` | 合成过程信息，包括计费信息和时间戳等。 |
| `STREAM_INPUT_TTS_EVENT_SENTENCE_END` | 服务端已完成一句文本的合成。 |
| `STREAM_INPUT_TTS_EVENT_SYNTHESIS_COMPLETE` | 服务端已返回全部音频数据，此后不会再调用 `onStreamInputTtsEventCallback`，是数据流结束的明确信号。该事件不表示本地播放器已经播放完成。 |
| `STREAM_INPUT_TTS_EVENT_TASK_FAILED` | 合成失败，可从 `all_response` 获取 `task_id`、`error_code` 和 `error_message`，也可通过回调参数 `ret_code` 和 `error_msg` 获取错误信息。 |

任务失败响应示例：

<a id="code-block-17"></a>

```json
{
  "header": {
    "task_id": "2bf83b9a-baeb-4fda-8d9a-xxxxxxxxxxxx",
    "event": "task-failed",
    "error_code": "InvalidParameter",
    "error_message": "[tts:]Engine return error code: 418",
    "attributes": {}
  },
  "payload": {}
}
```

<a id="高级功能"></a>

### 高级功能

<a id="ssml标记语言"></a>

<a id="shared-29"></a>

#### SSML标记语言

**目的**：通过在文本中嵌入XML标签，控制发音、语速和停顿等合成细节。

**使用限制**：仅一次性输入接口 `playStreamInputTts` 和 `asyncPlayStreamInputTts` 支持SSML；流式输入接口 `sendStreamInputTts` 不支持。

**使用方法**：调用 `playStreamInputTts` 或 `asyncPlayStreamInputTts` 时，SDK默认启用SSML，直接在 `text` 中传入包含SSML标签的文本。更多信息，请参见[SSML与LaTeX](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md)。

<a id="数学表达式"></a>

<a id="shared-31"></a>

#### 数学表达式

**目的**：使模型能够正确朗读常见的数学公式和表达式。

**使用方法**：在 `text` 中传入包含LaTeX格式数学表达式的文本。支持范围和写法，请参见[LaTeX公式转语音](https://help.aliyun.com/zh/model-studio/latex-capability-support-description)。
