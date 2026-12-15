# 语音合成与语音识别 API 对比

## 1. 背景与目的

在构建智能语音交互应用时，开发者通常面临两个核心需求：**将文本转化为自然流畅的音频（TTS）**以及**将音频转化为结构化文本（ASR）**。百炼平台提供了丰富的非实时语音合成（Speech Synthesis）和非实时语音识别（Speech Recognition）API，涵盖了 Qwen-Audio、CosyVoice、Paraformer、Fun-ASR 等多个主流模型系列。

本文旨在通过对比这两类 API 的关键维度、技术特性及适用场景，帮助开发者根据业务需求进行准确的技术选型，优化集成效率并控制成本。

## 2. 关键维度对比分析

下表详细对比了百炼平台语音合成（TTS）与语音识别（ASR）API 的核心差异：

| 对比维度 | 语音合成 (TTS) | 语音识别 (ASR) |
| :--- | :--- | :--- |
| **核心功能** | 文本转音频 (Text-to-Speech) | 音频转文本 (Speech-to-Text) |
| **主要支持模型** | **Qwen-Audio-TTS**, **CosyVoice** (v3.5/v3/v2), **Qwen-TTS** (flash), **MiniMax** | **Qwen-Audio-ASR** (Flash/Filetrans), **Fun-ASR** (Flash/Standard), **Paraformer** (v2等) |
| **输入格式** | **纯文本**、SSML 标记语言、LaTeX 公式<br>*(最大长度限制因模型而异，如 MiniMax <10k字符)* | **音频文件 URL**、Base64 Data URI、本地路径<br>*(支持 wav, mp3, pcm, opus 等常见格式)* |
| **输出格式** | **音频数据**：<br>- 非流式：完整音频 URL (有效期24h) 或 Base64<br>- 流式：SSE 事件流中的 Base64 音频块 | **结构化 JSON**：<br>- 转写文本<br>- 字级/句级时间戳<br>- 说话人分离信息 (Speaker Diarization)<br>- 置信度分数 |
| **API 端点类型** | **同步/流式 HTTP POST**<br>Endpoint: `/api/v1/services/audio/tts/SpeechSynthesizer`<br>或 `/api/v1/services/aigc/multimodal-generation/generation` | **混合模式**：<br>1. **同步/流式**: Flash 模型支持 SSE<br>2. **异步任务**: Filetrans/Paraformer 采用“提交-轮询”模式<br>需设置 `X-DashScope-Async: enable` |
| **高级控制参数** | - **音色定制**: 系统音色、声音复刻、声音设计<br>- **风格控制**: SSML 标签、情感指令 (`instruction`)、语速/音量/音调<br>- **特殊功能**: AIGC 隐性标识嵌入、字级时间戳返回 | - **准确率优化**: 定制热词列表 (`vocabulary_id`)<br>- **结构解析**: 说话人分离 (`diarization_enabled`)、指定说话人数<br>- **上下文增强**: 支持传入历史对话文本作为 Context |
| **SDK 支持** | Python, Java, HTTP | Python, Java, C#, Node.js, Ruby, Android, iOS, HarmonyOS, HTTP |
| **典型延迟特征** | **低延迟优先**：<br>流式输出可实现首包毫秒级响应，适合实时播报场景。 | **高吞吐/长时处理**：<br>短音频可秒级返回；长音频（录音文件）通常为分钟级异步处理。 |
| **计费方式** | 通常按**合成字符数**或**音频时长**计费。<br>不同模型单价不同（如 Plus vs Flash）。 | 通常按**识别音频时长**计费。<br>部分模型可能区分实时与非实时费率。 |

## 3. 各方案适用场景建议

### 3.1 语音合成 (TTS) 选型建议

*   **追求极致拟真与个性化 (推荐: CosyVoice / Qwen-Audio-TTS)**
    *   **场景**: 虚拟主播、有声书制作、品牌专属音色客服。
    *   **理由**: 支持声音复刻和声音设计，能生成极具辨识度的音色。CosyVoice v3.5+ 版本在音质和情感表现上更为细腻。
    *   **注意**: `cosyvoice-v3.5-plus/flash` 仅支持自定义音色，若需快速上线且无定制需求，请选择支持系统音色的旧版本或其他模型。

