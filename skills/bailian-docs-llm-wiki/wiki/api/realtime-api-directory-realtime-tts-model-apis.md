# realtime api directory realtime tts model apis

百炼实时语音合成（Realtime TTS）API 目录汇总了 Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 和 Sambert 四类模型的接入方式。所有模型均基于 WebSocket 协议提供流式音频输出，其中 Qwen-Audio-TTS 与 CosyVoice 共享 `run-task` / `continue-task` / `finish-task` 双向流式事件协议并额外支持 AOQ 接入；Qwen-TTS-Realtime 采用独立的 `session.update` 会话协议；Sambert 为一次性文本输入模式且仅限北京地域。本页整理各模型的协议差异、关键参数、SDK 覆盖范围与接入注意事项，便于开发者快速选型和落地。

## 支持的模型与协议概览

| 模型系列 | 代表型号 | 交互协议 | 流式文本输入 | AOQ 接入 | 可用地域 |
| --- | --- | --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash`、`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | run-task / continue-task / finish-task（duplex） | ✅ | ✅ | 北京、新加坡 |
| CosyVoice | `cosyvoice-v3-plus`、`cosyvoice-v3-flash` | run-task / continue-task / finish-task（duplex） | ✅ | ✅ | 北京、新加坡 |
| Qwen-TTS-Realtime | `qwen3-tts-flash-realtime` | session.update / input_text_buffer.append / commit | ✅（server_commit / commit 两种模式） | ❌ | 北京、新加坡 |
| Sambert | `sambert-zhichu-v1`、`sambert-zhijia-v1` 等数十个发音人 | run-task（streaming=out），无 continue/finish | ❌（一次性提交） | ❌ | **仅北京** |

模型总入口见 [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md)，其他模型分支见 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md)。

> **注意**：Sambert 不支持流式输入，待合成文本必须在 `run-task` 的 `input.text` 中一次性发送，也不支持 `continue-task` 和 `finish-task` 指令（见 [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md)）。若业务需要"边说边合"，请选择 Qwen-Audio-TTS、CosyVoice 或 Qwen-TTS-Realtime。

## 接口地址与鉴权

### WebSocket 地址

Qwen-Audio-TTS、CosyVoice、Sambert 使用统一的 Inference 路径，通过业务空间专属域名接入：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference      # 华北2（北京）
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference  # 新加坡
```

Qwen-TTS-Realtime 使用独立的 Realtime 路径，模型通过 URL 查询参数指定：

```
wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime       # 北京
wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime  # 新加坡
```

详见 [WebSocket 接入指南（Qwen-Audio-TTS）](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) 与 [WebSocket 接入指南（Qwen-TTS-Realtime）](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md)。

> **注意**：官方建议将旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.<region>.maas.aliyuncs.com` 专属域名以获得更好的性能与稳定性。但部分 SDK 示例（如 Node.js SDK 默认 `baseUrl` 仍为 `dashscope.aliyuncs.com`）尚未同步更新，实际使用时请显式设置新域名。

