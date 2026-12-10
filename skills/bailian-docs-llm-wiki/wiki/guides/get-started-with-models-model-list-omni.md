# get started with models model list omni

百炼平台的全模态（Omni）模型系列支持文本、图片、音频、视频的多模态输入，部分模型还支持语音输出和实时音视频交互。该系列涵盖 Qwen3.8、Qwen3.5 和 Qwen3 三代模型，分为非实时（离线理解与分析）和实时（Realtime，低延迟交互）两种调用模式，适用于语音助手、多媒体内容分析、音视频对话等场景。本文汇总各模型的能力差异、上下文限制、价格与调用方式，帮助开发者快速选型。

## 模型总览

根据 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) 模型列表，当前可用的 Omni 模型共 7 个：

| 模型名称 | 代际 | 调用模式 | 输出模态 | 定位 |
|---|---|---|---|---|
| qwen3.8-omni-flash | Qwen3.8 | 非实时 | 文本 | 音视频理解与内容分析，1M 上下文 |
| qwen3.8-omni-flash-realtime | Qwen3.8 | 实时 | 文本 + 音频 | 实时音视频交互，支持多通道音频与 MCP |
| qwen3.5-omni-plus | Qwen3.5 | 非实时 | 文本 + 音频 | 高质量全模态理解，支持结构化输出 |
| qwen3.5-omni-flash | Qwen3.5 | 非实时 | 文本 + 音频 | 性价比优先的全模态理解 |
| qwen3.5-omni-plus-realtime | Qwen3.5 | 实时 | 文本 + 音频 | 高质量实时语音交互 |
| qwen3.5-omni-flash-realtime | Qwen3.5 | 实时 | 文本 + 音频 | 性价比优先的实时语音交互 |
| qwen3-omni-flash | Qwen3 | 非实时 | 文本 + 音频 | 上一代模型，MoE 架构 |

> **注意**：qwen3.8-omni-flash 仅支持文本输出，不支持语音输出；如需语音输出请选择 Qwen3.5 系列或 Realtime 模型。

## 核心能力对比

### 非实时模型

以下信息综合自 [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md)、[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md)、[qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) 和 [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md)。

| 能力项 | qwen3.8-omni-flash | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
|---|---|---|---|---|
| Function Calling | ✅ | ✅（文本输出时） | ✅（文本输出时） | ✅（北京）/ ❌（新加坡） |
| 结构化输出 | ❌ | ✅ JSON Object | ❌ | ❌ |
| 联网搜索 | ✅ | ✅ | ✅ | ❌ |
| 深度思考 | ✅（默认开启） | ❌ | ❌ | ❌ |
| 流式输出 | ❌ | ✅ | ✅ | ❌ |
| 批量推理 | ❌ | ✅ | ✅ | ❌ |
| Cache 缓存 | ✅（隐式 + Session） | ❌ | ❌ | ❌ |
| 多通道音频 | ✅（空间音频） | — | — | — |
| 音频输入语种 | 113 种 | 60+ 种 | 60+ 种 | 20 种语音交互 |

### 实时模型

以下信息综合自 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md)、[qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) 和 [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md)。

| 能力项 | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus-realtime | qwen3.5-omni-flash-realtime |
|---|---|---|---|
| Function Calling | ✅ | ✅ | ✅ |
| MCP 工具 | ✅（远程 MCP） | ❌ | ❌ |
| 联网搜索 | ✅ | ✅ | ✅ |
| 语音打断 | ✅ | ✅ | ✅ |
| 多通道音频 | ✅（1/2/4 声道，16kHz PCM） | — | — |
| 接入协议 | WebSocket / WebRTC / AOQ | WebSocket | WebSocket |
| 音色选择 | ✅（默认 Tina） | — | — |

## 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
|---|---|---|---|
| qwen3.8-omni-flash | **1,000,000** | 991,808（非思考）/ 983,616（思考） | 131,072 |
| qwen3.8-omni-flash-realtime | — | 196,608（全部输入 Token） | 65,536 |
| qwen3.5-omni-plus / flash | 262,144 | 196,608 | 65,536 |
| qwen3.5-*-realtime | 262,144 | 196,608 | 65,536 |
| qwen3-omni-flash | 65,536 | 49,152 | 16,384 |

