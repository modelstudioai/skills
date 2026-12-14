# 多模态交互

多模态交互是指大模型同时接收并处理文本、图像、音频及视频等多种形式的输入，并根据场景需求输出文本、语音或结构化数据的能力。在百炼平台中，该概念贯穿从离线内容分析到实时音视频对话的全链路，旨在为开发者提供“听懂、看懂、会思考”的智能应用构建基础。

## 应用场景与模式选择

百炼平台的多模态交互主要分为**非实时（Offline）**和**实时（Realtime）**两种模式，开发者需根据业务对延迟、成本及交互复杂度的要求进行选型。

### 1. 非实时交互（HTTP API）
适用于长视频理解、会议纪要生成、文档分析及离线语音合成等场景。
*   **核心能力**：支持超长上下文窗口（如 Qwen3.8-Omni-Flash 支持 1M Token），适合处理大规模媒体文件。
*   **典型模型**：`qwen3.8-omni-flash`（高精度分析）、`qwen3.5-omni-plus`（结构化输出）。
*   **接入方式**：通过 Chat Completions API 或 Responses API 进行 HTTP 请求。

### 2. 实时交互（WebSocket/WebRTC/AOQ）
适用于智能客服、AI/AR 眼镜助手、实时同传翻译及低延迟语音对话场景。
*   **核心能力**：支持全双工对话、语音打断（Barge-in）、语义 VAD（Voice Activity Detection）及流式音频输出。
*   **典型模型**：`qwen3.8-omni-flash-realtime`（旗舰级实时）、`qwen3.8-livetranslate-flash-realtime`（实时翻译）。
*   **接入方式**：
    *   **WebSocket**：通用性强，适合服务端集成及快速原型开发。
    *   **WebRTC**：内置回声消除（AEC）和降噪，适合浏览器端及移动端 App。
    *   **AOQ (AI over QUIC)**：阿里云自研协议，针对弱网环境优化，提供更稳定的低延迟体验。

### 3. 硬件设备套件（Agent Development）
针对 AI/AR 眼镜、机器人等硬件，百炼提供端到端的多模态交互开发套件。
*   **特性**：集成语音唤醒、VAD、定向识音等端侧算法，支持无代码配置 Agent 及知识库。
*   **计费**：支持按量付费（ASR/TTS/LLM 独立计费）及设备 License 订阅模式。

## 关键参数与配置

在多模态交互的开发过程中，以下参数直接决定模型的响应行为与性能表现：

| 参数/配置项 | 说明 | 适用场景/备注 |
| :--- | :--- | :--- |
| **modalities** | 指定输出模态，可选 `["text"]` 或 `["text", "audio"]`。 | 实时模型默认输出文本+音频；非实时模型通常仅输出文本。 |
| **voice** | 设置输出音色。 | Qwen3.8/3.5 默认为 `Tina`，旧版默认为 `Cherry`。支持声音复刻。 |
| **turn_detection** | 控制语音轮次检测策略。 | `server_vad`（声学检测）、`semantic_vad`（语义检测，推荐用于 Qwen3.8）、`null`（手动触发）。 |
| **use_multichannel** | 启用多通道音频输入。 | 仅在 `qwen3.8-omni-flash` 等非实时模型中通过 Chat Completions 接口设置，用于空间音频分析。 |
| **instructions** | 系统提示词，设定模型角色。 | 更新时会完全替换原有指令，不会自动追加。 |
| **translation_options** | 翻译源语言与目标语言配置。 | 仅用于 LiveTranslate 系列模型，需指定 `source_lang` 和 `target_lang`。 |

## 开发者最佳实践

1.  **模型版本选择**：
    *   若需使用最新特性（如语义 VAD、AOQ 协议、远程 MCP 工具），请优先选择 `qwen3.8` 系列模型。
    *   注意 `qwen3.8-omni-flash`（非实时）不支持[流式输出](streaming-output.md)，而 `qwen3.5` 系列通常支持。

2.  **音频格式规范**：
    *   **输入建议**：转换为 16kHz、16 bit、单声道（mono）无压缩的 WAV 或 PCM 格式。
    *   **VAD 尾点**：在测试音频文件时，确保末尾包含至少 800-1000ms 静音，以便云端 VAD 正确判定语音结束。

3.  **会话管理**：
    *   **唯一标识**：每次开启新会话需生成新的 `task_id`（SDK 自动处理，API 调用需手动确保唯一性）。
    *   **历史限制**：实时模型存在历史轮次上限（如音频最多 100 轮/600 秒），超限后自动丢弃早期信息。

4.  **功能互斥检查**：
    *   Function Calling/MCP 工具配置与联网搜索（`enable_search`）在同一会话中互斥，不可同时开启。

5.  **地域与鉴权**：
    *   实时模型主要支持华北2（北京）和新加坡地域，调用时需确保 API Key 与 Endpoint 地域一致。
    *   WebSocket 连接必须使用绑定业务空间的专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`）。

## 关联主题页

- [get started with models model list omni](../guides/get-started-with-models-model-list-omni.md)
- [agent development multimodal products](../guides/agent-development-multimodal-products.md)
- [realtime api directory omni realtime api directory](../api/realtime-api-directory-omni-realtime-api-directory.md)
- [model experience omni modal](../guides/model-experience-omni-modal.md)


