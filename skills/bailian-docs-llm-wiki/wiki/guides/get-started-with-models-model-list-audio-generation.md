# get started with models model list audio generation

百炼平台目前主要支持 `qwen-audio-3.1-tts-next` 模型进行音频生成任务。该模型突破了传统 TTS 的限制，能够基于文本、时间戳及参考音频，一次性生成包含人声、音效和环境音的完整音频内容。开发者可通过 HTTPS API 调用该服务，适用于播客、短视频及影视游戏制作等场景。

### 核心功能与适用场景

根据 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 文档指引，当前列表中的核心模型为 `qwen-audio-3.1-tts-next`。这是一款面向统一音频生成的 Audiogen 模型，其核心能力包括：

*   **多模态输入**：支持结合文本、时间戳和参考音频进行生成。
*   **多样化任务**：涵盖多语种 TTS、单人/多人对话、Podcast 播客、影视剧声景、环境音与音效合成。
*   **高质量输出**：具备更自然的人声表达、稳定的音色保持以及灵活的时间控制能力。

### 关键参数限制

在调用前，需严格遵守以下上下文限制，具体参数详见 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)：

| 参数项 | 限制说明 |
| :--- | :--- |
| **单次生成时长** | 播客场景：最长 240 秒（4 分钟）；其他场景：最长 120 秒 |
| **参考音频数量** | 最多 3 条 |
| **单条参考音频时长** | 最长 30 秒 |
| **单条参考音频大小** | 不超过 10 MB |
| **参考音频格式** | 支持 WAV、MP3、OGG Opus；**不支持**裸 PCM 格式 |

> **注意**：不同地域（如华北2北京与新加坡）的计费单价存在差异，且新加坡区域的输出 Token 单价低于输入 Token 单价，这与常规 LLM 计费逻辑可能有所不同，请以控制台实时价格为准。

### 使用方式与计费

*   **调用接口**：通过 HTTPS API 发起请求，返回结果为完整的音频文件。具体的请求参数结构及代码示例，请参照 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 中链接指向的 API 参考文档。
*   **限流策略**：无论在北京还是新加坡区域，每分钟调用次数（RPM）上限均为 180 次。
*   **计费模式**：按输入和输出的 Token 数分别计费。例如在华北2（北京）区域，输入单价为 6 元/百万 Token，输出单价为 12 元/百万 Token。

### 注意事项

1.  **格式兼容性**：上传参考音频时务必转换为 WAV、MP3 或 OGG Opus 格式，避免直接使用 PCM 数据导致调用失败。
2.  **时长规划**：若需生成超过 120 秒的非播客类音频，建议分段生成后拼接，或确认业务场景是否符合“播客”定义以利用 240 秒的上限。
3.  **效果调优**：音频生成的最终效果高度依赖提示词（Prompt）的写法，建议在正式集成前，先在百炼控制台体验区测试不同 Prompt 对音色和节奏的影响。

## 来源文档

- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)
- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)


