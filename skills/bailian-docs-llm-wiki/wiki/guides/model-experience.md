# model experience

百炼平台的模型调用（Model Experience）提供统一的模型接入入口，覆盖文本、视觉、语音、向量和全模态五大类能力。开发者可通过平台快速体验和集成各类模型，无需自行部署推理服务。详细的分类说明参见 [模型调用](../../raw/model-user-guide/model-experience.md)。

## 支持的模型类别

| 类别 | 典型能力 | 参考文档 |
|------|---------|---------|
| **文本** | 文本生成、对话、摘要、翻译等 | [文本生成模型](../../raw/model-user-guide/model-experience/text-generation-model.md) |
| **视觉** | 图像理解、图像生成、视频生成 | [图像与视频生成](../../raw/model-user-guide/model-experience/image-and-video-generation.md) |
| **语音** | 语音识别（ASR）、语音合成（TTS） | [语音与音频](../../raw/model-user-guide/model-experience/speech-and-audio.md) |
| **向量** | 文本向量化（Embedding）、重排序（Rerank） | [向量与重排模型](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) |
| **全模态** | 多模态联合理解与生成 | [全模态模型](../../raw/model-user-guide/model-experience/omni-modal.md) |

## 使用方式

1. **控制台体验**：登录百炼控制台，在「模型广场」中选择目标模型，通过在线 Playground 直接输入测试。
2. **API 调用**：获取 API Key 后，通过 DashScope SDK 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)发起请求。不同类别的模型对应不同的 endpoint 和请求格式，具体参数请查阅各类别的子文档。
3. **应用集成**：将模型嵌入百炼应用（Agent / RAG 工作流），由平台统一调度。

## 关键参数（通用）

- `model`：模型标识符，如 `qwen-plus`、`qwen-vl-max` 等，决定调用的具体模型及版本。
- `input` / `messages`：输入内容，文本类使用 messages 数组，视觉类可能包含 image_url 字段。
- `parameters`：控制生成行为的参数集合，常见项包括 `temperature`、`top_p`、`max_tokens`、`result_format` 等。

> **注意**：不同模型类别支持的参数存在差异，例如语音模型不接受 `temperature`，向量模型不返回生成文本。请以各子文档中的参数表为准。

## 限制和注意事项

- **速率限制**：每个 API Key 有默认的 QPM / TPM 配额，超出会返回 429 错误，可在控制台申请提额。
- **上下文长度**：各模型的 context window 不同，超长输入会被截断或报错，调用前需确认模型规格。
- **计费**：按 token 用量或调用次数计费，免费额度用尽后自动转为付费，建议设置用量告警。
- **模型版本**：带日期后缀的模型 ID（如 `qwen-plus-2025-04-28`）为快照版本，不带后缀的为滚动更新版本，生产环境建议锁定快照版本以保证行为一致性。

完整的模型列表与各类别详细接入指南，请从 [模型调用](../../raw/model-user-guide/model-experience.md) 页面导航至对应子文档。

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md) · [官网](https://help.aliyun.com/zh/model-studio/model-experience)



