# get started with models model list speech to speech

百炼平台的语音转语音（Speech-to-Speech）模型分为三类：实时双工语音对话（Qwen-Audio Realtime 系列）、可并行处理后台任务的语音 Agent（Qwen-Audio-Live）、以及多语言实时音视频同传（Qwen3-LiveTranslate 系列）。本页汇总各模型的能力矩阵、上下文与音频限制、计费方式、限流以及接入协议，便于开发者在选型阶段快速比对。完整模型清单见 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md)。

## 模型总览

| 模型 ID | 类别 | 输入模态 | 输出模态 | 接入协议 |
| --- | --- | --- | --- | --- |
| `qwen-audio-3.1-live` | 语音 Agent（双工 + 后台任务） | 文本、音频 | 文本、音频 | WebSocket |
| `qwen-audio-3.1-realtime-plus` | 实时对话（质量优先） | 文本、音频 | 文本、音频 | Realtime API |
| `qwen-audio-3.1-realtime-flash` | 实时对话（速度/成本优先） | 文本、音频 | 文本、音频 | WebSocket、WebRTC、AOQ |
| `qwen-audio-3.0-realtime-plus` | 实时对话（上一代标准版） | 文本、音频 | 文本、音频 | Realtime API |
| `qwen-audio-3.0-realtime-flash` | 实时对话（上一代极速版） | 文本、音频 | 文本、音频 | Realtime API |
| `qwen3.8-livetranslate-flash-realtime` | 实时同传 | 音频、图像 | 文本、音频 | AOQ、WebRTC、WebSocket |
| `qwen3.5-livetranslate-flash-realtime` | 实时同传 | 音频、图像 | 文本、音频 | Realtime API |
| `qwen3-livetranslate-flash` | 同传（离线 + 实时） | 音频、图像 | 文本、音频 | HTTP API |

所有模型的推理服务供应商均为阿里云百炼；除 `qwen3-livetranslate-flash` 的价格表仅列出华北2（北京）外，其余模型均同时提供华北2（北京）与新加坡（国际部署）两个地域。

## 能力对比

### 实时语音对话（Qwen-Audio Realtime）

| 能力项 | 3.1-realtime-plus | 3.1-realtime-flash | 3.0-realtime-plus | 3.0-realtime-flash |
| --- | --- | --- | --- | --- |
| Function Calling | 支持 | 支持 | 支持 | 支持 |
| 联网搜索（`enable_search`） | 支持 | 支持 | 支持 | 支持 |
| 语音打断 | 支持 | **不支持** | 支持 | 支持 |
| 说话人增强 | 支持 | 支持（仅 `smart_turn` / `smart_turn_v2`） | 支持 | 支持 |
| 声音复刻 | 支持 | 支持 | — | — |
| 思考模式 | — | 不支持 `enable_thinking` | 有思考模式上下文约束 | 有思考模式上下文约束 |

- 联网搜索通过 `enable_search` 开启，**可与 Function Calling 同时启用**。
- 3.1 系列默认音色为 `longanqian_v3.1`。
- `qwen-audio-3.1-realtime-flash` 支持的交互模式：`server_vad`、`smart_turn`、`smart_turn_v2`（推荐）、push-to-talk。

