# realtime api directory realtime tts model apis

百炼平台的实时语音合成（Realtime TTS）API 目录涵盖四类模型系列：Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 和 Sambert。各系列均基于 WebSocket 协议提供流式语音合成能力，支持多种音频格式、采样率和音色配置，部分模型还支持 AOQ（Audio over QUIC）接入方式。本文汇总各系列的协议差异、关键参数、接入方式和 SDK 覆盖情况，帮助开发者快速选型和集成。

## 支持的模型与功能对比

| 模型系列 | 代表模型 ID | 流式输入 | AOQ 支持 | 地域 | 协议风格 |
|---|---|---|---|---|---|
| **Qwen-Audio-TTS** | `qwen-audio-3.1-tts-flash`、`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | ✅ 双向流式 | ✅ | 北京、新加坡 | run-task / continue-task / finish-task |
| **CosyVoice** | `cosyvoice-v3-plus`、`cosyvoice-v3-flash` | ✅ 双向流式 | ✅ | 北京、新加坡 | run-task / continue-task / finish-task |
| **Qwen-TTS-Realtime** | `qwen3-tts-flash-realtime` | ✅ 双向流式 | ❌ | 北京、新加坡 | session.update / input_text_buffer.append / commit |
| **Sambert** | `sambert-zhichu-v1`、`sambert-zhinan-v1` 等 | ❌ 仅单向流式输出 | ❌ | 仅北京 | run-task（一次性提交文本） |

> **注意**：Sambert 不支持流式输入（`continue-task` / `finish-task`），待合成文本必须在 `run-task` 的 `input.text` 中一次性发送。详见 [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md)。

Qwen-Audio-TTS 和 CosyVoice 共用相同的事件交互协议（`run-task` → `task-started` → `continue-task` → `result-generated` → `finish-task` → `task-finished`），且在多数 SDK 中共用同一套接口类（如 Python 的 `client.audio.tts`、C# 的 `CosyVoiceSpeechSynthesizer`）。选择不同模型时，只需切换 `model` 和对应的 `voice` 参数。

Qwen-TTS-Realtime 采用独立的 Realtime API 协议，通过 `session.update` 配置会话，支持 `server_commit`（服务端自动判断合成时机）和 `commit`（客户端手动触发）两种交互模式。详见 [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md)。

## 关键参数

### Qwen-Audio-TTS / CosyVoice 通用参数

以下参数在 `run-task` 事件的 `payload.parameters` 中设置：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `text_type` | string | 是 | 固定为 `PlainText` |
| `voice` | string | 是 | 音色 ID，须与所选模型匹配。支持系统音色、复刻音色和音色设计音色 |
| `format` | string | 否 | 音频编码格式：`pcm`、`wav`、`mp3`（默认）、`opus` |
| `sample_rate` | integer | 否 | 采样率（Hz）：8000、16000、22050（默认）、24000、44100、48000 |
| `volume` | integer | 否 | 音量，范围 [0, 100]，默认 50 |
| `rate` | float | 否 | 语速倍率 |

> **注意**：Qwen-Audio-TTS 客户端事件文档中 `sample_rate` 取值列表未包含 48000，而 CosyVoice 客户端事件文档明确列出了 48000。实际使用时请以各模型的音色列表和接口参考为准。参见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 与 [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md)。

### Qwen-TTS-Realtime 会话参数

通过 `session.update` 事件配置：

| 参数 | 说明 |
|---|---|
| `voice` | 系统音色（必填） |
| `mode` | `server_commit`（默认，推荐）或 `commit`（最低延迟） |
| `language_type` | 语种，默认 `Auto`；指定单一语种（如 `Chinese`、`English`）可提升质量 |
| `response_format` | 音频格式，默认 `pcm`，支持 `wav` 等 |

### Sambert 参数

Sambert 通过 `model` 参数同时决定发音人（如 `sambert-zhichu-v1` 对应"知厨"音色），无需单独设置 `voice`。支持字级和音素级时间戳。默认采样率因音色而异（16kHz 或 48kHz），支持升降采样但不会带来额外效果提升。

## 接入方式

### WebSocket 接入

所有模型系列均支持 WebSocket 接入，接口地址如下：

**Qwen-Audio-TTS / CosyVoice / Sambert：**
```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference    # 北京
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference # 新加坡（Sambert 不支持）
```

**Qwen-TTS-Realtime：**
```
wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime       # 北京
wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime   # 新加坡
```

> **注意**：Qwen-TTS-Realtime 的 WebSocket 接入指南仍使用旧域名 `dashscope.aliyuncs.com`，而 Qwen-Audio-TTS / CosyVoice 已迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。建议关注后续域名统一迁移公告。

请求头中必须携带 `Authorization: Bearer <your_api_key>`，鉴权在 WebSocket 握手阶段验证，失败返回 HTTP 401/403。

### AOQ 接入

Qwen-Audio-TTS 和 CosyVoice 支持通过 AOQ（Audio over QUIC）接入，适用于移动端低延迟场景。流程为：

1. **AppServer 获取连接凭证**：向 `https://{endpoint}/api/v1/webrtc/inference?model=<model>` 发送 POST 请求，获取 `aoqTokenForClient`、`sid`、`relayEndpoints` 等参数。
2. **客户端初始化 SDK 并建连**：使用 AOQ SDK 创建引擎，传入连接凭证建立连接。
3. **通过 Data 轨发送任务事件和文本，通过 Audio 轨接收合成音频**。

