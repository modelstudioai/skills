# get started with models model list omni

全模态（Omni）系列模型支持文本、图片、音频、视频混合输入，部分型号还可输出语音，可用于音视频理解、内容分析和实时语音对话。本页汇总百炼平台上全模态模型的清单、能力差异、上下文与限流约束、调用入口及计费要点，便于快速选型和接入。完整清单见 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md)。

## 模型清单与选型

按调用形态分为两类：**非实时（离线理解）** 走 Chat Completions / Responses，**Realtime（实时交互）** 走 WebSocket / WebRTC。

| 模型 | 形态 | 输入模态 | 输出模态 | 典型场景 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash` | 非实时 | 文本/图片/音频/视频 | 文本 | 音视频理解与内容分析，长上下文 |
| `qwen3.5-omni-plus` | 非实时 | 文本/图片/音频/视频 | 文本 + 音频 | 高质量音视频理解、语音播报 |
| `qwen3.5-omni-flash` | 非实时 | 文本/图片/音频/视频 | 文本 + 音频 | 性价比优先的音视频理解 |
| `qwen3-omni-flash` | 非实时 | 文本/图片/音频/视频 | 文本 + 音频 | 上一代，短上下文场景 |
| `qwen3.8-omni-flash-realtime` | 实时 | 文本/流式音频/视频帧 | 文本 + 音频 | 实时音视频交互，支持 MCP |
| `qwen3.5-omni-plus-realtime` | 实时 | 文本/图片/音频/视频 | 文本 + 音频 | 高质量实时语音对话 |
| `qwen3.5-omni-flash-realtime` | 实时 | 文本/图片/音频/视频 | 文本 + 音频 | 低成本实时语音对话 |

所有模型的推理服务供应商均为阿里云百炼。`qwen3.5-omni-*` 系列均提供 `-2026-03-15` 快照版本，主版本（不带日期后缀）功能等同于该快照；需要行为稳定时建议显式指定快照名。

## 能力对比

### 非实时模型

| 能力 | qwen3.8-omni-flash | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
| --- | --- | --- | --- | --- |
| Function Calling | 支持 | 支持（Chat Completions，文本输出） | 支持（Chat Completions，文本输出） | 北京支持 / 新加坡不支持 |
| 结构化输出 | 不支持 | 支持 JSON Object | 不支持 | 不支持 |
| 联网搜索 | 支持（Responses 内置工具 `web_search`） | 支持 | 支持 | 不支持 |
| 缓存 | 隐式缓存 + Responses Session 缓存 | 不支持 | 不支持 | 不支持 |
| 批量推理 | 不支持 | 支持 | 支持 | 不支持 |
| 深度思考 | 默认开启，可调思考强度 | 不支持 | 不支持 | 不支持 |
| 流式输出 | 不支持 | 支持 | 支持 | 不支持 |
| 多通道音频 | 支持空间音频，`use_multichannel` 开启 | — | — | — |

> **注意**：[qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) 的能力表标注「深度思考：不支持」，但上下文限制与价格表中均列出了思考模式相关项（思考模式最大输入 16384、最大思维链 32768）。以能力表为准前，建议先在控制台或 API 实测确认。

> **注意**：[qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) 与 [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) 的主版本标注「批量推理：支持」并给出 Batch File / Batch Chat 单价，但同名快照 `-2026-03-15` 标注「批量推理：不支持」且无 Batch 价格。使用批量推理时请使用主版本名，不要固定到该快照。

### 实时模型

| 能力 | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus-realtime | qwen3.5-omni-flash-realtime |
| --- | --- | --- | --- |
| Function Calling | 支持 | 支持 | 支持 |
| MCP 工具 | 支持远程 MCP | 不支持 | 不支持 |
| 语音打断 | 支持 | 支持（智能语义打断） | 支持（智能语义打断） |
| 联网搜索 | 支持 | 支持 | 支持 |
| 多通道音频 | WebSocket 支持 1/2/4 声道，16 kHz PCM | — | — |
| 视频聚合 | `session.video.input.representation_compact`，默认 `none`，可设 `normal` | — | — |
| 音色 | 默认 `Tina` | 见音色列表 | 见音色列表 |
| 接入协议 | WebSocket / WebRTC / AOQ | WebSocket | WebSocket |

### 语言覆盖

- `qwen3.8-omni-flash`：音频输入 113 种语言和方言（与 Qwen3.5-Omni 一致）。
- `qwen3.5-omni-*`：60+ 种语言音频输入，30+ 种语言语音输出。
- `qwen3-omni-flash`：119 种语言文本交互，20 种语言语音交互。

> **注意**：三组语言数量口径不同（文本交互 / 音频输入 / 语音输出），不能直接横向比较；具体语种以各自模型文档中的语种列表为准。

## 上下文与历史限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| `qwen3.8-omni-flash` | 1M Token | 991808（非思考）/ 983616（思考） | 131072 |
| `qwen3.8-omni-flash-realtime` | 输入 Token 总数上限 196608 | — | 65536 |
| `qwen3.5-omni-plus` / `flash` | 262144 | 196608 | 65536 |
| `qwen3.5-omni-*-realtime` | 262144 | 196608 | 65536 |
| `qwen3-omni-flash` | 65536 | 49152（思考模式 16384） | 16384 |

`qwen3.8-omni-flash-realtime` 额外有媒体历史约束：

- 音频历史：最多 100 轮，累计 600 秒。
- 视频历史：最多 50 轮，累计 240 秒。
- 超出轮次或累计时长上限时，**自动丢弃更早的历史**；媒体累计时长不等于会话总时长，长会话需自行做上下文摘要或状态外置。

`qwen3.5-omni-flash` / `plus` 宣称支持超过 10 小时音频理解、超过 400 秒 720P（1 FPS）音视频理解，实际仍受上表 Token 上限约束。

## 关键参数速查

| 参数 | 适用模型 | 说明 |
| --- | --- | --- |
| `use_multichannel` | `qwen3.8-omni-flash` | Chat Completions 中开启多通道/空间音频输入 |
| `session.video.input.representation_compact` | `qwen3.8-omni-flash-realtime` | 视频聚合表示，`none`（默认）/ `normal` |
| 思考强度 | `qwen3.8-omni-flash` | 深度思考默认开启，可调节强度；会占用输入额度 |
| 音色参数 | Realtime 系列 | `qwen3.8-omni-flash-realtime` 默认 `Tina` |
| `web_search` | `qwen3.8-omni-flash` | Responses API 内置联网搜索工具名 |

## 使用方式

**非实时调用**

- `qwen3.8-omni-flash`：Chat Completions 或 Responses 均可，参考 [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) 中的接入指南与 API 参考。
- `qwen3.5-omni-plus` / `flash`、`qwen3-omni-flash`：通过 Chat Completions API 调用（OpenAI 兼容）。

**实时调用**

- `qwen3.5-omni-*-realtime`：WebSocket 接入，参见 Omni Realtime API。
- `qwen3.8-omni-flash-realtime`：支持 WebSocket、WebRTC、AOQ，详见 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md)。**WebSocket 接入必须使用绑定业务空间的地址**，否则连接会失败。

**地域与 API Key**

- `qwen3.8-omni-flash`：华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）。
- `qwen3.8-omni-flash-realtime`：仅华北2（北京）、新加坡。
- 其余模型：华北2（北京）、新加坡（部署范围：国际）。
- 必须使用**对应地域**的 API Key，跨地域调用会鉴权失败。

## 计费要点

北京地域原价（元 / 百万 Token，不含活动优惠）：

| 模型 | 输入音频 | 输入文本/图片/视频 | 输出文本 | 输出文本+音频 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash-realtime` | 6 | 1.5 | 4.5 | 音频 12（音频与文本分别计费） |
| `qwen3.5-omni-flash` | 18 | 2.2 | 13.3 | 72 |
| `qwen3.5-omni-plus` | 53 | 7 | 40 | 213 |
| `qwen3.5-omni-flash-realtime` | 27 | 3.3 | 20 | 107 |
| `qwen3.5-omni-plus-realtime` | 80 | 10 | 60 | 300 |
| `qwen3-omni-flash` | 15.8 | 文本 1.8 / 图片视频 3.3 | 6.9（纯文本输入）/ 12.7（含多模态输入） | 62.6 |