> **注意**：同代的 plus 与 flash 在语音打断上能力不一致——[qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) 标注支持语音打断，而 [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 明确标注不支持。若业务依赖打断（barge-in），不要按“同代能力一致”假设选型。

> **注意**：3.0 系列文档给出了思考模式下的输入/输出/思维链长度，而 3.1-realtime-flash 明确不支持 `enable_thinking`。从 3.0 迁移到 3.1 时需移除思考模式相关配置。

### 语音 Agent：qwen-audio-3.1-live

支持实时双工语音对话：后台任务执行期间，语音模型仍可与用户交谈并播报进度与结果。两种工作模式：

- **Client 模式**：由应用侧处理任务；
- **Responses 模式**：由百炼调用指定的后台模型。

两种模式均可通过函数调用接入业务工具。输入限制：前台模型的系统指令与函数配置文本合计最多 **65,536 Token**。详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。

### 实时同传（Qwen3-LiveTranslate）

| 能力项 | qwen3.8-…-realtime | qwen3.5-…-realtime | qwen3-livetranslate-flash |
| --- | --- | --- | --- |
| 可识别源语言 | 60 种 | 60 种 | 19 种 |
| 可输出语音语言 | 29 种 | 29 种 | 10 种语言 + 8 种中文方言 |
| 源语种指定 | **不支持** | 支持 | — |
| 目标语种指定 | 支持 | 支持 | — |
| 翻译热词 | 支持 | 支持 | — |
| 翻译区分发言人 | 支持 | **不支持** | — |

> **注意**：3.8 与 3.5 在“源语种指定”和“区分发言人”上恰好相反，且两者的客户端/服务端事件与参数存在差异（3.8 使用 `session.output_modalities` 配置输出模态，流式译文通过 `response.text.delta` 或 `response.audio_transcript.delta` 返回）。升级模型版本时不能仅替换模型 ID，需同步核对事件协议，参见 [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) 与 [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md)。

## 上下文与音频历史限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| qwen-audio-3.1-realtime-plus / flash | 262,144 | 245,760 | 16,384 |
| qwen-audio-3.0-realtime-plus / flash | 65,535 | 57,344（思考模式 16,384） | 8,192（思考模式 8,192，思维链 ≤1,024） |
| qwen3.8 / 3.5-livetranslate-flash-realtime | 53,248 | 49,152 | 4,096 |
| qwen3-livetranslate-flash | 53,248 | 49,152 | 4,096 |
| qwen-audio-3.1-live | — | 系统指令 + 函数配置合计 ≤65,536 | — |

单位均为 Token。此外，`qwen-audio-3.1-realtime-flash` 对音频历史上下文另有约束：**最大 50 轮、累计音频时长 300 秒**。长会话需自行裁剪历史音频，否则会触及该上限。

## 计费

### 按 Token 计费（Realtime / LiveTranslate）

华北2（北京），单位：元/百万 Token。

| 模型 | 文本输入 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- | --- |
| qwen-audio-3.1-realtime-plus | 5 | 40 | — | 40 | 150 |
| qwen-audio-3.1-realtime-flash | 1.5 | 6 | — | 4.5 | 12 |
| qwen-audio-3.0-realtime-plus | 5 | 40 | — | 40 | 150 |
| qwen-audio-3.0-realtime-flash | 1.5 | 6 | — | 4.5 | 12 |
| qwen3.8-livetranslate-flash-realtime | — | 40 | 3.3 | 100 | 160 |
| qwen3.5-livetranslate-flash-realtime | — | 40 | 3.3 | 100 | 160 |
| qwen3-livetranslate-flash | — | 10 | 4 | 10 | 40 |

计费规则（Realtime 系列）：**仅输出文本时按文本输出单价计费；同时输出文本和音频时，仅对音频收取输出费用，伴随文本不另收输出费。**

新加坡地域单价更高（例如 3.1-realtime-plus 音频输出 175.002 元/百万 Token，3.1-realtime-flash 音频输出 13.636 元/百万 Token），跨境部署需按地域表核算成本。以上均为原价，不含限时优惠，实际优惠以百炼控制台模型市场为准。

### 按会话时长计费（qwen-audio-3.1-live）

- 计费单位：元/秒。华北2（北京）0.003330，新加坡 0.005177。
- 连接建立后**单次会话至少按 3 秒计费**，超过 3 秒按实际时长计费。
- **发送文字消息、静音、空闲时间同样计入会话时长**——不要靠保持空闲连接来“省钱”，应在空闲时主动断开。
- Responses 模式下百炼调用后台模型时，按该模型的实际 Token 用量**另行计费**。

## 限流

| 模型 | RPM | TPM | 并发连接 |
| --- | --- | --- | --- |
| qwen-audio-3.1-live | — | — | WebSocket 最多同时 5 条连接 |
| qwen-audio-3.1-realtime-plus | 60 | 100,000 | 无单独并发连接数限制 |
| qwen-audio-3.1-realtime-flash | 60 | 100,000 | 无单独并发连接数限制 |
| qwen-audio-3.0-realtime-plus / flash | 60 | 100,000 | — |
| qwen3.8 / 3.5-livetranslate-flash-realtime | 10 | 100,000 | — |
| qwen3-livetranslate-flash | 100 | 100,000 | — |

关键语义：**Realtime 模型的 WebSocket RPM 按“连接请求次数”统计，与模型响应次数无关**。因此长连接复用不会消耗 RPM，而频繁重连（如断线重试风暴）会迅速打满 RPM 60 的配额；客户端应实现指数退避重连。

> **注意**：`qwen-audio-3.1-live` 有明确的 5 条 WebSocket 并发上限，而 3.1-realtime 系列声明“无单独并发连接数限制”。两类模型的容量规划口径不同，不可混用。

## 使用方式

1. **实时语音对话（3.0 / 3.1 Realtime）**：通过 Realtime API 接入，参考「实时语音对话指南」与「语音对话 API 参考 / 客户端事件」。3.1-realtime-flash 额外支持 WebRTC 与 AOQ，弱网或浏览器端可优先考虑。
2. **语音 Agent（3.1-live）**：使用独立的 Qwen-Audio-Live 接入指南与 API 参考，先确定 Client / Responses 模式，再注册函数工具。
3. **实时同传（3.8 / 3.5 realtime）**：通过 Realtime API 的 AOQ、WebRTC 或 WebSocket 调用，模型 ID 即上表所列；协议选型见「实时音视频翻译 API 参考」，连接地址与示例见「实时翻译使用指南」。
4. **离线/实时同传（qwen3-livetranslate-flash）**：走 HTTP API，接入方式与其他 Realtime 模型不同，适合非长连接场景。

### 快照版本

生产环境建议锁定快照版本以避免默认版本滚动带来的行为变化：

- `qwen3.5-livetranslate-flash-realtime-2026-05-19`（能力、上下文、价格、限流与主版本一致）
- `qwen3-livetranslate-flash-2025-12-01`（2025-12-01 快照，规格与主版本一致）

## 注意事项汇总

- **地域差异**：新加坡为国际部署，单价与部分能力表项与北京不完全一致；`qwen3-livetranslate-flash` 的价格表仅给出北京单价，但限流表列出了新加坡，跨境成本需另行确认。
- **能力表缺项**：`qwen3.5-livetranslate-flash-realtime` 新加坡能力表未列出“翻译区分发言人”，北京表标注为不支持，按不支持处理更安全。
- **文档链接命名**：模型清单中 `qwen3.5-livetranslate-flash-realtime` 指向的文件名为 `qwen3-6.md`，属历史命名，检索时以模型 ID 为准。
- **协议不通用**：LiveTranslate 3.8 与 3.5 的事件/参数存在差异；`qwen3-livetranslate-flash` 为 HTTP API，不能直接套用 WebSocket 示例代码。
- **音频历史裁剪**：3.1-realtime-flash 的 50 轮 / 300 秒音频上限独立于 Token 上下文上限，长会话需双维度控制。

## 来源文档

- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)