qwen3.8-omni-flash-realtime 额外限制：音频历史最多 100 轮 / 累计 600 秒，视频历史最多 50 轮 / 累计 240 秒。超出上限时自动丢弃更早的历史。

## 价格概览（华北2-北京，元/百万 Token）

| 模型 | 音频输入 | 文本/图片/视频输入 | 纯文本输出 | 音频输出（含文本不计费） |
|---|---|---|---|---|
| qwen3.8-omni-flash | — | — | — | 仅文本输出，详见价格页 |
| qwen3.8-omni-flash-realtime | 6 | 1.5 | 4.5 | 12（音频单独计费） |
| qwen3.5-omni-plus | 53 | 7 | 40 | 213 |
| qwen3.5-omni-flash | 18 | 2.2 | 13.3 | 72 |
| qwen3.5-omni-plus-realtime | 80 | 10 | 60 | 300 |
| qwen3.5-omni-flash-realtime | 27 | 3.3 | 20 | 107 |
| qwen3-omni-flash | 15.8 | 文本 1.8 / 图片视频 3.3 | 6.9～12.7 | 62.6 |

> **注意**：qwen3.8-omni-flash-realtime 的音频输出和对应文本**分别计费**；而 Qwen3.5-Omni-Realtime 系列仅对音频计费，对应文本不额外收费。选型时需注意这一计费差异。

新加坡地域价格约为北京的 1.2～1.8 倍，具体以各模型文档为准。qwen3.5-omni-plus 和 qwen3.5-omni-flash 的 Batch File 模式可享半价优惠。

## 部署地域与限流

| 模型 | 支持地域 | RPM | TPM |
|---|---|---|---|
| qwen3.8-omni-flash | 北京、新加坡、中国香港、东京、法兰克福、弗吉尼亚 | 见限流文档 | 见限流文档 |
| qwen3.8-omni-flash-realtime | 北京、新加坡 | 60 | 2,000,000 |
| 其余所有模型 | 北京、新加坡 | 60 | 100,000 |

调用时需使用对应地域的 API Key。

## 调用方式

### 非实时模型

通过 **Chat Completions API** 或 **Responses API**（仅 qwen3.8-omni-flash）调用，兼容 OpenAI SDK 格式。

- qwen3.8-omni-flash：支持 Chat Completions 和 Responses 两种 API，详见其[接入指南](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md)中的调用方式章节。
- qwen3.5-omni-plus / flash、qwen3-omni-flash：通过 Chat Completions API 调用。

### 实时模型

通过 **WebSocket** 接入（所有 Realtime 模型），qwen3.8-omni-flash-realtime 额外支持 **WebRTC** 和 **AOQ** 协议。

- WebSocket 接入时必须使用绑定业务空间的地址。
- qwen3.8-omni-flash-realtime 可通过 `session.video.input.representation_compact` 配置视频聚合策略（默认 `none`，可设为 `normal`）。
- 多通道音频通过 `use_multichannel` 参数开启（Chat Completions）或 WebSocket 配置。

## 快照版本

Qwen3.5 系列的非实时和实时模型均提供日期快照版本（如 `qwen3.5-omni-plus-2026-03-15`），功能与对应的滚动版本一致。使用快照版本可锁定模型行为，避免滚动更新带来的输出变化。

> **注意**：qwen3.5-omni-plus 滚动版本支持批量推理，但其快照版本 `qwen3.5-omni-plus-2026-03-15` 在北京和新加坡均标注为不支持批量推理。qwen3.5-omni-flash 存在同样的差异。如需批量推理，请使用滚动版本名称。

## 选型建议

- **长音视频内容分析**（如会议记录、长视频摘要）→ `qwen3.8-omni-flash`，1M 上下文 + 深度思考
- **需要语音输出的离线任务** → `qwen3.5-omni-plus`（质量优先）或 `qwen3.5-omni-flash`（成本优先）
- **实时语音对话 / 语音助手** → `qwen3.8-omni-flash-realtime`（最低单价 + MCP 支持）或 `qwen3.5-omni-*-realtime`（语音输出文本不额外计费）
- **需要结构化 JSON 输出** → 仅 `qwen3.5-omni-plus` 支持
- **多地域部署** → `qwen3.8-omni-flash` 覆盖 6 个地域，其余模型仅北京和新加坡

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)


