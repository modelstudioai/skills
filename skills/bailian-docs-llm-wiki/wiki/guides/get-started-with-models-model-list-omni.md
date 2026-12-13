# get started with models model list omni

百炼全模态（Omni）系列模型支持文本、图片、音频、视频输入，可分为**非实时（音视频理解/内容分析）**与**实时（Realtime 音视频交互）**两类。本页汇总 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) 目录下 7 个模型的模态能力、上下文限制、关键参数、调用方式与计费/限流差异，供选型与接入时快速查阅。所有模型的推理服务供应商均为阿里云百炼。

## 模型总览

| 模型 | 类型 | 输入模态 | 输出模态 | 支持地域 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash` | 非实时 | 文本、图片、音频、视频 | 文本 | 北京、新加坡、中国香港、东京、法兰克福、弗吉尼亚 |
| `qwen3.8-omni-flash-realtime` | 实时 | 文本、流式音频、视频（连续图像帧） | 文本、音频 | 北京、新加坡 |
| `qwen3.5-omni-plus` | 非实时 | 文本、图片、音频、视频 | 文本、音频 | 北京、新加坡 |
| `qwen3.5-omni-flash` | 非实时 | 文本、图片、音频、视频 | 文本、音频 | 北京、新加坡 |
| `qwen3-omni-flash` | 非实时 | 文本、图片、音频、视频 | 文本、音频 | 北京、新加坡 |
| `qwen3.5-omni-plus-realtime` | 实时 | 文本、图片、音频、视频 | 文本、音频 | 北京、新加坡 |
| `qwen3.5-omni-flash-realtime` | 实时 | 文本、图片、音频、视频 | 文本、音频 | 北京、新加坡 |

跨地域调用需使用**对应地域的 API Key**，不能混用。

`qwen3.5-omni-plus`、`qwen3.5-omni-flash`、`qwen3.5-omni-plus-realtime`、`qwen3.5-omni-flash-realtime` 均有 `-2026-03-15` 快照版本，主版本当前功能等同于该快照；生产环境建议锁定快照版本以避免行为漂移。

## 能力对比

### 非实时模型

| 能力 | qwen3.8-omni-flash | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
| --- | --- | --- | --- | --- |
| Function Calling | 支持（自定义工具） | 支持（Chat Completions，文本输出） | 支持（Chat Completions，文本输出） | 北京支持；新加坡不支持 |
| 结构化输出 | 不支持 | 支持 JSON Object | 不支持 | 不支持 |
| 联网搜索 | 支持（Responses 内置工具 `web_search`） | 支持 | 支持 | 不支持 |
| 缓存 | 隐式缓存自动生效 + Responses Session 缓存 | 不支持 | 不支持 | 不支持 |
| 批量推理 | 不支持 | 支持 | 支持 | 不支持 |
| 深度思考 | 默认开启，可调思考强度 | 不支持 | 不支持 | 不支持 |
| 流式输出 | 不支持 | 支持 | 支持 | 不支持 |
| 多通道音频 | 支持空间音频，`use_multichannel` 开启 | — | — | — |
| 音频输入语种 | 113 种语言/方言 | 60+ 种 | 60+ 种 | 20 种语音交互（119 种文本交互） |

详见 [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md)、[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md)、[qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) 与 [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md)。

> **注意**：`qwen3.5-omni-plus` / `qwen3.5-omni-flash` 的**主版本标注支持批量推理，而 `-2026-03-15` 快照版本标注不支持**。若业务依赖 Batch，请使用主版本名称并在控制台确认实际可用性。

> **注意**：`qwen3-omni-flash` 的能力表标注"深度思考：不支持"，但上下文限制与价格表中仍列出思考模式的输入/输出长度与单价（最大思维链 32768）。该信息存在不一致，接入前请以控制台或最新 API 文档为准。

### 实时模型

| 能力 | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus-realtime | qwen3.5-omni-flash-realtime |
| --- | --- | --- | --- |
| Function Calling | 支持 | 支持 | 支持 |
| MCP 工具 | 支持远程 MCP | 不支持 | 不支持 |
| 联网搜索 | 支持 | 支持 | 支持 |
| 语音打断 | 支持 | 支持（智能语义打断） | 支持（智能语义打断） |
| 多通道音频 | WebSocket 支持 1/2/4 声道，16 kHz PCM | — | — |
| 视频聚合 | `session.video.input.representation_compact` | — | — |
| 音色 | 默认 `Tina`，可配置 | 可控语音对话 | 可控语音对话 |
| 接入协议 | WebSocket / WebRTC / AOQ | Realtime API | Realtime API |

## 上下文与历史限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| qwen3.8-omni-flash | 1M Token | 991,808（非思考）/ 983,616（思考） | 131,072 |
| qwen3.5-omni-plus / flash | 262,144 | 196,608 | 65,536 |
| qwen3.5-omni-*-realtime | 262,144 | 196,608 | 65,536 |
| qwen3-omni-flash | 65,536 | 49,152（思考模式 16,384） | 16,384 |
| qwen3.8-omni-flash-realtime | 输入 Token 总数上限 196,608 | — | 65,536 |

`qwen3.8-omni-flash-realtime` 额外有媒体历史限制（见 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md)）：

- 音频历史：最多 100 轮，累计 600 秒；
- 视频历史：最多 50 轮，累计 240 秒；
- 超出轮次或累计时长时，**自动丢弃更早的历史**；累计时长指保留的媒体时长，不等于会话总时长。

Qwen3.5-Omni 非实时版本宣称支持超过 10 小时音频理解、超过 400 秒 720P（1 FPS）音视频理解，实际仍受上表 Token 上限约束。

## 关键参数

| 参数 / 配置 | 适用模型 | 说明 |
| --- | --- | --- |
| `use_multichannel` | qwen3.8-omni-flash（Chat Completions） | 开启多通道/空间音频输入 |
| `session.video.input.representation_compact` | qwen3.8-omni-flash-realtime | 视频聚合，默认 `none`，可设 `normal` |
| 音色参数（默认 `Tina`） | qwen3.8-omni-flash-realtime | 取值见音色列表 |
| 思考强度 | qwen3.8-omni-flash | 深度思考默认开启，可调节强度 |
| 内置工具 `web_search` | qwen3.8-omni-flash（Responses） | 联网搜索 |
| Session 缓存 | qwen3.8-omni-flash（Responses） | 与隐式缓存并存，隐式缓存自动生效 |
| 音频格式 | qwen3.8-omni-flash-realtime 多通道 | 必须 16 kHz PCM，1/2/4 声道 |

## 使用方式

- **非实时理解**：通过 Chat Completions 或 Responses 调用（`qwen3.8-omni-flash` 两者皆可；Qwen3.5/Qwen3 系列文档仅列出 Chat Completions）。
- **实时交互**：通过 Realtime API 接入；`qwen3.8-omni-flash-realtime` 支持 WebSocket、WebRTC、AOQ。
- **WebSocket 接入约束**：`qwen3.8-omni-flash-realtime` 必须使用**绑定业务空间的 WebSocket 地址**，否则连接不可用。
- Function Calling 在 Qwen3.5 非实时模型上仅适用于 **Chat Completions + 文本输出**场景，音频输出模式下不要依赖工具调用。

## 价格与限流

华北2（北京）原价，单位：元 / 百万 Token（不含活动优惠，以控制台为准）：

| 模型 | 输入：音频 | 输入：文本/图片/视频 | 输出：文本 | 输出：音频 |
| --- | --- | --- | --- | --- |
| qwen3.8-omni-flash-realtime | 6 | 1.5 | 4.5 | 12 |
| qwen3.5-omni-flash | 18 | 2.2 | 13.3 | 72（文本+音频，文本不计费） |
| qwen3.5-omni-flash-realtime | 27 | 3.3 | 20 | 107（同上） |
| qwen3.5-omni-plus | 53 | 7 | 40 | 213（同上） |
| qwen3.5-omni-plus-realtime | 80 | 10 | 60 | 300（同上） |
| qwen3-omni-flash | 15.8 | 文本 1.8 / 图片视频 3.3 | 6.9（纯文本输入）/ 12.7（含多模态输入） | 62.6（文本+音频，文本不计费） |

- 新加坡地域单价普遍高于北京（约 1.2–1.6 倍），需按地域分别核算。
- `qwen3.5-omni-plus` / `flash` 的 **Batch File** 输入输出约为实时调用价的 5 折，**Batch Chat 不打折**。
- `qwen3.8-omni-flash` 的价格未在模型页列出，需查阅统一的模型价格页。

限流：除 `qwen3.8-omni-flash-realtime` 为 **60 RPM / 2,000,000 TPM** 外，其余模型在北京与新加坡均为 **60 RPM / 100,000 TPM**。

免费额度：`qwen3.8-omni-flash-realtime` 提供 100 万 Token，**仅限华北2（北京）**，有效期为开通百炼、模型发布或申请通过之日起 90 天（以较晚者为准）。

## 限制和注意事项

1. **计费口径差异**：`qwen3.8-omni-flash-realtime` 输出语音时，音频与对应文本**分别计费**；Qwen3.5-Omni-Realtime 系列**仅对音频计费**，对应文本不计费。迁移时需重算成本。
2. **输出模态差异**：`qwen3.8-omni-flash` 只输出文本，需要语音输出请选 Realtime 或 Qwen3.5/Qwen3 非实时模型。
3. **流式与批量互斥场景**：`qwen3.8-omni-flash` 不支持流式输出与批量推理；`qwen3-omni-flash` 同样不支持流式、批量、联网搜索与缓存。
4. **结构化输出**：仅 `qwen3.5-omni-plus`（含快照）支持 JSON Object，其余全模态模型均不支持，需要严格 JSON 时优先选它或改用文本模型。
5. **地域能力不对齐**：`qwen3-omni-flash` 在新加坡不支持 Function Calling；`qwen3.8-omni-flash` 的多地域覆盖不代表所有地域功能一致，跨地域部署前逐项核对。
6. **历史裁剪**：Realtime 会话超限时静默丢弃早期音视频历史，长会话需自行做摘要或状态外置。

> **注意**：`qwen3.5-omni-flash-realtime` 与 `qwen3.5-omni-plus-realtime` 的**新加坡主版本能力表未列出 MCP 工具项**，而快照版本明确标注"不支持"；按不支持处理更安全。

> **注意**：各模型页的价格与限流为文档快照值，且不含限时优惠。上线前请以[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)与最新价格/限流页为准。

## 来源文档

- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)


