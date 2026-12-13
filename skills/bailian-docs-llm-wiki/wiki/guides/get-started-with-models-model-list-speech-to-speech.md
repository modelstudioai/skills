# get started with models model list speech to speech

百炼平台的语音转语音（Speech-to-Speech）模型分为两类：面向实时双工语音对话的 Qwen-Audio 系列，以及面向多语言音视频同传的 Qwen-LiveTranslate 系列。全部模型的推理服务供应商均为阿里云百炼，主要在华北2（北京）与新加坡两个地域提供服务，计费与限流按地域分别定义。本文汇总各模型的能力、上下文限制、关键参数、调用协议与价格，便于选型和接入。

## 模型总览

完整清单见 [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md)。

| 模型 ID | 类别 | 输入模态 | 输出模态 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-live` | 实时双工对话（前后台协同） | 音频、文本 | 音频、文本 |
| `qwen-audio-3.1-realtime-plus` | 实时双工对话（标准版） | 音频、文本 | 音频、文本 |
| `qwen-audio-3.1-realtime-flash` | 实时双工对话（极速版） | 音频、文本 | 音频、文本 |
| `qwen-audio-3.0-realtime-plus` | 实时双工对话（3.0 标准版） | 音频、文本 | 音频、文本 |
| `qwen-audio-3.0-realtime-flash` | 实时双工对话（3.0 极速版） | 音频、文本 | 音频、文本 |
| `qwen3.8-livetranslate-flash-realtime` | 实时音视频同传 | 音频、图像 | 音频、文本 |
| `qwen3.5-livetranslate-flash-realtime` | 实时音视频同传 | 音频、图像 | 音频、文本 |
| `qwen3-livetranslate-flash` | 音视频翻译（HTTP，含离线） | 音频、图像 | 音频、文本 |

### 实时语音对话（Qwen-Audio）

- **3.1 realtime 系列**：支持 Function Calling、联网搜索、声音复刻、语音打断、说话人增强。plus 与 flash 的能力项一致，差异体现在价格与响应速度定位。参见 [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) 与 [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md)。
- **3.0 realtime 系列**：支持 Function Calling、联网搜索、语音打断、说话人增强；上下文限制中额外定义了思考模式相关上限。
- **`qwen-audio-3.1-live`**：支持应用/后台模型处理任务的同时继续与用户交谈，并播报任务进度与结果。提供两种模式：
  - **Client 模式**：任务由应用侧处理；
  - **Responses 模式**：由百炼调用指定的后台模型。
  两种模式均可通过函数调用接入业务工具。详见 [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md)。

### 实时同传（Qwen-LiveTranslate）

| 能力项 | qwen3.8-livetranslate-flash-realtime | qwen3.5-livetranslate-flash-realtime |
| --- | --- | --- |
| 源语言识别 | 60 种 | 60 种 |
| 语音输出语言 | 29 种 | 29 种 |
| 翻译热词 | 支持 | 支持 |
| 目标语种指定 | 支持 | 支持 |
| 源语种指定 | **不支持** | 支持 |
| 翻译区分发言人 | **支持** | 不支持 |

`qwen3-livetranslate-flash` 为较早版本，听懂 19 种语言、会说 10 种语言及 8 种中文方言，通过 HTTP API 调用，支持离线与实时两种翻译方式，见 [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md)。

> **注意**：`qwen3.8-livetranslate-flash-realtime` 与 `qwen3.5-livetranslate-flash-realtime` 的参数和事件存在差异（前者用 `session.output_modalities` 配置输出模态，流式译文通过 `response.text.delta` / `response.audio_transcript.delta` 返回），不能直接复用 3.5 的客户端代码。另外 [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) 的新加坡能力表未列出"翻译区分发言人"，与北京表（不支持）表述不完整，建议以北京表为准并在控制台复核。

## 关键参数

### 上下文限制（Token）

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| qwen-audio-3.1-realtime-plus / flash | 262,144 | 245,760 | 16,384 |
| qwen-audio-3.0-realtime-plus / flash | 65,535 | 57,344 | 8,192 |
| qwen-audio-3.0（思考模式下） | — | 16,384 | 8,192（最大思维链 1,024） |
| livetranslate 系列（3 / 3.5 / 3.8） | 53,248 | 49,152 | 4,096 |

其他限制：

- `qwen-audio-3.1-live`：前台模型的系统指令与函数配置文本合计最多 **65,536 Token**。
- `qwen-audio-3.1-realtime-flash`：音频历史上下文最多 **50 轮**，累计音频时长 **300 秒**。

### 会话与交互参数

| 参数 | 说明 |
| --- | --- |
| `enable_search` | 开启联网搜索，可与 Function Calling 同时启用（3.0/3.1 realtime 系列） |
| `enable_thinking` | `qwen-audio-3.1-realtime-flash` **不支持** |
| 交互模式 | `server_vad`、`smart_turn`、`smart_turn_v2`（推荐）、push-to-talk |
| 说话人增强 | 3.1-flash 仅在 `smart_turn` / `smart_turn_v2` 模式下生效 |
| 默认音色 | 3.1 realtime 系列为 `longanqian_v3.1` |
| `session.output_modalities` | 3.8-livetranslate 用于配置输出模态 |

> **注意**：3.0 realtime 文档给出了思考模式下的输入/输出/思维链上限，而 3.1 realtime-flash 明确不支持 `enable_thinking`。从 3.0 迁移到 3.1 时需移除思考模式相关配置。

## 使用方式

| 模型 | 协议 | 接入文档 |
| --- | --- | --- |
| qwen-audio-3.1/3.0 realtime 系列 | WebSocket、WebRTC、AOQ | 实时语音对话指南 + 语音对话 API 参考、客户端事件 |
| qwen-audio-3.1-live | WebSocket | Qwen-Audio-Live 接入指南 + Realtime API 目录 |
| qwen3.8 / qwen3.5-livetranslate-flash-realtime | Realtime API：AOQ、WebRTC、WebSocket | 实时音视频翻译 API 参考、实时翻译使用指南 |
| qwen3-livetranslate-flash | HTTP | Qwen3-LiveTranslate-Flash HTTP API 参考 |

调用时将模型 ID 填入请求（如 `qwen3.8-livetranslate-flash-realtime`）。WebSocket 连接地址与示例代码见对应使用指南。

### 快照版本

- `qwen3.5-livetranslate-flash-realtime-2026-05-19`：能力、上下文、价格、限流与主版本一致。
- `qwen3-livetranslate-flash-2025-12-01`：2025-12-01 快照，规格与主版本一致。

生产环境建议锁定快照版本以避免主版本更新带来的行为变化。

## 价格

### Qwen-Audio realtime（元/百万 Token）

华北2（北京）：

| 模型 | 文本输入 | 音频输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| qwen-audio-3.1-realtime-plus | 5 | 40 | 40 | 150 |
| qwen-audio-3.1-realtime-flash | 1.5 | 6 | 4.5 | 12 |
| qwen-audio-3.0-realtime-plus | 5 | 40 | 40 | 150 |
| qwen-audio-3.0-realtime-flash | 1.5 | 6 | 4.5 | 12 |

新加坡：

| 模型 | 文本输入 | 音频输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| qwen-audio-3.1-realtime-plus | 5.833 | 46.667 | 46.667 | 175.002 |
| qwen-audio-3.1-realtime-flash | 1.677 | 6.781 | 5.104 | 13.636 |
| qwen-audio-3.0-realtime-plus | 5.995 | 47.963 | 47.963 | 179.861 |
| qwen-audio-3.0-realtime-flash | 1.677 | 6.781 | 5.104 | 13.636 |

计费规则：仅输出文本时按文本输出单价计费；同时输出文本和音频时，**仅对音频收取输出费用**，伴随文本不另收输出费。

> **注意**：3.1 与 3.0 的 plus/flash 在北京价格完全相同，但新加坡的 plus 价格不同（3.1 略低）。跨地域部署时请以对应地域表格为准，不要按北京价格推算。

### qwen-audio-3.1-live（按会话时长计费）

| 地域 | 单价（元/秒） |
| --- | --- |
| 华北2（北京） | 0.003330 |
| 新加坡 | 0.005177 |

- 连接建立后，单次会话**至少按 3 秒计费**；超过 3 秒按实际时长计费。
- 发送文字消息、静音、空闲时间**均计入**会话时长。
- Responses 模式下百炼调用后台模型时，按该模型实际 Token 用量**另行计费**。

### LiveTranslate（元/百万 Token）

华北2（北京）：

| 模型 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| qwen3.8-livetranslate-flash-realtime | 40 | 3.3 | 100 | 160 |
| qwen3.5-livetranslate-flash-realtime | 40 | 3.3 | 100 | 160 |
| qwen3-livetranslate-flash | 10 | 4 | 10 | 40 |

新加坡：

| 模型 | 音频输入 | 图片输入 | 文本输出 | 音频输出 |
| --- | --- | --- | --- | --- |
| qwen3.8-livetranslate-flash-realtime | 54.688 | 4.01 | 145.835 | 218.752 |
| qwen3.5-livetranslate-flash-realtime | 56.207 | 4.122 | 149.884 | 224.826 |

以上均为调用原价，不含限时优惠，实际优惠请在百炼控制台模型市场查看。

## 限流

| 模型 | RPM | TPM | WebSocket 并发连接 |
| --- | --- | --- | --- |
| qwen-audio-3.1/3.0 realtime 系列 | 60 | 100,000 | 无单独限制 |
| qwen-audio-3.1-live | — | — | **最多 5 条** |
| qwen3.8 / qwen3.5-livetranslate-flash-realtime | 10 | 100,000 | — |
| qwen3-livetranslate-flash | 100 | 100,000 | — |

- realtime 系列的 WebSocket **RPM 按连接请求次数统计**，与模型响应次数无关；因此长连接内的多轮对话不会消耗 RPM，但频繁重连会快速触顶。
- LiveTranslate realtime 的 RPM 仅为 10，重连风暴场景需做退避重试。

## 限制与注意事项

1. **地域差异**：所有模型均在华北2（北京）与新加坡提供，新加坡为国际部署范围，价格普遍高于北京；`qwen3-livetranslate-flash` 的价格表仅给出北京数据。
2. **计费口径不统一**：`qwen-audio-3.1-live` 按秒计费（含空闲），其余按 Token 计费。长连接空闲场景下 live 的成本会持续累积，需在业务侧主动断开。
3. **并发模型不同**：live 有硬性 5 连接上限，realtime 系列无单独并发限制但受 RPM 60 约束，容量规划方式不同。
4. **音频历史裁剪**：3.1-realtime-flash 的音频历史仅保留 50 轮 / 300 秒，长会话需自行做摘要或上下文管理。
5. **同传能力取舍**：需要"区分发言人"选 3.8；需要"指定源语种"选 3.5，二者不可兼得。
6. **输入限制**：live 的系统指令 + 函数配置文本合计 65,536 Token，工具数量较多时需注意裁剪。
7. **版本迁移**：3.0 → 3.1 上下文大幅扩容（65,535 → 262,144），但思考模式参数被移除；3.5 → 3.8 同传的事件与参数不兼容，需按各自 API 参考调整。

## 来源文档

- [语音转语音](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-speech-to-speech)
- [qwen-audio-3.1-live](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen-audio-3-1-live.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-live)
- [qwen-audio-3.1-realtime-plus](../../raw/_short/qwen-audio-3-1-realtime-plus-279587b932ffd244.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-plus)
- [qwen-audio-3.1-realtime-flash](../../raw/_short/qwen-audio-3-1-realtime-flash-5b9fe71827656bd5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-realtime-flash)
- [qwen-audio-3.0-realtime-flash](../../raw/_short/qwen-audio-3-0-realtime-flash-989889f16aad7b46.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-flash)
- [qwen3.8-livetranslate-flash-realtime](../../raw/_short/qwen3-8-livetranslate-flash-realtime-ff0ad972469d86fe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-livetranslate-flash-realtime)
- [qwen-audio-3.0-realtime-plus](../../raw/_short/qwen-audio-3-0-realtime-plus-8f2970aa9a34c9eb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-0-realtime-plus)
- [qwen3.5-livetranslate-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-speech-to-speech/qwen3-6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-6)
- [qwen3-livetranslate-flash](../../raw/_short/model-qwen3-livetranslate-flash-ab59306224bb16b8.md) · [官网](https://help.aliyun.com/zh/model-studio/model-qwen3-livetranslate-flash)


