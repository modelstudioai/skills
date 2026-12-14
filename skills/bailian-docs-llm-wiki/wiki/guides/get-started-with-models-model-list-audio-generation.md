# get started with models model list audio generation

百炼平台目前主要支持 `qwen-audio-3.1-tts-next` 模型进行音频生成，该模型突破了传统 TTS 的限制，能够基于文本、时间戳及参考音频一次性生成包含人声、音效和环境音的完整声景。开发者可通过 HTTPS API 调用该服务，适用于播客制作、短视频配音及影视游戏音频创作等场景。

### 核心功能与适用场景

根据 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 文档指引，当前列表中的核心模型为 `qwen-audio-3.1-tts-next`。这是一款面向统一音频生成的 Audiogen 模型，其关键特性包括：

*   **多模态输入**：支持结合文本、时间戳和参考音频进行生成。
*   **丰富任务类型**：涵盖多语种 TTS、单人/多人对话、Podcast 播客、影视剧声景以及环境音与音效生成。
*   **高质量输出**：具备更自然的人声表达、稳定的音色保持能力以及灵活的时间控制。

### 关键参数与限制

在使用前，请务必注意以下上下文限制，详细规格可参考 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)：

| 参数项 | 限制说明 |
| :--- | :--- |
| **单次生成时长** | 播客场景：最长 240 秒（4 分钟）；其他场景：最长 120 秒 |
| **参考音频数量** | 最多 3 条 |
| **单条参考音频时长** | 最长 30 秒 |
| **单条参考音频大小** | 不超过 10 MB |
| **支持格式** | WAV、MP3、OGG Opus（**不支持**裸 PCM 格式） |

> **注意**：不同地域（如华北2北京与新加坡）的计费单价存在差异，且新加坡区域的输出 Token 单价低于输入 Token 单价，这与常规 LLM 计费逻辑可能有所不同，请在集成时仔细核对 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 中的价格表。

### 使用方式与计费

*   **调用接口**：通过 HTTPS API 发起请求，系统将返回完整的音频文件。具体的请求参数结构及代码示例，请查阅官方 API 参考文档。
*   **限流策略**：在华北2（北京）和新加坡区域，每分钟调用次数（RPM）上限均为 180 次。
*   **计费模式**：按输入和输出的 Token 数分别计费。具体单价因部署区域而异，建议直接访问百炼控制台获取最新优惠信息。

## 来源文档

- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)
- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)


