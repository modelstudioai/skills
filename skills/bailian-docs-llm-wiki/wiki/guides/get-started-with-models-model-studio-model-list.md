# get started with models model studio model list

百炼（Model Studio）平台提供覆盖文本、视觉、语音、视频等多模态的模型服务。本文档汇总平台支持的全部模型类别，帮助开发者快速定位所需能力并选择合适的模型进行集成。完整分类索引参见 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)。

## 支持的模型类别

百炼平台当前支持以下 14 个模型类别：

| 类别 | 说明 |
|------|------|
| **文本生成** | 大语言模型，支持对话、摘要、翻译、代码生成等任务 |
| **视觉理解** | 图像/视频内容理解与分析 |
| **图像生成** | 根据文本描述或参考图生成图像 |
| **视频生成** | 根据提示词或参考素材生成视频 |
| **全模态** | 同时处理文本、图像、音频等多种输入输出模态 |
| **语音识别** | 将语音转为文字（ASR） |
| **语音合成** | 将文字转为语音（TTS） |
| **音频打标** | 对音频内容进行分类与标签标注 |
| **音频生成** | 生成音乐、音效等非语音类音频 |
| **语音转语音** | 端到端语音对话，无需中间文本转换 |
| **世界模型** | 用于环境模拟与预测的世界模型 |
| **3D 模型生成** | 根据文本或图像生成三维模型 |
| **向量与重排序** | 文本向量化（Embedding）及检索结果重排序（Reranking） |
| **决策模型** | 面向规划与决策场景的专用模型 |

各类别下的具体模型名称、版本及能力差异，请查阅 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 中对应子页面。

## 使用方式

1. **确定任务类型**：根据业务需求从上表中选择对应的模型类别。
2. **查阅子页面**：进入具体类别页面，获取可用模型 ID、上下文长度、计费方式等关键参数。
3. **调用 API**：通过百炼统一 API 接口，传入 `model` 参数指定模型 ID 即可发起请求。不同类别可能使用不同的 API endpoint（如 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope 原生接口），以各子页面说明为准。

## 限制和注意事项

- **模型可用性**：部分模型可能需要申请开通或处于邀测阶段，具体状态以控制台和文档为准。
- **区域与配额**：不同地域可用的模型可能存在差异，调用前请确认目标 Region 的支持情况。
- **版本迭代**：模型会持续更新，旧版本可能下线。建议关注文档中的废弃通知并及时迁移。

> **注意**：本页面为分类索引，不包含各模型的具体参数（如 token 上限、价格、速率限制）。请务必进入 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 的各子页面获取最新详情，避免因信息滞后导致集成问题。

## 来源文档

- [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) · [官网](https://help.aliyun.com/zh/model-studio/model-studio-model-list)