API Key 仅保存在 AppServer，不下发给客户端。详见 [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)。

### SDK 覆盖

| 语言/平台 | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
|---|---|---|---|---|
| Python | ✅ | ✅ | ✅ | ✅ |
| Java | ✅ | ✅ | ✅ | ✅ |
| Node.js | ✅ | — | — | — |
| C# | ✅ | ✅ | — | ✅ |
| Ruby | ✅ | ✅ | — | ✅ |
| Android | ✅ | ✅ | — | ✅ |
| iOS | ✅ | ✅ | — | ✅ |
| HarmonyOS | ✅ | ✅ | — | ✅ |
| Flutter | ✅ | ✅ | — | ✅ |

Python SDK 中 Qwen-Audio-TTS 和 CosyVoice 共用 `client.audio.tts` 接口；C# / Ruby 中共用 `CosyVoiceSpeechSynthesizer` 类。切换模型只需修改 `model` 和 `voice`。

## 事件交互流程（Qwen-Audio-TTS / CosyVoice）

```
客户端                          服务端
  │── run-task ──────────────────▶│  启动任务，配置模型/音色/格式
  │◀──────────────── task-started │  任务就绪
  │── continue-task ─────────────▶│  发送待合成文本（可多次）
  │◀──────────── result-generated │  句子元信息
  │◀═══════════ 二进制音频帧 ═════│  音频数据（WebSocket binary frame）
  │── finish-task ───────────────▶│  文本发送完毕
  │◀──────────── result-generated │  剩余句子元信息
  │◀═══════════ 二进制音频帧 ═════│  剩余音频
  │◀─────────────── task-finished │  任务完成
```

**关键约束**：收到 `task-started` 后才能发送 `continue-task`。`run-task` 仅用于启动和配置，不携带待合成文本。

## 限制和注意事项

1. **地域限制**：Sambert 仅支持华北2（北京）地域，其他三个系列支持北京和新加坡。
2. **域名迁移**：建议使用业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`，旧域名 `dashscope.aliyuncs.com` 仍可用但性能和稳定性较低。
3. **移动端安全**：Android / iOS / HarmonyOS / Flutter 应用请勿硬编码长期 API Key，应由服务端生成临时 API Key 下发给客户端。
4. **音色匹配**：`voice` 必须与所选 `model` 匹配。Qwen-Audio-TTS 使用 `_v3.1` 后缀音色（如 `longanhuan_v3.1`），CosyVoice 使用 `_v3` 后缀音色（如 `longanyang`），不可混用。
5. **SSML 支持**：Qwen-Audio-TTS / CosyVoice 的一次性输入模式支持 SSML 标记语言，流式输入模式不支持。
6. **Node.js SDK 版本要求**：需要 Node.js 18 或以上版本，当前 SDK 版本为 0.1.0，需手动下载安装包。
7. **Qwen-TTS-Realtime Python SDK 版本要求**：DashScope Python SDK ≥ 2.0.1。

## 来源文档

- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)


