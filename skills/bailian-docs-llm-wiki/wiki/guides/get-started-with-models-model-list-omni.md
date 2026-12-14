# get started with models model list omni

百炼平台的全模态（Omni）模型系列支持文本、图片、音频及视频的多模态输入与输出，涵盖从非实时内容分析到实时音视频交互的多种场景。该系列主要包含 Qwen3.8、Qwen3.5 和 Qwen3 三个代际版本，开发者可根据对延迟、成本及功能特性（如深度思考、多通道音频、MCP 工具支持等）的需求选择合适的模型。

## 支持的模型概览

全模态模型分为**非实时（Offline/Flash）**和**实时（Realtime）**两大类，具体型号如下：

| 模型名称 | 类型 | 核心特点 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **qwen3.8-omni-flash** | 非实时 | 1M 上下文，支持深度思考，多通道音频输入 | 长视频理解、复杂内容分析 |
| **qwen3.8-omni-flash-realtime** | 实时 | WebSocket/WebRTC 接入，支持语音打断，远程 MCP | 实时语音助手、低延迟交互 |
| **qwen3.5-omni-plus** | 非实时 | 结构化输出，批量推理，高准确率 | 高精度多媒体分析、文档处理 |
| **qwen3.5-omni-flash** | 非实时 | 性价比高，支持[流式输出](../concepts/streaming-output.md) | 通用多模态对话、快速原型开发 |
| **qwen3.5-omni-plus-realtime** | 实时 | 智能语义打断，WebSearch，Function Call | 高端实时交互应用 |
| **qwen3.5-omni-flash-realtime** | 实时 | 轻量级实时交互，支持联网搜索 | 低成本实时语音客服 |
| **qwen3-omni-flash** | 非实时 | 基础多模态能力，119种语言文本交互 | 旧版兼容或特定语言需求场景 |

> **注意**：`qwen3.8-omni-flash` 不支持[流式输出](../concepts/streaming-output.md)，而 `qwen3.5` 和 `qwen3` 系列的非实时模型通常支持[流式输出](../concepts/streaming-output.md)。若需实时交互，必须选择带有 `-realtime` 后缀的模型。

## 关键参数与能力对比

### 1. 输入与输出模态
所有 Omni 模型均支持 **Text, Image, Video, Audio** 作为输入。
*   **非实时模型**（如 [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md)）：仅输出 **Text**。
*   **实时模型**（如 [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md)）：输出 **Text + Audio**，支持音色定制（默认 Tina）。

### 2. 上下文限制
不同代际模型的上下文窗口差异显著，直接影响可处理的媒体时长和 Token 数量：

| 模型系列 | 上下文长度 (Token) | 最大输入长度 (Token) | 备注 |
| :--- | :--- | :--- | :--- |
| **Qwen3.8-Omni** | 1M | ~990K (非思考模式) | 适合超长视频/音频分析 |
| **Qwen3.5-Omni** | 262K | 196K | 平衡性能与成本 |
| **Qwen3-Omni** | 65K | 49K | 早期版本，上下文较小 |

*   **实时模型历史限制**：以 `qwen3.8-omni-flash-realtime` 为例，音频历史最多 100 轮（累计 600 秒），视频历史最多 50 轮（累计 240 秒）。超过上限时自动丢弃更早的历史信息。

### 3. 高级功能支持
*   **深度思考 (Deep Thinking)**：仅 `qwen3.8-omni-flash` 支持，且默认开启，可调节强度。其他模型不支持。
*   **Function Calling / Tool Use**：
    *   所有模型均支持自定义工具调用。
    *   `qwen3.8-omni-flash-realtime` 额外支持 **远程 MCP 工具**。
    *   `qwen3.5-omni-plus` 支持 **结构化输出 (JSON Object)**，而 `qwen3.8-omni-flash` 不支持结构化输出。
*   **联网搜索**：大部分模型支持，但 `qwen3-omni-flash` 在部分地域不支持。Responses API 中内置工具名为 `web_search`。
*   **缓存机制**：`qwen3.8-omni-flash` 支持隐式缓存和 Responses Session 缓存；`qwen3.5` 及 `qwen3` 系列通常不支持 Cache 缓存。

## 使用方式与接入指南

### 非实时模型调用
主要通过 **Chat Completions API** 或 **Responses API** 进行 HTTP 请求。
*   **参考文档**：[qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) 提供了详细的 Chat Completions 接入示例。
*   **多通道音频**：在 `qwen3.8-omni-flash` 中，通过 Chat Completions 接口设置 `use_multichannel: true` 可启用空间音频输入。

### 实时模型调用
主要通过 **WebSocket**、**WebRTC** 或 **AOQ** 协议接入。
*   **连接要求**：必须使用绑定业务空间的 WebSocket 地址。
*   **配置项**：
    *   `session.video.input.representation_compact`：控制视频帧聚合策略（默认 `none`，可设为 `normal` 以降低带宽消耗）。
    *   **SDK 集成**：建议查阅官方 SDK 文档以简化握手和心跳维护逻辑。

## 限制与注意事项

1.  **地域与 API Key**：
    *   不同模型支持的地域不同。例如 `qwen3.8-omni-flash` 支持北京、新加坡、东京、法兰克福、弗吉尼亚等地；而 `qwen3.8-omni-flash-realtime` 目前仅支持北京和新加坡。
    *   **务必使用对应地域的 API Key**，跨地域调用会导致认证失败。

2.  **计费差异**：
    *   **实时模型**：音频输入和输出分别按 Token 计费。注意 `qwen3.8-omni-flash-realtime` 输出的文本也会计费，而 `Qwen3.5-Omni-Realtime` 系列仅对音频计费，对应文本不计费。
    *   **免费额度**：部分模型（如 `qwen3.8-omni-flash-realtime`）在北京地域提供 100 万 Token 的免费额度，有效期 90 天。

3.  **限流策略**：
    *   大多数 Omni 模型的默认限流为 **60 RPM** 和 **100,000 TPM**（每分钟请求数/Token数）。
    *   `qwen3.8-omni-flash-realtime` 的 TPM 限额较高，为 **2,000,000 TPM**。
    *   如需更高配额，请提交工单申请提升限流。

4.  **模型选型建议**：
    *   若需要**超长视频理解**或**复杂推理**，首选 `qwen3.8-omni-flash`。
    *   若需要**实时语音对话**且对延迟敏感，选择 `qwen3.8-omni-flash-realtime` 或 `qwen3.5-omni-plus-realtime`。
    *   若需要**结构化数据提取**（如 JSON），选择 `qwen3.5-omni-plus`。

## 来源文档

- [全模态](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-omni)
- [qwen3.8-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash)
- [qwen3.8-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-8-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-8-omni-flash-realtime)
- [qwen3.5-omni-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus)
- [qwen3.5-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash)
- [qwen3-omni-flash](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-omni-flash.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-omni-flash)
- [qwen3.5-omni-flash-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-flash-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-flash-realtime)
- [qwen3.5-omni-plus-realtime](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-omni/qwen3-5-omni-plus-realtime.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-omni-plus-realtime)


