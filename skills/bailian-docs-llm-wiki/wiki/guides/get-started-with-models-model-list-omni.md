# get started with models model list omni

全模态（Omni）系列模型支持文本、图片、音频、视频输入，可分为**非实时（理解/分析）**与**实时（音视频交互）**两类，部分型号支持音频输出。本页汇总百炼平台上架的 Omni 模型清单、能力差异、上下文与关键参数，便于选型和接入。完整清单见 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md)，所有模型的推理服务供应商均为阿里云百炼。

## 模型清单与选型

| 模型 | 类型 | 输入模态 | 输出模态 | 适用场景 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash` | 非实时 | 文本/图片/音频/视频 | 文本 | 音视频理解与内容分析，长上下文 |
| `qwen3.8-omni-flash-realtime` | 实时 | 文本/流式音频/视频（连续图像帧） | 文本 + 音频 | 实时音视频交互，多通道音频、MCP |
| `qwen3.5-omni-plus` | 非实时 | 文本/图片/音频/视频 | 文本 + 音频 | 高质量长音视频理解、语音生成 |
| `qwen3.5-omni-flash` | 非实时 | 文本/图片/音频/视频 | 文本 + 音频 | 性价比型音视频理解 |
| `qwen3-omni-flash` | 非实时 | 文本/图片/音频/视频 | 文本 + 音频 | 上一代，多语言语音交互 |
| `qwen3.5-omni-plus-realtime` | 实时 | 文本/图片/音频/视频 | 文本 + 音频 | 高质量实时语音对话 |
| `qwen3.5-omni-flash-realtime` | 实时 | 文本/图片/音频/视频 | 文本 + 音频 | 低成本实时语音对话 |

选型要点：

- 只需**文本结果**且输入很长（小时级音视频、1M Token 级上下文）→ `qwen3.8-omni-flash`。
- 需要**语音输出**的非实时任务 → Qwen3.5-Omni 非实时系列（3.8-omni-flash 不输出音频）。
- 需要**低延迟双向语音、语音打断** → Realtime 系列；需要 MCP 工具或多通道音频则选 `qwen3.8-omni-flash-realtime`。

## 能力对比

| 能力 | 3.8-omni-flash | 3.8-omni-flash-realtime | 3.5-omni-plus / flash | 3.5-omni-*-realtime | qwen3-omni-flash |
| --- | --- | --- | --- | --- | --- |
| Function Calling | 支持 | 支持 | 支持（Chat Completions，文本输出） | 支持 | 北京支持，新加坡不支持 |
| 结构化输出 | 不支持 | — | plus 支持 JSON Object；flash 不支持 | — | 不支持 |
| 联网搜索 | 支持（Responses 内置工具 `web_search`） | 支持 | 支持 | 支持 | 不支持 |
| MCP 工具 | — | 支持远程 MCP | — | 不支持 | — |
| 缓存 | 隐式缓存 + Responses Session 缓存 | — | 不支持 | — | 不支持 |
| 批量推理 | 不支持 | — | 支持（见下方注意） | — | 不支持 |
| 深度思考 | 默认开启，可调思考强度 | — | 不支持 | — | 不支持 |
| 流式输出 | 不支持 | 实时流式 | 支持 | 实时流式 | 不支持 |
| 语音打断 | — | 支持 | — | 支持 | — |
| 多通道音频 | 支持空间音频，`use_multichannel` 开启 | WebSocket 支持 1/2/4 声道 | — | — | — |

语言覆盖：`qwen3.8-omni-flash` 音频输入支持 113 种语言与方言（与 Qwen3.5-Omni 一致）；Qwen3.5-Omni 文档描述为 60+ 语言音频输入、30+ 语言语音输出；`qwen3-omni-flash` 为 119 种语言文本交互、20 种语言语音交互。

## 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
| --- | --- | --- | --- |
| `qwen3.8-omni-flash` | 1M Token | 991,808（非思考）/ 983,616（思考） | 131,072 |
| `qwen3.8-omni-flash-realtime` | — | 全部输入合计 196,608 | 65,536 |
| Qwen3.5-Omni 系列（含 Realtime） | 262,144 | 196,608 | 65,536 |
| `qwen3-omni-flash` | 65,536 | 49,152（思考模式 16,384） | 16,384（思维链最长 32,768） |

`qwen3.8-omni-flash-realtime` 额外有媒体历史限制：音频最多 100 轮、累计 600 秒；视频最多 50 轮、累计 240 秒。超限时自动丢弃更早历史；**媒体累计时长不等于会话总时长**。详见 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md)。

Qwen3.5-Omni 非实时系列宣称支持超过 10 小时音频理解、超过 400 秒 720P（1 FPS）音视频理解，实际仍受上表 Token 上限约束，见 [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md)。

## 关键参数

- `use_multichannel`：Chat Completions 中开启多通道（空间音频）输入，用于 `qwen3.8-omni-flash`。
- `session.video.input.representation_compact`：Realtime 视频聚合配置，默认 `none`，可设为 `normal`（`qwen3.8-omni-flash-realtime`）。
- 音色参数：`qwen3.8-omni-flash-realtime` 默认音色 `Tina`，可选音色见音色列表文档。
- 思考强度：`qwen3.8-omni-flash` 深度思考默认开启，可调节强度；思考模式会占用更多输入预算。
- 多通道音频格式：Realtime WebSocket 多通道使用 **16 kHz PCM**。
- Responses 内置联网搜索工具名：`web_search`。

## 使用方式

**非实时调用**（`qwen3.8-omni-flash`、Qwen3.5-Omni、`qwen3-omni-flash`）

- `qwen3.8-omni-flash` 可通过 **Chat Completions** 或 **Responses** API 调用。
- Qwen3.5-Omni 与 `qwen3-omni-flash` 通过 Chat Completions API 调用；Function Calling 仅在文本输出场景生效。
- 接入示例见各模型页的「接入指南」，例如 [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md)。

**实时调用**（Realtime 系列）

- `qwen3.8-omni-flash-realtime` 支持 **WebSocket、WebRTC、AOQ** 三种接入方式。
- 通过 WebSocket 接入时**必须使用绑定业务空间的 WebSocket 地址**，否则连接不可用。
- Qwen3.5-Omni-Realtime 系列使用 Omni Realtime API，接入指南与 API 参考见 [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md)。

**地域与 API Key**

- `qwen3.8-omni-flash`：华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）。
- 其余模型：华北2（北京）、新加坡（部署范围：国际）。
- 必须使用**对应地域的 API Key**，跨地域调用会失败。

## 计费要点

华北2（北京）原价，单位：元 / 百万 Token（不含限时优惠）。

| 模型 | 输入：音频 | 输入：文本/图片/视频 | 输出：文本 | 输出：文本+音频 |
| --- | --- | --- | --- | --- |
| `qwen3.8-omni-flash-realtime` | 6 | 1.5 | 4.5 | 音频输出 12 |
| `qwen3.5-omni-plus` | 53 | 7 | 40 | 213 |
| `qwen3.5-omni-flash` | 18 | 2.2 | 13.3 | 72 |
| `qwen3.5-omni-plus-realtime` | 80 | 10 | 60 | 300 |
| `qwen3.5-omni-flash-realtime` | 27 | 3.3 | 20 | 107 |
| `qwen3-omni-flash` | 15.8 | 文本 1.8 / 图片视频 3.3 | 6.9（纯文本输入）/ 12.7（含多模态输入） | 62.6 |

- **音频输出计费口径不同**：`qwen3.8-omni-flash-realtime` 的音频及其对应文本**分别**按音频输出、文本输出单价计费；Qwen3.5-Omni-Realtime 系列**仅对音频计费**，对应文本不计费。
- Qwen3.5-Omni 非实时系列支持 Batch：Batch File 输入/输出约为实时价 5 折，Batch Chat 与实时同价（仅北京地域列出）。
- `qwen3.8-omni-flash` 的价格未在模型页列出，需查阅模型价格页。
- 免费额度：`qwen3.8-omni-flash-realtime` 提供 100 万 Token，**仅限华北2（北京）**，有效期为开通百炼、模型发布或申请通过之日起 90 天（以较晚者为准）。

## 限流

- 默认：60 RPM、100,000 TPM（北京与新加坡一致），适用于 Qwen3.5-Omni 全系列与 `qwen3-omni-flash`。
- `qwen3.8-omni-flash-realtime`：60 RPM、**2,000,000 TPM**（北京、新加坡）。

## 限制与注意事项

> **注意**：`qwen3.5-omni-plus` 与 `qwen3.5-omni-flash` 的**稳定版**标注「批量推理：支持」，但对应快照版 `*-2026-03-15` 标注「批量推理：不支持」，且稳定版价格表列出了 Batch File / Batch Chat 计费项而快照版没有。若依赖批量推理，请以控制台与实际接口行为为准，或锁定稳定版模型名。

> **注意**：`qwen3-omni-flash` 能力表标注「深度思考：不支持」，但上下文限制与价格表均包含思考模式条目（思考模式输入 16,384、思维链 32,768）。该模型思考能力的可用性存在文档冲突，建议按不支持处理并在控制台确认。

> **注意**：`qwen3.8-omni-flash` 标注「流式输出：不支持」，同时「深度思考默认开启」。长音视频输入下响应时间可能较长，对延迟敏感的场景请改用 Realtime 系列或 Qwen3.5-Omni（支持流式）。

> **注意**：`qwen3.8-omni-flash` 虽属全模态清单，但**输出模态仅文本**，不具备语音生成能力；需要 TTS 式语音输出请选择 Qwen3.5-Omni 系列。

> **注意**：语言数量在不同代际文档中口径不一致（3.8 为 113 种音频输入语言、3.5 为 60+ 输入 / 30+ 输出、qwen3 为 119 文本 / 20 语音），比较时请以对应模型页的语种列表为准。

其他工程约束：

- Realtime 会话中媒体历史按轮次与累计时长双重裁剪，长会话需自行管理上下文摘要。
- 新加坡地域部分能力弱于北京（如 `qwen3-omni-flash` 新加坡不支持 Function Calling），跨地域部署前逐项核对，见 [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md)。
- 稳定版模型名（如 `qwen3.5-omni-plus`）会随快照更新而变化；需要行为可复现时请显式指定快照版本（如 `qwen3.5-omni-plus-2026-03-15`）。

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)


