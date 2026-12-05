# realtime api directory realtime tts model apis

百炼平台的实时语音合成（Realtime TTS）API 目录涵盖 Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 和 Sambert 四大模型系列，均通过 WebSocket 或 AOQ 协议提供流式文本到语音的转换能力。各模型在交互协议、音色体系、音频格式和 SDK 覆盖范围上存在差异，开发者应根据业务场景（如低延迟对话、长文本播报、多语种合成等）选择合适的模型与接入方式。

## 支持的模型与功能概览

| 模型系列 | 代表型号 | 交互模式 | 流式输入 | AOQ 支持 | 地域 |
|---|---|---|---|---|---|
| **Qwen-Audio-TTS** | `qwen-audio-3.1-tts-flash`、`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | duplex（双向流式） | ✅ | ✅ | 北京、新加坡 |
| **CosyVoice** | `cosyvoice-v3-flash`、`cosyvoice-v3-plus` | duplex（双向流式） | ✅ | ✅ | 北京、新加坡 |
| **Qwen-TTS-Realtime** | `qwen3-tts-flash-realtime` | server_commit / commit | ✅ | ❌ | 北京、新加坡 |
| **Sambert** | `sambert-zhichu-v1`、`sambert-zhinan-v1` 等数十种发音人 | out（单向输出） | ❌ | ❌ | 仅北京 |

详细模型列表与子文档入口见 [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md)。

### Qwen-Audio-TTS 与 CosyVoice

这两个系列共享相同的 duplex 事件协议（`run-task` → `task-started` → `continue-task` / `result-generated` → `finish-task` → `task-finished`），且共用移动端 SDK 的双向流式接口。主要区别在于音色体系和模型能力：

- **Qwen-Audio-TTS** 使用 `_v3.1` 后缀音色（如 `longanhuan_v3.1`、`longanfengyue_v3.1`），支持系统音色、复刻音色和音色设计音色。
- **CosyVoice** 使用无版本后缀或 `_v3` 后缀音色（如 `longanyang`、`longanhuan_v3`），同样支持系统音色、复刻音色和音色设计音色。

两者的客户端事件字段定义一致，详见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 和 [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md)。

### Qwen-TTS-Realtime

采用独立的 Realtime API 协议（基于 `session.update` / `input_text_buffer.append` / `response.audio.delta` 等事件），与上述 duplex 协议不兼容。支持两种交互模式：

- **server_commit**（默认）：服务端自动判断合成时机，平衡延迟与质量。
- **commit**：客户端手动触发合成，延迟最低但需自行管理句子完整性。

支持 10 种语言指定（Chinese、English、Japanese、Korean 等），默认 `Auto` 自动检测。详见 [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md)。

### Sambert

传统拼接式语音合成，**不支持流式输入**，需在 `run-task` 中一次性提交全部文本。每个 model ID 对应一个固定发音人（如 `sambert-zhichu-v1` = 知厨），无需单独设置 voice 参数。支持字级和音素级时间戳。**仅限北京地域**。

> **注意**：Sambert 的 `streaming` 字段固定为 `out`，而 Qwen-Audio-TTS / CosyVoice 固定为 `duplex`。Sambert 不支持 `continue-task` 和 `finish-task` 指令，混用会导致错误。

## 关键参数

### 通用合成参数（Qwen-Audio-TTS / CosyVoice）

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `model` | string | 是 | 模型名称 |
| `voice` | string | 是 | 音色 ID，须与模型匹配 |
| `text_type` | string | 是 | 固定 `PlainText` |
| `format` | string | 否 | 音频格式：`pcm`、`wav`、`mp3`（默认）、`opus` |
| `sample_rate` | integer | 否 | 采样率（Hz）：8000、16000、22050（默认）、24000、44100、48000 |
| `volume` | integer | 否 | 音量，0–100，默认 50 |
| `rate` | float | 否 | 语速倍率 |

### Qwen-TTS-Realtime 会话参数

| 参数 | 说明 |
|---|---|
| `voice` | 系统音色（必填） |
| `mode` | `server_commit`（默认）或 `commit` |
| `language_type` | `Auto`（默认）或指定语种 |
| `response_format` | `pcm`（默认）、`wav` 等 |

### Sambert 特有参数

| 参数 | 说明 |
|---|---|
| `model` | 同时决定发音人，如 `sambert-zhichu-v1` |
| `word_timestamp_enabled` | 启用字级时间戳 |
| `phoneme_timestamp_enabled` | 启用音素级时间戳（需同时开启字级） |

## 接入方式

### WebSocket 接入

所有模型均支持 WebSocket。接口地址因模型系列而异：

**Qwen-Audio-TTS / CosyVoice / Sambert：**
```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference   # 北京
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference  # 新加坡
```

**Qwen-TTS-Realtime：**
```
wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime       # 北京
wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime  # 新加坡
```

> **注意**：Qwen-TTS-Realtime 仍使用旧域名 `dashscope.aliyuncs.com`，尚未迁移至业务空间专属域名；而 Qwen-Audio-TTS、CosyVoice 和 Sambert 已推荐使用 `{WorkspaceId}` 专属域名。开发时请注意区分。

请求头统一要求 `Authorization: Bearer <api_key>`，可选 `X-DashScope-WorkSpace` 和 `X-DashScope-DataInspection`。鉴权在握手阶段验证，失败返回 HTTP 401/403。

### AOQ 接入

仅 Qwen-Audio-TTS 和 CosyVoice 支持 AOQ（Audio over QUIC）。流程为：AppServer 获取连接凭证 → 客户端初始化 AOQ SDK 建连 → 通过 Data 轨发送任务事件和文本 → 通过 Audio 轨接收合成音频。API Key 仅保存在 AppServer，不下发客户端。详见 [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)。

### SDK 覆盖

| SDK | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
|---|---|---|---|---|
| Python | ✅ | ✅ | ✅ (≥2.0.1) | ✅ |
| Java | ✅ | ✅ | ✅ (≥2.22.7) | ✅ |
| Node.js | ✅ | — | — | — |
| C# | ✅ | ✅ | — | ✅ |
| Ruby | ✅ | ✅ | — | ✅ |
| Android | ✅ | ✅ | — | ✅ |
| iOS | ✅ | ✅ | — | ✅ |
| HarmonyOS | ✅ | ✅ | — | ✅ |
| Flutter | ✅ | ✅ | — | ✅ |

Python SDK 中 Qwen-Audio-TTS 和 CosyVoice 共用 `client.audio.tts` 入口；C# / Ruby 中共用 `CosyVoiceSpeechSynthesizer` 类名（即使调用 Qwen-Audio-TTS 也使用该类）。移动端 SDK 通过统一的 NativeNui 接口调用，切换模型只需修改 model 和 voice 参数。

## 限制与注意事项

1. **地域限制**：Sambert 仅限北京地域；其余三个系列支持北京和新加坡，但 API Key 按地域隔离，不可跨域使用。
2. **音色匹配**：voice 必须与所选模型匹配。Qwen-Audio-TTS 使用 `_v3.1` 系列音色，CosyVoice 使用 `_v3` 或无后缀音色，混用会报错。
3. **流式输入约束**：必须先收到 `task-started` 后才能发送 `continue-task`；Sambert 完全不支持流式输入。
4. **SSML 支持**：Qwen-Audio-TTS / CosyVoice 的一次性输入模式支持 SSML，流式输入模式不支持。
5. **移动端安全**：禁止在客户端硬编码长期 API Key，应通过服务端生成临时 API Key 下发。
6. **域名迁移**：建议将 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，以获得更好的性能和稳定性。旧域名仍可正常使用。
7. **SDK 版本要求**：Qwen-TTS-Realtime Python SDK ≥ 2.0.1，Java SDK ≥ 2.22.7；Node.js SDK 需 v0.1.0+ 且 Node.js ≥ 18。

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


