# realtime api directory realtime tts model apis

百炼实时语音合成（Realtime TTS）提供基于 WebSocket 和 AOQ 协议的流式文本转语音能力，支持 Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 和 Sambert 四大模型系列。开发者可通过双向流式会话实现"边发文本、边收音频"的低延迟合成，适用于实时对话、语音播报等场景。各模型在协议事件、音色体系和接入方式上存在差异，本文汇总核心接口规范与使用要点。

---

## 支持的模型与功能概览

| 模型系列 | 代表型号 | 协议 | 流式输入 | 地域 |
|---------|---------|------|---------|------|
| **Qwen-Audio-TTS** | `qwen-audio-3.1-tts-flash`、`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | WebSocket / AOQ | ✅ 双向流式 | 北京、新加坡 |
| **CosyVoice** | `cosyvoice-v3-flash`、`cosyvoice-v3-plus` | WebSocket / AOQ | ✅ 双向流式 | 北京、新加坡 |
| **Qwen-TTS-Realtime** | `qwen3-tts-flash-realtime` | WebSocket（Realtime API） | ✅ ServerCommit / Commit 模式 | 北京、新加坡 |
| **Sambert** | `sambert-zhichu-v1`、`sambert-zhijia-v1` 等 | WebSocket | ❌ 仅一次性输入 | 仅北京 |

详细模型目录见 [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md)。

> **注意**：Sambert 不支持流式输入（无 `continue-task` / `finish-task`），待合成文本必须在 `run-task` 的 `input.text` 中一次性发送；且仅限华北2（北京）地域。

---

## 关键参数

### Qwen-Audio-TTS / CosyVoice 共用参数（WebSocket 事件协议）

通过 `run-task` 事件的 `payload.parameters` 设置：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型名称 |
| `voice` | string | 是 | 音色 ID，须与模型匹配 |
| `text_type` | string | 是 | 固定 `PlainText` |
| `format` | string | 否 | 音频格式：`pcm`、`wav`、`mp3`（默认）、`opus` |
| `sample_rate` | integer | 否 | 采样率（Hz）：8000 / 16000 / 22050（默认）/ 24000 / 44100 / 48000 |
| `volume` | integer | 否 | 音量 0–100，默认 50（CosyVoice 文档明确列出） |
| `rate` | float | 否 | 语速倍率 |

完整字段定义参见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 和 [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md)。

### Qwen-TTS-Realtime 参数（Realtime API 协议）

通过 `session.update` 事件设置：

| 参数 | 说明 |
|------|------|
| `voice` | 系统音色（必填） |
| `mode` | `server_commit`（默认，服务端自动分段）或 `commit`（客户端手动触发） |
| `language_type` | `Auto`（默认）或指定语种（Chinese / English / Japanese 等 10 种） |
| `response_format` | `pcm`（默认）、`wav`、`mp3` |

详见 [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md)。

### Sambert 参数

通过 `run-task` 的 `payload.parameters` 设置，`model` 同时决定发音人（无独立 `voice` 参数）。支持 `volume`、`rate`、`pitch`、字级/音素级时间戳开关。

---

## 使用方式

### 1. WebSocket 接入（Qwen-Audio-TTS / CosyVoice / Sambert）

**接口地址**（业务空间专属域名）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference   # 北京
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference  # 新加坡
```

**请求头**：`Authorization: Bearer <API_KEY>`（必填），可选 `X-DashScope-WorkSpace`。

**交互流程**（Qwen-Audio-TTS / CosyVoice）：

1. 建连后发送 `run-task` → 等待 `task-started`
2. 收到 `task-started` 后，通过 `continue-task` 分段发送文本
3. 同时接收 `result-generated`（句子元信息）+ 二进制音频帧
4. 文本发完后发送 `finish-task` → 等待 `task-finished`

> **注意**：必须收到 `task-started` 后才能发送 `continue-task`，否则行为未定义。

接入细节见 [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)。

### 2. WebSocket 接入（Qwen-TTS-Realtime）

接口路径不同，使用 `/api-ws/v1/realtime?model=<model_name>`：

```
wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime
```

交互基于 `session.update` → `input_text_buffer.append` → `response.audio.delta` 等 Realtime API 事件，与上述 task 协议不兼容。

### 3. AOQ 接入

Qwen-Audio-TTS 和 CosyVoice 支持通过 AOQ（Audio over QUIC）协议接入，适合移动端低延迟场景。流程：AppServer 获取连接凭证 → 客户端初始化 AOQ SDK 建连 → Data 轨发送任务事件 → Audio 轨接收合成音频。

详见 [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)。

### 4. SDK 覆盖

| 语言/平台 | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
|-----------|:-:|:-:|:-:|:-:|
| Python | ✅ | ✅ | ✅ | ✅ |
| Java | ✅ | ✅ | ✅ | ✅ |
| Node.js | ✅ | — | — | — |
| C# | ✅ | ✅ | — | ✅ |
| Ruby | ✅ | ✅ | — | ✅ |
| Android | ✅ | ✅ | — | ✅ |
| iOS | ✅ | ✅ | — | ✅ |
| HarmonyOS | ✅ | ✅ | — | ✅ |
| Flutter | ✅ | ✅ | — | ✅ |

Python / Java SDK 中 Qwen-Audio-TTS 与 CosyVoice 共用 `client.audio.tts` 接口，切换模型即可；C# / Ruby 中共用 `CosyVoiceSpeechSynthesizer` 类名。

---

## 限制和注意事项

1. **域名迁移**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但建议迁移至 `{WorkspaceId}.<region>.maas.aliyuncs.com` 以获得更好性能和稳定性。

2. **音色匹配**：`voice` 必须与所选 `model` 兼容。Qwen-Audio-TTS 使用 `_v3.1` / `_v3` 后缀音色，CosyVoice 使用 `longanyang`、`longanhuan_v3` 等音色，不可混用。

3. **移动端安全**：Android / iOS / HarmonyOS / Flutter 应用禁止硬编码长期 API Key，应由服务端生成临时 API Key 下发。

4. **Sambert 地域限制**：仅支持华北2（北京），不支持新加坡。

5. **Qwen-TTS-Realtime 协议差异**：该模型使用独立的 Realtime API 事件体系（`session.*` / `response.*`），与 Qwen-Audio-TTS / CosyVoice 的 `run-task` / `continue-task` 协议完全不同，SDK 入口也不同（`client.audio.realtime.connect`）。

> **注意**：Node.js SDK 示例中 `baseUrl` 默认值为 `dashscope.aliyuncs.com`（旧域名），与其他 SDK 文档推荐的业务空间专属域名不一致。实际使用时建议显式设置为新域名格式。

## 来源文档

- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)


