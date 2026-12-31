---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk
---

# Qwen-Audio-TTS Node.js SDK

通过语音 Node.js SDK 调用 Qwen-Audio-TTS，使用一次性或流式文本输入生成音频，并处理字级时间戳和用量事件。

<a id="前提条件"></a>

## 前提条件

在[控制台](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)获取 API Key，并配置为环境变量 `DASHSCOPE_API_KEY`。

<a id="安装-sdk"></a>

<a id="installation"></a>

### 安装 SDK

需要 Node.js 18 或以上版本。下载 [SDK 0.1.0 安装包](https://g-adoc.alcasset.com/media/maas_docs/sfm-cn/common/files/6a4b3c2d1e0f90c7.tgz)后，在项目目录运行：

<a id="code-block"></a>

```bash
npm install ./dashscope-sdk-nodejs-0.1.0.tgz
```

<a id="快速开始"></a>

<a id="quick-start"></a>

## 快速开始

将以下示例保存为 `example.mjs`，运行 `node example.mjs`。

<a id="code-block-2"></a>

```javascript
import { writeFile } from 'node:fs/promises'
import { SpeechSynthesizer } from 'dashscope-sdk-nodejs/tts'

const synth = new SpeechSynthesizer({
  apiKey: process.env.DASHSCOPE_API_KEY,
  workspaceId: process.env.DASHSCOPE_WORKSPACE_ID,
  baseUrl: 'dashscope.aliyuncs.com',
  model: 'qwen-audio-4-tts',
  voice: 'longanhuan_v4',
  format: 'mp3',
  sampleRate: 24000,
})
synth.on('error', err => console.error(err.code, err.message))

try {
  const audio = await synth.synthesize('Hello, welcome to Qwen Audio.')
  await writeFile('output.mp3', audio)
} finally {
  synth.close()
}
```

<a id="请求参数"></a>

<a id="constructor"></a>

<a id="构造参数"></a>

## 请求参数

使用 qwen-audio-4-tts 时，通过 `parameters` 传入 `speaker_timbre`、`speaker_prosody`、`speech_mode` 和 `duration`。各参数均可选，含义和使用条件请参见[合成参数](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#qwen-tts4-controls)。

`SpeechSynthesizer` 的构造参数如下。

<table><thead><tr><th><p>参数</p></th><th><p>类型</p></th><th><p>必填</p></th><th><p>说明</p></th></tr></thead><tbody><tr><td><p><code>apiKey</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>API Key。默认读取 <code>DASHSCOPE_API_KEY</code>。</p></td></tr><tr><td><p><code>workspaceId</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>业务空间 ID。默认读取 <code>DASHSCOPE_WORKSPACE_ID</code>。</p></td></tr><tr><td><p><code>baseUrl</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>服务域名，默认 <code>dashscope.aliyuncs.com</code>（北京）。</p></td></tr><tr><td><p><code>model</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>模型 ID。默认 <code>qwen-audio-3.1-tts-flash</code>。</p></td></tr><tr><td><p><code>voice</code></p></td><td><p><code>string</code></p></td><td><p>是</p></td><td><p>音色 ID，使用与模型匹配的<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md">音色</a>。</p></td></tr><tr><td><p><code>format</code></p></td><td><p><code>'pcm' | 'wav' | 'mp3' | 'opus'</code></p></td><td><p>否</p></td><td><p>音频编码格式。省略时使用服务端默认值。</p></td></tr><tr><td><p><code>sampleRate</code></p></td><td><p><code>8000 | 16000 | 22050 | 24000 | 44100 | 48000</code></p></td><td><p>否</p></td><td><p>音频采样率（Hz），与编码格式匹配；省略时由服务端决定。</p></td></tr><tr><td><p><code>volume</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>音量，范围 <code>[0,100]</code>，服务端默认 <code>50</code>。</p></td></tr><tr><td><p><code>rate</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>语速，范围 <code>[0.5,2.0]</code>，服务端默认 <code>1.0</code>。</p></td></tr><tr><td><p><code>pitch</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>音调，范围 <code>[0.5,2.0]</code>，服务端默认 <code>1.0</code>。</p></td></tr><tr><td><p><code>wordTimestampEnabled</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否返回字级时间戳，默认 <code>false</code>。</p></td></tr><tr><td><p><code>languageHints</code></p></td><td><p><code>string[]</code></p></td><td><p>否</p></td><td><p>目标语言提示，当前仅第一个元素生效。</p><ul><li>qwen-audio-4-tts：<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts4-languages">语言、方言和口音代码</a></li><li>qwen-audio-3.1-tts-flash：<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts31-language-hints">多语种与方言音色的设置方法</a></li></ul></td></tr><tr><td><p><code>instruction</code></p></td><td><p><code>string</code></p></td><td><p>否</p></td><td><p>设置指令，用于控制情感、语气、角色和表达风格等。</p></td></tr><tr><td><p><code>parameters</code></p></td><td><p><code>TtsSynthesisParameters</code></p></td><td><p>否</p></td><td><p>其他合成参数，如 <code>enable_ssml</code>、<code>seed</code> 和 <code>hot_fix</code>。</p></td></tr><tr><td><p><code>connectTimeoutMs</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>建连超时（ms），默认 <code>10000</code>。</p></td></tr><tr><td><p><code>taskTimeoutMs</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>任务启动或结束的等待超时（ms），默认 <code>60000</code>；<code>0</code> 表示不限制。</p></td></tr><tr><td><p><code>parameters.enable_ssml</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>开启 SSML。一次任务只发送一次完整的非空 SSML 文本；<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md">使用限制</a>。</p></td></tr><tr><td><p><code>parameters.bit_rate</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>MP3/Opus 码率（kbps），参数范围 <code>[6,510]</code>，默认 <code>32</code>。</p></td></tr><tr><td><p><code>parameters.seed</code></p></td><td><p><code>number</code></p></td><td><p>否</p></td><td><p>随机种子，范围 <code>[0,65535]</code>。</p></td></tr><tr><td><p><code>parameters.hot_fix</code></p></td><td><p><code>Record&lt;string, unknown&gt;</code></p></td><td><p>否</p></td><td><p>热修复配置，通过 <code>parameters.hot_fix</code> 传入；结构见<a href="qwen-audio-tts-client-events-26c1ffacfaed1e62.md">客户端事件</a>。</p></td></tr><tr><td><p><code>parameters.enable_llm_tn</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否启用智能文本规范化。默认值为 <code>true</code>。</p><ul><li><code>true</code>：使用大模型根据上下文判断数字、单位等的含义，选择合适的读法。开启后，首段音频（首包）的返回时间会延长。</li><li><code>false</code>：不使用大模型进行文本规范化。</li></ul><p><strong>示例</strong></p><ul><li>输入：请把 305 份资料送到 305 号会议室。</li><li>读法：请把三百零五份资料送到三零五号会议室。</li></ul></td></tr><tr><td><p><code>parameters.enable_markdown_filter</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否启用 Markdown 过滤。启用后，服务会在合成前将 Markdown 转换成适合朗读的文本。</p><p>默认值：<code>false</code>。设为 <code>true</code> 启用。</p></td></tr></tbody></table>

<a id="接口参考"></a>

<a id="api-reference"></a>

## 接口参考

<a id="主要方法"></a>

<a id="methods"></a>

### 主要方法

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| `synthesize(text: string)` | `Promise<Buffer>` | 合成完整文本并返回音频，文本最多 20000 字符。 |
| `begin()` | `Promise<void>` | 启动流式合成任务，完成后可发送文本。 |
| `sendText(text: string)` | `void` | 发送文本片段；每次最多 20000 字符，单任务累计最多 200000 字符。 |
| `end()` | `Promise<Buffer>` | 结束文本输入，等待合成完成并返回完整音频。 |
| `cancel()` | `void` | 发送取消合成的请求。 |
| `close(code?: number, reason?: string)` | `void` | 关闭连接并释放任务资源。 |

<a id="回调事件"></a>

<a id="events"></a>

### 回调事件

通过 `on(event, listener)` 注册回调；完整事件字段见[服务端事件](qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md)。

| 事件 | 负载 | 说明 |
| --- | --- | --- |
| `started` | `{ taskId: string }` | 任务已启动，可发送输入。 |
| `audio` | `Buffer` | 音频二进制块，可多次触发。 |
| `sentenceBegin` | `{ index: number; text: string }` | 开始合成一个句子。 |
| `sentenceEnd` | `{ index: number; text: string; characters?: number; words?: TtsWord[]; usage?: TtsUsage }` | 句子合成完成；可获取字级时间戳及原始用量。 |
| `finished` | `{ taskId: string; characters?: number; usage?: TtsUsage }` | 任务已结束，本地任务状态已清理。 |
| `failed / error` | `DashScopeError` | 调用错误，包含 `code`、`message` 和请求标识。 |
| `close` | `{ code: number; reason: string }` | 底层连接关闭通知。 |
| `event` | `ServerEvent` | 原始服务端 JSON 消息。 |
