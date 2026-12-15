# get started with models model list omni

百炼平台的全模态（Omni）模型系列支持文本、图片、音频及视频的多模态输入与输出，涵盖非实时分析与实时交互两大场景。该系列包含 Qwen3.8、Qwen3.5 和 Qwen3 多个版本，开发者可根据对延迟、成本及功能特性（如深度思考、语音打断、MCP 工具等）的需求选择合适的模型。本文汇总了各 Omni 模型的核心能力、参数限制及调用方式，旨在帮助开发者快速完成选型与接入。

## 支持的模型概览

全模态模型主要分为**非实时（Offline/Flash）**和**实时（Realtime）**两类。根据 [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) 列表，当前主要可用模型如下：

| 模型名称 | 类型 | 核心特点 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **qwen3.8-omni-flash** | 非实时 | 1M 上下文，支持深度思考，多通道音频输入 | 长音视频理解、内容分析 |
| **qwen3.8-omni-flash-realtime** | 实时 | WebSocket/WebRTC 接入，支持语音打断、远程 MCP | 实时语音助手、低延迟交互 |
| **qwen3.5-omni-plus** | 非实时 | 支持结构化输出，批量推理，60+语言输入 | 高精度多媒体分析、复杂任务处理 |
| **qwen3.5-omni-flash** | 非实时 | 性价比高，支持流式输出，批量推理 | 通用多模态理解、大规模离线处理 |
| **qwen3.5-omni-plus-realtime** | 实时 | 智能语义打断，WebSearch，Function Call | 高复杂度实时对话、搜索增强交互 |
| **qwen3.5-omni-flash-realtime** | 实时 | 轻量级实时交互，支持语音打断 | 低成本实时语音应用 |
| **qwen3-omni-flash** | 非实时 | MoE 架构，119种语言文本交互 | 基础多模态理解、跨语言沟通 |

> **注意**：`qwen3.5-omni-plus` 和 `qwen3.5-omni-flash` 的文档中提及“该模型版本功能等同于快照模型”，且部分旧版文档可能未更新最新的地域支持情况。建议以控制台实际开通状态为准。此外，`qwen3.8-omni-flash` 不支持流式输出，而 `qwen3.5` 系列通常支持，选型时需特别注意。

## 关键能力对比

### 输入与输出模态
所有列出的 Omni 模型均支持 **Text, Image, Video, Audio** 作为输入。
*   **非实时模型**（如 qwen3.8-omni-flash, qwen3.5-omni-plus）：主要输出为 **Text**。部分模型（如 qwen3.5-omni-plus）也支持 **Audio** 输出。
*   **实时模型**（如 *-realtime 后缀）：支持 **Text** 和 **Audio** 双向输出，具备语音合成能力。

### 高级功能支持
不同模型在工具调用和特殊功能上存在显著差异，详见下表：

| 功能项 | qwen3.8-omni-flash | qwen3.8-omni-flash-realtime | qwen3.5-omni-plus | qwen3.5-omni-flash | qwen3-omni-flash |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Function Calling** | ✅ (自定义工具) | ✅ (含远程 MCP) | ✅ | ✅ | ✅ (仅北京) |
| **联网搜索** | ✅ (Responses API) | ✅ | ✅ | ✅ | ❌ |
| **深度思考** | ✅ (默认开启) | ❌ | ❌ | ❌ | ❌ |
| **结构化输出** | ❌ | ❌ | ✅ (JSON Object) | ❌ | ❌ |
| **批量推理** | ❌ | ❌ | ✅ | ✅ | ❌ |
| **流式输出** | ❌ | N/A (实时协议) | ✅ | ✅ | ❌ |
| **语音打断** | N/A | ✅ | N/A | N/A | N/A |

*   **多通道音频**：`qwen3.8-omni-flash` 支持空间音频输入（通过 `use_multichannel` 开启）；`qwen3.8-omni-flash-realtime` 支持 1/2/4 声道 WebSocket 接入。
*   **缓存机制**：`qwen3.8-omni-flash` 支持隐式缓存及 Responses Session 缓存；其他多数模型暂不支持 cache 或需特定配置。

## 上下文与限流参数

### 上下文长度限制
*   **qwen3.8-omni-flash**：拥有最大的上下文窗口，达到 **1M Token**。最大输入长度为 991,808 Token（非思考模式），最大输出 131,072 Token。
*   **qwen3.5 / qwen3 系列**：标准上下文长度为 **262,144 Token**（部分旧版如 qwen3-omni-flash 为 65,536）。最大输入通常为 196,608 Token，最大输出 65,536 Token。
*   **实时模型历史限制**：`qwen3.8-omni-flash-realtime` 对媒体历史有严格限制，音频最多 100 轮（累计 600 秒），视频最多 50 轮（累计 240 秒），超出后自动丢弃早期信息。

### 限流（Rate Limiting）
大多数模型的默认限流策略较为一致，但具体数值可能因地域而异：
*   **RPM (每分钟请求数)**：通常为 **60**。
*   **TPM (每分钟 Tokens)**：
    *   `qwen3.8-omni-flash-realtime`：2,000,000 TPM。
    *   `qwen3.5` 及 `qwen3` 系列：通常为 **100,000 TPM**。
    *   `qwen3.8-omni-flash`：参考 [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) 中的限流说明，具体需查阅控制台最新配额。

## 使用方式与接入指南

### 非实时模型调用
主要通过 **Chat Completions API** 或 **Responses API** 进行 HTTP 请求。
*   **API 参考**：[Chat Completions API](../../../../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)
*   **示例代码**：参见 [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) 中的调用方式章节。
*   **地域要求**：需使用对应地域（如华北2、新加坡等）的 API Key。

### 实时模型调用
主要通过 **WebSocket**、**WebRTC** 或 **AOQ** 协议建立长连接。
*   **接入指南**：参见 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) 中的实时调用指南。
*   **关键配置**：
    *   WebSocket 必须绑定业务空间地址。
    *   音色默认 `Tina`，可通过参数调整。
    *   视频聚合可通过 `session.video.input.representation_compact` 配置。

## 计费与注意事项

### 计费模式
*   **按 Token 计费**：输入和输出分别计价。音频、视频、图片通常转换为 Token 后计费。
*   **实时模型特殊规则**：
    *   `qwen3.8-omni-flash-realtime`：音频输入/输出与文本输入/输出单价不同。
    *   `qwen3.5-omni-plus-realtime`：输出文本+音频时，**输出的文本不计费**，仅对音频部分计费（具体见 [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) 价格表）。
*   **免费额度**：部分模型（如 qwen3.8-omni-flash-realtime）提供 100 万 Token 免费额度，仅限华北2地域，有效期 90 天。

### 重要提示
1.  **地域可用性**：并非所有模型在所有地域都可用。例如，`qwen3.8-omni-flash-realtime` 目前仅支持华北2和新加坡。务必检查目标地域的支持列表。
2.  **功能差异**：`qwen3.8-omni-flash` 虽然上下文巨大且支持深度思考，但**不支持流式输出**和**批量推理**。若需流式响应或大批量离线处理，请选择 `qwen3.5` 系列。
3.  **版本迭代**：Qwen3.5 系列是 Qwen3 的全面进化版，支持更多语言（60+ 输入，30+ 输出）和更长的音视频理解时长（10小时音频/400秒视频）。新项目建议优先选用 Qwen3.5 或 Qwen3.8 系列。

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)