*   **多语言混合与复杂内容朗读 (推荐: Qwen-Audio-TTS)**
    *   **场景**: 教育课件、科技新闻播报、包含数学公式或代码的文档朗读。
    *   **理由**: 原生支持 LaTeX 公式朗读和 SSML 精细控制，对中英日等多语种混合输入的韵律处理较好。

*   **低成本快速集成 (推荐: Qwen-TTS Flash / MiniMax Turbo)**
    *   **场景**: 简单的通知播报、IoT 设备语音反馈。
    *   **理由**: Flash/Turbo 版本推理速度快，成本低。MiniMax 提供丰富的情感预设（happy, sad 等），适合需要简单情绪表达的轻量级应用。

### 3.2 语音识别 (ASR) 选型建议

*   **长音频批量处理 (推荐: Qwen-Audio-ASR-Filetrans / Paraformer)**
    *   **场景**: 会议记录归档、视频字幕生成、客服通话质检。
    *   **理由**: 专为大文件设计，支持异步提交和轮询，稳定性高。Paraformer 拥有广泛的 SDK 支持和最佳实践指南，适合企业级大规模部署。
    *   **注意**: 结果链接有效期通常为 24 小时，需及时下载存储。

*   **实时性要求较高的短音频 (推荐: Qwen-Audio-ASR Flash / Fun-ASR-Flash)**
    *   **场景**: 语音输入法、即时翻译助手、车载语音交互。
    *   **理由**: 支持 SSE 流式返回中间结果，用户可在说话过程中看到文字逐步浮现，体验更佳。
    *   **注意**: 对于 Flash 模型，音频时长需不少于 1 分钟才能触发流式中间结果返回，短音频将直接返回最终结果。

*   **专业领域高精度识别 (推荐: 任意 ASR + 定制热词)**
    *   **场景**: 医疗病历录入、法律庭审记录、金融术语识别。
    *   **理由**: 所有主要 ASR 模型均支持“定制热词”。通过预先上传专有名词列表，可显著提升特定词汇的识别准确率，降低后期人工校对成本。

## 4. 开发者技术选型参考指南

在进行技术选型时，请遵循以下决策流程：

1.  **明确方向**：
    *   如果是“让机器说话”，选择 **TTS**。
    *   如果是“让机器听懂”，选择 **ASR**。

2.  **评估延迟敏感度**：
    *   **TTS**: 若需边生成边播放（如直播弹幕回复），必须选择支持 **流式输出 (SSE)** 的模型（如 Qwen-Audio-TTS, CosyVoice）。
    *   **ASR**: 若需实时显示字幕，选择 **Flash** 系列模型；若为离线批处理，选择 **Filetrans/Paraformer**。

3.  **检查输入/输出约束**：
    *   **TTS**: 确认文本是否包含特殊符号（LaTeX/SSML）。若包含，优先选 Qwen-Audio-TTS。确认是否需要嵌入 AIGC 标识以符合合规要求。
    *   **ASR**: 确认音频来源。若是公网 URL，确保链接稳定；若是私有文件，建议使用阿里云 OSS 链接而非临时上传接口（后者限流严格且有效期短）。

4.  **地域与域名迁移**：
    *   无论 TTS 还是 ASR，强烈建议使用新的业务空间专属域名 `{WorkspaceId}.{Region}.maas.aliyuncs.com` 替代旧的 `dashscope.aliyuncs.com`，以获得更高的稳定性和隔离性。

5.  **SDK 兼容性**：
    *   若团队主要使用 .NET/C# 或移动端（Android/iOS/HarmonyOS），**ASR** 的 SDK 生态比 TTS 更完善。TTS 目前主要依赖 Python/Java SDK 或原生 HTTP 调用。

## 5. 总结

百炼平台的语音能力矩阵覆盖了从基础转换到高阶定制的完整链路。**TTS** 侧重于音色的多样性、内容的格式化解析（SSML/LaTeX）以及流式生成的低延迟；**ASR** 侧重于长音频处理的稳定性、说话人分离的结构化输出以及通过热词提升的专业领域准确率。

开发者应结合具体的业务场景（实时性、精度、成本、合规性）选择合适的模型组合，并注意利用平台提供的流式传输、异步任务管理和定制化工具来优化最终的用户体验。

## 被对比主题页

- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)