### 请求头

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <your_api_key>`，握手阶段校验，失败返回 HTTP 401/403 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `user-agent` | 否 | 客户端标识 |
| `X-DashScope-DataInspection` | 否 | 数据合规检测，非必要勿启用 |

移动端应用请勿硬编码长期 API Key，建议由 AppServer 生成临时 API Key 下发给客户端。

## 事件交互流程

### Qwen-Audio-TTS / CosyVoice（duplex 双向流式）

两类模型共用同一套事件协议，完整字段定义见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 和 [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md)：

1. 建连后立即发送 `run-task`（配置模型、音色、采样率等），等待服务端 `task-started`。
2. **收到 `task-started` 后**才能通过 `continue-task` 分段发送文本；同时接收 `result-generated`（句子元信息）和二进制音频帧。
3. 文本发送完毕后发送 `finish-task`，继续接收剩余音频直到 `task-finished`；失败时返回 `task-failed`。

`run-task` 关键字段：`header.streaming` 固定为 `duplex`，`payload.task_group=audio`、`task=tts`、`function=SpeechSynthesizer`，`parameters.text_type=PlainText`。

### Qwen-TTS-Realtime（会话式）

采用类 OpenAI Realtime 的事件风格：连接建立后服务端先返回 `session.created`，客户端发送 `session.update` 配置音色、模式和输出格式，随后追加文本并触发合成。支持两种模式：

- **server_commit**（默认）：服务端自动判断分段与合成时机，平衡延迟与质量，推荐大多数场景。
- **commit**：客户端手动提交每段文本，延迟最低，但需自行保证句子完整性。

### Sambert（单向输出）

`header.streaming` 固定为 `out`，文本在 `run-task.payload.input.text` 中一次性传入。服务端依次返回 `task-started` → 多个 `result-generated`（含字级/音素级时间戳）→ `task-finished`。

## 关键参数

### 通用合成参数（Qwen-Audio-TTS / CosyVoice）

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `model` | string | — | 必填，模型 ID |
| `voice` | string | — | 必填，须与模型匹配；支持系统音色、复刻音色、音色设计音色 |
| `format` | string | `mp3` | `pcm` / `wav` / `mp3` / `opus` |
| `sample_rate` | int | 22050 | 8000 / 16000 / 22050 / 24000 / 44100 / 48000（Qwen-Audio-TTS 文档未列出 48000，以实际模型规格为准） |
| `volume` | int | 50 | [0, 100] |
| `rate` | float | — | 语速倍率 |

> **注意**：Qwen-Audio-TTS 客户端事件文档中 `sample_rate` 取值列表截断于 44100，而 CosyVoice 明确包含 48000。两者底层能力可能一致，但请以各自最新接口参考为准，不要跨模型假设参数完全相同。

### Qwen-TTS-Realtime 特有参数

- `mode`：`server_commit`（默认）或 `commit`
- `language_type`：默认 `Auto`；单一语种场景建议显式指定（`Chinese`、`English`、`Japanese`、`Korean`、`French`、`German`、`Italian`、`Portuguese`、`Spanish`、`Russian`），效果优于 Auto
- `response_format`：默认 `pcm`，另支持 `wav` 等

### Sambert 特有约束

- 通过 `model` 选择发音人（如 `sambert-zhichu-v1`），**没有独立的 `voice` 参数**
- 每个音色有最佳默认采样率（16k 或 48k），升采样不会带来额外音质提升
- 支持字级时间戳（`WordTimestampEnabled`）和音素级时间戳（需同时开启字级）

## SDK 覆盖矩阵

| 语言/平台 | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
| --- | :-: | :-: | :-: | :-: |
| Python | ✅ | ✅ | ✅ (≥2.0.1) | ✅ |
| Java | ✅ | ✅ | ✅ (≥2.22.7) | ✅ |
| Node.js | ✅ (0.1.0) | ❌ | ❌ | ❌ |
| C# | ✅ | ✅ | ❌ | ✅ |
| Ruby | ✅ | ✅ | ❌ | ✅ |
| Android | ✅ | ✅ | ❌ | ✅ |
| iOS | ✅ | ✅ | ❌ | ✅ |
| HarmonyOS | ✅ | ✅ | ❌ | ✅ |
| Flutter | ✅ | ✅ | ❌ | ✅ |

Python / Java SDK 中 Qwen-Audio-TTS 与 CosyVoice 共用 `client.audio.tts` 入口，切换模型只需修改 `model` 和 `voice`。C# / Ruby 中两系列也共用 `CosyVoiceSpeechSynthesizer` 类。Flutter / HarmonyOS 移动端 SDK 同样复用同一套双向流式接口。

> **注意**：[CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) 的参数表中 `Model` 默认值为 `qwen-audio-3.1-tts-flash`、`Voice` 默认值为 `longanfengyue_v3.1`，这与该页标题"CosyVoice"及快速开始示例中的 `cosyvoice-v3-flash` 不一致。使用时请**显式指定** `Model` 和 `Voice`，不要依赖默认值。

## AOQ 接入

Qwen-Audio-TTS 和 CosyVoice 额外支持 AOQ（Audio over QUIC）传输：客户端通过 Data 轨提交文本和任务事件，通过 Audio 轨接收合成语音。适用于对弱网抗性和首包延迟敏感的移动端场景。

核心流程（详见 [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)）：

1. **AppServer 获取连接凭证**：POST `https://{endpoint}/api/v1/webrtc/inference?model=<model>`，携带 `Authorization` 和 `x-dashscope-rtc-transport: moq` 头。API Key 仅保存在 AppServer。
2. **下发连接参数**：将网关响应的 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`workspaceIdHash` 映射到 `AoqConnectConfig` 传给客户端。
3. **客户端建连**：用 AOQ SDK 创建引擎、注册回调，在 `onDataMsg` 中解析模型事件，在 Audio 轨回调中接收音频。

纯文本合成无需申请麦克风或摄像头权限。使用 Opus 传输时需同时导入 Opus 插件。Token Plan 用户的 `WorkspaceId` 固定为 `token-plan`。

## 限制与注意事项

- **事件时序严格**：duplex 协议下必须等到 `task-started` 才能发 `continue-task`；提前发送会导致任务失败。
- **音色与模型绑定**：`voice` 必须属于所选模型的音色列表，跨模型混用会报错。例如 `longanhuan_v3.1` 对应 Qwen-Audio-TTS 3.1 系列，`longanyang` 对应 CosyVoice v3。
- **Sambert 地域限制**：仅北京可用，新加坡部署的业务无法调用。
- **Qwen-TTS-Realtime 协议不兼容**：其 `session.*` 事件体系与 duplex 协议完全不同，不可混用 SDK 或事件处理逻辑。
- **域名迁移过渡期**：新旧域名并存，但 SDK 默认值更新进度不一，集成时务必检查实际连接的 endpoint。
- **移动端安全**：禁止在 APK/IPA 中嵌入长期 API Key，统一走临时 Key 方案。
- **采样率上限因模型而异**：不要假设所有模型都支持 48kHz，查阅对应模型的参数表确认。

## 来源文档

- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)


