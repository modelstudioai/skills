# 多模态交互能力

百炼平台的多模态交互能力是指模型同时处理文本、图像、音频及视频输入，并生成相应模态输出的综合技术体系。该能力涵盖从离线文件分析到实时全双工对话的多种场景，旨在为开发者提供“听懂、看懂、会思考”的智能化接口。

## 应用场景与选型指南

在百炼平台中，多模态交互能力主要应用于以下三类核心场景，开发者需根据延迟要求、交互模式及硬件环境选择合适的模型或套件：

### 1. 非实时分析与生成（Offline/Flash）
适用于长音视频理解、内容摘要、批量推理及高精度多媒体分析。
*   **推荐模型**：`qwen3.8-omni-flash`（支持深度思考、1M上下文）、`qwen3.5-omni-plus`（支持结构化输出、60+语言）。
*   **特点**：主要通过 HTTP API（Chat Completions/Responses）调用。部分模型支持音频输出（如 `qwen3.5-omni-plus`），但多数以文本输出为主。
*   **典型用例**：上传录音进行总结、视频内容打标、跨语言文档翻译。

### 2. 实时多模态对话（Realtime）
适用于智能语音助手、AI眼镜、机器人等需要低延迟、双向流式交互的场景。
*   **推荐模型**：`qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime`。
*   **特点**：支持 WebSocket、WebRTC 和 AOQ 三种接入协议。具备语音打断、语义 VAD（Voice Activity Detection）、声音复刻及实时视觉理解能力。
*   **典型用例**：实时语音聊天、视频通话中的地标识别、全双工客服对话。

### 3. 端侧设备集成套件（Multimodal Products）
专为 AI/AR 眼镜、学习机、智能家居等硬件设计的标准化开发套件。
*   **核心优势**：集成端侧算法（VAD、AEC、唤醒词检测）与云端大模型，降低功耗并提升响应速度。
*   **交互模式**：支持 Push2Talk（按键通话）、Tap2Talk（点击通话）和 Duplex（全双工）三种上行音频模式。
*   **适用系统**：Android、iOS、Linux 及 RTOS。

## 关键参数与配置

### 实时会话配置 (`session.update`)
在 Realtime API 中，通过 `session.update` 事件控制交互行为：
*   **`modalities`**：指定输出模态。默认值为 `["text", "audio"]`；若仅需文本回复可设为 `["text"]`。
*   **`voice`**：设置音色。Qwen3.8/3.5 系列默认为 `Tina`，历史型号可能为 `Cherry`。支持自定义复刻音色 ID。
*   **`turn_detection`**：配置语音活动检测策略。
    *   `server_vad`：基于声学特征自动划分轮次。
    *   `semantic_vad`：基于语义有效性过滤背景音和无意义附和声（推荐用于复杂环境）。
    *   `threshold`：灵敏度阈值 [-1.0, 1.0]，默认 0.5。
    *   `silence_duration_ms`：静音持续时间 [200, 6000] ms，默认 800 ms。

### 音频格式规范
*   **输入建议**：16kHz 采样率、16 bit 位深、单声道（Mono）无压缩 WAV 或 PCM 格式。
*   **多通道支持**：`qwen3.8-omni-flash` 支持空间音频输入（需开启 `use_multichannel`）；Realtime 模型支持 1/2/4 声道 WebSocket 接入。
*   **VAD 触发注意**：若使用 Tap2Talk/Duplex 模式且依赖云端 VAD，音频末尾需保留至少 800-1000ms 静音以确保结果返回。

### 上下文与限制
*   **媒体历史限制**：实时模型对会话中的媒体数据有严格上限。例如 `qwen3.8-omni-flash-realtime` 音频最多累计 600 秒（100轮），视频最多累计 240 秒（50轮），超出后早期信息将被丢弃。
*   **限流策略**：默认 RPM 通常为 60。TPM 因模型而异，Realtime 模型可达 2,000,000 TPM，非实时模型通常为 100,000 TPM。具体配额请以控制台为准。

## 开发者最佳实践

1.  **协议选型**：
    *   **后端服务/浏览器原生**：优先选择 **WebSocket**，配置简单，鉴权通过 Header 完成。
    *   **低延迟音视频通话**：选择 **WebRTC**，利用其内置的 AEC 和 UDP 传输特性，适合浏览器端复杂交互。
    *   **移动端 App**：选择 **AOQ (AI over QUIC)**，SDK 接管采集与编解码，弱网稳定性更佳。

2.  **安全与鉴权**：
    *   严禁在前端代码中硬编码长期 API Key。建议使用服务端代理或生成临时 Token（特别是 WebRTC 和 AOQ 场景）。
    *   每次新会话必须生成唯一的 `task_id` 以隔离状态。

3.  **成本优化**：
    *   **计费构成**：多模态交互通常包含 ASR（语音识别）、LLM（大模型推理）、TTS（语音合成）三部分费用。未使用的组件不计费。
    *   **特殊 Agent 计费**：新闻电台/儿童故事类 Agent 按播报句数线性计费 TTS；语音翻译类 Agent 按启动次数计费。
    *   **大规模部署**：对于超过 100 台设备的场景，建议采用预付费 License 模式以降低单位成本。

4.  **功能兼容性检查**：
    *   `qwen3.8-omni-flash` **不支持**流式输出，但支持深度思考。
    *   `qwen3.5` 系列通常支持流式输出和批量推理。
    *   旧版模型（如 `qwen3-omni-flash`）可能不支持联网搜索或 Function Calling，新项目建议优先选用 3.8 或 3.5 系列。

## 关联主题页

- [get started with models model list omni](../guides/get-started-with-models-model-list-omni.md)
- [agent development multimodal products](../guides/agent-development-multimodal-products.md)
- [realtime api directory omni realtime api directory](../api/realtime-api-directory-omni-realtime-api-directory.md)
- [model experience omni modal](../guides/model-experience-omni-modal.md)
- [world model api reference](../api/world-model-api-reference.md)