- Qwen3.5-Omni 系列输出语音时，**对应文本不计费**，只按「文本+音频」单价计。
- `qwen3.8-omni-flash-realtime` 输出语音时，**音频与对应文本分别计费**，与 3.5 系列口径不同，估算成本时不要套用。
- `qwen3.5-omni-flash` / `plus` 的 Batch File 输入约为实时价的 5 折，Batch Chat 与实时同价。
- `qwen3.8-omni-flash-realtime` 免费额度：100 万 Token，**仅华北2（北京）**，有效期为开通百炼 / 模型发布 / 申请通过之日起 90 天（以较晚者为准）。
- 新加坡地域单价普遍高于北京，跨境部署需单独核算。

## 限流

| 模型 | RPM | TPM |
| --- | --- | --- |
| `qwen3.8-omni-flash-realtime`（北京、新加坡） | 60 | 2,000,000 |
| 其余全模态模型（北京、新加坡） | 60 | 100,000 |

> **注意**：`qwen3.8-omni-flash-realtime` 的 TPM 为 200 万，比其他全模态模型高 20 倍。做容量规划或从 3.5 系列迁移时，请以各自模型页的限流数值为准，不要沿用统一默认值。

## 注意事项汇总

1. **能力按地域差异**：同一模型在北京与新加坡的能力表可能不同（如 `qwen3-omni-flash` 新加坡不支持 Function Calling），上线前确认目标地域。
2. **主版本 vs 快照**：主版本会随快照更新，批量推理等能力在快照上可能缺失；对行为一致性敏感的业务应固定快照并做回归。
3. **流式输出**：`qwen3.8-omni-flash` 与 `qwen3-omni-flash` 不支持流式输出，长输出场景需评估首字延迟；需要流式请选 3.5 系列或 Realtime。
4. **深度思考占额度**：`qwen3.8-omni-flash` 默认开启思考，思考模式下最大输入降至 983616 Token，长音视频输入需预留余量。
5. **实时历史裁剪**：Realtime 会话超限会静默丢弃早期音视频历史，关键信息应转成文本或外部存储。
6. **价格与限流会变**：本页数值为文档快照，实际以百炼控制台模型广场与官方限流页为准。

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)


