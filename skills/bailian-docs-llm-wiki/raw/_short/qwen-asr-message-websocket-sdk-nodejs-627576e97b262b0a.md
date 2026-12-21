---
source_url: https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs
---

# Qwen-Audio-ASR-Message Node.js SDK

<a id="前提条件"></a>

<a id="通用参考"></a>

## 前提条件

在[控制台](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取 API Key，并配置为环境变量 `DASHSCOPE_API_KEY`。

<a id="安装-sdk"></a>

<a id="model-qwen-audio-asr-streaming-installation"></a>

<a id="shared-1"></a>

### 安装 SDK

<a id="model-qwen-audio-asr-message-installation"></a>

需要 Node.js 18 或以上版本。下载 [SDK 0.1.0 安装包](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/files/6a4b3c2d1e0f90c7.tgz)后，在项目目录运行：

<a id="code-block"></a>

```bash
npm install ./dashscope-sdk-nodejs-0.1.0.tgz
```

<a id="快速开始"></a>

<a id="model-qwen-audio-asr-streaming-quick-start"></a>

<a id="model-qwen-audio-asr-message-quick-start"></a>

<a id="快速开始-2"></a>

## 快速开始

下载[示例音频](https://dashscope.oss-cn-beijing.aliyuncs.com/audios/welcome.mp3)，保存为 `input.mp3`，并转换为 16 kHz、16-bit、单声道 PCM：

<a id="code-block-2"></a>

```bash
ffmpeg -i input.mp3 -f s16le -ac 1 -ar 16000 input.pcm
```

将以下示例保存为 `example.mjs`，运行 `node example.mjs`。

<a id="code-block-3"></a>

```javascript
import { readFile } from 'node:fs/promises'
import { setTimeout as sleep } from 'node:timers/promises'
import { RecognitionClient } from 'dashscope-sdk-nodejs/asr'

const sampleRate = 16000
const chunkMs = 100
const chunkBytes = Math.floor(sampleRate * chunkMs / 1000) * 2 // 单声道 PCM16

const pcm = await readFile('input.pcm')
const asr = new RecognitionClient({
  apiKey: process.env.DASHSCOPE_API_KEY,
  workspaceId: process.env.DASHSCOPE_WORKSPACE_ID,
  baseUrl: 'dashscope.aliyuncs.com',
  model: 'qwen-audio-3.1-asr-flash-message',
  format: 'pcm',
  sampleRate,
})
asr.on('sentenceEnd', sentence => console.log('Final sentence:', sentence.text))
asr.on('error', err => console.error(err.code, err.message))

try {
  await asr.start()
  for (let offset = 0; offset < pcm.length; offset += chunkBytes) {
    asr.sendAudio(pcm.subarray(offset, offset + chunkBytes))
    await sleep(chunkMs)
  }
  await asr.finish()
} finally {
  asr.close()
}
```

<a id="请求参数"></a>

## 请求参数

<a id="qwen-audio-asr-message"></a>

<a id="model-qwen-audio-asr-message"></a>

<a id="model-qwen-audio-asr-message-constructor"></a>

<a id="构造参数-2"></a>

### Qwen-Audio-ASR-Message

`RecognitionClient` 的构造参数如下。

<table><thead><tr><th><p>参数</p></th><th><p>类型</p></th><th><p>必填</p></th><th><p>说明</p></th></tr></thead><tbody><tr><td><p><code>apiKey</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>API Key。默认读取 <code>DASHSCOPE_API_KEY</code>。</p></td></tr><tr><td><p><code>workspaceId</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>业务空间 ID。默认读取 <code>DASHSCOPE_WORKSPACE_ID</code>。</p></td></tr><tr><td><p><code>baseUrl</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>服务域名，默认 <code>dashscope.aliyuncs.com</code>（北京）。</p></td></tr><tr><td><p><code>model</code></p></td><td><p><code>string</code></p></td><td><p>是</p></td><td><p>模型 ID，设置为 <code>qwen-audio-3.1-asr-flash-message</code>。</p></td></tr><tr><td><p><code>format</code></p></td><td><p><code>'pcm' | 'wav' | 'mp3' | 'opus' | 'speex' | 'aac' | 'amr'</code></p></td><td><p>否</p></td><td><p>音频格式，默认 <code>pcm</code>；WAV 使用 PCM 编码，Opus/Speex 使用 Ogg 封装，AMR 使用 AMR-NB。</p></td></tr><tr><td><p><code>sampleRate</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>音频采样率，使用 <code>16000</code> Hz。</p></td></tr><tr><td><p><code>vocabularyId</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>预编译热词列表 ID。</p></td></tr><tr><td><p><code>languageHints</code></p></td><td><p><code>string[]</code></p></td><td><p>否</p></td><td><p>识别语言提示；未设置时自动识别。</p><ul><li>中间结果：仅支持中文、英文、日语、韩语、葡萄牙语、西班牙语、印尼语及其任意组合。包含其他语种时，不返回中间结果。</li><li>最终结果：支持所有语种，语种列表请参见<a href="qwen-asr-message-client-events-1721a061cc8750e6.md">客户端事件</a>。</li></ul></td></tr><tr><td><p><code>disfluencyRemovalEnabled</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>过滤语气词并润色结果，默认 <code>false</code>。</p></td></tr><tr><td><p><code>maxSentenceSilence</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>VAD 断句静音阈值（ms），范围 <code>[200,6000]</code>，默认 <code>800</code>。</p></td></tr><tr><td><p><code>heartbeat</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>静音保活开关，默认 <code>false</code>；开启后需持续发送静音音频。</p></td></tr><tr><td><p><code>context</code></p></td><td><p><code>AsrContextMessage[]</code></p></td><td><p>否</p></td><td><p>识别上下文。消息格式为 <code>{ role, content: [{ type: &quot;input_text&quot;, text }] }</code>，<code>role</code> 为 <code>user</code> 或 <code>assistant</code>；每种角色最多 5 条，文本共少于 400 字符，按对话轮次排列。</p></td></tr><tr><td><p><code>parameters</code></p></td><td><p><code>Partial&lt;RecognitionParameters&gt;</code></p></td><td><p>否</p></td><td><p>其他识别参数，如 <code>vad_model</code>、<code>keep_dialect</code> 和 <code>vocabulary</code>。</p></td></tr><tr><td><p><code>connectTimeoutMs</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>建连超时（ms），默认 <code>10000</code>。</p></td></tr><tr><td><p><code>taskTimeoutMs</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>任务启动或结束的等待超时（ms），默认 <code>60000</code>；<code>0</code> 表示不限制。</p></td></tr><tr><td><p><code>parameters.vad_model</code></p></td><td><p><code>'near_meeting_16k' | 'far_field_meeting_16k'</code></p></td><td><p>否</p></td><td><p>近场或远场 VAD，默认 <code>far_field_meeting_16k</code>。</p></td></tr><tr><td><p><code>parameters.keep_dialect</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>保留方言表达，默认 <code>false</code>。</p></td></tr><tr><td><p><code>parameters.vocabulary</code></p></td><td><p><code>Record&lt;string, number&gt;</code></p></td><td><p>否</p></td><td><p>即时热词：键为词，值为权重 <code>[1,5]</code> 或 <code>50</code>。</p></td></tr><tr><td><p><code>parameters.speech_noise_threshold</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>VAD 灵敏度阈值，范围 <code>[-1,1]</code>。</p></td></tr><tr><td><p><code>parameters.intermediate_result_enabled</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>返回识别中间结果，默认 <code>false</code>。</p></td></tr></tbody></table>

<a id="接口参考"></a>

## 接口参考

<a id="qwen-audio-asr-message-2"></a>

<a id="model-qwen-audio-asr-message-api-reference"></a>

<a id="接口参考-2"></a>

### Qwen-Audio-ASR-Message

<a id="主要方法"></a>

<a id="model-qwen-audio-asr-message-methods"></a>

#### 主要方法

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| `start()` | `Promise<void>` | 启动识别任务，完成后可发送音频。 |
| `sendAudio(audio: Buffer \| Uint8Array)` | `void` | 按配置的格式和采样率发送音频帧。 |
| `updateContext(context: AsrContextMessage[])` | `void` | 在任务启动后、结束输入前更新识别上下文。 |
| `finish()` | `Promise<void>` | 结束音频输入并等待任务完成，文本通过回调返回。 |
| `close(code?: number, reason?: string)` | `void` | 关闭连接并释放任务资源。 |

<a id="回调事件"></a>

<a id="model-qwen-audio-asr-message-events"></a>

#### 回调事件

通过 `on(event, listener)` 注册回调；完整事件字段见[服务端事件](qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

| 事件 | 负载 | 说明 |
| --- | --- | --- |
| `started` | `{ taskId: string }` | 任务已启动，可发送输入。 |
| `result` | `{ text: string; sentence_end: boolean; sentence_begin?: boolean; words?: RecognitionWord[] }` | 中间或最终句子，已过滤心跳结果。 |
| `sentenceEnd` | `{ text: string; sentence_end: boolean; sentence_begin?: boolean; words?: RecognitionWord[] }` | 最终句子，`sentence_end === true`。 |
| `finished` | `{ taskId: string; duration?: number; usage?: RecognitionUsage }` | 任务已结束，本地任务状态已清理。 |
| `failed / error` | `DashScopeError` | 调用错误，包含 `code`、`message` 和请求标识。 |
| `close` | `{ code: number; reason: string }` | 底层连接关闭通知。 |
| `event` | `ServerEvent` | 原始服务端 JSON 消息。 |
