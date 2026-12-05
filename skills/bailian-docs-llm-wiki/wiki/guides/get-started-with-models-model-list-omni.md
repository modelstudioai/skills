# get started with models model list omni

百炼平台的全模态（Omni）模型系列支持文本、图片、音频、视频的多模态输入，部分模型还支持语音输出和实时音视频交互。该系列涵盖 Qwen3.8-Omni、Qwen3.5-Omni 和 Qwen3-Omni 三代模型，按使用场景分为**非实时（离线）**和**实时（Realtime）**两类。本文汇总各模型的能力差异、上下文限制、价格和调用方式，帮助开发者快速选型。

## 模型总览

根据 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) 模型列表，当前可用的 Omni 模型共 7 个：

| 模型名称 | 类型 | 输入模态 | 输出模态 | 定位 |
|---|---|---|---|---|
| qwen3.8-omni-flash | 非实时 | 文本/图片/音频/视频 | 文本 | 最新一代，1M 上下文，深度思考 |
| qwen3.5-omni-plus | 非实时 | 文本/图片/音频/视频 | 文本+音频 | 高质量，支持批量推理 |
| qwen3.5-omni-flash | 非实时 | 文本/图片/音频/视频 | 文本+音频 | 性价比，支持批量推理 |
| qwen3-omni-flash | 非实时 | 文本/图片/音频/视频 | 文本+音频 | 上一代，MoE 架构 |
| qwen3.8-omni-flash-realtime | 实时 | 文本/流式音频/视频帧 | 文本+音频 | 最新一代实时，支持 MCP |
| qwen3.5-omni-plus-realtime | 实时 | 文本/图片/音频/视频 | 文本+音频 | 高质量实时交互 |
| qwen3.5-omni-flash-realtime | 实时 | 文本/图片/音频/视频 | 文本+音频 | 性价比实时交互 |

## 关键能力对比

### 非实时模型

| 能力 | qwen3.8-omni-flash | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
|---|---|---|---|---|
| Function Calling | ✅ | ✅（文本输出时） | ✅（文本输出时） | ✅（仅北京） |
| 结构化输出 | ❌ | ✅ JSON Object | ❌ | ❌ |
| 联网搜索 | ✅ | ✅ | ✅ | ❌ |
| 深度思考 | ✅（默认开启） | ❌ | ❌ | ❌ |
| 缓存 | ✅ 隐式缓存 + Session 缓存 | ❌ | ❌ | ❌ |
| 批量推理 | ❌ | ✅ | ✅ | ❌ |
| 流式输出 | ❌ | ✅ | ✅ | ❌ |
| 多通道音频 | ✅ 空间音频 | — | — | — |
| 音频输入语种 | 113 种 | 60+ 种 | 60+ 种 | 20 种语音交互 |

> **注意**：[qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) 仅输出文本，不支持语音输出；如需语音输出请选择 Qwen3.5-Omni 或 Qwen3-Omni 系列。同时该模型不支持流式输出，这与 Qwen3.5-Omni 系列不同。

### 实时模型

| 能力 | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus-realtime | qwen3.5-omni-flash-realtime |
|---|---|---|---|
| Function Calling | ✅ | ✅ | ✅ |
| MCP 工具 | ✅ | ❌ | ❌ |
| 语音打断 | ✅ | ✅ | ✅ |
| 联网搜索 | ✅ | ✅ | ✅ |
| 多通道音频 | ✅（1/2/4 声道） | — | — |
| 接入协议 | WebSocket / WebRTC / AOQ | WebSocket | WebSocket |

## 上下文限制

| 模型 | 上下文长度 | 最大输入 | 最大输出 |
|---|---|---|---|
| qwen3.8-omni-flash | **1,000,000** | 991,808（非思考）/ 983,616（思考） | 131,072 |
| qwen3.5-omni-plus / flash | 262,144 | 196,608 | 65,536 |
| qwen3-omni-flash | 65,536 | 49,152 | 16,384 |
| qwen3.8-omni-flash-realtime | — | 196,608（总输入上限） | 65,536 |
| qwen3.5-omni-*-realtime | 262,144 | 196,608 | 65,536 |

[qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) 的实时会话还有额外的历史限制：音频最多 100 轮 / 累计 600 秒，视频最多 50 轮 / 累计 240 秒，超限后自动丢弃早期历史。

## 价格概览（华北2-北京，元/百万 Token）

### 非实时模型

| 计费项 | qwen3.8-omni-flash | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
|---|---|---|---|---|
| 输入：音频 | 参见价格页 | 53 | 18 | 15.8 |
| 输入：文本/图片/视频 | 参见价格页 | 7 | 2.2 | 1.8 / 3.3 |
| 输出：纯文本 | 参见价格页 | 40 | 13.3 | 6.9 ~ 12.7 |
| 输出：文本+音频 | — | 213 | 72 | 62.6 |

### 实时模型

| 计费项 | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus-realtime | qwen3.5-omni-flash-realtime |
|---|---|---|---|
| 输入：音频 | 6 | 80 | 27 |
| 输入：文本/图片/视频 | 1.5 | 10 | 3.3 |
| 输出：音频 | 12 | 300（含文本） | 107（含文本） |
| 输出：文本 | 4.5 | 60 | 20 |

> **注意**：qwen3.8-omni-flash-realtime 的音频输出和对应文本**分别计费**；而 [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) 和 [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) 输出语音时仅对音频计费，对应文本不额外收费。选型时需注意这一计费差异。

## 部署地域与限流

- **qwen3.8-omni-flash**：华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚），共 6 个地域。
- **qwen3.8-omni-flash-realtime**：仅华北2（北京）和新加坡。
- **其余模型**：华北2（北京）和新加坡。

所有模型的默认限流均为 **60 RPM**。TPM 方面，qwen3.8-omni-flash-realtime 为 **2,000,000 TPM**，其余模型为 **100,000 TPM**。需使用对应地域的 API Key。

## 调用方式

### 非实时调用

通过 **Chat Completions API** 或 **Responses API**（仅 qwen3.8-omni-flash 支持 Responses）发起请求，兼容 OpenAI SDK。

- qwen3.8-omni-flash：参见 [qwen3.8-omni-flash 调用方式](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) 中的接入指南链接。
- qwen3.5-omni-plus / flash：通过 Chat Completions API 调用，详见 [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md)。
- qwen3-omni-flash：通过 Chat Completions API 调用，详见 [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md)。

### 实时调用

通过 **WebSocket** 建立长连接，qwen3.8-omni-flash-realtime 还额外支持 WebRTC 和 AOQ 协议。WebSocket 接入时必须使用绑定业务空间的地址。

## 快照版本

Qwen3.5-Omni 系列的 plus、flash 及其 realtime 变体均提供 `*-2026-03-15` 快照版本，功能与主版本一致但锁定在特定日期，适合需要版本稳定性的生产环境。

> **注意**：[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) 主版本支持批量推理，但其快照版本 `qwen3.5-omni-plus-2026-03-15` 明确标注批量推理为"不支持"。同样，[qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) 主版本支持批量推理，快照版本也不支持。如需批量推理能力，请使用主版本而非快照版本。

## 选型建议

| 场景 | 推荐模型 |
|---|---|
| 长音视频理解/分析（纯文本输出） | qwen3.8-omni-flash（1M 上下文，深度思考） |
| 需要语音输出的离线任务 | qwen3.5-omni-plus（高质量）或 flash（低成本） |
| 大批量离线处理 | qwen3.5-omni-plus / flash（支持 Batch File 半价） |
| 实时语音对话助手 | qwen3.5-omni-flash-realtime（性价比）或 plus-realtime（高质量） |
| 实时交互 + MCP 工具集成 | qwen3.8-omni-flash-realtime |
| 多地域部署 | qwen3.8-omni-flash（6 个地域） |

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)


