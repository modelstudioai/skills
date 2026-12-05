# get started with models model list omni

百炼平台的全模态（Omni）模型系列支持文本、图片、音频、视频的多模态输入，部分模型还支持语音输出和实时音视频交互。该系列包含 Qwen3.8-Omni、Qwen3.5-Omni 和 Qwen3-Omni 三代模型，按性能分为 Plus（高质量）和 Flash（高性价比）两档，并提供非实时与 Realtime（实时）两种调用模式。本文汇总各模型的能力差异、上下文限制、价格和接入方式，帮助开发者快速选型。

## 模型总览

根据 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) 目录，当前可用的 Omni 模型共 7 个：

| 模型 | 代际 | 定位 | 调用模式 |
|---|---|---|---|
| qwen3.8-omni-flash | 3.8 | 音视频理解与分析 | 非实时 |
| qwen3.8-omni-flash-realtime | 3.8 | 实时音视频交互 | 实时 |
| qwen3.5-omni-plus | 3.5 | 高质量多模态理解 | 非实时 |
| qwen3.5-omni-flash | 3.5 | 高性价比多模态理解 | 非实时 |
| qwen3.5-omni-plus-realtime | 3.5 | 高质量实时交互 | 实时 |
| qwen3.5-omni-flash-realtime | 3.5 | 高性价比实时交互 | 实时 |
| qwen3-omni-flash | 3.0 | 基础多模态理解 | 非实时 |

Qwen3.5 系列的非实时和实时模型均提供 `2026-03-15` 快照版本，功能与主版本一致，适合需要锁定模型行为的场景。

## 核心能力对比

### 输入输出模态

所有模型均支持 **文本、图片、音频、视频** 四种输入模态。输出方面：

- **非实时模型**：qwen3.8-omni-flash 仅输出文本；其余非实时模型（qwen3.5-omni-plus/flash、qwen3-omni-flash）支持文本 + 音频输出。
- **实时模型**：全部支持文本 + 音频输出。

### 关键功能矩阵

| 功能 | qwen3.8-omni-flash | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3.5-*-realtime | qwen3-omni-flash |
|---|---|---|---|---|---|---|
| Function Calling | ✅ | ✅ | ✅（文本输出时） | ✅（文本输出时） | ✅ | ✅（北京） |
| 联网搜索 | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| 深度思考 | ✅（默认开启） | — | ❌ | ❌ | — | ❌ |
| 结构化输出 | ❌ | — | ✅ JSON Object | ❌ | — | ❌ |
| 流式输出 | ❌ | — | ✅ | ✅ | — | ❌ |
| 批量推理 | ❌ | — | ✅ | ✅ | — | ❌ |
| Cache 缓存 | ✅（隐式+Session） | — | ❌ | ❌ | — | ❌ |
| MCP 工具 | — | ✅ | — | — | ❌ | — |
| 语音打断 | — | ✅ | — | — | ✅ | — |

> **注意**：[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) 主版本标注支持批量推理，但其快照版本 `qwen3.5-omni-plus-2026-03-15` 标注不支持批量推理。同样，[qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) 也存在主版本与快照版本在批量推理支持上的差异。如需使用批量推理，请以主版本为准并关注后续文档更新。

### 语言支持

- **Qwen3.8-Omni**：音频输入支持 113 种语言和方言。
- **Qwen3.5-Omni**：音频输入 60+ 种语言，语音输出 30+ 种语言。
- **Qwen3-Omni**：文本交互 119 种语言，语音交互 20 种语言。

## 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
|---|---|---|---|
| qwen3.8-omni-flash | 1,000,000 | 991,808（非思考）/ 983,616（思考） | 131,072 |
| qwen3.8-omni-flash-realtime | 196,608（输入上限） | — | 65,536 |
| qwen3.5-omni-plus / flash | 262,144 | 196,608 | 65,536 |
| qwen3.5-*-realtime | 262,144 | 196,608 | 65,536 |
| qwen3-omni-flash | 65,536 | 49,152（普通）/ 16,384（思考） | 16,384 |

[qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) 的实时会话还有媒体历史限制：音频最多 100 轮 / 累计 600 秒，视频最多 50 轮 / 累计 240 秒。超出后自动丢弃更早的历史。

## 价格概览（华北2-北京，元/百万 Token）

| 模型 | 音频输入 | 文本/图片/视频输入 | 音频输出（含文本不计费） | 纯文本输出 |
|---|---|---|---|---|
| qwen3.8-omni-flash | — | — | — | — |
| qwen3.8-omni-flash-realtime | 6 | 1.5 | 12 | 4.5 |
| qwen3.5-omni-plus | 53 | 7 | 213 | 40 |
| qwen3.5-omni-flash | 18 | 2.2 | 72 | 13.3 |
| qwen3.5-omni-plus-realtime | 80 | 10 | 300 | 60 |
| qwen3.5-omni-flash-realtime | 27 | 3.3 | 107 | 20 |
| qwen3-omni-flash | 15.8 | 文本 1.8 / 图片视频 3.3 | 62.6 | 6.9～12.7 |

> **注意**：qwen3.8-omni-flash-realtime 输出语音时，音频和对应文本**分别计费**；而 Qwen3.5-Omni-Realtime 系列输出语音时，对应文本**不计费**。两者计费逻辑不同，开发时需注意成本估算差异。

qwen3.8-omni-flash-realtime 提供 100 万 Token 免费额度（仅限北京地域，90 天有效期）。新加坡地域价格普遍高于北京约 15%–55%，具体见各模型详情页。

## 部署地域与限流

| 模型 | 支持地域 | RPM | TPM |
|---|---|---|---|
| qwen3.8-omni-flash | 北京、新加坡、港、东京、法兰克福、弗吉尼亚 | 见限流文档 | 见限流文档 |
| qwen3.8-omni-flash-realtime | 北京、新加坡 | 60 | 2,000,000 |
| 其余所有模型 | 北京、新加坡 | 60 | 100,000 |

调用时需使用对应地域的 API Key。

## 调用方式

### 非实时模型

通过 **Chat Completions API** 或 **Responses API**（仅 qwen3.8-omni-flash）调用，兼容 OpenAI SDK 格式。

- qwen3.8-omni-flash 支持 Chat Completions 和 Responses 两种接口，详见其 [接入指南](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md)。
- qwen3.5-omni-plus/flash 和 qwen3-omni-flash 通过 Chat Completions API 调用。

### 实时模型

通过 **WebSocket**、**WebRTC** 或 **AOQ** 协议接入：

- qwen3.8-omni-flash-realtime 支持 WebSocket / WebRTC / AOQ 三种接入方式，WebSocket 需绑定业务空间地址。支持多通道音频（1/2/4 声道，16 kHz PCM），可通过 `session.video.input.representation_compact` 配置视频聚合模式。
- qwen3.5-*-realtime 通过 WebSocket 接入，支持语音打断和 Function Calling，但不支持 MCP 工具。

### 选型建议

- **长音视频分析**（如会议录音转写、视频内容理解）→ qwen3.8-omni-flash（1M 上下文，支持深度思考）
- **实时语音助手**（低延迟、可打断）→ qwen3.8-omni-flash-realtime（支持 MCP、多通道音频）或 qwen3.5-*-realtime
- **多模态内容生成**（需要语音输出 + 批量处理）→ qwen3.5-omni-plus（质量优先）或 qwen3.5-omni-flash（成本优先）
- **轻量多模态问答**（预算有限、无需高级功能）→ qwen3-omni-flash

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)


